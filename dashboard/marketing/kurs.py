"""Profil firmy i kurs marketingowy projektu."""

import hashlib
import json
import math
import os
import re
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path


DOMYSLNE_PROGI = {
    "koszt_rozmowy": 15, "koszt_zgloszenia": 25, "koszt_kontaktu": 25,
    "koszt_klienta": 250, "czas_odpowiedzi_min": 15, "strona_docelowa_proc": 50,
    "przerwa_tresci_dni": 3, "dni_bez_kontaktu": 2, "mnoznik_kosztu": 2,
    "min_wydatki_oceny": 50, "termin_w_odpowiedzi_proc": 100,
    "zapytanie_ogledziny_proc": 40,
}


ETAP_SPOTKANIA = "oględziny"
AUTONOMIA = ("weto", "zgoda")       # weto: silnik decyduje w granicach zasad, właściciel może zawetować
KLIENCI_Z_OGLEDZIN = 0.5            # plan leadów: klienci = oględziny × 50% (umowa, runda 6 B)
WIDELKI = 0.25                      # plan leadów: widełki ±25%
CELE_PLANU = {"rozmowy": ("rozmowy_zapytania", "rozmowy", "kontakty"), "ogledziny": ("ogledziny",),
              "klienci": ("klienci_zadatek", "klienci")}


def _profil():
    return {"firma": "", "branza": "", "miasto": "", "opis": "", "cennik": [],
            "kanaly": [], "limit_budzetu_mies": None, "zasady_wlasciciela": [],
            "wiedza": [], "rejestr_zrodla": {}}


def _kurs():
    return {"okres": {"od": None, "do": None},
            "budzet": {"dzienny_limit": None, "miesieczny_limit": None},
            "progi": {}, "cele": [], "kamienie": [], "plan": [], "martwe_okresy": [],
            "etap_spotkania": ETAP_SPOTKANIA}


def _czy_liczba(x):
    return type(x) is int or (type(x) is float and math.isfinite(x))


def _slownik(x):
    return x if isinstance(x, dict) else {}


def progi(kurs):
    wynik = dict(DOMYSLNE_PROGI)
    dane = _slownik(kurs).get("progi")
    if isinstance(dane, dict):
        for pole, x in dane.items():
            if pole in wynik and _czy_liczba(x) and x >= 0:
                wynik[pole] = x
    return wynik


def limit_dzienny(profil, kurs):
    budzet = _slownik(_slownik(kurs).get("budzet"))
    dzienny = budzet.get("dzienny_limit")
    if _czy_liczba(dzienny):
        return dzienny
    for limit in (budzet.get("miesieczny_limit"), _slownik(profil).get("limit_budzetu_mies")):
        if _czy_liczba(limit):
            return round(limit / 30, 2)
    return None


def _chwila(x):
    """datetime z „RRRR-MM-DD”, „RRRR-MM-DDTGG:MM” albo datetime; inaczej None."""
    if isinstance(x, datetime):
        return x.replace(tzinfo=None)
    if isinstance(x, date):
        return datetime(x.year, x.month, x.day)
    if isinstance(x, str):
        try:
            return datetime.fromisoformat(x.strip())
        except ValueError:
            return None
    return None


def _dzien_pl(d):
    return "%d.%02d.%d" % (d.day, d.month, d.year)


