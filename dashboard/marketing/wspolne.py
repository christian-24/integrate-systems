"""Wspólne narzędzia silnika „Marketing”: czas, liczby, teksty bez długich myślników, ochrona danych osób.

Czas w rejestrze: tekst RRRR-MM-DD albo RRRR-MM-DDTGG:MM (czas lokalny Polski, bez strefy); sam dzień = 00:00.
Kwoty w zł jako liczby; na wejściu przecinek dziesiętny i spacje tysięcy („1 590 zł”, „27,63”).
"""
import datetime
import math
import re
import unicodedata

try:
    from zoneinfo import ZoneInfo
    _STREFA = ZoneInfo("Europe/Warsaw")
except Exception:  # noqa: BLE001  (brak modułu albo bazy stref: czas lokalny)
    _STREFA = None

MYSLNIKI = ("\u2013", "\u2014")
PRYWATNE_POLA = ("imie", "nazwisko", "telefon", "email", "osoba", "mail")
# Numer telefonu: opcjonalnie +48 albo 0048, potem 7 i więcej cyfr rozdzielonych spacjami, kropkami, ukośnikami,
# nawiasami albo łącznikami („600 123 456”, „600.123.456”, „(600) 123 456”, „+48 600-123-456”).
TELEFON = re.compile(r"(?:(?:\+|00)\s?48[\s./()-]{0,2})?(?:\d[\s./()-]{0,2}){7,}")

_KIEDY = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}))?)?$")
# Przed szukaniem telefonu usuwane są: daty RRRR-MM-DD (z godziną), dni D.MM i D.MM.RRRR (prawdziwy dzień i miesiąc),
# godziny GG:MM i kwoty z „zł” („1 234 567 zł”, „1.590,00 zł”).
_DATY = re.compile(
    r"\d{4}-\d{1,2}-\d{1,2}(?:[T ]\d{1,2}:\d{2}(?::\d{2})?)?"
    r"|(?<![\d.])(?:0?[1-9]|[12]\d|3[01])\.(?:0?[1-9]|1[0-2])(?:\.(?:\d{4}|\d{2}))?(?![\d]|\.\d)"
    r"|(?<!\d)(?:[01]?\d|2[0-3]):[0-5]\d(?!\d)"
    r"|(?<![\d.,])(?<!\d )\d{1,3}(?:[ \u00a0\u202f.]\d{3}){0,2}(?:,\d{1,2})?\s*(?:zł|zl|pln)\b", re.IGNORECASE)
_TYSIACE_KROPKA = re.compile(r"[-+]?\d{1,3}(?:\.\d{3})+")
_MYSLNIK_SPACJE = re.compile("[ \t]+[\u2013\u2014][ \t]+")


def teraz():
    """Bieżąca chwila w czasie polskim (Europe/Warsaw), bez strefy w wyniku, z dokładnością do minuty.
    Bez bazy stref (zoneinfo): czas lokalny maszyny."""
    if _STREFA is not None:
        dt = datetime.datetime.now(_STREFA).replace(tzinfo=None)
    else:
        dt = datetime.datetime.now()
    return dt.replace(second=0, microsecond=0)


def parse_kiedy(t):
    """datetime z „RRRR-MM-DD”, „RRRR-MM-DDTGG:MM” albo „RRRR-MM-DD GG:MM” (sam dzień = 00:00).
    Przyjmuje też datetime i date. None, pusty tekst albo błąd: None."""
    if t is None:
        return None
    if isinstance(t, datetime.datetime):
        return t.replace(tzinfo=None)
    if isinstance(t, datetime.date):
        return datetime.datetime(t.year, t.month, t.day)
    if not isinstance(t, str):
        return None
    m = _KIEDY.match(t.strip())
    if not m:
        return None
    try:
        return datetime.datetime(*(int(x or 0) for x in m.groups()[:5]))
    except ValueError:
        return None


def sam_dzien(t):
    """True, gdy tekst czasu to sam dzień (bez godziny)."""
    return isinstance(t, str) and bool(_KIEDY.match(t.strip())) and _KIEDY.match(t.strip()).group(4) is None


def kiedy_tekst(dt, dzien=False):
    """Tekst czasu do rejestru: „RRRR-MM-DD” (dzien=True) albo „RRRR-MM-DDTGG:MM”."""
    return dt.strftime("%Y-%m-%d") if dzien else dt.strftime("%Y-%m-%dT%H:%M")


