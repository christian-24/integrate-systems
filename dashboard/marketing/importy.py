"""Import danych do rejestru marketingu: wskazniki.csv (format analizy Meta) i zasilenie z pliku JSON.

wskazniki.csv: separator „;”, przecinek dziesiętny, kolumny data;pora;kanal;nazwa;wydane_zl;wyswietlenia;zasieg;
klikniecia;rozmowy;zgloszenia_formularz;koszt_kontaktu_zl;uwagi (koszt_kontaktu_zl jest pochodny i pomijany).

Okresy migawek (granice włącznie, „do” to ostatnia minuta okresu):
- reklama_7d, kampania_7d: z uwag „okres 7-13.12” (albo „okres 28.11-4.12”, także z półpauzą albo pauzą zamiast
  łącznika): od = 7.12 00:00, do = 13.12 23:59. Bez „okres” w uwagach: 7 pełnych dni przed dniem „data”; „okres”,
  którego nie da się odczytać, to błąd wiersza (bez cichego okresu domyślnego).
- reklama_dzis, kampania_dzis: od = data 00:00, do = data i godzina z uwag „do 20:10” („do ok. 16:00”), inaczej
  godzina pory: rano 08:00, poludnie 16:00, wieczor 20:10 (pora pusta: 23:59).
- post_ig, post_fb, post_fbig: poziom „post”, narastająco od dnia publikacji z nazwy „(zdjecie 13.12)”, do = jak wyżej.
- obserwujacy: poziom „konto”, od = data 00:00, do = jak wyżej.
Kanał migawki: reklamy i kampanie „meta”, post_ig „instagram”, post_fb „facebook”, post_fbig „meta” (FB i IG razem).
Nazwa kampanii z kodami reklam w nawiasie („Formularz - Cisza (F1+F4)”) daje obiekt „Formularz - Cisza”,
a kody trafiają do uwag. Kod reklamy migawki (`kod`): z początku nazwy („F1 Drzwi od 1590” → „F1”), inaczej jedyny kod
w nawiasie na końcu („Ruch - bon (B1)” → „B1”); kilka kodów („(F1+F4)”) albo brak: None. wyswietlenia_strony z uwag: „48 wejsc na strone”, „6 wyswietlen strony docelowej”.
Źródło migawki: „wskazniki.csv RRRR-MM-DD pora”; wiersz z tego samego dnia i pory dla tego samego obiektu zastępuje
wcześniejszy (w pliku i w rejestrze przy zasil), więc ponowny import niczego nie dubluje.
"""
import csv
import datetime
import io
import json
import re

from . import rejestr as R
from . import wspolne as W

MAX_CSV = 2 * 1024 * 1024
PORY = {"rano": (8, 0), "poludnie": (16, 0), "wieczor": (20, 10)}
KOLUMNY = {"data": "data", "pora": "pora", "kanal": "kanal", "nazwa": "nazwa", "wydane_zl": "wydane",
           "wydane": "wydane", "wyswietlenia": "wyswietlenia", "zasieg": "zasieg", "klikniecia": "klikniecia",
           "rozmowy": "rozmowy", "zgloszenia_formularz": "zgloszenia", "zgloszenia": "zgloszenia",
           "koszt_kontaktu_zl": "koszt", "uwagi": "uwagi"}
WYMAGANE = ("data", "kanal", "nazwa")
KANALY_CSV = {"reklama_7d": ("reklama", "meta"), "kampania_7d": ("kampania", "meta"),
              "reklama_dzis": ("reklama", "meta"), "kampania_dzis": ("kampania", "meta"),
              "post_ig": ("post", "instagram"), "post_fb": ("post", "facebook"), "post_fbig": ("post", "meta"),
              "obserwujacy": ("konto", "meta")}
RODZAJ_POSTU = {"zdjecie": "post", "post": "post", "karuzela": "post", "grafika": "post", "rolka": "rolka",
                "film": "rolka", "relacja": "relacja"}

_OKRES = re.compile(r"okres\s+(\d{1,2})(?:\.(\d{1,2}))?\s*-\s*(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?")
_DO = re.compile(r"\bdo\s+(?:ok\.?\s*)?(\d{1,2}):(\d{2})\b")
_STRONA = re.compile(r"(\d+)\s+(?:wejsc\w*|wyswietlen\w*)\s+(?:na\s+)?stron\w*")
_KOD = re.compile(r"^([A-Za-z]{1,3}\d{1,3})(?=\s|$)")
_KODY = re.compile(r"\s*\(([A-Za-z]{1,3}\d{1,3}(?:\s*\+\s*[A-Za-z]{1,3}\d{1,3})*)\)\s*$")
_POST = re.compile(r"^(.*?)\s*\((\w+)\b[^()]*?(\d{1,2})\.(\d{1,2})(?:\.(\d{2,4}))?\s*\)\s*$")


