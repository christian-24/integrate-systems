"""Rejestr historii marketingu projektu: kampanie, zdarzenia (oś zmian), migawki wskaźników, leady, decyzje, treści.

Dane leżą poza repozytorium: PANEL_MARKETING_DIR (domyślnie ~/dane/marketing), plik <pid>/rejestr.json,
katalogi 0700, plik 0600, zapis atomowy (tmp + os.replace). Model danych i API: dashboard/marketing/UMOWA.md.
Bez danych osób: pola imie, nazwisko, telefon, email, osoba, mail są odrzucane, tekst z numerem telefonu też;
lead to „#4”. Do /api/data wolno tylko podsumowanie() (same liczby).

Decyzje szczegółowe:
- id nadaje rejestr: prefiks rodzaju (k, z, w, d, t, p; obserwacje konkurencji też k, jak w umowie) i kolejny numer; licznik w polu „licznik” pliku, numery nie
  wracają po usunięciu. Lead ma id podane („#4”) albo nadane „#N”.
- zasil(zastap=False) łączy: wpis o tym samym id albo tym samym kluczu naturalnym zastępuje istniejący (id zostaje),
  więc ponowny import tych samych danych niczego nie dubluje. zastap=True zastępuje całe listy rodzajów podanych
  w danych; pozostałe rodzaje zostają.
- koniec kampanii jako sam dzień oznacza, że kampania działa przez cały ten dzień.
- nazwa kampanii jest unikalna w projekcie (bez względu na kanał, porównanie przez wspolne.klucz_nazwy); powtórzona
  nazwa = 400 przy dodaj, zmien i zasil.
- uszkodzony rejestr.json nie jest nadpisywany: wczytaj() daje pusty szkielet z kluczem „_blad” (tylko do odczytu),
  zapis (dodaj, zmien, usun, zasil, zapisz) odmawia z kodem 500, a plik zostaje; raz powstaje kopia <plik>.bad.
- zapis: odczyt-zmiana-zapis pod blokadą fcntl.flock na <pid>/rejestr.lock (między procesami) i threading.Lock
  (w procesie); plik tymczasowy z tempfile.mkstemp w tym samym katalogu, potem os.replace.
- propozycje (runda 4): klucz = regula + "|" + obiekt (małe litery), liczony przez rejestr, gdy go nie podano;
  dlaczego_teoria z odwołaniem do wiedzy („wiedza/…”) albo progu z kursu (poza propozycjami ręcznymi);
  stan „odrzucona” wymaga powodu. Propozycja niczego nie wykonuje.
- konkurencja (runda 4): walidację robi konkurencja.waliduj_wpis (import leniwy, telefony zamieniane na „[telefon]”);
  duplikat (ta sama firma i link albo firma, kanał i opis) nie powstaje: dodaj daje 200 z istniejącym wpisem
  i polem "duplikat": true (pole tylko w odpowiedzi, nie w pliku).
- propozycje (runda 5): reguly (lista id), priorytet (1 = najważniejsza), stan „kolejka”, ocena_po, zgodnosc.
- runda 6: propozycja w stanie „czeka_weto” z weto_do (silnik decyduje, właściciel może zawetować); decyzja
  przyjeta_auto (bool); lead proby (lista chwil, nie wcześniej niż pierwszy kontakt) i auto_i_zakres (bool|null).
- decyzje (runda 4 i 5): pola opcjonalne propozycja, obiekt, miernik, zgodnosc, ocena, wykonanie; zgodnosc i ocena wylicza kod
  (decyzje.py), rejestr sprawdza tylko typy. Pola nowe pojawiają się w wpisie tylko, gdy je podano.
- transakcja(pid, f): odczyt-zmiana-zapis pod blokadą dla kilku wpisów naraz (np. decyzja i propozycja);
  zmienione i nowe wpisy przechodzą walidację, nowe dostają id.
"""
import contextlib
import datetime
import importlib
import json
import os
import re
import tempfile
import threading

try:
    import fcntl
except ImportError:  # pragma: no cover  (Windows: tylko blokada w procesie)
    fcntl = None

from . import wspolne as W

# RODZAJE: rodzaje historii z danych startowych (pliki importu i testy akceptacyjne mają każdy z nich);
# RODZAJE_RUNDY_4: propozycje i obserwacje konkurencji; WSZYSTKIE_RODZAJE: to, co obsługuje Rejestr.
RODZAJE = ("kampanie", "zdarzenia", "wskazniki", "leady", "decyzje", "tresci")
RODZAJE_RUNDY_4 = ("propozycje", "konkurencja")
WSZYSTKIE_RODZAJE = RODZAJE + RODZAJE_RUNDY_4
PREFIKSY = {"kampanie": "k", "zdarzenia": "z", "wskazniki": "w", "decyzje": "d", "tresci": "t", "leady": "#",
            "propozycje": "p", "konkurencja": "o"}   # o = obserwacja (k mają kampanie)
LIMIT_WPISOW = 20000
LIMIT_TEKSTU = 500

KANALY_KAMPANII = ("meta", "google", "wizytowka", "strona", "inne")
KANALY_TRESCI = ("instagram", "facebook", "tiktok", "youtube", "inne")
KANALY = KANALY_KAMPANII + KANALY_TRESCI[:-1]
CELE = ("rozmowy", "zgloszenia", "klikniecia", "zasieg", "polaczenia", "inne")
CELE_KONTAKTOWE = ("rozmowy", "zgloszenia", "polaczenia")
TYPY = ("kampania", "promowany_post")
STANY = ("wl", "wyl")
POLA_ZDARZEN = ("stan", "budzet_dzienny", "cel", "kreacja", "grupa", "inne")
KTO = ("właściciel", "agent", "meta", "inne")
POZIOMY = ("kampania", "reklama", "post", "konto")
ZRODLA_LEADOW = ("wiadomosci", "formularz", "komentarz", "telefon", "polecenie", "google", "wizytowka", "strona", "inne")
ETAPY = ("zapytanie", "wycena", "termin", "ogledziny", "zadatek", "klient", "stracony")
RODZAJE_TRESCI = ("post", "rolka", "relacja")
KOLEJ = ("wlasciciel", "klient")
LICZNIKI = ("wyswietlenia", "zasieg", "klikniecia", "wyswietlenia_strony", "rozmowy", "zgloszenia")
ZRODLA_PROPOZYCJI = ("kontrola", "orkiestrator", "konkurencja", "viral", "reczna")
MIERNIKI = ("kontakty", "koszt_kontaktu", "wydane", "zasieg", "ogledziny", "klienci", "inne")
STANY_PROPOZYCJI = ("czeka", "czeka_weto", "kolejka", "przyjeta", "odrzucona", "wygasla")
LIMIT_PROB = 50
STANY_WYKONANIA = ("czeka", "w_toku", "wykonana", "blad", "czeka_na_maca", "recznie", "niewykonana")
ZRODLA_WYKONANIA = ("rejestr", "wlasciciel", "silnik")
TYPY_DZIALANIA = ("wylacz", "wlacz", "budzet", "wiadomosc", "zamknij_lead", "plan", "kolejnosc", "ocena", "inne")
SWIATLA_OCENY = ("zielone", "zolte", "czerwone", "za_wczesnie", "brak_danych", "nie_dotyczy")
LIMIT_ZGODNOSCI = 20

