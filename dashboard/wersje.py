"""Wersje panelu: numer i lista zmian każdego wdrożenia, liczone z historii git produkcji.

Wdrożenie to commit „Wdrożenie z gałęzi rozwoj (<sha>)” na gałęzi produkcji (robi go /usr/local/bin/wdroz-panel).
Numer wersji = kolejny numer takiego commitu w historii pierwszego rodzica (najstarszy = v1), data = data commitu.
Zmiany wersji = commity bez scaleń, które weszły tym wdrożeniem (pierwszy rodzic..wdrożenie), bez commitów danych
(„Panel: zmiany z serwera”, same szkice/ albo raporty/) i scaleń. Wpis: temat commita bez dopisków w nawiasach,
w grupie z pierwszego słowa tematu („Oś czasu: …”) albo z plików (panel.html, agents.py, server.py, standard/).

Panel liczy to przy starcie (Versions.load) i trzyma w pamięci; listy zmian zapisuje w pliku stanu (wersje.json
w katalogu uruchomień), żeby nie liczyć ich od nowa. Bez gita albo bez commitów wdrożeń numer to „nieznana”.
"""
import datetime
import json
import os
import re
import subprocess
import threading

DEPLOY_RE = re.compile(r"^Wdrożenie z gałęzi (\S+) \(([0-9a-f]{4,40})\)")
DEPLOY_GREP = "^Wdrożenie z gałęzi "
SKIP_RE = re.compile(r"^(Panel: zmiany z serwera|Scalenie\b|Merge\b|Wdrożenie z gałęzi |WIP\b)")
DATA_PATHS = ("szkice/", "raporty/")
# grupa z plików, gdy temat nie ma obszaru przed dwukropkiem (pierwsze dopasowanie wygrywa)
FILE_AREAS = (("dashboard/panel.html", "Wygląd panelu"), ("dashboard/agents.py", "Agenci"),
              ("dashboard/server.py", "Serwer panelu"), ("standard/", "Standard"))
OTHER = "Inne"
UNKNOWN = "nieznana"
KEEP = 30           # tyle ostatnich wdrożeń z listą zmian (uzupełnienie historii wstecz)
FILE_VERSION = 1


def _git(repo, *args, timeout=30):
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout if r.returncode == 0 else None


def deploys(repo):
    """Commity wdrożeń na gałęzi produkcji, od najstarszego: [{n, sha, parent, source, at}]; None bez gita."""
    out = _git(repo, "log", "--first-parent", "--format=%H%x09%P%x09%cI%x09%s", "--grep", DEPLOY_GREP, "HEAD")
    if out is None:
        return None
    items = []
    for line in out.splitlines():
        parts = line.split("\t", 3)
        if len(parts) < 4:
            continue
        sha, parents, at, subject = parts
        m = DEPLOY_RE.match(subject)
        if not m:
            continue
        items.append({"sha": sha, "parent": (parents.split() or [""])[0], "source": m.group(2), "at": at})
    items.reverse()
    for i, x in enumerate(items):
        x["n"] = i + 1
    return items


def clean(subject):
    """Temat commita jako jeden wiersz: bez dopisków w nawiasach na końcu, bez znaczników kodu, z wielkiej litery."""
    s = re.sub(r"\s+", " ", str(subject or "")).strip().replace("`", "")
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\s*[(\[][^()\[\]]*[)\]]\s*$", "", s).strip()
    s = s.rstrip(" .;,:—-").strip()
    if len(s) > 180:
        s = s[:179].rstrip() + "…"
    return s[:1].upper() + s[1:]


def split_area(subject):
    """(obszar, reszta) z tematu „Obszar: reszta”; obszar None, gdy temat go nie ma."""
    m = re.match(r"^([^:()\[\]`/]{2,40}?):\s+(\S.*)$", str(subject or "").strip())
    if not m or len(m.group(1).split()) > 5:
        return None, subject
    return m.group(1).strip(), m.group(2)


def is_data(files):
    """Commit danych: zmienia tylko szkice/ albo raporty/ (karty projektów, notatki PM)."""
    return bool(files) and all(f.startswith(DATA_PATHS) for f in files)


def file_area(files):
    for prefix, name in FILE_AREAS:
        if any(f == prefix or f.startswith(prefix) for f in files):
            return name
    return OTHER


def entry(subject, files):
    """Wpis zmiany {area, text} albo None, gdy commit nie jest zmianą panelu (dane, scalenie)."""
    subject = str(subject or "").strip()
    if not subject or SKIP_RE.match(subject) or is_data(files):
        return None
    area, rest = split_area(subject)
    text = clean(rest)
    if not text:
        return None
    return {"area": area or file_area(files), "text": text}