def _dzien(tekst, rok):
    s = (tekst or "").strip()
    dt = W.parse_kiedy(s)
    if dt is not None:
        return dt.date()
    m = re.fullmatch(r"(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(3) or rok), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def _data_przed(dzien, miesiac, przed, rok=None):
    """Data D.MM najpóźniej w dniu „przed” (rok z „przed”, a gdy wychodzi później, rok wcześniej)."""
    d = datetime.date(rok or przed.year, miesiac, dzien)
    if rok is None and d > przed:
        d = d.replace(year=d.year - 1)
    return d


def _okres(uwagi_n, dzien, nr=0):
    m = _OKRES.search(uwagi_n)
    if not m:
        if re.search(r"\bokres\b", uwagi_n):
            raise ValueError("Wiersz %d: nieczytelny okres w uwagach (wzór „okres 7-13.12” albo „okres 28.11-4.12”)." % nr)
        return (datetime.datetime.combine(dzien - datetime.timedelta(days=7), datetime.time()),
                datetime.datetime.combine(dzien - datetime.timedelta(days=1), datetime.time(23, 59)))
    d1, m1, d2, m2, rok = m.groups()
    rok = int(rok) if rok else None
    try:
        koniec = _data_przed(int(d2), int(m2), dzien, rok)
        m1 = int(m1) if m1 else koniec.month
        poczatek = datetime.date(koniec.year, m1, int(d1))
    except ValueError:
        raise ValueError("Wiersz %d: zła data w okresie „%s”." % (nr, m.group(0)))
    if poczatek > koniec:
        poczatek = poczatek.replace(year=poczatek.year - 1)
    return (datetime.datetime.combine(poczatek, datetime.time()),
            datetime.datetime.combine(koniec, datetime.time(23, 59)))


def _do_pory(dzien, pora_n, uwagi_n, nr):
    m = _DO.search(uwagi_n)
    if m:
        h, mi = int(m.group(1)), int(m.group(2))
    elif not pora_n:
        h, mi = 23, 59
    elif pora_n in PORY:
        h, mi = PORY[pora_n]
    else:
        raise ValueError("Wiersz %d: nieznana pora „%s” (rano, poludnie, wieczor)." % (nr, pora_n))
    if h > 23 or mi > 59:
        raise ValueError("Wiersz %d: zła godzina w uwagach." % nr)
    return datetime.datetime.combine(dzien, datetime.time(h, mi))


def _publikacja(nazwa, przed):
    """(tytuł, rodzaj, dzień) z nazwy posta „Tytuł (rolka detailing 15.12)” albo None."""
    m = _POST.match(nazwa or "")
    if not m:
        return None
    tytul, slowo, d, mo, rok = m.groups()
    rodzaj = RODZAJ_POSTU.get(W.norm(slowo))
    if rodzaj is None:
        return None
    if rok and len(rok) == 2:
        rok = "20" + rok
    try:
        dzien = _data_przed(int(d), int(mo), przed, int(rok) if rok else None)
    except ValueError:
        return None
    return tytul.strip(), rodzaj, dzien


def _kod(nazwa):
    """Kod reklamy z nazwy: „F1 Drzwi od 1590” → „F1”, „Ruch - bon (B1)” → „B1”, „Formularz - Cisza (F1+F4)” → None."""
    s = (nazwa or "").strip()
    m = _KOD.match(s)
    if m:
        return m.group(1).upper()
    m = _KODY.search(s)
    if m and "+" not in m.group(1):
        return m.group(1).strip().upper()
    return None


def wczytaj_wskazniki_csv(tekst, rok_domyslny=None):
    """Lista migawek (bez id) z treści wskazniki.csv. ValueError z numerem wiersza przy złych danych."""
    if not isinstance(tekst, str):
        raise ValueError("Plik CSV musi być tekstem.")
    if len(tekst.encode("utf-8")) > MAX_CSV:
        raise ValueError("Plik CSV większy niż 2 MB.")
    rok = rok_domyslny or W.teraz().year
    wiersze = list(csv.reader(io.StringIO(tekst.lstrip("﻿")), delimiter=";"))
    if not wiersze:
        return []
    naglowek = [KOLUMNY.get(W.norm(c).replace(" ", "_")) for c in wiersze[0]]
    brak = [c for c in WYMAGANE if c not in naglowek]
    if brak:
        raise ValueError("Brak kolumn: %s." % ", ".join(brak))
    wynik = {}
    for nr, wiersz in enumerate(wiersze[1:], start=2):
        if not any(c.strip() for c in wiersz):
            continue
        r = {}
        for kol, wart in zip(naglowek, wiersz):
            if kol:
                r[kol] = wart.strip()
        kanal_csv = W.norm(r.get("kanal")).replace(" ", "_")
        if kanal_csv not in KANALY_CSV:
            raise ValueError("Wiersz %d: nieznany kanał „%s”." % (nr, r.get("kanal")))
        poziom, kanal = KANALY_CSV[kanal_csv]
        dzien = _dzien(r.get("data"), rok)
        if dzien is None:
            raise ValueError("Wiersz %d: data w formacie RRRR-MM-DD." % nr)
        pora_n = W.norm(r.get("pora"))
        uwagi = r.get("uwagi") or ""
        uwagi_n = W.norm(W.bez_myslnikow(uwagi, " - "))
        nazwa = r.get("nazwa") or ""
        narastajaco = False
        if kanal_csv.endswith("_7d"):
            od, do = _okres(uwagi_n, dzien, nr)
        else:
            do = _do_pory(dzien, pora_n, uwagi_n, nr)
            od = datetime.datetime.combine(dzien, datetime.time())
            if poziom == "post":
                pub = _publikacja(nazwa, dzien)
                if pub:
                    od = datetime.datetime.combine(pub[2], datetime.time())
                narastajaco = True
        obiekt = nazwa
        kod = _kod(nazwa)
        if poziom == "kampania":
            m = _KODY.search(nazwa)
            if m:
                obiekt = nazwa[:m.start()].strip()
                kody = re.sub(r"\s+", "", m.group(1))
                uwagi = "reklamy %s; %s" % (kody, uwagi) if uwagi else "reklamy %s" % kody
        strona = _STRONA.search(uwagi_n)
        m = {"od": W.kiedy_tekst(od), "do": W.kiedy_tekst(do), "kanal": kanal, "poziom": poziom, "obiekt": obiekt,
             "kod": kod if poziom in ("reklama", "kampania") else None,
             "wydane": W.liczba(r.get("wydane")),
             "wyswietlenia": W.liczba(r.get("wyswietlenia")), "zasieg": W.liczba(r.get("zasieg")),
             "klikniecia": W.liczba(r.get("klikniecia")),
             "wyswietlenia_strony": int(strona.group(1)) if strona else None,
             "rozmowy": W.liczba(r.get("rozmowy")), "zgloszenia": W.liczba(r.get("zgloszenia")),
             "narastajaco": narastajaco,
             "zrodlo": "wskazniki.csv %s %s" % (dzien.isoformat(), pora_n or "dzien"),
             "uwagi": uwagi or None}
        for pole in ("wydane", "wyswietlenia", "zasieg", "klikniecia", "rozmowy", "zgloszenia"):
            if r.get(pole) and m[pole] is None:
                v = r.get(pole)
                raise ValueError("Wiersz %d: „%s” nie jest liczbą." % (nr, v if len(v) <= 30 else v[:27] + "..."))
        w, blad = R.waliduj("wskazniki", m)
        if blad:
            raise ValueError("Wiersz %d: %s" % (nr, blad))
        wynik[(dzien, pora_n, kanal_csv, W.norm(nazwa))] = w
    return list(wynik.values())


def tresci_z_wskaznikow(migawki):
    """Treści (bez id) z migawek poziomu „post”: tytuł, dzień publikacji i rodzaj z nazwy „(zdjecie 13.12)”,
    „(rolka 3.12)”, „(rolka detailing 15.12)”. Post z FB i IG razem (kanał „meta”) daje treść na Instagramie.
    Jedna treść na kanał, dzień i tytuł; migawki bez daty w nazwie są pomijane."""
    out = {}
    for m in migawki or []:
        if m.get("poziom") != "post":
            continue
        przed = W.parse_kiedy(m.get("do"))
        if przed is None:
            continue
        pub = _publikacja(m.get("obiekt"), przed.date())
        if not pub:
            continue
        tytul, rodzaj, dzien = pub
        kanal = m.get("kanal") if m.get("kanal") in ("instagram", "facebook") else "instagram"
        t = {"kiedy": dzien.isoformat(), "kanal": kanal, "tytul": tytul, "rodzaj": rodzaj,
             "zrodlo": "wskazniki.csv, nazwa posta"}
        if m.get("kanal") == "meta":
            t["uwagi"] = "także Facebook"
        out.setdefault((kanal, t["kiedy"], W.norm(tytul)), t)
    return sorted(out.values(), key=lambda t: (t["kiedy"], t["kanal"]))


def importuj_csv(rejestr, pid, tekst, rok_domyslny=None):
    """Import wskazniki.csv do rejestru (tylko migawki). (kod, błąd, liczby) jak Rejestr.zasil."""
    try:
        migawki = wczytaj_wskazniki_csv(tekst, rok_domyslny)
    except (ValueError, OverflowError) as e:
        return 400, str(e) if isinstance(e, ValueError) else "Liczba poza zakresem.", {}
    return rejestr.zasil(pid, {"wskazniki": migawki})


def zasil_z_pliku(rejestr, pid, sciezka, zastap=False):
    """Zasilenie rejestru z pliku JSON w postaci rejestru ({"kampanie": [...], "zdarzenia": [...], ...}).
    (kod, błąd, liczby) jak Rejestr.zasil."""
    try:
        with open(sciezka, encoding="utf-8") as f:
            dane = json.load(f)
    except OSError:
        return 400, "Nie można odczytać pliku.", {}
    except ValueError:
        return 400, "Plik nie jest poprawnym JSON.", {}
    if not isinstance(dane, dict):
        return 400, "Plik musi zawierać obiekt rejestru.", {}
    return rejestr.zasil(pid, {k: v for k, v in dane.items() if k in R.RODZAJE}, zastap=zastap)