def liczba(x):
    """float z liczby albo tekstu („27,63”, „1 590 zł”, „1.590 zł”, „1.590,50”); pusty, None, nie-liczba albo liczba
    nieskończona (NaN, Infinity, 400 cyfr): None."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        try:
            v = float(x)
        except OverflowError:
            return None
        return v if math.isfinite(v) else None
    if not isinstance(x, str):
        return None
    s = x.strip().lower().replace("\u00a0", " ").replace("\u202f", " ")
    s = re.sub(r"\s*(zł|zl|pln|%)\s*$", "", s)
    s = re.sub(r"(?<=\d)[ ](?=\d{3}\b)", "", s)
    if not s:
        return None
    if "," in s and "." in s:
        s = s.replace(".", "")
    elif _TYSIACE_KROPKA.fullmatch(s):
        s = s.replace(".", "")          # „1.590” to tysiąc pięćset dziewięćdziesiąt, nie ułamek
    s = s.replace(",", ".")
    if not re.fullmatch(r"[-+]?\d+(?:\.\d+)?", s):
        return None
    try:
        v = float(s)
    except OverflowError:
        return None
    return v if math.isfinite(v) else None


def bez_myslnikow(tekst, zamiennik=": "):
    """Tekst bez długich myślników (U+2013, U+2014): myślnik ze spacjami na zamiennik („: ”), pozostałe na „-”."""
    s = "" if tekst is None else str(tekst)
    s = _MYSLNIK_SPACJE.sub(zamiennik, s)
    for m in MYSLNIKI:
        s = s.replace(m, "-")
    return s


def norm(tekst):
    """Małe litery bez polskich znaków, pojedyncze spacje (porównywanie nazw i kluczy)."""
    s = unicodedata.normalize("NFKD", str(tekst or "").strip().lower().replace("ł", "l"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", s)


def klucz_nazwy(tekst):
    """Klucz nazwy kampanii albo reklamy: bez polskich znaków, wielkości liter, myślników i końcowego nawiasu
    („Wiadomości: Cisza (S1+S4+S5)” z długim myślnikiem i „Wiadomosci - Cisza” dają to samo)."""
    s = norm(bez_myslnikow(tekst, " - "))
    s = re.sub(r"\s*\([^()]*\)\s*$", "", s)
    return re.sub(r"\s*-\s*", " - ", s).strip()


def ma_telefon(tekst):
    """True, gdy tekst zawiera numer telefonu (TELEFON); daty, godziny i kwoty w zł nie są liczone jako numer."""
    return bool(TELEFON.search(_DATY.sub(" ", str(tekst or ""))))


def pole_prywatne(nazwa):
    """True dla nazw pól z danymi osób (PRYWATNE_POLA, bez względu na wielkość liter i polskie znaki)."""
    return norm(nazwa) in PRYWATNE_POLA


def dzien_pl(dt):
    """„10.12 21:30” albo „10.12” (sam dzień albo północ). Przyjmuje datetime, date albo tekst czasu."""
    if isinstance(dt, str):
        dzien = sam_dzien(dt)
        dt = parse_kiedy(dt)
    else:
        dzien = isinstance(dt, datetime.date) and not isinstance(dt, datetime.datetime)
        dt = parse_kiedy(dt)
    if dt is None:
        return ""
    s = "%d.%02d" % (dt.day, dt.month)
    if dzien or (dt.hour, dt.minute) == (0, 0):
        return s
    return "%s %d:%02d" % (s, dt.hour, dt.minute)


def _num_pl(x, miejsca):
    x = round(float(x), miejsca)
    if miejsca == 0 or x == int(x):
        s = "%d" % round(x)
    else:
        s = ("%.*f" % (miejsca, x)).replace(".", ",")
    if abs(x) >= 10000:
        cale, _, ulamek = s.partition(",")
        znak = "-" if cale.startswith("-") else ""
        cale = cale.lstrip("-")
        grupy = []
        while len(cale) > 3:
            grupy.insert(0, cale[-3:])
            cale = cale[:-3]
        grupy.insert(0, cale)
        s = znak + " ".join(grupy) + ("," + ulamek if ulamek else "")
    return s


def zl(x):
    """Kwota po polsku: „112 zł”, „27,63 zł”, „12 500 zł”. Brak liczby: „brak danych”."""
    v = liczba(x)
    return "brak danych" if v is None else _num_pl(v, 2) + " zł"


def proc(x):
    """Procent po polsku z wartości w procentach (31.2 → „31%”). Brak liczby: „brak danych”."""
    v = liczba(x)
    return "brak danych" if v is None else _num_pl(v, 0) + "%"
