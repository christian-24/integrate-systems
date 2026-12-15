"""Dokumenty marketingu projektu i wiedza ogólna, z datą stanu każdego pliku.

- `lista(folder)`: pliki z `<folder projektu>/marketing/dokumenty/**` (.md, .csv, .txt), bez ukrytych.
- `wiedza()` i `czytaj_wiedze(nazwa)`: pliki z `dashboard/marketing/wiedza/`.
- `prywatne(pid)` i `czytaj_prywatny(pid, nazwa)`: pliki z `PANEL_MARKETING_DIR/<pid>/prywatne/` (dane osób,
  poza repozytorium). Nigdy nie trafiają do `/api/data`.
- `stan_z_tekstu(tekst)`: data stanu z pierwszych wierszy tekstu, jako RRRR-MM-DD.

Tylko biblioteka standardowa.
"""
import datetime
import os
import tempfile
import stat
import re

TU = os.path.dirname(os.path.abspath(__file__))
WIEDZA_DIR = os.path.join(TU, "wiedza")
ROZSZERZENIA = (".md", ".csv", ".txt")
INDEKS = "INDEKS.md"
GRUPA_WIEDZY = "Wiedza ogólna"
WIERSZE_STANU = 15
PID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,80}$")

MIESIACE = {"sty": 1, "lut": 2, "mar": 3, "kwi": 4, "maj": 5, "cze": 6, "lip": 7, "sie": 8,
            "wrz": 9, "paź": 10, "paz": 10, "lis": 11, "gru": 12}

SLOWO_STANU = re.compile(r"\b(stan|aktualizacja|aktualizacji|raport|odczyt|data)\b", re.IGNORECASE)
DATA = re.compile(
    r"(?<!\d)(?P<iso>(?P<r1>\d{4})-(?P<m1>\d{1,2})-(?P<d1>\d{1,2}))(?!\d)"
    r"|(?<![\d.])(?P<pl>(?P<d2>\d{1,2})\.(?P<m2>\d{1,2})\.(?P<r2>\d{4}))(?!\d)"
    r"|(?<!\d)(?P<slow>(?P<d3>\d{1,2})\s+(?P<m3>[a-ząćęłńóśźż]{3,})\.?\s+(?P<r3>\d{4}))(?!\d)",
    re.IGNORECASE,
)
WIERSZ_INDEKSU = re.compile(r"^\|\s*\[[^\]]*\]\(([^)]+)\)\s*\|.*?\|\s*(\d{4}-\d{2}-\d{2})\s*\|")


def _data(m):
    try:
        if m.group("iso"):
            r, mi, d = int(m.group("r1")), int(m.group("m1")), int(m.group("d1"))
        elif m.group("pl"):
            r, mi, d = int(m.group("r2")), int(m.group("m2")), int(m.group("d2"))
        else:
            mi = MIESIACE.get(m.group("m3").lower()[:3])
            if not mi:
                return None
            r, d = int(m.group("r3")), int(m.group("d3"))
        return datetime.date(r, mi, d).isoformat()
    except (ValueError, TypeError):
        return None


def stan_z_tekstu(tekst, wierszy=WIERSZE_STANU):
    """Data stanu z pierwszych wierszy: „Stan na 15.12.2026”, „Aktualizacja: 15.12.2026, 20:15”,
    „# Meta: raport 15.12.2026, wieczór”, „stan: 2026-12-15”, „stan na 15 lis 2026”. Inaczej None."""
    if not isinstance(tekst, str):
        return None
    for wiersz in tekst.splitlines()[:wierszy]:
        slowo = SLOWO_STANU.search(wiersz)
        if not slowo:
            continue
        for m in DATA.finditer(wiersz, slowo.start()):
            d = _data(m)
            if d:
                return d
    return None


def _poczatek(sciezka, ile=16384):
    try:
        with open(sciezka, "rb") as f:
            return f.read(ile).decode("utf-8", errors="replace")
    except OSError:
        return ""


def _tytul(sciezka, poczatek):
    if sciezka.lower().endswith(".md"):
        for wiersz in poczatek.splitlines()[:80]:
            if re.match(r"^#{1,6}\s+\S", wiersz):
                return wiersz.lstrip("#").strip()
    return os.path.basename(sciezka)


