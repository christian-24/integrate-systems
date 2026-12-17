"""Podgląd plików projektu w panelu: bezpieczne ścieżki, typy, lista folderu, nagłówki odpowiedzi.

Używa go server.py (GET /api/pliki, /api/pliki/plik, /api/pliki/info, /api/pliki/zip) i odbiór zadania
(/api/odbior/plik). Tylko biblioteka standardowa.

Zasady (dashboard/AGENCI.md, „Podgląd plików”):
- plik musi leżeć w jednym z folderów bazowych (folder projektu, folder karty) także po rozwinięciu dowiązań
  (realpath), ścieżka bez „..”, bez części ukrytych (.git, .env…) i bez nazw sekretów (*.key, *.pem, id_*, *token*,
  panel.env, *secret*, credentials*);
- typ MIME ustawia serwer według rozszerzenia; treści tekstowe (JSON, Markdown, CSV, kod) idą jako text/plain,
  HTML tylko z nagłówkiem CSP „sandbox allow-scripts” i bez dostępu do sieci, SVG w piaskownicy bez skryptów,
  nieznane typy jako application/octet-stream do pobrania.
"""
import fnmatch
import io
import os
import posixpath
import re
import stat
import zipfile

# rodzaje podglądu według rozszerzenia
KINDS = {}
for _kind, _exts in (
        ("json", ".json .geojson .webmanifest .har"),
        ("jsonl", ".jsonl .ndjson"),
        ("md", ".md .markdown"),
        ("csv", ".csv"),
        ("tsv", ".tsv .tab"),
        ("text", ".txt .log .py .js .mjs .cjs .ts .tsx .jsx .css .scss .yml .yaml .sh .bash .zsh .toml .ini .cfg .conf "
                 ".xml .sql .swift .go .rs .java .kt .c .h .cpp .hpp .rb .php .ics .srt .vtt .plist .bat .ps1 .przyklad "
                 ".diff .patch .rst .tex .gitignore .service .timer .path .r .lua .pl .vue .svelte .dockerfile .mk"),
        ("image", ".png .jpg .jpeg .webp .gif .avif .bmp .ico"),
        ("svg", ".svg"),
        ("pdf", ".pdf"),
        ("video", ".mp4 .mov .webm .m4v"),
        ("audio", ".m4a .mp3 .wav .ogg .oga .aac .flac .opus"),
        ("html", ".html .htm")):
    for _e in _exts.split():
        KINDS[_e] = _kind
TEXT_KINDS = ("json", "jsonl", "md", "csv", "tsv", "text")
NAMES_TEXT = {"makefile", "dockerfile", "readme", "license", "procfile"}

MEDIA_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
               ".gif": "image/gif", ".avif": "image/avif", ".bmp": "image/bmp", ".ico": "image/x-icon",
               ".svg": "image/svg+xml", ".pdf": "application/pdf",
               ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".m4v": "video/mp4",
               ".m4a": "audio/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg", ".oga": "audio/ogg",
               ".aac": "audio/aac", ".flac": "audio/flac", ".opus": "audio/ogg"}

# HTML: skrypty strony działają, ale bez pochodzenia panelu (bez ciasteczek i API) i bez żadnej sieci poza samym plikiem
HTML_CSP = ("sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
            "img-src data: blob:; media-src data: blob:; font-src data:; connect-src 'none'; form-action 'none'; "
            "base-uri 'none'; frame-src 'none'; object-src 'none'")
SVG_CSP = "sandbox; default-src 'none'; style-src 'unsafe-inline'; img-src data:"

SECRET_NAMES = ("*.key", "*.pem", "*.p12", "*.pfx", "*.crt", "*.der", "*.kdbx", "*.keystore", "*.jks", "id_*",
                "*token*", "*secret*", "*sekret*", "credentials*", "panel.env", "*.env", "*password*", "*haslo*",
                "*hasło*", "*.ovpn", "*.age", "*.gpg", "*.asc", "rclone.conf", "*.sqlite-journal")
SKIP_DIRS = {"node_modules", "__pycache__", ".git"}

LIST_MAX = 2000            # najwięcej pozycji w jednym folderze
RESPONSE_MAX = 512 << 20   # najwięcej bajtów w jednej odpowiedzi (cały plik albo zakres)
ZIP_MAX = 128 << 20        # „Pobierz folder”: razem
ZIP_FILES = 2000


def kind_of(name):
    """Rodzaj podglądu: json, jsonl, md, csv, tsv, text, image, svg, pdf, video, audio, html albo other."""
    low = posixpath.basename(str(name or "")).lower()
    ext = os.path.splitext(low)[1]
    if ext in KINDS:
        return KINDS[ext]
    if low in NAMES_TEXT or low.startswith(("readme", "license", "changelog")):
        return "text"
    return "other"


def mime_of(name):
    """(Content-Type, dodatkowe nagłówki) do wysłania pliku. Tekst zawsze jako text/plain (nigdy wykonywany)."""
    kind = kind_of(name)
    ext = os.path.splitext(str(name or "").lower())[1]
    if kind in TEXT_KINDS:
        return "text/plain; charset=utf-8", []
    if kind == "html":
        return "text/html; charset=utf-8", [("Content-Security-Policy", HTML_CSP), ("Referrer-Policy", "no-referrer"),
                                            ("Cross-Origin-Resource-Policy", "same-origin")]
    if kind == "svg":
        return "image/svg+xml", [("Content-Security-Policy", SVG_CSP)]
    if ext in MEDIA_TYPES:
        return MEDIA_TYPES[ext], []
    return "application/octet-stream", []