_KATALOG_PANELU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(_KATALOG_PANELU)


class Blad(ValueError):
    """Błąd walidacji wpisu (komunikat po polsku dla właściciela)."""


class Uszkodzony(RuntimeError):
    """Plik rejestru istnieje, ale nie da się go odczytać jako rejestru (zapis odmawia, kod 500)."""


def pusty():
    """Szkielet rejestru."""
    d = {"wersja": 1}
    for r in WSZYSTKIE_RODZAJE:
        d[r] = []
    d["licznik"] = {}
    return d


# ---------- walidacja ----------
def _tekst(wartosc, etykieta, wymagany=False, nazwa=False, limit=LIMIT_TEKSTU):
    if wartosc is None or (isinstance(wartosc, str) and not wartosc.strip()):
        if wymagany:
            raise Blad("%s: pole wymagane." % etykieta)
        return None if not nazwa else ""
    if isinstance(wartosc, bool) or not isinstance(wartosc, (str, int, float)):
        raise Blad("%s: oczekiwany tekst." % etykieta)
    s = re.sub(r"[ \t]+", " ", str(wartosc)).strip()
    s = W.bez_myslnikow(s, " - " if nazwa else ": ")
    if len(s) > limit:
        raise Blad("%s: najwyżej %d znaków." % (etykieta, limit))
    if W.ma_telefon(s):
        raise Blad("%s: bez numerów telefonów." % etykieta)
    return s


def _kiedy(wartosc, etykieta, wymagany=False):
    if wartosc is None or wartosc == "":
        if wymagany:
            raise Blad("%s: pole wymagane (RRRR-MM-DD albo RRRR-MM-DDTGG:MM)." % etykieta)
        return None
    dt = W.parse_kiedy(wartosc)
    if dt is None:
        raise Blad("%s: czas w formacie RRRR-MM-DD albo RRRR-MM-DDTGG:MM." % etykieta)
    dzien = W.sam_dzien(wartosc) or (isinstance(wartosc, datetime.date) and not isinstance(wartosc, datetime.datetime))
    return W.kiedy_tekst(dt, dzien)


def _kwota(wartosc, etykieta, calkowita=False):
    if wartosc is None or (isinstance(wartosc, str) and not wartosc.strip()):
        return None
    v = W.liczba(wartosc)
    if v is None:
        raise Blad("%s: oczekiwana liczba (skończona)." % etykieta)
    if v < 0:
        raise Blad("%s: liczba nie może być ujemna." % etykieta)
    if calkowita:
        return int(round(v))
    return int(v) if v == int(v) else round(v, 2)


def _tak_nie(wartosc, etykieta):
    if wartosc is None or isinstance(wartosc, bool):
        return wartosc
    n = W.norm(wartosc)
    if n in ("tak", "true", "1"):
        return True
    if n in ("nie", "false", "0"):
        return False
    if n == "":
        return None
    raise Blad("%s: tak albo nie." % etykieta)


def _wybor(wartosc, dozwolone, etykieta, domyslna=None):
    if wartosc is None or (isinstance(wartosc, str) and not wartosc.strip()):
        if domyslna is None:
            raise Blad("%s: pole wymagane (%s)." % (etykieta, ", ".join(dozwolone)))
        return domyslna
    n = W.norm(wartosc).replace(" ", "_")
    for d in dozwolone:
        if W.norm(d) == n:
            return d
    raise Blad("%s: jedno z: %s." % (etykieta, ", ".join(dozwolone)))


def _stan(wartosc, etykieta):
    n = W.norm(wartosc)
    if n in ("wl", "wlaczona", "wlaczony", "on", "aktywna", "true"):
        return "wl"
    if n in ("wyl", "wylaczona", "wylaczony", "off", "wstrzymana", "false"):
        return "wyl"
    raise Blad("%s: wl albo wyl." % etykieta)