def _w_srodku(sciezka, baza):
    r = os.path.realpath(sciezka)
    b = os.path.realpath(baza)
    return r == b or r.startswith(b + os.sep)


def _pliki(baza):
    """Względne ścieżki (z „/”) plików .md .csv .txt w `baza`, rekurencyjnie, bez ukrytych i bez wyjść poza katalog."""
    wynik = []
    if not os.path.isdir(baza):
        return wynik
    for katalog, podkatalogi, pliki in os.walk(baza):
        podkatalogi[:] = sorted(d for d in podkatalogi if not d.startswith("."))
        for nazwa in pliki:
            if nazwa.startswith(".") or not nazwa.lower().endswith(ROZSZERZENIA):
                continue
            pelna = os.path.join(katalog, nazwa)
            if not os.path.isfile(pelna) or not _w_srodku(pelna, baza):
                continue
            wynik.append(os.path.relpath(pelna, baza).replace(os.sep, "/"))
    return wynik


def _stany_z_indeksu(baza):
    stany = {}
    tekst = _poczatek(os.path.join(baza, INDEKS), 262144)
    for wiersz in tekst.splitlines():
        m = WIERSZ_INDEKSU.match(wiersz.strip())
        if m:
            stany[m.group(1).strip().lstrip("./")] = m.group(2)
    return stany


def _wpis(baza, rel, prefiks, grupa, stany, prywatny):
    pelna = os.path.join(baza, *rel.split("/"))
    poczatek = _poczatek(pelna)
    stan = None if rel.lower().endswith(".csv") else stan_z_tekstu(poczatek)
    if stan is None:
        stan = stany.get(rel)
    try:
        rozmiar = os.path.getsize(pelna)
    except OSError:
        rozmiar = 0
    return {"sciezka": prefiks + rel, "nazwa": rel, "tytul": _tytul(pelna, poczatek), "grupa": grupa,
            "stan": stan, "rozmiar": rozmiar, "prywatny": prywatny}


def _grupa(rel):
    return rel.split("/", 1)[0] if "/" in rel else ""


def _kolejnosc(w):
    return (w["nazwa"] != INDEKS, w["grupa"], w["nazwa"].lower())


def lista(folder):
    """Dokumenty projektu z `<folder>/marketing/dokumenty/**`. INDEKS.md pierwszy, potem grupa i nazwa."""
    if not folder:
        return []
    baza = os.path.join(folder, "marketing", "dokumenty")
    stany = _stany_z_indeksu(baza)
    wpisy = [_wpis(baza, rel, "marketing/dokumenty/", _grupa(rel), stany, False) for rel in _pliki(baza)]
    return sorted(wpisy, key=_kolejnosc)


def wiedza(katalog=None):
    """Pliki wiedzy ogólnej (`dashboard/marketing/wiedza/*.md`), README.md pierwszy."""
    baza = katalog or WIEDZA_DIR
    wpisy = [_wpis(baza, rel, "wiedza/", GRUPA_WIEDZY, {}, False)
             for rel in _pliki(baza) if "/" not in rel and rel.lower().endswith(".md")]
    return sorted(wpisy, key=lambda w: (w["nazwa"] != "README.md", w["nazwa"].lower()))


def _bezpieczna_nazwa(nazwa):
    if not isinstance(nazwa, str) or not nazwa or "\\" in nazwa or "\x00" in nazwa:
        return False
    if nazwa.startswith("/") or any(c in ("", ".", "..") or c.startswith(".") for c in nazwa.split("/")):
        return False
    return True