def parse_log(out):
    """Wyjście git log z formatem %x1e%H%x09%s i --name-only -> [(sha, temat, [pliki])]."""
    commits = []
    for block in (out or "").split("\x1e"):
        lines = [x for x in block.splitlines() if x.strip()]
        if not lines:
            continue
        sha, _, subject = lines[0].partition("\t")
        commits.append((sha, subject, [x.strip() for x in lines[1:]]))
    return commits


def changes(repo, deploy):
    """Zmiany jednego wdrożenia: [{area, text, sha}] w kolejności commitów (najstarszy pierwszy); None przy błędzie gita."""
    rng = "%s..%s" % (deploy["parent"], deploy["sha"]) if deploy.get("parent") else deploy["sha"]
    out = _git(repo, "log", "--no-merges", "--reverse", "--format=%x1e%H%x09%s", "--name-only", rng)
    if out is None:
        return None
    seen, items = set(), []
    for sha, subject, files in parse_log(out):
        e = entry(subject, files)
        if not e or (e["area"], e["text"]) in seen:
            continue
        seen.add((e["area"], e["text"]))
        e["sha"] = sha[:7]
        items.append(e)
    return items


def groups(items):
    """[{area, items:[text]}] w kolejności pierwszego wystąpienia obszaru; „Inne” na końcu."""
    order, by = [], {}
    for e in items or []:
        if e["area"] not in by:
            by[e["area"]] = []
            order.append(e["area"])
        by[e["area"]].append(e["text"])
    order.sort(key=lambda a: a == OTHER)
    return [{"area": a, "items": by[a]} for a in order]


def label(n, at):
    """„v148 · 30.11 19:05” albo „nieznana”."""
    if not n:
        return UNKNOWN
    try:
        dt = datetime.datetime.fromisoformat(str(at))
        if dt.tzinfo:
            dt = dt.astimezone().replace(tzinfo=None)
        return "v%d · %s" % (n, dt.strftime("%d.%m %H:%M"))
    except ValueError:
        return "v%d" % n


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict) or data.get("format") != FILE_VERSION or not isinstance(data.get("items"), dict):
        return {}
    return data["items"]


def _write(path, items):
    tmp = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"format": FILE_VERSION, "items": items}, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)
    except OSError:
        pass


def build(repo, path, keep=KEEP):
    """Lista wersji od najnowszej: [{n, label, at, sha, source, count, groups}] (najwyżej keep). Listy zmian bierze
    z pliku path, brakujące liczy z gita i zapisuje. Pusta lista: brak gita albo brak wdrożeń."""
    all_deploys = deploys(repo)
    if not all_deploys:
        return []
    recent = all_deploys[-keep:]
    cache = _read(path)
    fresh, dirty = {}, False
    for d in recent:
        got = cache.get(d["sha"])
        if not isinstance(got, list):
            got = changes(repo, d)
            if got is None:
                got = []
            else:
                dirty = True
        fresh[d["sha"]] = got
    if dirty or set(fresh) != set(cache):
        _write(path, fresh)
    out = []
    for d in reversed(recent):
        items = fresh[d["sha"]]
        out.append({"n": d["n"], "label": label(d["n"], d["at"]), "at": d["at"], "sha": d["sha"][:7],
                    "source": d["source"][:7], "count": len(items), "groups": groups(items)})
    return out


class Versions:
    """Wersje liczone raz przy starcie panelu (w tle), potem z pamięci."""

    def __init__(self, repo, path, keep=KEEP):
        self.repo, self.path, self.keep = repo, path, keep
        self.items = None
        self._lock = threading.Lock()

    def load(self):
        try:
            items = build(self.repo, self.path, self.keep)
        except Exception:  # noqa: BLE001  (wersje nie mogą zatrzymać panelu)
            items = []
        with self._lock:
            self.items = items
        return items

    def start(self):
        threading.Thread(target=self.load, daemon=True).start()

    def current(self):
        """Blok "version" w /api/data: {n, label, at, count}; przed policzeniem label pusty."""
        with self._lock:
            items = self.items
        if items is None:
            return {"n": 0, "label": "", "at": "", "count": 0}
        if not items:
            return {"n": 0, "label": UNKNOWN, "at": "", "count": 0}
        x = items[0]
        return {"n": x["n"], "label": x["label"], "at": x["at"], "count": x["count"]}

    def list(self):
        with self._lock:
            return list(self.items or [])