def _sprawdz_prywatne(obj, sciezka=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if W.pole_prywatne(k):
                raise Blad("Bez danych osób: pole „%s” jest niedozwolone." % k)
            _sprawdz_prywatne(v, k)
    elif isinstance(obj, list):
        for v in obj:
            _sprawdz_prywatne(v, sciezka)


def _wspolne_pola(w, wynik):
    wynik["zrodlo"] = _tekst(w.get("zrodlo"), "Źródło") or ""
    wynik["uwagi"] = _tekst(w.get("uwagi"), "Uwagi")


def _kampania(w):
    k = {"nazwa": _tekst(w.get("nazwa"), "Nazwa", True, True),
         "kanal": _wybor(w.get("kanal"), KANALY_KAMPANII, "Kanał"),
         "cel": _wybor(w.get("cel"), CELE, "Cel"),
         "przekaz": _tekst(w.get("przekaz"), "Przekaz", nazwa=True),
         "typ": _wybor(w.get("typ"), TYPY, "Typ", "kampania"),
         "start": _kiedy(w.get("start"), "Start", True),
         "koniec": _kiedy(w.get("koniec"), "Koniec"),
         "budzet_dzienny": _kwota(w.get("budzet_dzienny"), "Budżet dzienny"),
         "stan": _stan(w.get("stan") or "wl", "Stan")}
    dk = w.get("daje_kontakty")
    k["daje_kontakty"] = k["cel"] in CELE_KONTAKTOWE if dk is None else _tak_nie(dk, "Daje kontakty")
    reklamy = w.get("reklamy") or []
    if isinstance(reklamy, str):
        reklamy = [x for x in re.split(r"[,+;\s]+", reklamy) if x]
    if not isinstance(reklamy, list):
        raise Blad("Reklamy: lista kodów, np. [\"S1\", \"S4\"].")
    k["reklamy"] = [_tekst(r, "Reklama", True, True, 120) for r in reklamy]
    if k["koniec"] and W.parse_kiedy(k["koniec"]) < W.parse_kiedy(k["start"]):
        raise Blad("Koniec kampanii przed startem.")
    _wspolne_pola(w, k)
    return k


def _wartosc_zdarzenia(pole, v, etykieta):
    if v is None or v == "":
        return None
    if pole == "stan":
        return _stan(v, etykieta)
    if pole == "budzet_dzienny":
        return _kwota(v, etykieta)
    if pole == "cel":
        return _wybor(v, CELE, etykieta)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if W.liczba(v) is None:
            raise Blad("%s: oczekiwana liczba skończona." % etykieta)
        if W.ma_telefon(str(v)):
            raise Blad("%s: bez numerów telefonów." % etykieta)
        return v
    return _tekst(v, etykieta, nazwa=True)


def _zdarzenie(w):
    pole = _wybor(w.get("pole"), POLA_ZDARZEN, "Pole")
    z = {"kiedy": _kiedy(w.get("kiedy"), "Kiedy", True),
         "kanal": _wybor(w.get("kanal"), KANALY, "Kanał") if w.get("kanal") else None,
         "obiekt": _tekst(w.get("obiekt"), "Obiekt", True, True),
         "pole": pole,
         "z": _wartosc_zdarzenia(pole, w.get("z"), "Wartość przed"),
         "na": _wartosc_zdarzenia(pole, w.get("na"), "Wartość po"),
         "kto": _wybor(w.get("kto"), KTO, "Kto", "inne"),
         "na_prosbe": _tak_nie(w.get("na_prosbe"), "Na prośbę właściciela")}
    if z["na"] is None and pole in ("stan", "budzet_dzienny"):
        raise Blad("Wartość po: pole wymagane.")
    if z["na_prosbe"] is not None and z["kto"] == "właściciel":
        raise Blad("Na prośbę właściciela: tylko przy zmianie agenta albo innej osoby (kto inny niż właściciel).")
    _wspolne_pola(w, z)
    return z


def _migawka(w):
    m = {"od": _kiedy(w.get("od"), "Od", True), "do": _kiedy(w.get("do"), "Do", True),
         "kanal": _wybor(w.get("kanal"), KANALY, "Kanał"),
         "poziom": _wybor(w.get("poziom"), POZIOMY, "Poziom"),
         "obiekt": _tekst(w.get("obiekt"), "Obiekt", True, True),
         "kod": _tekst(w.get("kod"), "Kod reklamy", nazwa=True, limit=40) or None,
         "wydane": _kwota(w.get("wydane"), "Wydane")}
    for p in LICZNIKI:
        m[p] = _kwota(w.get(p), p.replace("_", " ").capitalize(), calkowita=True)
    m["opinie"] = _kwota(w.get("opinie"), "Opinie", calkowita=True)
    m["narastajaco"] = bool(_tak_nie(w.get("narastajaco"), "Narastająco"))
    if W.parse_kiedy(m["do"]) < W.parse_kiedy(m["od"]):
        raise Blad("Migawka: „do” przed „od”.")
    _wspolne_pola(w, m)
    return m


def _lead(w):
    id_ = w.get("id")
    if isinstance(id_, int) and not isinstance(id_, bool) or isinstance(id_, str) and id_.strip().isdigit():
        id_ = "#%s" % str(id_).strip()
    l = {"id": id_,
         "kanal": _wybor(w.get("kanal"), KANALY, "Kanał", "inne"),
         "zrodlo": _wybor(w.get("zrodlo"), ZRODLA_LEADOW, "Źródło leada", "inne"),
         "kampania": _tekst(w.get("kampania"), "Kampania", nazwa=True) or None,
         "kod": _tekst(w.get("kod"), "Kod", nazwa=True, limit=40) or None,
         "pierwszy_kontakt": _kiedy(w.get("pierwszy_kontakt"), "Pierwszy kontakt", True),
         "pierwsza_odpowiedz": _kiedy(w.get("pierwsza_odpowiedz"), "Pierwsza odpowiedź"),
         "odpowiedz_cena": _tak_nie(w.get("odpowiedz_cena"), "Odpowiedź z ceną"),
         "odpowiedz_termin": _tak_nie(w.get("odpowiedz_termin"), "Odpowiedź z terminem"),
         "etap": _wybor(w.get("etap"), ETAPY, "Etap", "zapytanie"),
         "powod_utraty": _tekst(w.get("powod_utraty"), "Powód utraty"),
         "wartosc": _kwota(w.get("wartosc"), "Wartość"),
         "ostatnia_wiadomosc": _kiedy(w.get("ostatnia_wiadomosc"), "Ostatnia wiadomość"),
         "kolej": _wybor(w.get("kolej"), KOLEJ, "Kolej", "") or None,
         "szkic": _tak_nie(w.get("szkic"), "Szkic"),
         "nastepny_kontakt": _kiedy(w.get("nastepny_kontakt"), "Następny kontakt")}
    if l["id"] is not None:
        if not isinstance(l["id"], str) or not re.fullmatch(r"#\d{1,7}", l["id"].strip()):
            raise Blad("Id leada w postaci „#4”.")
        l["id"] = l["id"].strip()
    etapy = w.get("etapy") or []
    if not isinstance(etapy, list):
        raise Blad("Etapy: lista {etap, kiedy}.")
    l["etapy"] = []
    for e in etapy:
        if not isinstance(e, dict):
            raise Blad("Etapy: lista {etap, kiedy}.")
        l["etapy"].append({"etap": _wybor(e.get("etap"), ETAPY, "Etap"), "kiedy": _kiedy(e.get("kiedy"), "Kiedy etapu", True)})
    if l["etap"] == "stracony" and not l["powod_utraty"]:
        raise Blad("Etap „stracony” wymaga powodu utraty.")
    if l["pierwsza_odpowiedz"] and _przed(l["pierwsza_odpowiedz"], l["pierwszy_kontakt"]):
        raise Blad("Pierwsza odpowiedź przed pierwszym kontaktem.")
    if l["ostatnia_wiadomosc"] and _przed(l["ostatnia_wiadomosc"], l["pierwszy_kontakt"]):
        raise Blad("Ostatnia wiadomość przed pierwszym kontaktem.")
    if l["nastepny_kontakt"] and _przed(l["nastepny_kontakt"], l["pierwszy_kontakt"]):
        raise Blad("Następny kontakt przed pierwszym kontaktem.")
    # runda 6: próby kontaktu studia po pierwszej odpowiedzi i „podał auto i zakres” (pola tylko, gdy podane)
    if "proby" in w and w.get("proby") is not None:
        proby = w.get("proby")
        if not isinstance(proby, list) or len(proby) > LIMIT_PROB:
            raise Blad("Próby: lista chwil (najwyżej %d)." % LIMIT_PROB)
        l["proby"] = sorted({_kiedy(x, "Próba", True) for x in proby}, key=W.parse_kiedy)
        if any(_przed(x, l["pierwszy_kontakt"]) for x in l["proby"]):
            raise Blad("Próba kontaktu przed pierwszym kontaktem.")
    if "auto_i_zakres" in w:
        l["auto_i_zakres"] = _tak_nie(w.get("auto_i_zakres"), "Auto i zakres")
    _wspolne_pola(w, l)
    return l


def _przed(a, b):
    """True, gdy czas a jest wcześniej niż b; gdy któryś to sam dzień, porównywane są dni."""
    da, db = W.parse_kiedy(a), W.parse_kiedy(b)
    if W.sam_dzien(a) or W.sam_dzien(b):
        return da.date() < db.date()
    return da < db


def _id_wpisu(wartosc, prefiks, etykieta):
    if wartosc is None or wartosc == "":
        return None
    if not isinstance(wartosc, str) or not re.fullmatch(re.escape(prefiks) + r"\d{1,7}", wartosc.strip()):
        raise Blad("%s: id w postaci „%s12”." % (etykieta, prefiks))
    return wartosc.strip()


def _prosta_wartosc(v, etykieta):
    """Wartość liczbowa albo krótki tekst w słownikach przed/po oceny decyzji."""
    if v is None or isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        if W.liczba(v) is None:
            raise Blad("%s: oczekiwana liczba skończona." % etykieta)
        return v
    return _tekst(v, etykieta, nazwa=True, limit=120)


def _zgodnosc(lista):
    if lista is None:
        return None
    if not isinstance(lista, list):
        raise Blad("Zgodność: lista {zasada, zrodlo, uwaga}.")
    if len(lista) > LIMIT_ZGODNOSCI:
        raise Blad("Zgodność: najwyżej %d pozycji." % LIMIT_ZGODNOSCI)
    out = []
    for z in lista:
        if not isinstance(z, dict):
            raise Blad("Zgodność: lista {zasada, zrodlo, uwaga}.")
        out.append({"zasada": _tekst(z.get("zasada"), "Zgodność: zasada", True),
                    "zrodlo": _tekst(z.get("zrodlo"), "Zgodność: źródło", True),
                    "uwaga": _tekst(z.get("uwaga"), "Zgodność: uwaga")})
    return out


def _ocena(o):
    if o is None:
        return None
    if not isinstance(o, dict):
        raise Blad("Ocena: obiekt {kiedy, swiatlo, zdanie, przed, po}.")
    out = {"kiedy": _kiedy(o.get("kiedy"), "Ocena: kiedy", True),
           "swiatlo": _wybor(o.get("swiatlo"), SWIATLA_OCENY, "Ocena: światło"),
           "zdanie": _tekst(o.get("zdanie"), "Ocena: zdanie", True)}
    for strona in ("przed", "po"):
        d = o.get(strona) or {}
        if not isinstance(d, dict) or len(d) > 30:
            raise Blad("Ocena: „%s” to słownik (najwyżej 30 pól)." % strona)
        out[strona] = {}
        for k, v in d.items():
            if not isinstance(k, str) or not re.fullmatch(r"[a-z_0-9]{1,40}", k):
                raise Blad("Ocena: nazwa pola „%s” (małe litery i podkreślenia)." % k)
            out[strona][k] = _prosta_wartosc(v, "Ocena: %s" % k)
    return out


def _decyzja(w):
    d = {"kiedy": _kiedy(w.get("kiedy"), "Kiedy", True),
         "kto": _tekst(w.get("kto"), "Kto", nazwa=True) or "właściciel",
         "co": _tekst(w.get("co"), "Co", True),
         "dlaczego": _tekst(w.get("dlaczego"), "Dlaczego"),
         "oczekiwany_efekt": _tekst(w.get("oczekiwany_efekt"), "Oczekiwany efekt"),
         "sprawdzic_po": _kiedy(w.get("sprawdzic_po"), "Sprawdzić po"),
         "wynik": _tekst(w.get("wynik"), "Wynik")}
    # runda 4: pola opcjonalne, w wpisie tylko wtedy, gdy podane (stare decyzje bez zmian)
    nowe = {"propozycja": lambda v: _id_wpisu(v, "p", "Propozycja"),
            "obiekt": lambda v: _tekst(v, "Obiekt", nazwa=True) or None,
            "miernik": lambda v: _wybor(v, MIERNIKI, "Miernik", "") or None,
            "zgodnosc": _zgodnosc,
            "ocena": _ocena,
            "wykonanie": _wykonanie,
            "przyjeta_auto": lambda v: _tak_nie(v, "Przyjęta automatycznie"),
            "dzialanie": _dzialanie}
    for pole, f in nowe.items():
        if pole in w:
            d[pole] = f(w.get(pole))
    _wspolne_pola(w, d)
    return d


def klucz_propozycji(regula, obiekt):
    """„regula|obiekt” małymi literami (obiekt przez klucz nazwy, bez polskich znaków i różnic w myślnikach)."""
    return ("%s|%s" % (W.norm(regula or ""), W.klucz_nazwy(obiekt) if obiekt else ""))[:LIMIT_TEKSTU]


def _ma_odwolanie(tekst):
    n = W.norm(tekst)
    return "wiedza/" in n or "z kursu" in n


def _lista_regul(lista, regula):
    """Lista id reguł propozycji (runda 5: jedna propozycja z kilku reguł tego samego działania)."""
    if lista is None:
        return [regula.strip()] if isinstance(regula, str) and regula.strip() else []
    if not isinstance(lista, list) or len(lista) > 30:
        raise Blad("Reguły: lista id reguł (najwyżej 30).")
    out = []
    for r in lista:
        if not isinstance(r, str) or not re.fullmatch(r"[a-z0-9_]{1,60}", r.strip()):
            raise Blad("Reguły: id reguły małymi literami, np. follow_up.")
        if r.strip() not in out:
            out.append(r.strip())
    return out


def _priorytet(v):
    if v is None or v == "":
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or W.liczba(v) is None or int(v) != v or v < 1:
        raise Blad("Priorytet: liczba całkowita od 1.")
    return int(v)


def _wykonanie(v):
    if v is None:
        return None
    if not isinstance(v, dict):
        raise Blad("Wykonanie: obiekt {stan, kiedy, zrodlo}.")
    return {"stan": _wybor(v.get("stan"), STANY_WYKONANIA, "Wykonanie: stan", "czeka"),
            "kiedy": _kiedy(v.get("kiedy"), "Wykonanie: kiedy"),
            "zrodlo": _wybor(v.get("zrodlo"), ZRODLA_WYKONANIA, "Wykonanie: źródło", "rejestr")}


def _dzialanie(v):
    """Działanie rozstrzygniętej propozycji (runda 6): {typ, obiekt, z, na, tresc}."""
    if v is None:
        return None
    if not isinstance(v, dict):
        raise Blad("Działanie: obiekt {typ, obiekt, z, na, tresc}.")

    def wart(x, nazwa):
        if x is None or isinstance(x, bool):
            return None if x is None else x
        if isinstance(x, (int, float)):
            return x
        return _tekst(x, nazwa, limit=200) or None
    return {"typ": _wybor(v.get("typ"), TYPY_DZIALANIA, "Działanie: typ", "inne"),
            "obiekt": _tekst(v.get("obiekt"), "Działanie: obiekt", limit=200) or None,
            "z": wart(v.get("z"), "Działanie: z"), "na": wart(v.get("na"), "Działanie: na"),
            "tresc": _tekst(v.get("tresc"), "Działanie: treść") or None}


def _propozycja(w):
    p = {"kiedy": _kiedy(w.get("kiedy"), "Kiedy", True),
         "zrodlo_prop": _wybor(w.get("zrodlo_prop"), ZRODLA_PROPOZYCJI, "Źródło propozycji", "reczna"),
         "regula": _tekst(w.get("regula"), "Reguła", nazwa=True, limit=60) or None,
         "obiekt": _tekst(w.get("obiekt"), "Obiekt", nazwa=True) or None,
         "klucz": _tekst(w.get("klucz"), "Klucz", nazwa=True) or None,
         "co": _tekst(w.get("co"), "Co", True),
         "dlaczego_teoria": _tekst(w.get("dlaczego_teoria"), "Dlaczego (wiedza)"),
         "dlaczego_rynek": _tekst(w.get("dlaczego_rynek"), "Dlaczego (rynek)"),
         "oczekiwany_efekt": _tekst(w.get("oczekiwany_efekt"), "Oczekiwany efekt"),
         "miernik": _wybor(w.get("miernik"), MIERNIKI, "Miernik", "inne"),
         "stan": _wybor(w.get("stan"), STANY_PROPOZYCJI, "Stan", "czeka"),
         "odpowiedz_kiedy": _kiedy(w.get("odpowiedz_kiedy"), "Kiedy odpowiedź"),
         "decyzja": _id_wpisu(w.get("decyzja"), "d", "Decyzja"),
         "powod_odrzucenia": _tekst(w.get("powod_odrzucenia"), "Powód odrzucenia"),
         "reguly": _lista_regul(w.get("reguly"), w.get("regula")),
         "priorytet": _priorytet(w.get("priorytet")),
         "ocena_po": _kiedy(w.get("ocena_po"), "Ocena po"),
         "zgodnosc": _zgodnosc(w.get("zgodnosc")) or [],
         "weto_do": _kiedy(w.get("weto_do"), "Weto do")}
    if "dzialanie" in w:
        p["dzialanie"] = _dzialanie(w.get("dzialanie"))
    if p["stan"] == "czeka_weto" and not p["weto_do"]:
        raise Blad("Propozycja do weta wymaga terminu weta (weto_do).")
    if not p["klucz"]:
        p["klucz"] = klucz_propozycji(p["regula"], p["obiekt"])
    p["klucz"] = p["klucz"].lower()
    if p["zrodlo_prop"] != "reczna" and not (p["dlaczego_teoria"] and _ma_odwolanie(p["dlaczego_teoria"])):
        raise Blad("Dlaczego (wiedza): podaj odwołanie do wiedzy („wiedza/plik.md, reguła”) albo „próg z kursu”.")
    if p["stan"] == "odrzucona" and not p["powod_odrzucenia"]:
        raise Blad("Odrzucona propozycja wymaga powodu.")
    if p["stan"] in ("czeka", "czeka_weto", "kolejka") and (p["decyzja"] or p["odpowiedz_kiedy"]):
        raise Blad("Propozycja czekająca nie ma jeszcze odpowiedzi ani decyzji.")
    _wspolne_pola(w, p)
    return p


def _konkurencja(w):
    """Obserwacja konkurencji: walidacja w module konkurencja (import leniwy: moduł pisze osobny agent)."""
    try:
        mod = importlib.import_module((__package__ or "marketing") + ".konkurencja")
    except ImportError:
        raise Blad("Obserwacje konkurencji: moduł konkurencja niedostępny.")
    wpis, blad = mod.waliduj_wpis(w)
    if blad:
        raise Blad(str(blad))
    if not isinstance(wpis, dict):
        raise Blad("Obserwacja konkurencji: zły wynik walidacji.")
    wpis = dict(wpis)
    wpis.pop("id", None)
    return wpis


def _tresc(w):
    t = {"kiedy": _kiedy(w.get("kiedy"), "Kiedy", True),
         "kanal": _wybor(w.get("kanal"), KANALY_TRESCI, "Kanał"),
         "tytul": _tekst(w.get("tytul"), "Tytuł", True, True),
         "rodzaj": _wybor(w.get("rodzaj"), RODZAJE_TRESCI, "Rodzaj", "post")}
    _wspolne_pola(w, t)
    return t


_WALIDATORY = {"kampanie": _kampania, "zdarzenia": _zdarzenie, "wskazniki": _migawka, "leady": _lead,
               "decyzje": _decyzja, "tresci": _tresc, "propozycje": _propozycja, "konkurencja": _konkurencja}


def waliduj(rodzaj, wpis):
    """(wpis znormalizowany, None) albo (None, błąd). Id nie jest nadawane (robi to Rejestr); dla leadów
    sprawdzany jest format podanego id. Pola spoza modelu są pomijane, pola z danymi osób odrzucane."""
    if rodzaj not in _WALIDATORY:
        return None, "Nieznany rodzaj wpisu: %s." % rodzaj
    if not isinstance(wpis, dict):
        return None, "Wpis musi być obiektem."
    try:
        _sprawdz_prywatne(wpis)
        w = _WALIDATORY[rodzaj](wpis)
    except Blad as e:
        return None, str(e)
    if rodzaj != "leady" and isinstance(wpis.get("id"), str):
        w["id"] = wpis["id"]
    return w, None


# ---------- klucze, id ----------
def klucz(rodzaj, w):
    """Klucz naturalny wpisu (do łączenia przy zasil): ten sam klucz = ten sam fakt."""
    if rodzaj == "kampanie":
        return W.klucz_nazwy(w.get("nazwa"))
    if rodzaj == "zdarzenia":
        return (w.get("kiedy"), W.klucz_nazwy(w.get("obiekt")), w.get("pole"), str(w.get("na")))
    if rodzaj == "wskazniki":
        zr = w.get("zrodlo") or ""
        # import wskazniki.csv: ten sam dzień i pora = ten sam odczyt, choćby godzina „do” się zmieniła
        koniec = zr if zr.startswith("wskazniki.csv ") else (w.get("do"), zr)
        return (w.get("poziom"), w.get("kanal"), W.norm(w.get("obiekt")), w.get("od"), koniec)
    if rodzaj == "leady":
        return w.get("id")
    if rodzaj == "decyzje":
        return (w.get("kiedy"), W.norm(w.get("co")))
    if rodzaj == "tresci":
        return (w.get("kanal"), w.get("kiedy"), W.norm(w.get("tytul")))
    if rodzaj == "propozycje":
        return (w.get("klucz"), w.get("kiedy"))
    if rodzaj == "konkurencja":
        return klucze_obserwacji(w)[0] + (ceny_obserwacji(w), w.get("kiedy"))
    return None


def klucze_obserwacji(w):
    """Klucze duplikatu obserwacji konkurencji: (firma, link) gdy link jest, oraz (firma, kanał, opis)."""
    firma = W.norm(w.get("firma"))
    out = []
    if w.get("link"):
        out.append(("link", firma, str(w.get("link")).strip().rstrip("/").lower()))
    out.append(("opis", firma, W.norm(w.get("kanal")), W.norm(w.get("opis"))))
    return out


def ceny_obserwacji(w):
    """Znormalizowana lista cen obserwacji (usługa bez wielkości liter i polskich znaków, cena) albo None."""
    ceny = (w or {}).get("ceny")
    if not isinstance(ceny, list) or not ceny:
        return None
    out = []
    for c in ceny:
        if isinstance(c, dict):
            v = W.liczba(c.get("cena_od"))
            out.append((W.norm(c.get("usluga")), round(v, 2) if v is not None else None))
    return tuple(sorted(out, key=lambda x: (x[0], x[1] if x[1] is not None else -1))) or None


def duplikat_obserwacji(lista, w):
    """Istniejąca obserwacja z tym samym kluczem co w (albo None). Inna lista cen (po normalizacji: usługa i cena)
    niż w najnowszej istniejącej obserwacji o tym samym kluczu to nowy fakt, nie duplikat (np. nowy cennik pod tym
    samym adresem); starsze obserwacje nie są brane pod uwagę."""
    kl = set(klucze_obserwacji(w))
    najnowsza = None
    for i, x in enumerate(lista or []):
        if isinstance(x, dict) and kl & set(klucze_obserwacji(x)):
            znak = (W.parse_kiedy(x.get("kiedy")) or datetime.datetime.min, i)
            if najnowsza is None or znak >= najnowsza[0]:
                najnowsza = (znak, x)
    # porównanie tylko z najnowszą obserwacją o tym kluczu: powrót ceny 1590 → 1190 → 1590 to nowy fakt
    if najnowsza is not None and ceny_obserwacji(najnowsza[1]) == ceny_obserwacji(w):
        return najnowsza[1]
    return None


def powtorzone_nazwy(kampanie):
    """Nazwy kampanii, które występują więcej niż raz (porównanie przez klucz_nazwy, bez względu na kanał)."""
    widziane, out = {}, []
    for k in kampanie or []:
        kl = W.klucz_nazwy(k.get("nazwa"))
        if kl in widziane and k.get("nazwa") not in out:
            out.append(k.get("nazwa"))
        widziane.setdefault(kl, k.get("nazwa"))
    return out


def _blad_nazwy(nazwy):
    return "Kampania o nazwie „%s” już jest w projekcie; nazwa kampanii musi być unikalna." % nazwy[0]


def _numer(id_, prefiks):
    if isinstance(id_, str) and id_.startswith(prefiks) and id_[len(prefiks):].isdigit():
        return int(id_[len(prefiks):])
    return 0


def _nowe_id(dane, rodzaj):
    p = PREFIKSY[rodzaj]
    licznik = dane.setdefault("licznik", {})
    n = max([licznik.get(rodzaj, 0)] + [_numer(w.get("id"), p) for w in dane[rodzaj]]) + 1
    licznik[rodzaj] = n
    return p + str(n)


def _zajmij_id(dane, rodzaj, id_):
    licznik = dane.setdefault("licznik", {})
    licznik[rodzaj] = max(licznik.get(rodzaj, 0), _numer(id_, PREFIKSY[rodzaj]))


def _normalizuj(d):
    if not isinstance(d, dict):
        d = {}
    out = pusty()
    for r in WSZYSTKIE_RODZAJE:
        lista = d.get(r)
        out[r] = [w for w in lista if isinstance(w, dict)] if isinstance(lista, list) else []
    if isinstance(d.get("licznik"), dict):
        out["licznik"] = {k: v for k, v in d["licznik"].items() if k in WSZYSTKIE_RODZAJE and isinstance(v, int)}
    return out


# ---------- rejestr na dysku ----------
BLAD_USZKODZONY = ("Rejestr marketingu jest uszkodzony (%s). Zapis wstrzymany, żeby nie stracić danych; "
                   "kopia pliku: %s. Popraw albo usuń plik rejestr.json i spróbuj ponownie.")


class Rejestr:
    def __init__(self, katalog=None, now=None):
        k = katalog or os.environ.get("PANEL_MARKETING_DIR", "").strip() or "~/dane/marketing"
        self.katalog = os.path.abspath(os.path.expanduser(k))
        rk, rr = os.path.realpath(self.katalog), os.path.realpath(REPO)
        if rk == rr or rk.startswith(rr + os.sep):
            raise ValueError("Rejestr marketingu musi leżeć poza repozytorium: %s" % self.katalog)
        self.now = now or W.teraz
        self.lock = threading.RLock()

    def sciezka(self, pid):
        nazwa = re.sub(r"[^a-z0-9_.-]", "_", str(pid).lower()).strip(".") or "_"
        return os.path.join(self.katalog, nazwa, "rejestr.json")

    def _katalogi(self, pid):
        path = self.sciezka(pid)
        for d in (self.katalog, os.path.dirname(path)):
            os.makedirs(d, mode=0o700, exist_ok=True)
            os.chmod(d, 0o700)
        return path

    @contextlib.contextmanager
    def _blokada(self, pid):
        """Wyłączny dostęp do rejestru projektu na czas odczyt-zmiana-zapis: threading.Lock w procesie
        i fcntl.flock (LOCK_EX) na <pid>/rejestr.lock między procesami (serwer panelu, skrypty, CLI)."""
        with self.lock:
            path = self._katalogi(pid)
            if fcntl is None:  # pragma: no cover
                yield
                return
            fd = os.open(os.path.join(os.path.dirname(path), "rejestr.lock"), os.O_RDWR | os.O_CREAT, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                yield
            finally:
                try:
                    fcntl.flock(fd, fcntl.LOCK_UN)
                finally:
                    os.close(fd)

    def _czytaj(self, pid):
        """Rejestr z dysku. Brak pliku: pusty szkielet. Plik nieczytelny albo nie-rejestr: Uszkodzony (raz kopia .bad)."""
        path = self.sciezka(pid)
        try:
            with open(path, encoding="utf-8") as f:
                tekst = f.read()
        except FileNotFoundError:
            return pusty()
        except (OSError, ValueError) as e:
            raise Uszkodzony(BLAD_USZKODZONY % ("nie można odczytać: %s" % type(e).__name__, "brak"))
        try:
            d = json.loads(tekst, parse_constant=lambda _: None)   # NaN i Infinity ze starych zapisów: brak liczby
            if not isinstance(d, dict):
                raise ValueError("to nie obiekt")
            for r in WSZYSTKIE_RODZAJE:
                if r in d and not isinstance(d[r], list):
                    raise ValueError("„%s” to nie lista" % r)
        except ValueError as e:
            kopia = self._kopia_bad(path, tekst)
            powod = "zły JSON" if isinstance(e, json.JSONDecodeError) else str(e)
            raise Uszkodzony(BLAD_USZKODZONY % (powod, kopia or "nie udało się"))
        return _normalizuj(d)

    @staticmethod
    def _kopia_bad(path, tekst):
        """Kopia uszkodzonego pliku obok (<plik>.bad, 0600), tylko raz: istniejąca kopia nie jest nadpisywana."""
        bad = path + ".bad"
        if os.path.exists(bad):
            return bad
        try:
            fd = os.open(bad, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(tekst)
            return bad
        except OSError:
            return None

    def wczytaj(self, pid):
        """Rejestr projektu; pusty szkielet, gdy brak pliku. Plik uszkodzony: pusty szkielet z kluczem „_blad”
        (tekst dla właściciela); taki wynik służy tylko do odczytu, zapis i tak odmówi."""
        try:
            return self._czytaj(pid)
        except Uszkodzony as e:
            d = pusty()
            d["_blad"] = str(e)
            return d

    def _zapisz_plik(self, pid, dane):
        path = self._katalogi(pid)
        katalog = os.path.dirname(path)
        fd, tmp = tempfile.mkstemp(prefix=".rejestr-", suffix=".tmp", dir=katalog)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(_normalizuj(dane), f, ensure_ascii=False, indent=1, allow_nan=False)
                f.flush()
                os.fsync(f.fileno())
            os.chmod(tmp, 0o600)
            os.replace(tmp, path)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(tmp)
            raise

    def zapisz(self, pid, dane):
        """Zapis całego rejestru: atomowo, plik 0600, katalogi 0700, pod blokadą. Uszkodzony plik na dysku nie jest
        nadpisywany (wyjątek Uszkodzony)."""
        if isinstance(dane, dict) and dane.get("_blad"):
            raise Uszkodzony(str(dane["_blad"]))
        with self._blokada(pid):
            self._czytaj(pid)
            self._zapisz_plik(pid, dane)

    def dodaj(self, pid, rodzaj, wpis):
        """(200, None, wpis z id) albo (400|404|409|500, błąd, None)."""
        w, blad = waliduj(rodzaj, wpis)
        if blad:
            return 400, blad, None
        with self._blokada(pid):
            try:
                dane = self._czytaj(pid)
            except Uszkodzony as e:
                return 500, str(e), None
            if len(dane[rodzaj]) >= LIMIT_WPISOW:
                return 400, "Limit %d wpisów w „%s”." % (LIMIT_WPISOW, rodzaj), None
            if rodzaj == "kampanie" and powtorzone_nazwy(dane["kampanie"] + [w]):
                return 400, _blad_nazwy([w["nazwa"]]), None
            if rodzaj == "konkurencja":
                stary = duplikat_obserwacji(dane["konkurencja"], w)
                if stary is not None:
                    return 200, None, dict(stary, duplikat=True)
            if rodzaj == "leady" and w.get("id"):
                if any(x.get("id") == w["id"] for x in dane["leady"]):
                    return 409, "Lead %s już jest w rejestrze." % w["id"], None
                _zajmij_id(dane, rodzaj, w["id"])
            else:
                w["id"] = _nowe_id(dane, rodzaj)
            w = _z_id_na_poczatku(w)
            dane[rodzaj].append(w)
            self._zapisz_plik(pid, dane)
        return 200, None, w

    def zmien(self, pid, rodzaj, id_, zmiany):
        """Zmiana pól wpisu (pozostałe zostają); id nie zmienia się. (200, None, wpis) albo (kod, błąd, None)."""
        if rodzaj not in WSZYSTKIE_RODZAJE:
            return 400, "Nieznany rodzaj wpisu: %s." % rodzaj, None
        if not isinstance(zmiany, dict):
            return 400, "Zmiany muszą być obiektem.", None
        with self._blokada(pid):
            try:
                dane = self._czytaj(pid)
            except Uszkodzony as e:
                return 500, str(e), None
            for i, stary in enumerate(dane[rodzaj]):
                if stary.get("id") == id_:
                    break
            else:
                return 404, "Nie ma wpisu %s." % id_, None
            nowy = dict(stary)
            nowy.update({k: v for k, v in zmiany.items() if k != "id"})
            w, blad = waliduj(rodzaj, nowy)
            if blad:
                return 400, blad, None
            w["id"] = id_
            w = _z_id_na_poczatku(w)
            if rodzaj == "kampanie":
                inne = [k for j, k in enumerate(dane["kampanie"]) if j != i]
                if powtorzone_nazwy(inne + [w]):
                    return 400, _blad_nazwy([w["nazwa"]]), None
            dane[rodzaj][i] = w
            self._zapisz_plik(pid, dane)
        return 200, None, w

    def usun(self, pid, rodzaj, id_):
        """(200, None) albo (404|500, błąd)."""
        if rodzaj not in WSZYSTKIE_RODZAJE:
            return 400, "Nieznany rodzaj wpisu: %s." % rodzaj
        with self._blokada(pid):
            try:
                dane = self._czytaj(pid)
            except Uszkodzony as e:
                return 500, str(e)
            zostaja = [w for w in dane[rodzaj] if w.get("id") != id_]
            if len(zostaja) == len(dane[rodzaj]):
                return 404, "Nie ma wpisu %s." % id_
            dane[rodzaj] = zostaja
            self._zapisz_plik(pid, dane)
        return 200, None

    def transakcja(self, pid, f):
        """Odczyt-zmiana-zapis pod blokadą: f(dane) zmienia dane w miejscu i zwraca (kod, blad, wynik).
        Przy kodzie 200 nowe i zmienione wpisy (porównanie z odczytem po id) przechodzą walidację, nowe bez id
        dostają id; błąd walidacji = 400 i nic nie jest zapisane. (kod, blad, wynik)."""
        with self._blokada(pid):
            try:
                dane = self._czytaj(pid)
            except Uszkodzony as e:
                return 500, str(e), None
            przed = {r: {w.get("id"): json.dumps(w, sort_keys=True, ensure_ascii=False) for w in dane[r]}
                     for r in WSZYSTKIE_RODZAJE}
            kod, blad, wynik = f(dane)
            if kod != 200:
                return kod, blad, wynik
            for r in WSZYSTKIE_RODZAJE:
                lista = dane.get(r)
                if not isinstance(lista, list):
                    return 400, "„%s”: oczekiwana lista." % r, None
                if len(lista) > LIMIT_WPISOW:
                    return 400, "Limit %d wpisów w „%s”." % (LIMIT_WPISOW, r), None
                for i, w in enumerate(lista):
                    if not isinstance(w, dict):
                        return 400, "„%s”: wpis musi być obiektem." % r, None
                    id_ = w.get("id")
                    if id_ in przed[r] and przed[r][id_] == json.dumps(w, sort_keys=True, ensure_ascii=False):
                        continue
                    nowy, blad = waliduj(r, w)
                    if blad:
                        return 400, "%s %s: %s" % (r, id_ or "(nowy)", blad), None
                    if r == "leady":
                        if not nowy.get("id"):
                            nowy["id"] = _nowe_id(dane, r)
                        _zajmij_id(dane, r, nowy["id"])
                    elif id_:
                        nowy["id"] = id_
                        _zajmij_id(dane, r, id_)
                    else:
                        nowy["id"] = _nowe_id(dane, r)
                    nowy = _z_id_na_poczatku(nowy)
                    w.clear()
                    w.update(nowy)          # ten sam obiekt: wynik f widzi nadane id
                ids = [w.get("id") for w in lista]
                if len(set(ids)) != len(ids):
                    return 400, "„%s”: powtórzone id." % r, None
            if powtorzone_nazwy(dane["kampanie"]):
                return 400, "kampanie: " + _blad_nazwy(powtorzone_nazwy(dane["kampanie"])), None
            self._zapisz_plik(pid, dane)
        return 200, None, wynik

    def zasil(self, pid, dane, zastap=False):
        """Import całego zestawu {rodzaj: [wpisy]}. Najpierw walidacja wszystkiego (błąd = nic nie zapisane).
        (200, None, {"dodane", "zmienione", "rodzaje": {rodzaj: {"dodane", "zmienione"}}}) albo (400|500, błąd, {})."""
        if not isinstance(dane, dict):
            return 400, "Dane importu muszą być obiektem.", {}
        nowe = {}
        for r in WSZYSTKIE_RODZAJE:
            if r not in dane:
                continue
            if not isinstance(dane[r], list):
                return 400, "„%s”: oczekiwana lista." % r, {}
            if len(dane[r]) > LIMIT_WPISOW:
                return 400, "Limit %d wpisów w „%s”." % (LIMIT_WPISOW, r), {}
            nowe[r] = []
            for i, wpis in enumerate(dane[r]):
                w, blad = waliduj(r, wpis)
                if blad:
                    return 400, "%s, wpis %d: %s" % (r, i + 1, blad), {}
                nowe[r].append(w)
        if "kampanie" in nowe and powtorzone_nazwy(nowe["kampanie"]):
            return 400, "kampanie: " + _blad_nazwy(powtorzone_nazwy(nowe["kampanie"])), {}
        liczby = {"dodane": 0, "zmienione": 0, "rodzaje": {}}
        with self._blokada(pid):
            try:
                stan = self._czytaj(pid)
            except Uszkodzony as e:
                return 500, str(e), {}
            for r, wpisy in nowe.items():
                if zastap:
                    stan[r] = []
                po_id = {w.get("id"): i for i, w in enumerate(stan[r]) if w.get("id")}
                po_kluczu = {klucz(r, w): i for i, w in enumerate(stan[r])}
                dod = zm = 0
                for w in wpisy:
                    i = po_id.get(w.get("id")) if w.get("id") else None
                    if i is None:
                        i = po_kluczu.get(klucz(r, w))
                        if i is not None and r == "kampanie" and stan[r][i].get("kanal") != w.get("kanal"):
                            # ta sama nazwa w innym kanale to inna kampania, a nazwa musi być unikalna
                            return 400, "kampanie: " + _blad_nazwy([w["nazwa"]]), {}
                    if i is not None:
                        w["id"] = stan[r][i]["id"]
                        stan[r][i] = _z_id_na_poczatku(w)
                        zm += 1
                    else:
                        if r == "leady" and w.get("id"):
                            _zajmij_id(stan, r, w["id"])
                        elif w.get("id") and _numer(w["id"], PREFIKSY[r]):
                            _zajmij_id(stan, r, w["id"])
                        else:
                            w["id"] = _nowe_id(stan, r)
                        w = _z_id_na_poczatku(w)
                        stan[r].append(w)
                        i = len(stan[r]) - 1
                        dod += 1
                    po_id[w["id"]] = i
                    po_kluczu[klucz(r, w)] = i
                if len(stan[r]) > LIMIT_WPISOW:
                    return 400, "Limit %d wpisów w „%s”." % (LIMIT_WPISOW, r), {}
                liczby["rodzaje"][r] = {"dodane": dod, "zmienione": zm}
                liczby["dodane"] += dod
                liczby["zmienione"] += zm
            if powtorzone_nazwy(stan["kampanie"]):
                return 400, "kampanie: " + _blad_nazwy(powtorzone_nazwy(stan["kampanie"])), {}
            self._zapisz_plik(pid, stan)
        return 200, None, liczby


def _z_id_na_poczatku(w):
    out = {"id": w.get("id")}
    out.update((k, v) for k, v in w.items() if k != "id")
    return out


# ---------- odczyty ----------
def _chwila(kiedy):
    dt = W.parse_kiedy(kiedy) if kiedy is not None else W.teraz()
    if dt is None:
        raise ValueError("Czas w formacie RRRR-MM-DD albo RRRR-MM-DDTGG:MM.")
    return dt


def _koniec_kampanii(k):
    """Pierwsza chwila po końcu kampanii (sam dzień = cały ten dzień) albo None."""
    dt = W.parse_kiedy(k.get("koniec"))
    if dt is None:
        return None
    return dt + datetime.timedelta(days=1) if W.sam_dzien(k.get("koniec")) else dt


def stan_kampanii(dane, kiedy=None):
    """Stan każdej kampanii na chwilę kiedy (domyślnie teraz):
    {nazwa: {"stan","budzet_dzienny","kanal","cel","przekaz","daje_kontakty","zmiana"}}.
    Start: stan i budżet z kampanii (to stan w chwili start); potem zdarzenia z kiedy w [start, chwila] w kolejności
    czasu (pola stan, budzet_dzienny, cel). Zdarzenie o reklamie z listy „reklamy” nie zmienia kampanii.
    Przed startem i po końcu: wyl. „zmiana” = czas ostatniej zmiany stanu albo budżetu (albo start).
    Zdarzenia są czytane raz i grupowane po kluczu nazwy obiektu (koszt liniowy, nie kampanie × zdarzenia)."""
    t = _chwila(kiedy)
    dane = dane or {}
    klucze = {}
    czasy = {}
    grupy = {}
    for n, z in enumerate(dane.get("zdarzenia", [])):
        kiedy_z = z.get("kiedy")
        if kiedy_z not in czasy:
            czasy[kiedy_z] = W.parse_kiedy(kiedy_z) if isinstance(kiedy_z, str) else None
        kz = czasy[kiedy_z]
        if kz is None or kz > t or z.get("pole") not in ("stan", "budzet_dzienny", "cel"):
            continue
        obiekt = z.get("obiekt")
        if obiekt not in klucze:
            klucze[obiekt] = W.klucz_nazwy(obiekt)
        grupy.setdefault(klucze[obiekt], []).append((kz, n, z))
    for g in grupy.values():
        g.sort(key=lambda x: (x[0], x[1]))
    out = {}
    for k in dane.get("kampanie", []):
        start = W.parse_kiedy(k.get("start"))
        if start is None:
            continue
        s = {"stan": k.get("stan") or "wl", "budzet_dzienny": k.get("budzet_dzienny"), "kanal": k.get("kanal"),
             "cel": k.get("cel"), "przekaz": k.get("przekaz") or "",
             "daje_kontakty": bool(k.get("daje_kontakty", k.get("cel") in CELE_KONTAKTOWE)),
             "zmiana": k.get("start")}
        nazwa = W.klucz_nazwy(k.get("nazwa"))
        reklamy = {W.klucz_nazwy(r) for r in k.get("reklamy") or []}
        if nazwa not in reklamy:
            for kz, _, z in grupy.get(nazwa, ()):
                if kz < start:
                    continue
                if z.get("kanal") and k.get("kanal") and z["kanal"] != k["kanal"] and z["kanal"] in KANALY_KAMPANII:
                    continue
                pole, na = z.get("pole"), z.get("na")
                if pole == "stan" and na in STANY:
                    s["stan"] = na
                    s["zmiana"] = z["kiedy"]
                elif pole == "budzet_dzienny" and isinstance(na, (int, float)) and not isinstance(na, bool):
                    s["budzet_dzienny"] = na
                    s["zmiana"] = z["kiedy"]
                elif pole == "cel" and na in CELE:
                    s["cel"] = na
        koniec = _koniec_kampanii(k)
        if t < start or (koniec is not None and t >= koniec):
            s["stan"] = "wyl"
        out[k.get("nazwa")] = s
    return out


def kontakty(dane, od=None, do=None):
    """Leady z pierwszy_kontakt w [od, do) (None = bez granicy), w kolejności czasu."""
    a = W.parse_kiedy(od) if od is not None else None
    b = W.parse_kiedy(do) if do is not None else None
    out = []
    for l in (dane or {}).get("leady", []):
        t = W.parse_kiedy(l.get("pierwszy_kontakt"))
        if t is None or (a is not None and t < a) or (b is not None and t >= b):
            continue
        out.append(l)
    return sorted(out, key=lambda l: W.parse_kiedy(l["pierwszy_kontakt"]))


def podsumowanie(dane, teraz=None):
    """Same liczby (do /api/data): kampanie (wszystkie, włączone teraz), leady na etap, liczby wpisów,
    czas ostatniej migawki (najpóźniejsze „do”)."""
    dane = dane or {}
    stan = stan_kampanii(dane, teraz)
    etapy = {e: 0 for e in ETAPY}
    for l in dane.get("leady", []):
        if l.get("etap") in etapy:
            etapy[l["etap"]] += 1
    ostatnia = None
    for m in dane.get("wskazniki", []):
        dt = W.parse_kiedy(m.get("do"))
        if dt is not None and (ostatnia is None or dt > ostatnia[0]):
            ostatnia = (dt, m.get("do"))
    return {"kampanie": len(dane.get("kampanie", [])),
            "kampanie_wl": sum(1 for s in stan.values() if s["stan"] == "wl"),
            "budzet_wl": round(sum(s["budzet_dzienny"] or 0 for s in stan.values() if s["stan"] == "wl"), 2),
            "leady": len(dane.get("leady", [])), "leady_etapy": etapy,
            "zdarzenia": len(dane.get("zdarzenia", [])), "wskazniki": len(dane.get("wskazniki", [])),
            "decyzje": len(dane.get("decyzje", [])), "tresci": len(dane.get("tresci", [])),
            "ostatnia_migawka": ostatnia[1] if ostatnia else None}
