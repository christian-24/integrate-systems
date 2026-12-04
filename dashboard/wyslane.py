"""Wysłana wersja posta (właściciel 1.12: „jak już wysłałem, warianty powinny się kasować i nie być widoczne”).

Po „Wyślij” (plan albo publikacja teraz) panel zapisuje w folderze posta wyslane.json: co wyszło albo wyjdzie
(grafika, story, film, tekst każdego kanału, kanały, czas, stan „zaplanowane” albo „opublikowane”, linki).
Warianty (wariant-N.png, wariant-N-story.png) i sekcja „## Warianty” z post.md idą do stare/warianty-<data>/
(sekcja jako warianty.md). „Anuluj plan” przenosi je z powrotem. Niczego nie kasuje: pliki tylko się przenoszą.

Migracja przy starcie panelu (migrate): publikacje z `zaplanowane:`, `wynik: opublikowane …` albo zamknięte
z `link:` dostają wyslane.json z bieżących plików posta, a ich warianty trafiają do archiwum.
"""
import datetime
import hashlib
import json
import os
import re
import tempfile

FILE = "wyslane.json"
ARCHIVE = "stare"
SECTION_FILE = "warianty.md"
VARIANT = re.compile(r"^wariant-\d{1,3}(?:-story)?\.(?:png|jpe?g|webp)$", re.I)
SECTION = re.compile(r"^## Warianty[ \t]*\n[\s\S]*?(?=^## |\Z)", re.M)
FILM_NAMES = ("film.mp4", "film.mov")
SCHED = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d)(?:;\s*(.*))?$")
PUBLISHED = re.compile(r"^opublikowane (\d\d)\.(\d\d) (\d\d:\d\d)")
LINK = re.compile(r"\b(facebook|instagram|reels|linkedin|story|fbstory) (https://\S+?),?(?=\s|$)")
CHANNEL_SECTIONS = {"facebook": ("Facebook",), "instagram": ("Instagram", "Reels", "Facebook"),
                    "reels": ("Reels", "Facebook"), "linkedin": ("LinkedIn",),
                    "story": ("Instagram",), "fbstory": ("Facebook",)}