def postep_celow(kurs, fakty, teraz=None):
    """Światło na cel kursu. fakty: {kpi: wartość} liczone w okresie kursu (kontrola.py, od okres.od do teraz).
    Przed startem okresu: brak_danych („Okres zaczyna się …”). Cel liczbowy z kierunkiem min (poza %) porównany
    z oczekiwanym na dziś: cel × upłynięta część okresu (od okres.od do do_dnia celu albo okres.do);
    zielone >= oczekiwane, żółte >= połowa. Kierunek max (co najwyżej): zielone <= cel, żółte <= 1,5 × cel."""
    fakty = _slownik(fakty)
    teraz = _chwila(teraz) or _chwila(fakty.get("teraz")) or datetime.now().replace(second=0, microsecond=0)
    okres = _slownik(_slownik(kurs).get("okres"))
    od = _chwila(okres.get("od"))
    wynik = []
    cele = _slownik(kurs).get("cele")
    for cel in cele if isinstance(cele, list) else []:
        if not isinstance(cel, dict):
            continue
        wpis = {k: cel.get(k) for k in ("id", "nazwa", "kpi", "cel", "kierunek")}
        wpis["jednostka"] = cel.get("jednostka", "")
        x = fakty.get(wpis["kpi"])
        prog = wpis["cel"]
        oczekiwane = prog if _czy_liczba(prog) else None
        if od is not None and teraz < od:
            wynik.append(dict(wpis, wartosc=None, oczekiwane=None, swiatlo="brak_danych",
                              uwagi="Okres zaczyna się %s." % _dzien_pl(od)))
            continue
        if not (_czy_liczba(x) and _czy_liczba(prog)):
            wynik.append(dict(wpis, wartosc=None, oczekiwane=oczekiwane, swiatlo="brak_danych"))
            continue
        if wpis["kierunek"] == "max":  # co najwyżej (koszt, czas): mniej znaczy lepiej
            kolor = "zielone" if x <= prog else "zolte" if x <= prog * 1.5 else "czerwone"
        else:  # min: co najmniej (liczba rozmów, oględzin, udział)
            kon = _chwila(cel.get("do_dnia")) or _chwila(okres.get("do"))
            if od is not None and kon is not None and wpis["jednostka"] != "%":
                kon += timedelta(days=1)                # do_dnia włącznie
                calosc = (kon - od).total_seconds()
                czesc = min(max((teraz - od).total_seconds() / calosc, 0.0), 1.0) if calosc > 0 else 1.0
                oczekiwane = round(prog * czesc, 2)
            kolor = "zielone" if x >= oczekiwane else "zolte" if x >= oczekiwane / 2 else "czerwone"
        wynik.append(dict(wpis, wartosc=x, oczekiwane=oczekiwane, swiatlo=kolor))
    return wynik


def _typ(x, typ, pole):
    if not isinstance(x, typ):
        nazwa = {dict: "słownik", list: "lista", str: "tekst"}[typ]
        raise ValueError(f"{pole}: oczekiwano typu {nazwa}")
    return x


def _oczysc(x, pole):
    if isinstance(x, str):
        if len(x) > 500:
            raise ValueError(f"{pole}: maksymalnie 500 znaków")
        return x.replace("–", "-").replace("—", "-")
    if isinstance(x, list):
        return [_oczysc(v, f"{pole}[{i}]") for i, v in enumerate(x)]
    if isinstance(x, dict):
        return {_oczysc(k, pole) if isinstance(k, str) else k: _oczysc(v, f"{pole}.{k}" if pole else str(k))
                for k, v in x.items()}
    return x


def _liczba(x, pole, opcjonalna=False):
    if x is None and opcjonalna:
        return None
    if isinstance(x, str) and re.fullmatch(r"[+-]?[0-9]+(?:[.,][0-9]+)?", x.strip()):
        x = float(x.replace(",", ".")) if "." in x or "," in x else int(x)
    if not _czy_liczba(x) or x < 0:
        raise ValueError(f"{pole}: wymagana liczba nieujemna")
    return x