def _czytaj(sciezka):
    try:
        with open(sciezka, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def czytaj_wiedze(nazwa, katalog=None):
    """Tekst pliku wiedzy. Tylko nazwy z `wiedza()`; „wiedza/” na początku jest dozwolone. Inaczej None."""
    if isinstance(nazwa, str) and nazwa.startswith("wiedza/"):
        nazwa = nazwa[len("wiedza/"):]
    if not _bezpieczna_nazwa(nazwa) or "/" in nazwa:
        return None
    if nazwa not in {w["nazwa"] for w in wiedza(katalog)}:
        return None
    return _czytaj(os.path.join(katalog or WIEDZA_DIR, nazwa))


def katalog_danych(katalog=None):
    return os.path.expanduser(katalog or os.environ.get("PANEL_MARKETING_DIR", "").strip() or "~/dane/marketing")


def _katalog_prywatny(pid, katalog=None):
    if not isinstance(pid, str) or not PID.match(pid):
        return None
    return os.path.join(katalog_danych(katalog), pid, "prywatne")


def prywatne(pid, katalog=None):
    """Pliki z danymi osób z `PANEL_MARKETING_DIR/<pid>/prywatne/` (prywatny: true). Brak katalogu = []."""
    baza = _katalog_prywatny(pid, katalog)
    if not baza:
        return []
    wpisy = [_wpis(baza, rel, "prywatne/", _grupa(rel), {}, True) for rel in _pliki(baza)]
    return sorted(wpisy, key=_kolejnosc)


def czytaj_prywatny(pid, nazwa, katalog=None):
    """Tekst pliku prywatnego. Tylko nazwy z `prywatne(pid)`; „prywatne/” na początku jest dozwolone. Inaczej None."""
    if isinstance(nazwa, str) and nazwa.startswith("prywatne/"):
        nazwa = nazwa[len("prywatne/"):]
    baza = _katalog_prywatny(pid, katalog)
    if not baza or not _bezpieczna_nazwa(nazwa):
        return None
    if nazwa not in {w["nazwa"] for w in prywatne(pid, katalog)}:
        return None
    return _czytaj(os.path.join(baza, *nazwa.split("/")))


SKRZYNKA = "/home/agent/dane/marketing-wysylka"   # wysyłka plików prywatnych z Maca (grupa projekty, 2770)
SKRZYNKA_TYPY = (".md", ".csv", ".txt")
SKRZYNKA_MAX = 2 * 1024 * 1024


def odbierz_prywatne(pid, skrzynka=None, katalog=None):
    """Przenosi pliki z `<skrzynka>/<pid>/prywatne/**` do katalogu prywatnego projektu (pliki 0600, katalogi 0700).

    Skrzynka: argument, inaczej PANEL_MARKETING_SKRZYNKA (pusta wartość wyłącza), inaczej SKRZYNKA. Bierze tylko zwykłe
    pliki .md/.csv/.txt do 2 MB, bez dowiązań i ukrytych nazw; plik w skrzynce usuwa po skopiowaniu (gdy może).
    Zwraca liczbę przeniesionych plików. Nigdy nie rzuca wyjątku."""
    try:
        if skrzynka is None:
            env = os.environ.get("PANEL_MARKETING_SKRZYNKA")
            skrzynka = env.strip() if env is not None else SKRZYNKA
        cel = _katalog_prywatny(pid, katalog)
        if not skrzynka or not cel:
            return 0
        zrodlo = os.path.join(skrzynka, pid, "prywatne")
        if not os.path.isdir(zrodlo) or os.path.islink(zrodlo):
            return 0
        ile = 0
        for kat, katalogi, pliki in os.walk(zrodlo):
            katalogi[:] = [k for k in katalogi if not k.startswith(".") and not os.path.islink(os.path.join(kat, k))]
            for nazwa in pliki:
                sciezka = os.path.join(kat, nazwa)
                rel = os.path.relpath(sciezka, zrodlo)
                st = os.lstat(sciezka)
                if (nazwa.startswith(".") or os.path.splitext(nazwa)[1].lower() not in SKRZYNKA_TYPY
                        or not stat.S_ISREG(st.st_mode) or st.st_size > SKRZYNKA_MAX or ".." in rel.split(os.sep)):
                    continue
                with open(sciezka, "rb") as f:
                    dane = f.read(SKRZYNKA_MAX + 1)
                docel = os.path.join(cel, rel)
                os.makedirs(os.path.dirname(docel), mode=0o700, exist_ok=True)
                fd, tmp = tempfile.mkstemp(dir=os.path.dirname(docel), prefix=".tmp-")
                with os.fdopen(fd, "wb") as f:
                    f.write(dane)
                os.chmod(tmp, 0o600)
                os.replace(tmp, docel)
                ile += 1
                try:
                    os.remove(sciezka)
                except OSError:
                    pass
        return ile
    except Exception:  # noqa: BLE001  (skrzynka nie może zepsuć widoku dokumentów)
        return 0