def is_secret(name):
    low = str(name or "").lower()
    return any(fnmatch.fnmatchcase(low, pat) for pat in SECRET_NAMES)


def clean_rel(rel):
    """Ścieżka względna w postaci a/b/c albo None (pusta to katalog główny ""). Odrzuca .., ukryte części i sekrety."""
    rel = str(rel or "").strip().replace("\\", "/")
    if "\x00" in rel or rel.startswith(("/", "~")) or re.match(r"^[A-Za-z]:", rel):
        return None
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    for p in parts:
        if p == ".." or p.startswith(".") or is_secret(p):
            return None
    return "/".join(parts)


def inside(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def resolve(bases, rel, want_dir=False, deny=None, allowed=None):
    """Pełna ścieżka pliku (albo folderu) względem kolejnych folderów bases albo None (realpath, kolejność ma znaczenie).
    Dowiązania: wynik po realpath musi leżeć w którymś z folderów allowed (domyślnie bases); deny(path) -> True odrzuca."""
    rel = clean_rel(rel)
    if rel is None:
        return None
    allowed = allowed or bases
    for base in bases:
        path = os.path.realpath(os.path.join(base, *rel.split("/"))) if rel else base
        if not any(inside(b, path) for b in allowed):
            continue
        tail = os.path.relpath(path, next(b for b in allowed if inside(b, path))).replace(os.sep, "/")
        if tail != "." and clean_rel(tail) != tail:
            continue                       # dowiązanie prowadzi do pliku ukrytego albo sekretu
        if deny and deny(path):
            continue
        try:
            st = os.stat(path)
        except OSError:
            continue
        if want_dir and stat.S_ISDIR(st.st_mode):
            return path
        if not want_dir and stat.S_ISREG(st.st_mode):
            return path
    return None


def info(path, rel):
    st = os.stat(path)
    name = os.path.basename(path)
    return {"name": name, "path": rel, "size": st.st_size, "mtime": int(st.st_mtime), "kind": kind_of(name),
            "mime": mime_of(name)[0]}


def listing(bases, root_index, rel, deny=None):
    """(kod, odpowiedź) listy folderu: pozycje bez ukrytych, sekretów i dowiązań wychodzących poza foldery bazowe."""
    base = bases[root_index]
    rel = clean_rel(rel)
    if rel is None:
        return 404, {"ok": False, "error": "Nie ma takiego folderu."}
    path = resolve([base], rel, want_dir=True, deny=deny, allowed=bases)
    if not path:
        return 404, {"ok": False, "error": "Nie ma takiego folderu."}
    items, more = [], False
    try:
        with os.scandir(path) as it:
            names = sorted(it, key=lambda e: e.name)
    except OSError:
        return 404, {"ok": False, "error": "Nie udało się odczytać folderu."}
    for e in names:
        if e.name.startswith(".") or is_secret(e.name) or e.name in SKIP_DIRS:
            continue
        full = os.path.realpath(e.path)
        if not any(inside(b, full) for b in bases) or (deny and deny(full)):
            continue
        try:
            st = os.stat(full)
        except OSError:
            continue
        if len(items) >= LIST_MAX:
            more = True
            break
        child = (rel + "/" if rel else "") + e.name
        if stat.S_ISDIR(st.st_mode):
            items.append({"name": e.name, "path": child, "dir": True, "mtime": int(st.st_mtime)})
        elif stat.S_ISREG(st.st_mode):
            items.append({"name": e.name, "path": child, "dir": False, "size": st.st_size, "mtime": int(st.st_mtime),
                          "kind": kind_of(e.name)})
    return 200, {"ok": True, "path": rel, "items": items, "more": more}


def folder_zip(bases, root_index, rel, deny=None):
    """(kod, bajty | komunikat): zip folderu (bez ukrytych i sekretów), najwyżej ZIP_MAX i ZIP_FILES plików."""
    rel = clean_rel(rel)
    path = resolve([bases[root_index]], rel, want_dir=True, deny=deny, allowed=bases) if rel is not None else None
    if not path:
        return 404, "Nie ma takiego folderu."
    out, total, count = io.BytesIO(), 0, 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
        for top, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not is_secret(d) and d not in SKIP_DIRS
                             and not os.path.islink(os.path.join(top, d)))
            for name in sorted(files):
                if name.startswith(".") or is_secret(name):
                    continue
                full = os.path.join(top, name)
                real = os.path.realpath(full)
                if not any(inside(b, real) for b in bases) or (deny and deny(real)) or not os.path.isfile(real):
                    continue
                size = os.path.getsize(real)
                count += 1
                total += size
                if total > ZIP_MAX or count > ZIP_FILES:
                    return 413, "Folder jest za duży do pobrania jako ZIP (najwyżej 128 MB i 2000 plików)."
                archive.write(real, os.path.relpath(full, path).replace(os.sep, "/"))
    return 200, out.getvalue()


def parse_range(header, size):
    """(start, end) z nagłówka Range: bytes=a-b albo None (cały plik); (-1, -1) gdy zakres jest poza plikiem.
    Zakres przycięty do RESPONSE_MAX bajtów."""
    m = re.match(r"^bytes=(\d*)-(\d*)$", str(header or "").strip())
    if not m or not (m.group(1) or m.group(2)):
        return None
    if m.group(1):
        start = int(m.group(1))
        end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
    else:
        start, end = max(0, size - int(m.group(2))), size - 1
    if start >= size or start > end:
        return -1, -1
    return start, min(end, start + RESPONSE_MAX - 1)