def _plain(folder, name):
    p = os.path.join(folder, name)
    return os.path.isfile(p) and not os.path.islink(p)


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def _write_text(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    try:
        os.chmod(tmp, os.stat(path).st_mode & 0o7777)
    except OSError:
        os.chmod(tmp, 0o664)
    os.replace(tmp, path)


def read(folder):
    """Zapis wysłanej wersji albo None."""
    try:
        with open(os.path.join(folder, FILE), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except (OSError, ValueError, TypeError):
        return None


def write(folder, data):
    path = os.path.join(folder, FILE)
    if not os.path.exists(path):
        with open(path, "a", encoding="utf-8"):
            pass
        os.chmod(path, 0o664)
    _write_text(path, json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def variant_files(folder):
    try:
        return sorted(n for n in os.listdir(folder) if VARIANT.match(n) and _plain(folder, n))
    except OSError:
        return []


def has_variants(folder):
    if variant_files(folder):
        return True
    try:
        with open(os.path.join(folder, "post.md"), encoding="utf-8") as f:
            return bool(SECTION.search(f.read()))
    except OSError:
        return False


def archive(folder, day=None):
    """Warianty i sekcja „## Warianty” do stare/warianty-<data>[-n]/. Ścieżka względna archiwum albo "" (nic do przeniesienia)."""
    names = variant_files(folder)
    post = os.path.join(folder, "post.md")
    text = ""
    if os.path.isfile(post):
        with open(post, encoding="utf-8") as f:
            text = f.read()
    sec = SECTION.search(text)
    if not names and not sec:
        return ""
    base = "warianty-" + (day or datetime.date.today().isoformat())
    rel, n = os.path.join(ARCHIVE, base), 2
    while os.path.exists(os.path.join(folder, rel)):
        rel, n = os.path.join(ARCHIVE, "%s-%d" % (base, n)), n + 1
    dest = os.path.join(folder, rel)
    os.makedirs(dest)
    for name in names:
        os.replace(os.path.join(folder, name), os.path.join(dest, name))
    if sec:
        with open(os.path.join(dest, SECTION_FILE), "w", encoding="utf-8") as f:
            f.write(sec.group(0).rstrip() + "\n")
        rest = (text[:sec.start()] + text[sec.end():]).rstrip() + "\n"
        _write_text(post, rest)
    return rel


def restore(folder, rel):
    """Warianty z archiwum z powrotem do folderu posta (plik o tej samej nazwie w folderze zostaje). Liczba plików."""
    src = os.path.realpath(os.path.join(folder, rel or ""))
    if not rel or os.path.commonpath([os.path.realpath(folder), src]) != os.path.realpath(folder) or not os.path.isdir(src):
        return 0
    moved = 0
    for name in sorted(os.listdir(src)):
        if VARIANT.match(name) and not os.path.exists(os.path.join(folder, name)):
            os.replace(os.path.join(src, name), os.path.join(folder, name))
            moved += 1
    sec_path = os.path.join(src, SECTION_FILE)
    post = os.path.join(folder, "post.md")
    if os.path.isfile(sec_path) and os.path.isfile(post):
        with open(post, encoding="utf-8") as f:
            text = f.read()
        if not SECTION.search(text):
            with open(sec_path, encoding="utf-8") as f:
                sec = f.read().strip()
            _write_text(post, text.rstrip() + "\n\n" + sec + "\n")
            os.remove(sec_path)           # treść wróciła do post.md
    try:
        os.rmdir(src)
    except OSError:
        pass
    return moved


def snapshot(folder, info, chans, state, at, caption, links=None, archived=""):
    """Co wyszło albo wyjdzie: pliki posta w chwili zapisu i tekst każdego kanału (caption: publikacja.caption)."""
    film = next((n for n in FILM_NAMES if _plain(folder, n)), "")
    img = "grafika.png" if not film and _plain(folder, "grafika.png") else ""
    story = "grafika-story.png" if _plain(folder, "grafika-story.png") else ""
    return {"stan": state, "czas": at, "kanaly": list(chans),
            "grafika": img, "grafikaSha": _sha(os.path.join(folder, img)) if img else "",
            "story": story, "film": film,
            "tekst": {ch: caption(info, *CHANNEL_SECTIONS.get(ch, ("Facebook",))) for ch in chans},
            "linki": dict(links or {}), "archiwum": archived,
            "zapisano": datetime.datetime.now().isoformat(timespec="seconds")}


def sent(folder, info, chans, state, at, caption, links=None, day=None):
    """Po planie albo publikacji: warianty do archiwum (raz) i wyslane.json. Zwraca zapis."""
    old = read(folder) or {}
    rel = old.get("archiwum") or ""
    more = archive(folder, day)            # nowe warianty po wcześniejszym zapisie też idą do archiwum
    rel = rel or more
    d = snapshot(folder, info, chans, state, at, caption, links, rel)
    if more and more != rel:
        d["archiwumDodatkowe"] = sorted(set(old.get("archiwumDodatkowe") or []) | {more})
    write(folder, d)
    return d


def cancel(folder):
    """„Anuluj plan”: warianty wracają, wyslane.json znika. Opublikowanego posta nie rusza. True, gdy coś cofnięto."""
    d = read(folder)
    if not d or d.get("stan") != "zaplanowane":
        return False
    for rel in [d.get("archiwum") or ""] + list(d.get("archiwumDodatkowe") or []):
        restore(folder, rel)
    os.remove(os.path.join(folder, FILE))
    return True


def published_at(result, year):
    """„opublikowane 01.12 07:51: …” → „RRRR-12-01 07:51” albo ""."""
    m = PUBLISHED.match(result or "")
    return "%d-%s-%s %s" % (year, m.group(2), m.group(1), m.group(3)) if m else ""


def task_state(t):
    """('zaplanowane'|'opublikowane'|'', czas, kanały, linki) z pól zadania publikacji (zaplanowane:, wynik:, link:)."""
    d = t.get("detail") or {}
    if t.get("kind") != "publikacja" or t.get("row") == "reklama":
        return "", "", [], {}
    result = str(d.get("result") or "")
    link = str(d.get("link") or (d.get("stats") or {}).get("link") or "").strip()
    year = int(str(t.get("date") or "0000")[:4] or 0) or datetime.date.today().year
    if result.startswith("opublikowane"):
        links = {m.group(1): m.group(2) for m in LINK.finditer(result)}
        return "opublikowane", published_at(result, year), list(links), links
    m = SCHED.match(str(d.get("scheduled") or "").strip())
    if m and t.get("state") not in ("done", "cancelled"):
        chans = [c.strip() for c in (m.group(2) or "").split(",") if c.strip()]
        return "zaplanowane", m.group(1), chans, {}
    if t.get("state") == "done" and link.startswith("https://"):
        ch = "instagram" if "instagram.com" in link else "linkedin" if "linkedin.com" in link else "facebook"
        return "opublikowane", "", [ch], {ch: link}
    return "", "", [], {}


def ensure(folder, t, info, caption):
    """Publikacja wysłana według pól zadania, a folder bez wyslane.json albo z wariantami: uporządkuj. Zapis albo None."""
    state, at, chans, links = task_state(t)
    if not folder:
        return None
    d = read(folder)
    if not state:
        if d and d.get("stan") == "zaplanowane":      # plan zniknął z wiersza (np. zmiana w pliku): warianty wracają
            cancel(folder)
        return None
    if d and d.get("stan") == "opublikowane" and state == "zaplanowane":
        return d                          # publikacja w toku: wiersz jeszcze ma zaplanowane:
    if d and d.get("stan") == state and not has_variants(folder):
        return d
    if d and d.get("stan") == state:      # warianty dodane po wysłaniu: tylko do archiwum
        more = archive(folder)
        if more:
            d["archiwumDodatkowe"] = sorted(set(d.get("archiwumDodatkowe") or []) | {more})
            write(folder, d)
        return d
    return sent(folder, info, chans or ["facebook"], state, at or str(t.get("date") or "")[:10], caption, links,
                day=(at or str(t.get("date") or ""))[:10] or None)


def migrate(tasks, folder_of, info_of, caption, log=None):
    """Jednorazowe uporządkowanie wysłanych postów (przy starcie panelu). [(id publikacji, folder, archiwum)]."""
    done = []
    for t in tasks:
        if not task_state(t)[0]:
            continue
        folder = folder_of(t)
        if not folder:
            continue
        before = read(folder)
        if before and not has_variants(folder):
            continue
        try:
            d = ensure(folder, t, info_of(folder), caption)
        except OSError as e:
            if log:
                log("wysłane posty: %s: %s" % (os.path.basename(folder), e))
            continue
        if d:
            done.append((t["id"], folder, d.get("archiwum") or ""))
    return done
