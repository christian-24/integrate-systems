"""Indeks zdjęć z Google Drive projektu (zlecenie właściciela 1.12.2026).

Plik `<folder karty>/media/indeks-drive.json` (zapis atomowy):
  {"skan": "2026-12-01T18:00:00", "pliki": {"Cupra /Po/IMG_1.jpg": {"rozmiar": 123, "zmiana": "…", "dodano": "…",
   "nowe": true, "post": "posty/2026-12-02-post-dnia", "dzien": "2026-12-02", "zadanie": "Nowe zdjęcie z Drive: …"}},
   "powiadomienie": "2026-12-01", "doPowiadomienia": 2}

- Pierwszy skan zapisuje stan Drive jako bazę: zdjęcia, które już tam były, nie są nowe.
- Kolejne skany (najwyżej co SCAN_MINUTES min, przy przebiegu Automatu) wykrywają zdjęcia, których nie było
  w indeksie. Każde nowe dostaje zadanie agenta „Nowe zdjęcie z Drive: <plik> → post <dzień>”, które dokłada wariant
  „Nowe zdjęcie z Drive (<folder>)” do najbliższego nieopublikowanego posta (od jutra), i jest oznaczone jako użyte
  w tym poście. Oś czasu pokazuje przy poście znaczek „nowe zdjęcie” (photos_by_folder).
- Jedno powiadomienie dziennie z liczbą nowych zdjęć (pending_notice / mark_notified).

Drive jest tylko do odczytu: moduł niczego tam nie zapisuje.
"""
import datetime
import json
import os
import tempfile

INDEX_NAME = "indeks-drive.json"
SCAN_MINUTES = 30
PHOTO_EXT = (".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".dng")
TASK_PREFIX = "Nowe zdjęcie z Drive: "
SCAN_MAX = 20000            # ochrona przed ogromnym Drive: tyle plików najwyżej w jednym skanie


def index_path(cards):
    return os.path.join(cards, "media", INDEX_NAME)


def read(cards):
    try:
        with open(index_path(cards), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get("pliki"), dict) else {}
    except (OSError, ValueError):
        return {}


def write(cards, data):
    """Zapis atomowy obok pliku (uprawnienia grupy jak folder media/)."""
    path = index_path(cards)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".indeks-", suffix=".json", dir=os.path.dirname(path))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
        os.chmod(tmp, 0o660)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def scan(root):
    """{ścieżka względna: {"rozmiar", "zmiana"}} zdjęć na Drive (bez ukrytych plików i folderów)."""
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for n in sorted(files):
            if n.startswith(".") or not n.lower().endswith(PHOTO_EXT):
                continue
            full = os.path.join(base, n)
            try:
                st = os.stat(full)
            except OSError:
                continue
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            out[rel] = {"rozmiar": st.st_size,
                        "zmiana": datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")}
            if len(out) >= SCAN_MAX:
                return out
    return out


def due(data, now):
    """Czy minęło SCAN_MINUTES od ostatniego skanu."""
    try:
        last = datetime.datetime.fromisoformat(str(data.get("skan") or ""))
    except ValueError:
        return True
    return now - last >= datetime.timedelta(minutes=SCAN_MINUTES)


def update(data, files, now):
    """Uzupełnia indeks o wynik skanu. Zwraca listę nowych ścieżek (pusta przy pierwszym skanie, który jest bazą).
    Zdjęcia usunięte z Drive zostają w indeksie z "usuniete": true (historia użycia)."""
    stamp = now.isoformat(timespec="seconds")
    first = not data.get("skan")
    known = data.setdefault("pliki", {})
    new = []
    for rel, meta in files.items():
        rec = known.get(rel)
        if rec is None:
            known[rel] = dict(meta, dodano=stamp, nowe=not first)
            if not first:
                new.append(rel)
        else:
            rec.update(meta)
            rec.pop("usuniete", None)
    for rel, rec in known.items():
        if rel not in files:
            rec["usuniete"] = True
    data["skan"] = stamp
    return new


def folder_label(rel):
    """Folder zdjęcia na Drive do nazwy wariantu: „Cupra/Po” (bez spacji na brzegach członów), „Drive” w korzeniu."""
    parts = [p.strip() for p in rel.split("/")[:-1] if p.strip()]
    return "/".join(parts) or "Drive"


def task_title(rel, day):
    name = rel.rsplit("/", 1)[-1]
    return "%s%s → post %s" % (TASK_PREFIX, name, day)


def task_detail(rel, drive_root, post_rel, day):
    label = folder_label(rel)
    return {
        "cel": "nowe zdjęcie z Drive %s/%s: dołóż do posta %s (%s) wariant „Nowe zdjęcie z Drive (%s)” według zasady "
               "„1. Zdjęcie z Drive” z marketing/wyglad-grafik.md (tylko lekka poprawka, kadr 4:5 i 9:16, skład "
               "marketing/uklad/sklad.py); gdy zdjęcie nie pasuje do tematu posta, napisz to w wyniku i nie naciągaj; "
               "istniejących wariantów nie zmieniaj" % (drive_root, rel, day, post_rel, label),
        "gotowe gdy": "w %s/post.md jest nagłówek „### Wariant N · <temat> · Nowe zdjęcie z Drive (%s)” z podpisem, "
                      "w folderze są wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), kontrola "
                      "dashboard/kontrola.py z --warianty bez „UWAGA”; nic nie opublikowano" % (post_rel, label),
        "materiał": ["marketing/wyglad-grafik.md", post_rel + "/post.md"],
    }


def mark_used(data, rel, post_rel, day, title):
    rec = data.setdefault("pliki", {}).setdefault(rel, {})
    rec.update(post=post_rel, dzien=day, zadanie=title)


def count_pending(data, new):
    data["doPowiadomienia"] = int(data.get("doPowiadomienia") or 0) + len(new)


def pending_notice(data, today):
    """Liczba nowych zdjęć do powiadomienia albo 0, gdy dziś już było powiadomienie albo nie ma nowych."""
    n = int(data.get("doPowiadomienia") or 0)
    if n <= 0 or data.get("powiadomienie") == today.isoformat():
        return 0
    return n


def mark_notified(data, today):
    data["powiadomienie"] = today.isoformat()
    data["doPowiadomienia"] = 0


def notice_text(n, project_name):
    word = "nowe zdjęcie" if n == 1 else "nowe zdjęcia" if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else "nowych zdjęć"
    return "Drive (%s): %d %s. Panel dołożył je do najbliższych postów." % (project_name, n, word)


def photos_by_folder(cards):
    """{folder posta (względny, np. "posty/2026-12-02-post-dnia"): [ścieżka zdjęcia]} nowych zdjęć użytych w postach."""
    out = {}
    for rel, rec in (read(cards).get("pliki") or {}).items():
        if rec.get("nowe") and rec.get("post"):
            out.setdefault(rec["post"], []).append(rel)
    return out