def _data(wpis, klucz, pole):
    x = wpis.setdefault(klucz, None)
    if x is None:
        return
    if isinstance(x, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", x):
        try:
            date.fromisoformat(x)
            return
        except ValueError:
            pass
    raise ValueError(f"{pole}.{klucz}: błędna data RRRR-MM-DD")


def _wiersze(d, sekcja):
    for i, wpis in enumerate(_typ(d[sekcja], list, sekcja)):
        pole = f"{sekcja}[{i}]"
        yield pole, _typ(wpis, dict, pole)


def waliduj_profil(d):
    try:
        profil = _profil()
        profil.update(_oczysc(_typ(d, dict, "profil"), ""))
        for k in ("firma", "branza", "miasto", "opis"):
            _typ(profil[k], str, k)
        for pole, wpis in _wiersze(profil, "cennik"):
            _typ(wpis.get("usluga"), str, pole + ".usluga")
            wpis["cena_od"] = _liczba(wpis.get("cena_od"), pole + ".cena_od", True)
        for k in ("kanaly", "zasady_wlasciciela", "wiedza"):
            for i, tekst in enumerate(_typ(profil[k], list, k)):
                pole = f"{k}[{i}]"
                _typ(tekst, str, pole)
                if k == "wiedza" and any(s in tekst for s in ("/", "\\", "..")):
                    raise ValueError(f"{pole}: błędna nazwa pliku")
        k = "limit_budzetu_mies"
        profil[k] = _liczba(profil[k], k, True)
        _typ(profil["rejestr_zrodla"], dict, "rejestr_zrodla")
        return profil, None
    except ValueError as blad:
        return None, str(blad)


def _niepusty(wpis, k, pole):
    if not _typ(wpis.get(k), str, f"{pole}.{k}").strip():
        raise ValueError(f"{pole}.{k}: wymagany niepusty tekst")


def _z_id(d, sekcja, prefiks):
    zajete = set()
    for pole, wpis in _wiersze(d, sekcja):
        if "id" in wpis:
            ident = _typ(wpis["id"], str, pole + ".id")
            if not ident.strip():
                raise ValueError(f"{pole}.id: wymagany niepusty tekst")
            if ident in zajete:
                raise ValueError(f"{pole}.id: powtórzony identyfikator")
            zajete.add(ident)
    nr = 1
    for pole, wpis in _wiersze(d, sekcja):
        if "id" not in wpis:
            while f"{prefiks}{nr}" in zajete:
                nr += 1
            wpis["id"] = f"{prefiks}{nr}"
            nr += 1
        _niepusty(wpis, "nazwa", pole)
        yield pole, wpis


def waliduj_kurs(d):
    try:
        kurs = _kurs()
        kurs.update(_oczysc(_typ(d, dict, "kurs"), ""))
        okres = _typ(kurs["okres"], dict, "okres")
        for k in ("od", "do"):
            _data(okres, k, "okres")
        if okres["od"] and okres["do"] and okres["od"] > okres["do"]:
            raise ValueError("okres.od: data późniejsza niż okres.do")
        budzet = _typ(kurs["budzet"], dict, "budzet")
        for k in ("dzienny_limit", "miesieczny_limit"):
            budzet[k] = _liczba(budzet.get(k), "budzet." + k, True)
        for k, x in _typ(kurs["progi"], dict, "progi").items():
            if k not in DOMYSLNE_PROGI:
                raise ValueError(f"progi: nieznany próg {k}")
            kurs["progi"][k] = _liczba(x, "progi." + k)
        for pole, wpis in _z_id(kurs, "cele", "c"):
            _niepusty(wpis, "kpi", pole)
            wpis["cel"] = _liczba(wpis.get("cel"), pole + ".cel")
            _typ(wpis.setdefault("jednostka", ""), str, pole + ".jednostka")
            if wpis.get("kierunek") not in ("min", "max"):
                raise ValueError(f"{pole}.kierunek: dozwolone min albo max")
            _data(wpis, "do_dnia", pole)
        for pole, wpis in _z_id(kurs, "kamienie", "k"):
            _data(wpis, "termin", pole)
            _typ(wpis.setdefault("kryterium", ""), str, pole + ".kryterium")
            if wpis.setdefault("stan", "otwarty") not in ("otwarty", "osiagniety", "nieosiagniety"):
                raise ValueError(f"{pole}.stan: nieznany stan")
        for pole, wpis in _wiersze(kurs, "martwe_okresy"):
            for k in ("od", "do"):
                if wpis.get(k) is None:
                    raise ValueError(f"{pole}.{k}: wymagana data RRRR-MM-DD")
                _data(wpis, k, pole)
            if wpis["od"] > wpis["do"]:
                raise ValueError(f"{pole}.od: data późniejsza niż {pole}.do")
            if not _typ(wpis.setdefault("nazwa", "martwy okres"), str, pole + ".nazwa").strip():
                raise ValueError(f"{pole}.nazwa: wymagany niepusty tekst")
        if kurs.get("autonomia") is not None and kurs["autonomia"] not in AUTONOMIA:
            raise ValueError("autonomia: weto albo zgoda")
        etap = kurs.get("etap_spotkania")
        if etap is None:
            kurs["etap_spotkania"] = ETAP_SPOTKANIA
        elif not _typ(etap, str, "etap_spotkania").strip() or len(etap) > 40:
            raise ValueError("etap_spotkania: wymagany tekst do 40 znaków")
        else:
            kurs["etap_spotkania"] = etap.strip()
        for i, (pole, wpis) in enumerate(_wiersze(kurs, "plan"), 1):
            nr = _liczba(wpis.get("nr", i), pole + ".nr")
            if nr < 1 or nr != int(nr):
                raise ValueError(f"{pole}.nr: wymagana dodatnia liczba całkowita")
            wpis["nr"] = int(nr)
            _niepusty(wpis, "co", pole)
            for k in ("kto", "efekt", "miernik", "stan"):
                _typ(wpis.setdefault(k, ""), str, f"{pole}.{k}")
            wpis["koszt"] = _liczba(wpis.get("koszt"), pole + ".koszt", True)
            _data(wpis, "termin", pole)
        return kurs, None
    except ValueError as blad:
        return None, str(blad)


def _wersja(tekst):
    if isinstance(tekst, str):
        tekst = tekst.encode("utf-8")
    return hashlib.sha1(tekst).hexdigest()[:12]


def _odczyt(sciezka):
    try:
        surowe = sciezka.read_bytes()
    except FileNotFoundError:
        return None, ""
    return surowe, _wersja(surowe)


def wczytaj(folder):
    wynik = {"profil": _profil(), "kurs": _kurs(), "wersja": {}}
    for co in ("profil", "kurs"):
        plik = Path(folder) / "marketing" / (co + ".json")
        tekst, wynik["wersja"][co] = _odczyt(plik)
        if tekst is None:
            continue
        try:
            dane = json.loads(tekst.decode("utf-8"))
            if not isinstance(dane, dict):
                raise ValueError("oczekiwano słownika")
        except ValueError as blad:
            if isinstance(blad, json.JSONDecodeError):
                opis = f"wiersz {blad.lineno}, kolumna {blad.colno}"
            elif isinstance(blad, UnicodeDecodeError):
                opis = "kodowanie inne niż UTF-8"
            else:
                opis = str(blad)
            wynik.setdefault("bledy", []).append(f"{plik.name}: zły JSON ({opis})")
            continue
        for k, x in dane.items():
            if isinstance(wynik[co].get(k), dict) and isinstance(x, dict):
                wynik[co][k].update(x)
            else:
                wynik[co][k] = x
    # progi zostają takie, jak w pliku: brakujące uzupełnia progi() (DOMYSLNE_PROGI), a kontrola
    # oznacza je w dowodach jako „próg domyślny silnika”
    if not isinstance(wynik["kurs"]["progi"], dict):
        wynik["kurs"]["progi"] = {}
    return wynik


def _zapis_atomowy(plik, tekst):
    cel = os.path.realpath(plik)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(cel), prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(tekst)
        try:
            prawa = os.stat(cel).st_mode & 0o7777
        except FileNotFoundError:
            maska = os.umask(0)
            os.umask(maska)
            prawa = 0o666 & ~maska
        os.chmod(tmp, prawa)
        os.replace(tmp, cel)
    except BaseException:
        os.unlink(tmp)
        raise


def zapisz(folder, co, dane, wersja):
    if co not in ("profil", "kurs"):
        return 400, f"Nieznany plik: {co}", None
    plik = Path(folder) / "marketing" / (co + ".json")
    _, aktualna = _odczyt(plik)
    if aktualna != ("" if wersja is None else wersja):
        return 409, "Plik zmienił się w międzyczasie. Odśwież i zapisz ponownie.", None
    waliduj = waliduj_profil if co == "profil" else waliduj_kurs
    dane, blad = waliduj(dane)
    if blad:
        return 400, blad, None
    tekst = json.dumps(dane, ensure_ascii=False, indent=2) + "\n"
    plik.parent.mkdir(parents=True, exist_ok=True)
    _zapis_atomowy(plik, tekst)
    return 200, None, _wersja(tekst)


def autonomia(kurs):
    """Tryb decyzji silnika: „weto” (domyślnie) albo „zgoda”."""
    t = _slownik(kurs).get("autonomia")
    return t if t in AUTONOMIA else "weto"


# ---------- plan dostaw leadów (runda 6 B) ----------

def _dzien(x):
    d = _chwila(x)
    return d.date() if d else None


def _kampanie_kontaktowe(dane, teraz):
    """(suma budżetów dziennych włączonych kampanii kontaktowych, nazwy kontaktowych) albo (None, nazwy) bez kampanii."""
    kampanie = [k for k in _slownik(dane).get("kampanie") or [] if isinstance(k, dict)]
    nazwy = {k.get("nazwa") for k in kampanie if k.get("daje_kontakty") or k.get("cel") in ("rozmowy", "zgloszenia",
                                                                                              "polaczenia")}
    if not kampanie:
        return None, nazwy
    try:
        from . import rejestr as _rej
        stan = _rej.stan_kampanii(dane, teraz)
    except Exception:  # noqa: BLE001  (bez odtworzenia stanu: stan z wpisów kampanii)
        stan = {k.get("nazwa"): k for k in kampanie}
    suma = 0.0
    for nazwa, s in stan.items():
        if nazwa in nazwy and s.get("stan") == "wl" and _czy_liczba(s.get("budzet_dzienny")):
            suma += s["budzet_dzienny"]
    return suma, nazwy


def _koszt_rozmowy(dane, nazwy, teraz, dni=14):
    """Koszt rozmowy z ostatnich `dni`: wydane z migawek kampanii kontaktowych (bez narastających, bez nakładania
    się okresów) przez leady z pierwszym kontaktem w tym czasie. None, gdy nie da się policzyć."""
    od = teraz - timedelta(days=dni)
    po_obiekcie = {}
    for m in _slownik(dane).get("wskazniki") or []:
        if not isinstance(m, dict) or m.get("narastajaco") or m.get("poziom") != "kampania" \
                or m.get("obiekt") not in nazwy or not _czy_liczba(m.get("wydane")):
            continue
        a, b = _chwila(m.get("od")), _chwila(m.get("do"))
        if a is None or b is None or a < od or a > teraz:
            continue
        po_obiekcie.setdefault(m["obiekt"], []).append((a, b, m["wydane"]))
    wydane = 0.0
    for lista in po_obiekcie.values():
        koniec = None
        for a, b, w in sorted(lista, key=lambda x: (x[0], -(x[1] - x[0]).total_seconds())):
            if koniec is None or a >= koniec:
                wydane += w
                koniec = b
    leady = sum(1 for l in _slownik(dane).get("leady") or [] if isinstance(l, dict)
                and od <= (_chwila(l.get("pierwszy_kontakt")) or datetime.min) <= teraz)
    if wydane <= 0 or leady <= 0:
        return None
    return wydane / leady


def _doszedl_kiedy(lead, etapy):
    """Najwcześniejsza chwila, gdy lead osiągnął któryś z etapów (z historii etapy)."""
    chwile = [_chwila(e.get("kiedy")) for e in lead.get("etapy") or [] if isinstance(e, dict) and e.get("etap") in etapy]
    chwile = [c for c in chwile if c is not None]
    return min(chwile) if chwile else None


def _odm(n, jedna, kilka, wiele):
    n = abs(int(n))
    if n == 1:
        return jedna
    return kilka if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else wiele


def _widelki(x):
    a, b = max(0, int(round(x * (1 - WIDELKI)))), int(round(x * (1 + WIDELKI)))
    return a, max(a, b)


def _zakres_tekst(a, b, formy):
    liczba = "%d" % a if a == b else "%d-%d" % (a, b)
    return "%s %s" % (liczba, _odm(b, *formy))


def _formy_spotkania(nazwa):
    return ("oględziny", "oględziny", "oględzin") if nazwa == ETAP_SPOTKANIA else (nazwa, nazwa, nazwa)


def plan_leadow(kurs, dane, teraz=None):
    """Plan dostaw leadów tydzień po tygodniu w okresie kursu:
    [{"od","do","dni","stan":"przeszly|biezacy|przyszly","rozmowy":{"plan","od","do","jest"},"ogledziny":{...},
    "klienci":{...},"swiatlo","zdanie"}]. Plan rozmów: cel kursu (kpi rozmowy_zapytania) rozłożony na dni, inaczej
    budżet włączonych kampanii kontaktowych / koszt rozmowy z 14 dni (inaczej próg koszt_rozmowy); oględziny = rozmowy
    × zapytanie_ogledziny_proc, klienci = oględziny × 50% (cele kursu mają pierwszeństwo). „Jest” z rejestru
    (pierwszy kontakt, etapy). Światło: przeszły tydzień jest/plan rozmów (≥ 100% zielone, ≥ 50% żółte), bieżący
    wobec planu do dziś, przyszły brak_danych. Bez okresu kursu: []."""
    kurs, dane = _slownik(kurs), _slownik(dane)
    teraz = _chwila(teraz) or datetime.now().replace(second=0, microsecond=0)
    okres = _slownik(kurs.get("okres"))
    od, do = _dzien(okres.get("od")), _dzien(okres.get("do"))
    if od is None or do is None or do < od:
        return []
    dni_okresu = (do - od).days + 1
    pr = progi(kurs)
    budzet, nazwy = _kampanie_kontaktowe(dane, teraz)
    if budzet is None:
        budzet = limit_dzienny({}, kurs) or 0
    koszt = _koszt_rozmowy(dane, nazwy, teraz) or pr.get("koszt_rozmowy") or None
    na_dzien = {"rozmowy": (budzet / koszt) if koszt else 0.0}
    na_dzien["ogledziny"] = na_dzien["rozmowy"] * pr.get("zapytanie_ogledziny_proc", 40) / 100.0
    na_dzien["klienci"] = na_dzien["ogledziny"] * KLIENCI_Z_OGLEDZIN
    for co, kpi in CELE_PLANU.items():        # cel kursu wyznacza sumę okresu
        cel = next((c for c in kurs.get("cele") or [] if isinstance(c, dict) and c.get("kpi") in kpi
                    and c.get("kierunek", "min") == "min" and _czy_liczba(c.get("cel"))), None)
        if cel is not None:
            na_dzien[co] = cel["cel"] / dni_okresu
    leady = [l for l in dane.get("leady") or [] if isinstance(l, dict)]
    zdarzenia = {"rozmowy": [_chwila(l.get("pierwszy_kontakt")) for l in leady],
                 "ogledziny": [_doszedl_kiedy(l, ("ogledziny", "zadatek", "klient")) for l in leady],
                 "klienci": [_doszedl_kiedy(l, ("zadatek", "klient")) for l in leady]}
    spotkanie = _formy_spotkania(kurs.get("etap_spotkania") or ETAP_SPOTKANIA)
    out = []
    start = od
    while start <= do:
        koniec = min(start + timedelta(days=6), do)
        dni = (koniec - start).days + 1
        a, b = datetime(start.year, start.month, start.day), datetime(koniec.year, koniec.month, koniec.day) + \
            timedelta(days=1)
        stan = "przeszly" if teraz >= b else "przyszly" if teraz < a else "biezacy"
        w = {"od": start.isoformat(), "do": koniec.isoformat(), "dni": dni, "stan": stan}
        for co in ("rozmowy", "ogledziny", "klienci"):
            plan = na_dzien[co] * dni
            lo, hi = _widelki(plan)
            jest = sum(1 for t in zdarzenia[co] if t is not None and a <= t < b and t <= teraz)
            w[co] = {"plan": round(plan, 1), "od": lo, "do": hi, "jest": jest if stan != "przyszly" else None}
        plan_r = w["rozmowy"]["plan"]
        if stan == "przyszly" or plan_r <= 0:
            w["swiatlo"] = "brak_danych"
        else:
            oczek = plan_r if stan == "przeszly" else plan_r * min(1.0, (teraz - a).total_seconds() / (b - a).total_seconds())
            jest = w["rozmowy"]["jest"]
            w["swiatlo"] = "zielone" if jest >= oczek else "zolte" if jest >= oczek / 2 else "czerwone"
        tekst = "Do %s: %s, %s" % (_dzien_krotko(koniec), _zakres_tekst(w["rozmowy"]["od"], w["rozmowy"]["do"],
                                                                          ("rozmowa", "rozmowy", "rozmów")),
                                   _zakres_tekst(w["ogledziny"]["od"], w["ogledziny"]["do"], spotkanie))
        if stan != "przyszly":
            tekst += "; jest %d %s, %d %s" % (w["rozmowy"]["jest"], _odm(w["rozmowy"]["jest"], "rozmowa", "rozmowy",
                                                                       "rozmów"),
                                              w["ogledziny"]["jest"], _odm(w["ogledziny"]["jest"], *spotkanie))
        w["zdanie"] = tekst + "."
        out.append(w)
        start = koniec + timedelta(days=1)
    return out


def _dzien_krotko(d):
    return "%d.%02d" % (d.day, d.month)
