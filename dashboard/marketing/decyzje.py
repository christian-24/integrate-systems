"""Silnik „Marketing”: moduł decyzji (umowa w marketing/UMOWA.md, Runda 4).

Propozycje z kontroli, przyjęcie i odrzucenie (decyzja właściciela), zgodność decyzji z wiedzą i zasadami
właściciela, ocena decyzji przed/po, historia kontroli i kierunek w czasie.
Moduł tylko proponuje i ocenia: nic nie wysyła, niczego nie zmienia w reklamach.

Decyzje szczegółowe:
- Funkcje z umowy działają na słowniku rejestru bez zapisu na dysk. propozycje_z_kontroli zmienia w miejscu
  propozycje „czeka” (aktualizacja i wygaśnięcie; ich id są w wyniku), a nowe zwraca bez id i bez dopisywania.
  przyjmij i odrzuc niczego nie zmieniają w dane: zwracają nowe obiekty (decyzja z id kolejnym w rejestrze).
  Zapis pod jedną blokadą robią pomocnicze zapisz_propozycje, zapisz_odpowiedz i zapisz_oceny
  (Rejestr.transakcja); przy zapisie samym Rejestr.dodaj id decyzji może się zmienić, wtedy wołający wpisuje
  nowe id w propozycja["decyzja"].
- Błąd przyjęcia albo odrzucenia: wyjątek Blad z polem kod (404 brak propozycji, 409 już rozpatrzona, 400 dane).
- Propozycja powstaje z wyniku czerwonego albo żółtego z działaniem: krok niepusty, nie „Obserwuj …”,
  „Bez zmian …”, nie brak_danych i nie krok odsyłający do otwartej decyzji (obiekt z decyzją, której
  sprawdzic_po jest w przyszłości). Krok odsyłający do kamienia kursu jest działaniem (decyzja „czekaj do …”).
- Powtórki: ten sam klucz w stanie „czeka” = aktualizacja (dlaczego_rynek, co, kiedy; kiedy tylko przy zmianie
  treści). Nie powstaje też nowa propozycja z kluczem przyjętym (decyzja jeszcze przed oceną albo odpowiedź
  w ostatnich 7 dniach) ani odrzuconym w ostatnich 7 dniach.
- Wygasanie: reguła z katalogu zielona albo bez wyniku (nie dotyczy), albo obiekt z otwartą decyzją.
- Odrzucenie: decyzja „Nie robić: …”, bez sprawdzic_po (nie jest otwartą decyzją dla reguł), zgodność z jednym
  wpisem: od której zasady wiedzy odchodzi właściciel.
- Ocena: okna przed i po decyzji tej samej długości L = najwyżej okno_dni, ograniczone do chwili ostatnich danych
  w rejestrze (migawki, leady). L krótsze niż pół okna: za_wczesnie (przed sprawdzic_po) albo brak_danych.
  Kontakty = większa z liczb: leady z pierwszym kontaktem w oknie, kontakty z migawek (proporcjonalnie do czasu).
  Wynik ±10% (kwoty, zasięg) albo ta sama liczba (sztuki) = bez zmiany.
- Historia kontroli: <PANEL_MARKETING_DIR>/<pid>/historia-kontroli.jsonl, wpis z tą samą chwilą „kiedy” zastępuje
  poprzedni (ponowna kontrola w tej samej minucie nie dubluje punktu).
"""
import contextlib
import datetime
import json
import os
import re
import tempfile
import threading

try:
    import fcntl
except ImportError:  # pragma: no cover
    fcntl = None

from . import kontrola as KON
from . import reguly as R
from . import rejestr as REJ
from . import wspolne as W

DZIEN = datetime.timedelta(days=1)
LIMIT = REJ.LIMIT_TEKSTU
PLIK_HISTORII = "historia-kontroli.jsonl"
LIMIT_HISTORII = 2000
DNI_PUNKTOW = 90

MIERNIK_REGULY = {"koszt_kontaktu": "koszt_kontaktu", "brak_kontaktow": "kontakty", "kanal_wylaczony": "kontakty",
                  "suma_budzetow": "wydane", "wlaczona_bez_emisji": "wydane", "follow_up": "ogledziny",
                  "termin_w_odpowiedzi": "ogledziny", "lejek": "ogledziny", "czas_odpowiedzi": "ogledziny",
                  "martwy_okres": "ogledziny", "koszt_klienta": "klienci", "rozproszenie": "koszt_kontaktu",
                  "czeste_zmiany": "koszt_kontaktu", "przerwa_tresci": "zasieg", "strona_docelowa": "inne",
                  "zmiany_agenta": "inne", "kamienie_decyzje": "inne"}
NAZWY_MIERNIKOW = {"kontakty": "Kontakty", "koszt_kontaktu": "Koszt kontaktu", "wydane": "Wydane",
                   "zasieg": "Zasięg", "ogledziny": "Oględziny", "klienci": "Klienci z zadatkiem"}
NIZEJ_LEPIEJ = ("koszt_kontaktu", "wydane")
GRUPY = {"domkniecie": ("follow_up", "termin_w_odpowiedzi", "lejek", "koszt_klienta", "czas_odpowiedzi", "martwy_okres"),
         "budzet": ("suma_budzetow", "rozproszenie", "czeste_zmiany"),
         "kanal": ("kanal_wylaczony", "brak_kontaktow")}
GRUPA_REGULY = {r: g for g, lista in GRUPY.items() for r in lista}
AKTYWNE = ("czeka", "czeka_weto", "kolejka")
LIMIT_CZEKA = 5                     # runda 6: najwyżej 5 decyzji Tak/Nie naraz, reszta w kolejce
WEWNETRZNE = ("plan", "kolejnosc", "ocena", "zamknij_lead")   # weto: przyjmują się same po weto_do
DNI_KOSZTU = 14
DNI_WAZNOSCI = 7
DOBA_EMISJI = datetime.timedelta(hours=24)
OKNO_WYKONANIA = datetime.timedelta(days=3)     # zmiana w rejestrze potwierdza decyzję, gdy jest do 3 dni po niej
_ZASADA = re.compile(r"^(bez |nigdy|zawsze|zasada|nie dawac|nie dajemy|nie robimy)|\bbudzet\w*( reklam\w*)? (ok\. |okolo )?"
                     r"[\d ]+ ?zl (miesiecznie|na miesiac|mies)")
RANGA = {"czerwone": 3, "zolte": 2, "brak_danych": 1, "zielone": 0}
WERDYKT = {"zielone": "Zadziałała.", "zolte": "Bez zmiany.", "czerwone": "Nie zadziałała."}

ZR_BUDZET = "wiedza/zasady-meta.md, reguła 7; wiedza/zasady-rynku.md, Czego nie robić 6"
ZR_SUMA = ("limit z kursu; wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 4 i sekcja 4 pkt 1; "
           "wiedza/zasady-rynku.md, Czego nie robić 6")
ZR_ROZPROSZENIE = "wiedza/zasady-meta.md, reguła 5; wiedza/zasady-rynku.md, Czego nie robić 6; wiedza/zasady-sprzedaz.md, reguła 19"
ZR_BOOST = "wiedza/zasady-meta.md, reguła 17"
ZR_RABAT = ("wiedza/zasady-sprzedaz.md, sekcja 2.2 (Obiekcje) i sekcja 5 pkt 4; wiedza/zasady-meta.md, sekcja 3.2")
ZR_KANAL = ("wiedza/zasady-rynku.md, Czego nie robić 1 i zasada 4; wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 1; "
            "wiedza/zasady-meta.md, reguła 19")
ZR_MARTWY = "wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 5; martwe okresy z kursu"

_PROMO = re.compile(r"rabat\w*|znizk\w*|upust\w*|gratis\w*|darmow\w*|za darmo|bezplatn\w*|promocj\w*"
                    r"|(?<![\w%])-\s?\d+(?:[.,]\d+)?\s?%")
_NISKIE_RYZYKO = re.compile(r"\s*(ogledzin|odsluch|wycen|pomiar)")       # zasady-meta.md, reguła 8: to nie rabat
_PRZECZENIE = re.compile(r"\b(bez|nie|zadnych|zadnego|zakaz\w*|odrzucon\w*|odrzuc\w*|wycof\w*|usun\w*|koniec)\b")
_KOD = re.compile(r"(?<!\w)[A-ZĄĆĘŁŃÓŚŹŻ]{3,}(?!\w)")
_LEAD = re.compile(r"#\d{1,7}")
_WARUNEK = re.compile(r"bez laczeni\w* z (\w+ )?(\w+)")
_WARUNEK_ORYG = re.compile(r"bez [lł][aą]czeni\w* z (?:\w+ )?\w+", re.IGNORECASE)
_DO_DATY = re.compile(r"\bdo (\d{1,2})\.(\d{1,2})\.(\d{4})")
_STOP = {"po", "na", "do", "dla", "od", "w", "z", "i", "przy", "za", "o", "u", "ze", "we"}
_Z_NA = re.compile(r"\bz (\d+(?:[.,]\d+)?)(?: zl)? na (\d+(?:[.,]\d+)?) zl")
_NA_DZIEN = re.compile(r"(\d+(?:[.,]\d+)?) zl (?:dziennie|na dzien|/ ?dzien)")
_WYLACZ = re.compile(r"\b(wylacz|wstrzym|zatrzym|pauz)")
_WLACZ = re.compile(r"\b(wlacz|uruchom|wznow)")
_NOWA = re.compile(r"\b(now[aey]j? kampani|now[aąy] reklam|dodaj\w* kampani|drug[aą] kampani|uruchom\w* kampani)")
_BOOST = re.compile(r"\b(promuj\w*|promowan\w*|promowac|boost\w*)")
_PROCENT = re.compile(r"\bo (\d+(?:[.,]\d+)?)\s?%")
_W_GORE = re.compile(r"\b(zwieksz|podnie|podnos|wiecej)")
_W_DOL = re.compile(r"\b(zmniejsz|obniz|zetnij|ogranicz|mniej)")
_AGENT = r"\b(agent\w*|silnik\w*|claude|bot\w*|automat\w*)\s+(?:ma\s+|moze\s+|bedzie\s+|sam\s+)?"
_AGENT_PISZE = re.compile(_AGENT + r"(napis|odpis|wysl|wysyl|odpowi|pisz|dzwon|zadzwon)\w*")
_AGENT_REKLAMY = re.compile(_AGENT + r"(zmien|wlacz|wylacz|ustaw|podnie|zmniejsz|obniz|zwieksz|wstrzym)\w*")
ZR_WLASCICIEL = "zasady właściciela w profilu"


class Blad(ValueError):
    """Błąd przyjęcia albo odrzucenia propozycji (tekst dla właściciela, kod HTTP w polu kod)."""

    def __init__(self, tekst, kod=400):
        super().__init__(tekst)
        self.kod = kod


# ---------------------------------------------------------------- drobne

def _chwila(t):
    if t is None:
        return W.teraz()
    dt = R.parse(t)
    if dt is None:
        raise ValueError("Nieczytelna chwila: %r" % (t,))
    return dt


def _t(dt):
    return dt.strftime("%Y-%m-%dT%H:%M")


def _czysc(s):
    return W.bez_myslnikow(s, " - ") if s is not None else None


def _skroc(s, n=LIMIT):
    s = " ".join(_czysc(s or "").split())
    return s if len(s) <= n else s[:n - 3].rstrip() + "..."


def _male(s):
    return s[:1].lower() + s[1:] if s else s


def _znak_proc(x):
    return ("+" if x > 0 else "") + W.proc(x)


def _kampanie(dane):
    return [k for k in (dane or {}).get("kampanie") or [] if isinstance(k, dict) and k.get("nazwa")]


def _kampania(dane, obiekt):
    kn = R.K(obiekt)
    for k in _kampanie(dane):
        if R.K(k["nazwa"]) == kn:
            return k
    return None


def _kl(tekst):
    """Klucz tekstu do szukania nazw kampanii: jak klucz nazwy, ale bez obcinania końcowego nawiasu."""
    return re.sub(r"\s*-\s*", " - ", W.norm(W.bez_myslnikow(tekst or "", " - ")))


def wspomniane_kampanie(dane, tekst):
    """Kampanie, których nazwa (klucz) występuje w tekście; najdłuższe nazwy pierwsze."""
    t = _kl(tekst)
    out = [k for k in _kampanie(dane) if R.K(k["nazwa"]) and R.K(k["nazwa"]) in t]
    return sorted(out, key=lambda k: -len(k["nazwa"]))


def _obiekt_wyniku(dane, w):
    """Obiekt wyniku reguły: liczby.obiekt albo liczby.kampania, inaczej kampania z początku wniosku („X: …”)."""
    liczby = w.get("liczby") or {}
    for pole in ("obiekt", "kampania"):
        if isinstance(liczby.get(pole), str) and liczby[pole].strip():
            return liczby[pole].strip()
    wn = R.K(w.get("wniosek") or "") or ""
    for k in sorted(_kampanie(dane), key=lambda k: -len(k["nazwa"])):
        kn = R.K(k["nazwa"])
        if kn and (wn.startswith(kn + ":") or wn.startswith(kn + " wlaczona")):
            return k["nazwa"]
    return None


def otwarta_decyzja(dane, obiekt, teraz, propozycja=None, pomin=None):
    """Najnowsza otwarta decyzja (bez wyniku, kiedy <= teraz < sprawdzic_po) dotycząca obiektu albo propozycji.
    Dopasowanie jak reguly.otwarte: pole obiekt (klucz nazwy), inaczej klucz obiektu w treści „co”."""
    kn = R.K(obiekt) if obiekt else None
    najl = None
    for d in (dane or {}).get("decyzje") or []:
        if not isinstance(d, dict) or d.get("wynik") or (pomin and d.get("id") == pomin):
            continue
        t, sp = R.parse(d.get("kiedy")), R.parse(d.get("sprawdzic_po"))
        if t is None or sp is None or t > teraz or sp <= teraz:
            continue
        ok = bool(propozycja) and d.get("propozycja") == propozycja
        if not ok and kn:
            ok = R.K(d["obiekt"]) == kn if d.get("obiekt") else kn in (R.K(d.get("co")) or "")
        if ok and (najl is None or t > R.parse(najl["kiedy"])):
            najl = d
    return najl


def _nastepne_id(dane, rodzaj):
    p = REJ.PREFIKSY[rodzaj]
    licznik = ((dane or {}).get("licznik") or {}).get(rodzaj, 0)
    nums = [REJ._numer(w.get("id"), p) for w in (dane or {}).get(rodzaj) or [] if isinstance(w, dict)]
    return p + str(max([licznik if isinstance(licznik, int) else 0] + nums) + 1)


# ---------------------------------------------------------------- propozycje z kontroli

def _efekt(miernik, w):
    liczby = w.get("liczby") or {}
    if miernik == "kontakty":
        return "Nowe kontakty w 7 dniach po decyzji, więcej niż w 7 dniach przed."
    if miernik == "koszt_kontaktu":
        prog = liczby.get("prog")
        cel = ", cel %s" % W.zl(prog) if isinstance(prog, (int, float)) and not isinstance(prog, bool) else ""
        return "Niższy koszt kontaktu w 7 dniach po decyzji%s." % cel
    if miernik == "wydane":
        lim = liczby.get("limit_dzienny")
        if isinstance(lim, (int, float)) and not isinstance(lim, bool):
            return "Suma budżetów w limicie %s dziennie, bez spadku kontaktów." % W.zl(lim)
        return "Mniejsze wydatki bez spadku kontaktów."
    if miernik == "ogledziny":
        return "Więcej umówionych oględzin w 7 dniach po decyzji."
    if miernik == "klienci":
        return "Więcej klientów z zadatkiem w 7 dniach po decyzji."
    if miernik == "zasieg":
        return "Większy zasięg publikacji w 7 dniach po decyzji."
    return "Reguła „%s” bez czerwonego i żółtego światła przy kolejnej kontroli." % _male(w.get("nazwa") or w.get("id"))


def _wlaczona_od(dane, nazwa, teraz):
    """Ostatnie włączenie kampanii (zdarzenie stanu na wl) nie później niż teraz, inaczej start."""
    kn = R.K(nazwa)
    najl = None
    for z in (dane or {}).get("zdarzenia") or []:
        if isinstance(z, dict) and z.get("pole") == "stan" and z.get("na") == "wl" and R.K(z.get("obiekt")) == kn:
            t = R.parse(z.get("kiedy"))
            if t is not None and t <= teraz and (najl is None or t > najl):
                najl = t
    if najl is None:
        k = _kampania(dane, nazwa)
        najl = R.parse(k.get("start")) if k else None
    return najl


def _ma_dzialanie(w, dane=None, teraz=None):
    if w.get("swiatlo") not in ("czerwone", "zolte"):
        return False
    krok = (w.get("nastepny_krok") or "").strip()
    if not krok:
        return False
    n = W.norm(krok)
    if n.startswith(("obserwuj", "bez zmian", "nic pilnego")):
        return False
    otw = (w.get("liczby") or {}).get("otwarte")
    if isinstance(otw, str) and re.fullmatch(r"d\d+", otw):
        return False                                    # krok odsyła do otwartej decyzji
    if w.get("id") == "suma_budzetow" and w.get("swiatlo") == "zolte":
        return False                                    # do 20% ponad limit: bez propozycji (runda 5)
    if w.get("id") == "wlaczona_bez_emisji" and dane is not None and teraz is not None:
        nazwa = _obiekt_wyniku(dane, w)
        od = _wlaczona_od(dane, nazwa, teraz) if nazwa else None
        if od is not None and teraz - od < DOBA_EMISJI:
            return False                                # przed 24 h od włączenia Meta jeszcze się uczy
    return True


def _teoria(w):
    zr = (w.get("zrodlo") or "").strip()
    return "%s: %s." % (zr.rstrip("."), w.get("nazwa") or w["id"]) if zr else ""


def _propozycja_z_grupy(dane, grupa, lista, teraz):
    """Jedna propozycja z wyników reguł tego samego działania; treść z reguły o najwyższym priorytecie."""
    w = lista[0]
    obiekt = _obiekt_wyniku(dane, w)
    miernik = MIERNIK_REGULY.get(w["id"], "inne")
    teoria = _teoria(w)
    if len(lista) > 1:
        teoria += " Też: %s." % ", ".join(_male(x.get("nazwa") or x["id"]) for x in lista[1:])
    rynek = " ".join([w.get("wniosek") or ""] + [_skroc(x.get("wniosek"), 140) for x in lista[1:]])
    p = {"kiedy": _t(teraz), "zrodlo_prop": "kontrola", "regula": w["id"], "reguly": [x["id"] for x in lista],
         "obiekt": obiekt, "klucz": REJ.klucz_propozycji(grupa, obiekt), "co": _skroc(w.get("nastepny_krok")),
         "dlaczego_teoria": _skroc(teoria), "dlaczego_rynek": _skroc(rynek),
         "oczekiwany_efekt": _skroc(_efekt(miernik, w)), "miernik": miernik, "stan": "czeka",
         "odpowiedz_kiedy": None, "decyzja": None, "powod_odrzucenia": None, "priorytet": None, "zgodnosc": [],
         "zrodlo": "kontrola %s, reguła %s" % (R.dz(teraz), w["id"]), "uwagi": None, "ocena_po": None}
    prog = R.parse((w.get("liczby") or {}).get("prog_oceny_dnia"))
    if prog is not None and prog > teraz:
        p["uwagi"] = "Prognoza progu oceny: %s." % R.dzien(prog)
        p["ocena_po"] = prog.strftime("%Y-%m-%d")
    wpis, blad = REJ.waliduj("propozycje", p)
    return None if blad else wpis


def _grupa(klucz):
    g = (klucz or "").split("|")[0]
    return g if g in GRUPY else None


def _ten_sam(a, b):
    """Ta sama propozycja: ten sam klucz albo ta sama grupa działań (obiekt grupy może się zmienić)."""
    return a == b or (_grupa(a) is not None and _grupa(a) == _grupa(b))


def _zablokowany(dane, klucz, teraz):
    """Klucz z propozycją przyjętą (decyzja przed oceną albo odpowiedź w 7 dniach) albo odrzuconą w 7 dniach."""
    for p in (dane or {}).get("propozycje") or []:
        if not isinstance(p, dict) or not _ten_sam(p.get("klucz"), klucz) or \
                p.get("stan") not in ("przyjeta", "odrzucona"):
            continue
        odp = R.parse(p.get("odpowiedz_kiedy"))
        if odp is not None and teraz - odp < R.TYDZIEN:
            return True
        if p.get("stan") == "przyjeta" and p.get("decyzja"):
            for d in (dane or {}).get("decyzje") or []:
                if isinstance(d, dict) and d.get("id") == p["decyzja"] and not d.get("wynik"):
                    sp = R.parse(d.get("sprawdzic_po"))
                    if sp is not None and sp > teraz:
                        return True
    return False


def _wygas(p, teraz, powod, wygasle):
    p["stan"] = "wygasla"
    p["odpowiedz_kiedy"] = _t(teraz)
    p["uwagi"] = _skroc(("%s " % p["uwagi"] if p.get("uwagi") else "") + "Wygasła %s: %s." % (R.dz(teraz), powod))
    wygasle.append(p.get("id"))


def _wygas_stare(dane, teraz, wygasle):
    """Propozycje czeka/kolejka starsze niż 7 dni (od „kiedy” powstania) → wygasla, „bez decyzji”."""
    for p in (dane or {}).get("propozycje") or []:
        if isinstance(p, dict) and p.get("stan") in AKTYWNE:
            t = R.parse(p.get("kiedy"))
            if t is not None and teraz - t >= datetime.timedelta(days=DNI_WAZNOSCI):
                _wygas(p, teraz, "bez decyzji przez %d dni" % DNI_WAZNOSCI, wygasle)


def _otwarta_decyzja_kanalu(dane, teraz):
    """Otwarta decyzja (bez wyniku, kiedy <= teraz < sprawdzic_po) o włączeniu albo wyłączeniu kampanii
    kontaktowej: wtedy grupa „kanal” (brak kontaktów, wyłączony kanał) nie daje propozycji."""
    for d in (dane or {}).get("decyzje") or []:
        if not isinstance(d, dict) or d.get("wynik"):
            continue
        t, sp = R.parse(d.get("kiedy")), R.parse(d.get("sprawdzic_po"))
        if t is None or sp is None or t > teraz or sp <= teraz:
            continue
        n = W.norm(d.get("co"))
        if n.startswith("nie robic"):
            continue
        stan_k = {R.K(nazwa): (nazwa, s) for nazwa, s in _stan_przed({"dane": dane, "teraz": t}, t).items()}
        if any((dz["wlacz"] or dz["wylacz"]) and R.kontaktowa(dz["k"]) for dz in _dzialania(dane, d, n, stan_k)):
            return d
    return None


def kandydaci_z_kontroli(dane, wynik_kontroli, teraz):
    """Propozycje z wyniku kontroli przed porównaniem z rejestrem: reguły z działaniem, bez obiektów z otwartą
    decyzją, połączone w grupy działań (GRUPY). [propozycja bez id]."""
    wyniki = [w for w in (wynik_kontroli or {}).get("wyniki") or [] if isinstance(w, dict) and w.get("id")]
    grupy = {}
    kanal_w_toku = _otwarta_decyzja_kanalu(dane, teraz)
    zamkniecia = []
    for w in sorted(wyniki, key=lambda w: R.priorytet(w["id"])):
        if not _ma_dzialanie(w, dane, teraz):
            continue
        if w["id"] == "follow_up" and (w.get("liczby") or {}).get("do_zamkniecia"):
            zamkniecia.append(w)
            if (w.get("liczby") or {}).get("tylko_zamkniecie"):
                continue
        if kanal_w_toku and GRUPA_REGULY.get(w["id"]) == "kanal":
            continue                # decyzja o włączeniu albo wyłączeniu kampanii kontaktowej czeka na ocenę
        ob = _obiekt_wyniku(dane, w)
        if ob and otwarta_decyzja(dane, ob, teraz):
            continue
        grupy.setdefault(GRUPA_REGULY.get(w["id"], w["id"]), []).append(w)
    out = []
    for g, lista in grupy.items():
        p = _propozycja_z_grupy(dane, g, lista, teraz)
        if p is not None:
            out.append(p)
    for w in zamkniecia:
        p = _propozycja_zamkniecia(w, teraz)
        if p is not None:
            out.append(p)
    try:
        stan = R.stan_na(dane, teraz)
    except Exception:  # noqa: BLE001
        stan = {}
    for p in out:                            # runda 6: treść rozstrzygnięta przed porównaniem z czekającymi
        rozstrzygnij(p, dane, {"stan": stan}, teraz)
    return out


def _propozycja_zamkniecia(w, teraz):
    """Runda 6 C: leady po ostatniej próbie bez odpowiedzi (7 dni) → „Zamknąć jako stracone” (decyzja wewnętrzna,
    w trybie weta przyjmuje się sama)."""
    ids = [i for i in (w.get("liczby") or {}).get("do_zamkniecia") or [] if i]
    if not ids:
        return None
    lista = ", ".join(ids)
    p = {"kiedy": _t(teraz), "zrodlo_prop": "kontrola", "regula": "follow_up", "reguly": ["follow_up"],
         "obiekt": None, "klucz": REJ.klucz_propozycji("zamknij", "leady"),
         "co": _skroc("Zamknąć jako %s (brak odpowiedzi po ostatniej próbie): %s." % (
             "stracony" if len(ids) == 1 else "stracone", lista)),
         "dlaczego_teoria": _skroc(_teoria(w)),
         "dlaczego_rynek": "Ostatnia wiadomość studia ponad %d dni temu, bez odpowiedzi; kolejne próby wyczerpane."
                           % R.DNI_DO_ZAMKNIECIA,
         "oczekiwany_efekt": "Lista leadów pokazuje tylko rozmowy w toku.", "miernik": "inne", "stan": "czeka",
         "odpowiedz_kiedy": None, "decyzja": None, "powod_odrzucenia": None, "priorytet": None, "zgodnosc": [],
         "zrodlo": "kontrola %s, reguła follow_up" % R.dz(teraz), "uwagi": None, "ocena_po": None,
         "dzialanie": {"typ": "zamknij_lead", "obiekt": lista, "z": None, "na": "stracony",
                       "tresc": "brak odpowiedzi"}}
    wpis, blad = REJ.waliduj("propozycje", p)
    return None if blad else wpis


POLA_AKTUALIZACJI = ("co", "dlaczego_rynek", "dlaczego_teoria", "reguly", "regula", "obiekt", "klucz", "miernik",
                     "oczekiwany_efekt", "ocena_po", "dzialanie")


def propozycje_z_kontroli(dane, wynik_kontroli, teraz=None):
    """(nowe, zmienione, wygasle): nowe propozycje (bez id, niedopisane), id propozycji zaktualizowanych i id
    wygasłych. Propozycje czeka/kolejka w dane["propozycje"] są zmieniane w miejscu (zapis robi wołający).
    Wygasa propozycja: starsza niż 7 dni, której żadna reguła nie daje już działania (zielona, bez wyniku, krok
    „obserwuj” albo odesłanie do otwartej decyzji) albo której obiekt ma otwartą decyzję."""
    teraz = _chwila(teraz if teraz is not None else (wynik_kontroli or {}).get("teraz"))
    dane.setdefault("propozycje", [])
    wyniki = [w for w in (wynik_kontroli or {}).get("wyniki") or [] if isinstance(w, dict) and w.get("id")]
    po_id = {w["id"]: w for w in wyniki}
    znane = {r.id for r in R.REGULY}
    kandydaci = kandydaci_z_kontroli(dane, wynik_kontroli, teraz)
    dzialajace = {r for p in kandydaci for r in p.get("reguly") or []}
    nowe, zmienione, wygasle = [], [], []
    _wygas_stare(dane, teraz, wygasle)
    wygasle_klucze = set()
    for p in dane["propozycje"]:
        if not isinstance(p, dict) or p.get("stan") not in AKTYWNE:
            continue
        reg = [r for r in (p.get("reguly") or [p.get("regula")]) if r in znane]
        powod = None
        dk = _otwarta_decyzja_kanalu(dane, teraz) if set(reg) & set(GRUPY["kanal"]) else None
        if dk is not None:
            powod = "otwarta decyzja %s o kanale (ocena %s)" % (dk.get("id") or "", W.dzien_pl(dk.get("sprawdzic_po")))
        elif reg and not set(reg) & dzialajace:
            zielone = all(po_id.get(r, {}).get("swiatlo") in ("zielone", None) for r in reg)
            powod = ("reguła %s zielona" if zielone else "reguła %s bez działania") % ", ".join(reg)
        elif p.get("obiekt"):
            d = otwarta_decyzja(dane, p["obiekt"], teraz, propozycja=p.get("id"))
            if d is not None:
                powod = "otwarta decyzja %s (ocena %s)" % (d.get("id") or "", W.dzien_pl(d.get("sprawdzic_po")))
        if powod:
            _wygas(p, teraz, powod, wygasle)
            wygasle_klucze.add(p.get("klucz"))
            continue
        k = next((x for x in kandydaci if _ten_sam(x["klucz"], p.get("klucz"))), None)
        if k is None:
            continue
        kandydaci.remove(k)
        if p.get("zrodlo_prop") != "kontrola":
            continue
        zm = False
        for pole in POLA_AKTUALIZACJI:
            if k.get(pole) != p.get(pole):
                p[pole] = k.get(pole)
                zm = True
        if zm:
            zmienione.append(p.get("id"))
    for p in kandydaci:
        if p["klucz"] in wygasle_klucze:
            continue          # propozycja z tym kluczem właśnie wygasła: nie wraca w tej samej kontroli
        if not _zablokowany(dane, p["klucz"], teraz):
            nowe.append(p)
    return nowe, zmienione, wygasle


def _intencje(dane, p, stan_k):
    """Kierunki działań propozycji: {(klucz kampanii, "+"|"-")} oraz {("zostaw", klucz kampanii)}."""
    n = W.norm(p.get("co"))
    out = set()
    for dz in _dzialania(dane, {"co": p.get("co"), "obiekt": p.get("obiekt")}, n, stan_k):
        kn = R.K(dz["k"]["nazwa"])
        if dz["wylacz"]:
            out.add((kn, "-"))
        elif dz["wlacz"]:
            out.add((kn, "+"))
        if dz["proc"]:
            out.add((kn, "+" if dz["proc"] > 0 else "-"))
    for z in _zdania(n):
        if re.search(r"\bzostaw", z):
            for k in _kampanie_w_tekscie(dane, z)[:1]:
                out.add(("zostaw", R.K(k["nazwa"])))
    return out


def _akcje(intencje, stan_k):
    """Działania z intencji: {(kampania, "+"|"-")}; „zostaw X”, gdy X jest wyłączona, znaczy „włącz X”."""
    out = {(kn, z) for kn, z in intencje if kn != "zostaw"}
    for kn, x in intencje:
        if kn == "zostaw" and (stan_k.get(x) or (None, {}))[1].get("stan") == "wyl":
            out.add((x, "+"))
    return out


def _sprzeczne(dane, a, b):
    """Opis sprzeczności dwóch zbiorów intencji albo None: włącz/wyłącz albo zwiększ/zmniejsz ten sam obiekt,
    „zostaw jedną kampanię X” przy „włącz Y” (Y kampania kontaktowa) albo przy „wyłącz X”."""
    for x, y in ((a, b), (b, a)):
        for kn, znak in x:
            if kn != "zostaw" and (kn, "-" if znak == "+" else "+") in y:
                return "przeciwne działania na tym samym obiekcie"
        for typ, zostaw in x:
            if typ != "zostaw":
                continue
            for kn, znak in y:
                if kn == "zostaw":
                    if znak != zostaw:
                        return "inna kampania do zostawienia"
                    continue
                k = _kampania(dane, kn) or next((k for k in _kampanie(dane) if R.K(k["nazwa"]) == kn), None)
                if znak == "+" and kn != zostaw and k is not None and R.kontaktowa(k):
                    return "zostawić jedną kampanię kontaktową, a włączyć inną"
                if znak == "-" and kn == zostaw:
                    return "zostawić kampanię, którą druga propozycja wyłącza"
    return None


def _klucz_kolejnosci(p):
    """Kolejność propozycji: najpierw z kontroli według wpływu (reguly.PRIORYTET), potem rynek, potem viral,
    potem ręczne; w tej samej randze starsza pierwsza."""
    ranga = {"kontrola": 0, "orkiestrator": 1, "konkurencja": 2, "viral": 3, "reczna": 4}.get(p.get("zrodlo_prop"), 5)
    reg = [r for r in (p.get("reguly") or [p.get("regula")]) if r]
    return (ranga, min([R.priorytet(r) for r in reg] or [len(R.PRIORYTET)]), p.get("kiedy") or "")


def scal_propozycje(dane, nowe_z_kontroli, nowe_z_rynku, profil=None, kurs=None, teraz=None):
    """Łączy nowe propozycje z kontroli i z rynku (konkurencja, virale) z propozycjami czekającymi w rejestrze.
    (nowe, zmienione, wygasle): nowe bez id (do dopisania przez wołającego), id zmienionych i wygasłych (zmienione
    w dane w miejscu). Kroki: propozycje starsze niż 7 dni wygasają; powtórki z rynku (ten sam klucz) aktualizują
    czekającą; każda nowa przechodzi przez zgodnosc (złamanie zasady właściciela = nie powstaje, inne ostrzeżenia
    w polu zgodnosc); sprzeczność z propozycją o wyższym priorytecie = nie powstaje (czekająca: wygasa);
    priorytet 1..n, pierwsze LIMIT_CZEKA w stanie czeka, reszta kolejka."""
    t = _chwila(teraz)
    dane.setdefault("propozycje", [])
    ctx = _ctx(dane, profil, kurs, t)
    zmienione, wygasle = [], []
    _wygas_stare(dane, t, wygasle)
    aktywne = [p for p in dane["propozycje"] if isinstance(p, dict) and p.get("stan") in AKTYWNE]
    kandydaci = []
    for surowa in list(nowe_z_kontroli or []) + list(nowe_z_rynku or []):
        if not isinstance(surowa, dict):
            continue
        p, blad = REJ.waliduj("propozycje", dict(surowa, stan="czeka", priorytet=None))
        if blad:
            continue
        p.pop("id", None)
        stara = next((x for x in aktywne if x.get("klucz") == p["klucz"]), None)
        if stara is not None:
            if stara.get("zrodlo_prop") == p["zrodlo_prop"] and (stara.get("co"), stara.get("dlaczego_rynek")) != \
                    (p["co"], p["dlaczego_rynek"]):
                stara["co"], stara["dlaczego_rynek"] = p["co"], p["dlaczego_rynek"]
                zmienione.append(stara.get("id"))
            continue
        if _zablokowany(dane, p["klucz"], t) or any(x["klucz"] == p["klucz"] for x in kandydaci):
            continue
        zg = zgodnosc({"kiedy": p["kiedy"], "co": p["co"], "obiekt": p.get("obiekt")}, ctx)
        if any(ZR_WLASCICIEL in (z.get("zrodlo") or "") for z in zg):
            continue                                    # łamie zasadę właściciela: propozycja nie powstaje
        p["zgodnosc"] = zg
        kandydaci.append(p)
    stan_k = {R.K(nazwa): (nazwa, s) for nazwa, s in (ctx.get("stan") or {}).items()}
    for p in aktywne + kandydaci:            # runda 6: rozstrzygnięcie propozycji bez pola dzialanie (rynek, starsze)
        if isinstance(p.get("dzialanie"), dict):
            continue
        przed = (p.get("co"), p.get("obiekt"), json.dumps(p.get("dzialanie"), sort_keys=True))
        rozstrzygnij(p, dane, ctx, t)
        if p.get("id") and przed != (p.get("co"), p.get("obiekt"), json.dumps(p.get("dzialanie"), sort_keys=True)):
            zmienione.append(p.get("id"))
    zostaja = []
    for p in sorted(aktywne + kandydaci, key=_klucz_kolejnosci):
        intencje = _intencje(dane, p, stan_k)
        akcje = _akcje(intencje, stan_k)
        wspolna = next((q for q, iq in zostaja if akcje and _akcje(iq, stan_k) == akcje), None)
        if wspolna is not None:
            # to samo działanie (np. „włącz Wiadomości” z kanału i „zostaw wyłączone Wiadomości” z rozproszenia):
            # jedna propozycja, reguły drugiej dopisane do pierwszej
            dodane = [r for r in p.get("reguly") or [] if r not in (wspolna.get("reguly") or [])]
            if dodane and wspolna.get("zrodlo_prop") == "kontrola":
                wspolna["reguly"] = list(wspolna.get("reguly") or []) + dodane
                if wspolna.get("id"):
                    zmienione.append(wspolna.get("id"))
            if p.get("id"):
                _wygas(p, t, "połączona z %s (to samo działanie)" % (wspolna.get("id") or "nową propozycją"), wygasle)
            continue
        kolizja = next((q for q, iq in zostaja if _sprzeczne(dane, intencje, iq)), None)
        if kolizja is not None:
            if p.get("id"):
                _wygas(p, t, "sprzeczna z %s (%s)" % (kolizja.get("id") or "nową propozycją", _sprzeczne(
                    dane, intencje, _intencje(dane, kolizja, stan_k))), wygasle)
            continue
        zostaja.append((p, intencje))
    weto = _autonomia(kurs) == "weto"
    miejsca = 0
    for i, (p, _) in enumerate(zostaja):
        if weto and wewnetrzna(p):
            stan = "czeka_weto"
            p["weto_do"] = p.get("weto_do") or _t(termin_weta(t))
        else:
            stan = "czeka" if miejsca < LIMIT_CZEKA else "kolejka"
            miejsca += 1
            p.pop("weto_do", None)
        if p.get("id") and (p.get("stan"), p.get("priorytet")) != (stan, i + 1):
            zmienione.append(p.get("id"))
        p["stan"], p["priorytet"] = stan, i + 1
    nowe = [p for p, _ in zostaja if not p.get("id")]
    zmienione = [i for i in dict.fromkeys(zmienione) if i not in wygasle]
    return nowe, zmienione, wygasle


def propozycje(dane, wynik_kontroli, nowe_z_rynku=None, profil=None, kurs=None, teraz=None):
    """propozycje_z_kontroli + scal_propozycje w jednym kroku: (nowe, zmienione, wygasle)."""
    t = _chwila(teraz if teraz is not None else (wynik_kontroli or {}).get("teraz"))
    nk, zm, wyg = propozycje_z_kontroli(dane, wynik_kontroli, t)
    nowe, zm2, wyg2 = scal_propozycje(dane, nk, nowe_z_rynku, profil, kurs, t)
    wygasle = list(dict.fromkeys(wyg + wyg2))
    return nowe, [i for i in dict.fromkeys(zm + zm2) if i not in wygasle], wygasle


# ---------------------------------------------------------------- przyjęcie i odrzucenie

def _znajdz(dane, id_):
    for p in (dane or {}).get("propozycje") or []:
        if isinstance(p, dict) and p.get("id") == id_:
            return p
    raise Blad("Nie ma propozycji %s." % id_, 404)


def _sprawdz_czeka(p):
    if p.get("stan") not in AKTYWNE:
        stany = {"przyjeta": "przyjęta", "odrzucona": "odrzucona", "wygasla": "wygasła"}
        raise Blad("Propozycja %s jest już %s." % (p.get("id"), stany.get(p.get("stan"), p.get("stan"))), 409)


def _ctx(dane, profil, kurs, teraz):
    return KON.kontekst(dane, profil or {}, kurs or {}, teraz)


def przyjmij(dane, id, teraz=None, zmiana_co=None, sprawdzic_po=None, profil=None, kurs=None):
    """(decyzja, propozycja): decyzja właściciela z propozycji (co z propozycji albo zmiana_co), sprawdzic_po
    podane, inaczej prognoza progu oceny z reguły (ocena_po), inaczej kiedy + 7 dni; zgodność policzona z profilem
    i kursem (gdy podane). Nic nie zmienia w dane. Błąd: wyjątek Blad (kod 404, 409, 400)."""
    t = _chwila(teraz)
    p = _znajdz(dane, id)
    _sprawdz_czeka(p)
    co = (zmiana_co or "").strip() or p.get("co")
    if sprawdzic_po:
        sp = R.parse(sprawdzic_po)
        if sp is None:
            raise Blad("Sprawdzić po: czas w formacie RRRR-MM-DD albo RRRR-MM-DDTGG:MM.")
        if sp.date() < t.date():
            raise Blad("Sprawdzić po: nie wcześniej niż dziś.")
        sp_txt = W.kiedy_tekst(sp, W.sam_dzien(sprawdzic_po))
    else:
        prog = R.parse(p.get("ocena_po"))
        sp_txt = W.kiedy_tekst(prog, True) if prog is not None and prog > t else _t(t + R.TYDZIEN)
    dlaczego = p.get("dlaczego_rynek") or ""
    if p.get("dlaczego_teoria"):
        dlaczego = "%s Wiedza: %s" % (dlaczego, p["dlaczego_teoria"]) if dlaczego else p["dlaczego_teoria"]
    d = {"id": _nastepne_id(dane, "decyzje"), "kiedy": _t(t), "kto": "właściciel", "co": _skroc(co),
         "dlaczego": _skroc(dlaczego) or None, "oczekiwany_efekt": p.get("oczekiwany_efekt"), "sprawdzic_po": sp_txt,
         "wynik": None, "propozycja": p.get("id"), "obiekt": p.get("obiekt"), "miernik": p.get("miernik"),
         "zrodlo": "propozycja %s (%s%s)" % (p.get("id"), p.get("zrodlo_prop") or "reczna",
                                             ", reguła %s" % p["regula"] if p.get("regula") else ""),
         "uwagi": "Zmienione przy przyjęciu: %s" % _skroc(p.get("co"), 400) if zmiana_co and co != p.get("co") else None,
         "wykonanie": {"stan": "czeka", "kiedy": None, "zrodlo": "rejestr"}}
    if isinstance(p.get("dzialanie"), dict):
        d["dzialanie"] = dict(p["dzialanie"], tresc=p["dzialanie"].get("tresc")) if co == p.get("co") else \
            dict(p["dzialanie"], typ="inne", tresc=_skroc(co, 200))
    if wewnetrzna(p) and co == p.get("co"):
        d["wykonanie"] = {"stan": "wykonana", "kiedy": _t(t), "zrodlo": "silnik"}   # wykonuje zapis_odpowiedzi
    d["zgodnosc"] = zgodnosc(d, _ctx(dane, profil, kurs, t))
    wpis, blad = REJ.waliduj("decyzje", d)
    if blad:
        raise Blad(blad)
    wpis["id"] = d["id"]
    nowa = dict(p, stan="przyjeta", odpowiedz_kiedy=_t(t), decyzja=d["id"])
    return REJ._z_id_na_poczatku(wpis), nowa


def odrzuc(dane, id, teraz, powod):
    """(decyzja, propozycja): odrzucenie to też decyzja („Nie robić: …”, dlaczego = powód właściciela),
    bez sprawdzic_po. Nic nie zmienia w dane. Błąd: wyjątek Blad."""
    t = _chwila(teraz)
    p = _znajdz(dane, id)
    _sprawdz_czeka(p)
    powod = _skroc(powod)
    if not powod:
        raise Blad("Podaj powód odrzucenia.")
    zg = []
    teoria = p.get("dlaczego_teoria") or ""
    if p.get("zrodlo_prop") != "reczna" and "wiedza/" in teoria:
        zr, _, zasada = teoria.rpartition(": ")
        zg.append({"zasada": _skroc(zasada or teoria), "zrodlo": _skroc(zr or teoria),
                   "uwaga": _skroc("Odrzucona propozycja wynikała z tej zasady; decyzja właściciela od niej odchodzi. "
                                   "Powód: %s" % powod)})
    d = {"id": _nastepne_id(dane, "decyzje"), "kiedy": _t(t), "kto": "właściciel",
         "co": _skroc("Nie robić: %s" % p.get("co")), "dlaczego": powod, "oczekiwany_efekt": None,
         "sprawdzic_po": None, "wynik": None, "propozycja": p.get("id"), "obiekt": p.get("obiekt"),
         "miernik": p.get("miernik"), "zgodnosc": zg,
         "zrodlo": "propozycja %s odrzucona (%s)" % (p.get("id"), p.get("zrodlo_prop") or "reczna"), "uwagi": None}
    wpis, blad = REJ.waliduj("decyzje", d)
    if blad:
        raise Blad(blad)
    wpis["id"] = d["id"]
    nowa = dict(p, stan="odrzucona", odpowiedz_kiedy=_t(t), decyzja=d["id"], powod_odrzucenia=powod)
    return REJ._z_id_na_poczatku(wpis), nowa


# ---------------------------------------------------------------- runda 6: rozstrzygnięcie, weto, wykonanie

def _autonomia(kurs):
    t = (kurs or {}).get("autonomia") if isinstance(kurs, dict) else None
    return t if t in ("weto", "zgoda") else "weto"


def termin_weta(teraz):
    """Do kiedy właściciel może zawetować: dziś 20:00, a po 18:00 jutro 12:00."""
    if teraz.hour >= 18:
        return (teraz + DZIEN).replace(hour=12, minute=0, second=0, microsecond=0)
    return teraz.replace(hour=20, minute=0, second=0, microsecond=0)


def wewnetrzna(p):
    """Decyzja wewnętrzna (plan, kolejność, oceny, zamknięcie leada po regule): nie zmienia reklam i nie idzie do
    klientów, więc w trybie weta przyjmuje się sama. Wszystko inne zawsze Tak/Nie."""
    dz = (p or {}).get("dzialanie")
    return isinstance(dz, dict) and dz.get("typ") in WEWNETRZNE


def _kwota(x):
    x = round(float(x), 2)
    return ("%d" % x if x == int(x) else ("%.2f" % x).replace(".", ","))


def _wyniki_kampanii(dane, nazwa, teraz):
    """(wydane, kontakty) kampanii z ostatnich 14 dni: migawki bez narastających, kontakty = większa z liczb:
    rozmowy i zgłoszenia z migawek albo leady z tej kampanii."""
    od = teraz - datetime.timedelta(days=DNI_KOSZTU)
    kn = R.K(nazwa)
    wyd = kont = 0.0
    for m in (dane or {}).get("wskazniki") or []:
        if not isinstance(m, dict) or m.get("narastajaco") or m.get("poziom") != "kampania" \
                or R.K(m.get("obiekt") or "") != kn:
            continue
        a = R.parse(m.get("od"))
        if a is None or a < od or a > teraz:
            continue
        wyd += W.liczba(m.get("wydane")) or 0.0
        kont += (W.liczba(m.get("rozmowy")) or 0.0) + (W.liczba(m.get("zgloszenia")) or 0.0)
    leady = sum(1 for l in (dane or {}).get("leady") or [] if isinstance(l, dict) and l.get("kampania")
                and R.K(l["kampania"]) == kn and od <= (R.parse(l.get("pierwszy_kontakt")) or datetime.datetime.min) <= teraz)
    return wyd, max(kont, leady)


def wybierz_do_wylaczenia(dane, ctx, teraz):
    """Suma budżetów ponad limit: (nazwa, budżet, suma) kampanii do wyłączenia albo None. Najpierw kampania bez
    kontaktów i z największym wydatkiem w 14 dniach, potem większy budżet. Nigdy kampania kontaktowa ani dająca
    kontakty; nigdy kampania z otwartą decyzją właściciela (np. decyzja z 15.12: bez niego nie ruszać)."""
    stan = (ctx or {}).get("stan") or {}
    wl = [(n, W.liczba(s.get("budzet_dzienny")) or 0.0) for n, s in stan.items()
          if isinstance(s, dict) and s.get("stan") == "wl"]
    suma = sum(b for _, b in wl)
    kand = []
    for n, b in wl:
        k = _kampania(dane, n)
        if k is None or b <= 0 or R.kontaktowa(k) or otwarta_decyzja(dane, n, teraz):
            continue
        wyd, kont = _wyniki_kampanii(dane, n, teraz)
        if kont > 0:
            continue
        kand.append((-wyd, -b, n, b))
    if not kand:
        return None
    _, _, n, b = sorted(kand)[0]
    return n, b, suma


def rozstrzygnij(p, dane, ctx, teraz):
    """Runda 6: propozycja jako jedna konkretna decyzja Tak/Nie. Ustawia p["dzialanie"] {typ, obiekt, z, na, tresc};
    suma budżetów ponad limit dostaje wybraną kampanię („Wyłączyć X (15 zł dziennie)? Suma spadnie z 66 do 51 zł.”).
    Bez rozstrzygnięcia treść zostaje, typ „inne”."""
    if isinstance(p.get("dzialanie"), dict) and p["dzialanie"].get("typ") in WEWNETRZNE:
        return p
    reg = [r for r in (p.get("reguly") or [p.get("regula")]) if r]
    if p.get("zrodlo_prop") == "kontrola" and reg and reg[0] == "suma_budzetow":
        wyb = wybierz_do_wylaczenia(dane, ctx, teraz)
        if wyb is not None:
            n, b, suma = wyb
            p["co"] = _skroc("Wyłączyć %s (%s zł dziennie)? Suma spadnie z %s do %s zł." % (
                n, _kwota(b), _kwota(suma), _kwota(suma - b)))
            p["obiekt"] = n
            p["dzialanie"] = {"typ": "wylacz", "obiekt": n, "z": b, "na": 0,
                              "tresc": "suma budżetów z %s na %s zł dziennie" % (_kwota(suma), _kwota(suma - b))}
            return p
    if reg and reg[0] == "follow_up":
        ids = _LEAD.findall(p.get("co") or "")
        p["dzialanie"] = {"typ": "wiadomosc", "obiekt": ", ".join(dict.fromkeys(ids)) or None, "z": None, "na": None,
                          "tresc": _skroc(p.get("co"), 200)}
        return p
    stan_k = {R.K(nazwa): (nazwa, s) for nazwa, s in (ctx.get("stan") or {}).items()}
    try:
        dz = _dzialania(dane, {"co": p.get("co"), "obiekt": p.get("obiekt")}, W.norm(p.get("co")), stan_k)
    except Exception:  # noqa: BLE001  (bez rozstrzygnięcia: typ inne)
        dz = []
    if len(dz) == 1:
        x = dz[0]
        typ = "wylacz" if x["wylacz"] else "wlacz" if x["wlacz"] else "budzet" if x["b"] is not None else "inne"
        p["dzialanie"] = {"typ": typ, "obiekt": x["k"]["nazwa"], "z": x["a"],
                          "na": 0 if typ == "wylacz" else x["b"], "tresc": None}
    else:
        p["dzialanie"] = {"typ": "inne", "obiekt": p.get("obiekt"), "z": None, "na": None, "tresc": None}
    return p


def _wykonaj_wewnetrzna(dane, p, teraz, symulacja=False):
    """Decyzja wewnętrzna wykonana przez silnik w rejestrze: zamknięcie leadów (etap stracony, powód „brak
    odpowiedzi”). Zmienia dane w miejscu (symulacja=True: tylko sprawdza). Lista zamkniętych id."""
    dz = p.get("dzialanie") or {}
    if dz.get("typ") != "zamknij_lead":
        return []
    ids = set(_LEAD.findall(dz.get("obiekt") or ""))
    out = []
    for l in (dane or {}).get("leady") or []:
        if isinstance(l, dict) and l.get("id") in ids and l.get("etap") not in ("klient", "stracony"):
            out.append(l["id"])
            if not symulacja:
                l["etap"] = "stracony"
                l["powod_utraty"] = "brak odpowiedzi (zamknięte po regule follow_up, propozycja %s)" % (p.get("id") or "")
                l["etapy"] = list(l.get("etapy") or []) + [{"etap": "stracony", "kiedy": _t(teraz)}]
                l["kolej"] = None
    return out


def rozstrzygnij_weto(dane, teraz):
    """Propozycje „czeka_weto” po weto_do bez weta → decyzja silnika (kto: silnik, przyjeta_auto: true). Decyzje
    wewnętrzne silnik wykonuje sam w rejestrze (wykonanie: wykonana, źródło silnik). Zmienia dane w miejscu;
    zwraca nowe decyzje."""
    t = _chwila(teraz)
    nowe = []
    for p in (dane or {}).get("propozycje") or []:
        if not isinstance(p, dict) or p.get("stan") != "czeka_weto":
            continue
        wd = R.parse(p.get("weto_do"))
        if wd is None or wd > t:
            continue
        wew = wewnetrzna(p)
        d = {"id": _nastepne_id(dane, "decyzje"), "kiedy": _t(t), "kto": "silnik", "co": _skroc(p.get("co")),
             "dlaczego": _skroc(p.get("dlaczego_rynek") or p.get("dlaczego_teoria") or "") or None,
             "oczekiwany_efekt": p.get("oczekiwany_efekt"), "sprawdzic_po": None, "wynik": None,
             "propozycja": p.get("id"), "obiekt": p.get("obiekt"), "miernik": p.get("miernik"),
             "zrodlo": "propozycja %s bez weta do %s" % (p.get("id"), W.dzien_pl(p.get("weto_do"))),
             "uwagi": None, "zgodnosc": [], "przyjeta_auto": True, "dzialanie": p.get("dzialanie"),
             "wykonanie": {"stan": "wykonana" if wew else "czeka", "kiedy": _t(t) if wew else None,
                           "zrodlo": "silnik" if wew else "rejestr"}}
        if wew:
            zam = _wykonaj_wewnetrzna(dane, p, t)
            if p["dzialanie"].get("typ") == "zamknij_lead":
                d["wynik"] = "Zamknięte: %s." % (", ".join(zam) or "nic (leady już zamknięte)")
        wpis, blad = REJ.waliduj("decyzje", d)
        if blad:
            continue
        wpis["id"] = d["id"]
        dane.setdefault("decyzje", []).append(wpis)
        p.update(stan="przyjeta", odpowiedz_kiedy=_t(t), decyzja=d["id"])
        nowe.append(wpis)
    return nowe


def wykonaj_kolejke(dane, teraz):
    """Zaślepka wykonawcy (runda 6): silnik tylko czyta Meta i Google i nic nie wysyła klientom, więc decyzje,
    które zmieniają reklamy albo idą do klientów, zostają w stanie wykonanie „czeka”. Nic nie zmienia; []."""
    return []


# ---------------------------------------------------------------- zgodność z wiedzą i zasadami właściciela

def _num(s):
    return W.liczba(s.replace(",", ".")) if isinstance(s, str) else None


def _stan_przed(ctx, t):
    try:
        return R.stan_na(ctx["dane"], t - datetime.timedelta(minutes=1))
    except Exception:  # noqa: BLE001
        return ctx.get("stan") or {}


def _kontakty_kampanii(ctx, k, od, do):
    """(leady z kampanii albo kodem jej reklam, kontakty z migawek kampanii) w [od, do)."""
    kn = R.K(k["nazwa"])
    kody = {R.K(r) for r in k.get("reklamy") or []}
    leady = 0
    for lead in (ctx["dane"].get("leady") or []):
        if not isinstance(lead, dict):
            continue
        t = R.parse(lead.get("pierwszy_kontakt"))
        if t is None or not od <= t < do:
            continue
        if R.K(lead.get("kampania")) == kn or (lead.get("kod") and R.K(lead["kod"]) in kody):
            leady += 1
    mig, _ = _suma_migawek(ctx if ctx.get("teraz") is not None else dict(ctx, teraz=do), "kontakty", od, do, kn)
    return leady, mig


def _wyjatki(profil):
    """(zakaz: tekst|None, wyjątki: [{"tekst","kody","leady","pary","do"}]) z profil.zasady_wlasciciela."""
    zakaz, out = None, []
    for linia in (profil or {}).get("zasady_wlasciciela") or []:
        if not isinstance(linia, str):
            continue
        for seg in linia.split(";"):
            n = W.norm(seg)
            trafienia = list(_PROMO.finditer(n))
            if not trafienia and "wyjat" not in n:
                continue
            wolne = [m for m in trafienia if not _PRZECZENIE.search(n[max(0, m.start() - 20):m.start()])]
            if trafienia and not wolne and "wyjat" not in n:
                zakaz = zakaz or linia.strip()
                continue
            slowa = re.findall(r"[a-z]+", n)
            pary = set()
            for i, s in enumerate(slowa):
                if _PROMO.fullmatch(s) or s.startswith(("rabat", "gratis", "darmow", "bezplatn", "promocj", "znizk")):
                    for nast in slowa[i + 1:i + 3]:
                        if nast not in _STOP and len(nast) >= 4:
                            pary.add((s[:5], nast[:5]))
                            break
            m = _DO_DATY.search(n)
            do = None
            if m:
                with contextlib.suppress(ValueError):
                    do = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            pokaz = [m.group(0) for m in _WARUNEK_ORYG.finditer(seg)]
            warunki = {(pokaz[i] if i < len(pokaz) else m.group(0), m.group(2)[:5])
                       for i, m in enumerate(_WARUNEK.finditer(n))}
            warunki = {(t, st) for t, st in warunki if st not in _STOP}
            out.append({"tekst": seg.strip(), "kody": set(_KOD.findall(seg)), "leady": set(_LEAD.findall(seg)),
                        "pary": pary, "do": do, "warunki": warunki, "tylko_leady": "nie rozszerz" in n})
    return zakaz, out


def _pasuje_wyjatek(tekst, n, w):
    """(pasuje, złamany warunek|None): decyzja trafia w wyjątek (kod, lead, para słów); warunek wyjątku („bez
    łączenia z pakietami”, „nie rozszerzać na innych”) złamany = wyjątek jej nie obejmuje."""
    slowa = re.findall(r"[a-z]+", n)
    pasuje = any(re.search(r"(?<!\w)%s(?!\w)" % re.escape(k), tekst) for k in w["kody"])
    if not pasuje and w["leady"] and set(_LEAD.findall(tekst)) & w["leady"]:
        pasuje = True
    if not pasuje:
        pary = {(a[:5], b[:5]) for a, b in zip(slowa, slowa[1:])}
        pary |= {(a[:5], c[:5]) for a, b, c in zip(slowa, slowa[1:], slowa[2:]) if b in _STOP}
        pasuje = bool(pary & w["pary"])
    if not pasuje:
        return False, None
    rdzenie = {s[:5] for s in re.findall(r"[a-z]+", _WARUNEK.sub(" ", n))}    # powtórzony warunek nie łamie go
    for tekst_w, rdzen in w["warunki"]:
        if rdzen in rdzenie:
            return True, tekst_w
    if w["tylko_leady"] and w["leady"] and set(_LEAD.findall(tekst)) - w["leady"]:
        return True, "tylko %s, nie rozszerzać na innych" % ", ".join(sorted(w["leady"]))
    return True, None


def _rabat(decyzja, ctx, t):
    tekst = decyzja.get("co") or ""
    n = W.norm(tekst)
    trafienia = []
    for m in _PROMO.finditer(n):
        if _PRZECZENIE.search(n[max(0, m.start() - 20):m.start()]):
            continue
        if m.group(0).startswith(("bezplatn", "darmow", "za darmo")) and _NISKIE_RYZYKO.match(n, m.end()):
            continue
        trafienia.append(m.group(0))
    if not trafienia:
        return None
    zakaz, wyjatki = _wyjatki(ctx.get("profil"))
    wygasle, zlamane = [], []
    for w in wyjatki:
        pasuje, warunek = _pasuje_wyjatek(tekst, n, w)
        if pasuje:
            if w["do"] is not None and t.date() > w["do"]:
                wygasle.append(w)
                continue
            if warunek:
                zlamane.append((w, warunek))
                continue
            return None
    uwaga = "W decyzji: %s." % ", ".join("„%s”" % x for x in dict.fromkeys(trafienia))
    if zlamane:
        uwaga += " Wyjątek z profilu ma warunek „%s”, a decyzja go łamie: %s" % (zlamane[0][1], zlamane[0][0]["tekst"])
    elif wygasle:
        uwaga += " Wyjątek z profilu był ważny do %s: %s" % (wygasle[0]["do"].strftime("%d.%m.%Y"),
                                                           wygasle[0]["tekst"])
    elif wyjatki:
        uwaga += " Nie pasuje do wyjątków właściciela: %s" % "; ".join(w["tekst"] for w in wyjatki)
    zasada = ("Zasada właściciela: %s" % zakaz) if zakaz else \
        "Bez rabatów i gratisów przy usłudze premium: uczą czekania i targowania."
    zrodlo = (ZR_WLASCICIEL + "; " + ZR_RABAT) if zakaz else ZR_RABAT
    return {"zasada": _skroc(zasada), "zrodlo": zrodlo, "uwaga": _skroc(uwaga)}


def _zdania(n):
    """Części decyzji (średnik, kropka kończąca zdanie, „ i ”, „ oraz ”): działanie przypisane do kampanii
    z tej samej części („Formularz z 12 na 42 zł i wyłączenie promowania elastomeru”)."""
    return [z.strip() for z in re.split(r";|\.(?!\d)| i | oraz ", n) if z.strip()]


def _wolne(wzor, tekst):
    """Trafienia wzoru bez przeczenia tuż przed („nie wyłączaj” to nie wyłączenie)."""
    return [m for m in wzor.finditer(tekst) if not re.search(r"\b(nie|bez)\s+$", tekst[max(0, m.start() - 6):m.start()])]


def _przekazy(dane):
    """{słowo przekazu: kampania} dla przekazów jednej kampanii (np. „elastomer”), słowo co najmniej 5 liter."""
    licz = {}
    for k in _kampanie(dane):
        for slowo in re.findall(r"[a-z]{5,}", W.norm(k.get("przekaz"))):
            licz.setdefault(slowo, []).append(k)
    return {s: ks[0] for s, ks in licz.items() if len(ks) == 1}


def _kampanie_w_tekscie(dane, tekst):
    """Kampanie z nazwy (klucz nazwy) albo z jednoznacznego słowa przekazu („promowanie elastomeru”)."""
    out = list(wspomniane_kampanie(dane, tekst))
    n = W.norm(tekst)
    for slowo, k in _przekazy(dane).items():
        if re.search(r"\b" + slowo, n) and k not in out:
            out.append(k)
    return out


def _w_zdaniu(k, z, przekazy):
    kn = R.K(k["nazwa"])
    if kn and kn in _kl(z):
        return True
    return any(kk is k and re.search(r"\b" + slowo, z) for slowo, kk in przekazy.items())


def _dzialania(dane, decyzja, n, stan_k):
    """[{"k": kampania, "wylacz", "wlacz", "a": budżet przed|None, "b": budżet po|None, "proc": zmiana %|None}]
    dla kampanii decyzji (pole obiekt albo nazwy i słowa przekazu w treści). Przy polu obiekt i braku nazwy w treści
    cała treść dotyczy obiektu. Przeczenie („nie wyłączaj”) nie jest działaniem."""
    if decyzja.get("obiekt"):
        k = _kampania(dane, decyzja["obiekt"])
        kampanie = [k] if k else []
    else:
        kampanie = _kampanie_w_tekscie(dane, decyzja.get("co"))
    przekazy = _przekazy(dane)
    zdania = _zdania(n)
    out = []
    for k in kampanie:
        kn = R.K(k["nazwa"])
        moje = [z for z in zdania if _w_zdaniu(k, z, przekazy)]
        if not moje and decyzja.get("obiekt"):
            moje = [n]
        if not moje:
            continue
        tekst = " ".join(moje)
        wylacz = bool(_wolne(_WYLACZ, tekst))
        a = b = proc = None
        przed = W.liczba((stan_k.get(kn) or (None, {}))[1].get("budzet_dzienny"))
        m = _Z_NA.search(tekst)
        if m:
            a, b = _num(m.group(1)), _num(m.group(2))
        else:
            m = _NA_DZIEN.search(tekst)
            mp = _PROCENT.search(tekst)
            if m:
                b = _num(m.group(1))
                a = przed
            elif mp and (_W_GORE.search(tekst) or _W_DOL.search(tekst)):
                proc = _num(mp.group(1)) * (-1 if _W_DOL.search(tekst) and not _W_GORE.search(tekst) else 1)
                a = przed
                b = round(a * (1 + proc / 100.0), 2) if a else None
        if a and b is not None and proc is None:
            proc = (b - a) / a * 100
        out.append({"k": k, "wylacz": wylacz, "wlacz": bool(_wolne(_WLACZ, tekst)) and not wylacz, "a": a, "b": b,
                    "proc": proc})
    return out


def zgodnosc(decyzja, ctx):
    """Lista ostrzeżeń [{"zasada","zrodlo","uwaga"}]: zmiana budżetu > 20%, suma budżetów ponad limit, nowa
    kampania albo promowany post przy działającej kampanii kontaktowej, rabat/gratis/darmowe poza wyjątkami
    z profil.zasady_wlasciciela, wyłączenie kanału, który dawał kontakty, zmiana przed oceną otwartej decyzji,
    martwy okres między decyzją a oceną. ctx jak kontrola.kontekst. Odrzucenia („Nie robić: …”) bez ostrzeżeń."""
    if not isinstance(decyzja, dict):
        return []
    co = decyzja.get("co") or ""
    n = W.norm(co)
    if n.startswith("nie robic"):
        return []
    ctx = dict(ctx or {})
    dane = ctx.get("dane") or {}
    ctx["dane"] = dane
    t = R.parse(decyzja.get("kiedy")) or ctx.get("teraz") or W.teraz()
    stan = _stan_przed(ctx, t)
    stan_k = {R.K(nazwa): (nazwa, s) for nazwa, s in stan.items()}
    dzialania = _dzialania(dane, decyzja, n, stan_k)
    zdania = _zdania(n)
    out = []

    for dz in dzialania:
        k, a, b = dz["k"], dz["a"], dz["b"]
        # budżet: „z A na B zł”, „B zł dziennie” albo „o N%” wobec budżetu kampanii przed decyzją
        if dz["proc"] is not None and abs(dz["proc"]) > 20:
            opis = "z %s na %s dziennie" % (W.zl(a), W.zl(b)) if a and b is not None else "zmiana budżetu"
            out.append({"zasada": "Budżet zmieniaj najwyżej o ok. 20% na raz; większa zmiana zaczyna naukę od nowa.",
                        "zrodlo": ZR_BUDZET,
                        "uwaga": "%s: %s (%s)." % (k["nazwa"], opis, _znak_proc(dz["proc"]))})
        # zmiana kampanii przed oceną otwartej decyzji o niej
        if b is not None or dz["wylacz"] or dz["wlacz"]:
            d = otwarta_decyzja(dane, k["nazwa"], t, pomin=decyzja.get("id"))
            if d is not None and d.get("propozycja") != decyzja.get("propozycja") and R.parse(d.get("kiedy")) < t:
                out.append({"zasada": "Decyzje co 7 dni: nie zmieniaj kampanii przed oceną poprzedniej decyzji.",
                            "zrodlo": ZR_BUDZET,
                            "uwaga": _skroc("Decyzja %s z %s o %s ma ocenę %s." % (
                                d.get("id") or "", W.dzien_pl(d.get("kiedy")), k["nazwa"],
                                W.dzien_pl(d.get("sprawdzic_po"))))})

    # budżet w procentach bez nazwy kampanii („Zwiększ budżet o 50%”)
    if not any(dz["proc"] is not None for dz in dzialania):
        for z in zdania:
            mp = _PROCENT.search(z)
            if mp and "budzet" in z and (_W_GORE.search(z) or _W_DOL.search(z)):
                proc = _num(mp.group(1)) * (-1 if _W_DOL.search(z) and not _W_GORE.search(z) else 1)
                if abs(proc) > 20:
                    out.append({"zasada": "Budżet zmieniaj najwyżej o ok. 20% na raz; większa zmiana zaczyna naukę "
                                          "od nowa.", "zrodlo": ZR_BUDZET,
                                "uwaga": "Zmiana budżetu %s." % _znak_proc(proc)})
                break

    # suma budżetów po decyzji: tylko decyzja, która sumę podnosi; ponowne włączenie kanału, który dawał kontakty,
    # nie dostaje tego ostrzeżenia (zasady-rynku.md, zasada 4: nie wyłączać kanału z kontaktami)
    limit = W.liczba(ctx.get("limit_dzienny"))
    zmiany_budzetu = [dz for dz in dzialania if dz["b"] is not None or dz["wlacz"] or dz["wylacz"]]
    if limit is not None and zmiany_budzetu:
        budzety = {nazwa: W.liczba(s.get("budzet_dzienny")) or 0.0 for nazwa, s in stan.items() if s.get("stan") == "wl"}
        przed = sum(budzety.values())
        for dz in zmiany_budzetu:
            nazwa_k, s_k = stan_k.get(R.K(dz["k"]["nazwa"]), (dz["k"]["nazwa"], {}))
            if dz["wylacz"]:
                budzety.pop(nazwa_k, None)
            elif dz["wlacz"] or nazwa_k in budzety:
                budzety[nazwa_k] = dz["b"] if dz["b"] is not None else (W.liczba(s_k.get("budzet_dzienny")) or 0.0)
        po = sum(budzety.values())
        podnosza = [dz for dz in zmiany_budzetu if dz["wlacz"] or (dz["a"] is not None and dz["b"] is not None
                                                                   and dz["b"] > dz["a"])]
        powrot = all(dz["wlacz"] and dz["b"] in (None, dz["a"]) and R.kontaktowa(dz["k"])
                     and max(_kontakty_kampanii(ctx, dz["k"], datetime.datetime(2000, 1, 1), t)) > 0
                     for dz in podnosza) if podnosza else False
        if po > limit + 0.005 and po > przed + 0.005 and not powrot:
            out.append({"zasada": "Suma budżetów dziennych w limicie z kursu.", "zrodlo": ZR_SUMA,
                        "uwaga": "Po decyzji suma budżetów włączonych kampanii %s dziennie (ok. %s miesięcznie), "
                                 "limit %s." % (W.zl(po), W.zl(po * 30), W.zl(limit))})

    # nowa kampania albo promowany post przy działającej kampanii kontaktowej
    posty = [dz for dz in dzialania if dz["wlacz"] and dz["k"].get("typ") == "promowany_post"]
    nowa = any(_NOWA.search(z) and not _wolne(_WYLACZ, z) for z in zdania) or bool(posty)
    if nowa:
        dotyczy = {R.K(dz["k"]["nazwa"]) for dz in dzialania}
        kontaktowe = [nazwa for nazwa, s in stan.items() if s.get("stan") == "wl" and s.get("daje_kontakty")
                      and R.K(nazwa) not in dotyczy]
        przekazy = sorted({s.get("przekaz") for s in stan.values() if s.get("stan") == "wl" and s.get("przekaz")})
        if kontaktowe:
            out.append({"zasada": "Przy małym budżecie 1 kampania i 1-2 zestawy reklam; nie rozdrabniaj budżetu.",
                        "zrodlo": ZR_ROZPROSZENIE,
                        "uwaga": _skroc("Przed decyzją włączone kampanie z celem kontaktowym: %s; przekazy: %s." % (
                            R.lista_tekst(kontaktowe, 5), R.lista_tekst(przekazy, 5) if przekazy else "brak"))})
    if any(_wolne(_BOOST, z) and not _wolne(_WYLACZ, z) for z in zdania) or posty:
        out.append({"zasada": "Nie promuj postów przyciskiem Promuj, gdy celem są kontakty.", "zrodlo": ZR_BOOST,
                    "uwaga": "Promowanie optymalizuje pod zaangażowanie, nie pod zapytania."})

    # agent albo silnik pisze do klientów albo zmienia reklamy bez prośby właściciela (zasady właściciela 1 i 4)
    zasady = [z for z in (ctx.get("profil") or {}).get("zasady_wlasciciela") or [] if isinstance(z, str)]

    def _zasada(slowa, domyslna):
        for z in zasady:
            if all(x in W.norm(z) for x in slowa):
                return z
        return domyslna
    for z in zdania:
        if _AGENT_PISZE.search(z) and "tylko wlasciciel" not in z:
            out.append({"zasada": _skroc(_zasada(("nie pisze", "klient"), "Silnik i agenci nie piszą do klientów; "
                                                  "szkice są dla właściciela, wysyła właściciel.")),
                        "zrodlo": ZR_WLASCICIEL + "; wiedza/meta-jak-to-dziala.md, sekcja 4 pkt 7",
                        "uwaga": "Decyzja zleca agentowi albo silnikowi kontakt z klientami."})
            break
    for z in zdania:
        if _AGENT_REKLAMY.search(z) and "na prosbe" not in z and ("reklam" in z or "budzet" in z or "kampani" in z
                                                                 or _kampanie_w_tekscie(dane, z)):
            out.append({"zasada": _skroc(_zasada(("tylko odczyt",), "Zmiany w reklamach i budżetach tylko na wyraźną "
                                                  "prośbę właściciela; silnik i agenci tylko odczytują.")),
                        "zrodlo": ZR_WLASCICIEL + "; wiedza/meta-jak-to-dziala.md, sekcja 4 pkt 7",
                        "uwaga": "Decyzja zleca agentowi zmianę w reklamach bez zapisanej prośby właściciela."})
            break

    # rabat, gratis, darmowe
    r = _rabat(decyzja, ctx, t)
    if r:
        out.append(r)

    # wyłączenie kanału, który dawał kontakty
    for dz in dzialania:
        k = dz["k"]
        if dz["wylacz"] and R.kontaktowa(k):
            leady, mig = _kontakty_kampanii(ctx, k, t - R.TYDZIEN, t)
            ile = max(leady, int(round(mig)))
            if ile > 0:
                out.append({"zasada": "Nie wyłączaj kanału, który daje kontakty, zanim nowy się sprawdzi.",
                            "zrodlo": ZR_KANAL,
                            "uwaga": "%s: %d %s w 7 dniach przed decyzją." % (
                                k["nazwa"], ile, R.odm(ile, "kontakt", "kontakty", "kontaktów"))})

    # martwy okres między decyzją a oceną
    sp = R.parse(decyzja.get("sprawdzic_po")) or t + R.TYDZIEN
    for mo in (ctx.get("kurs") or {}).get("martwe_okresy") or []:
        if not isinstance(mo, dict):
            continue
        od, do = R.parse(mo.get("od")), R.koniec(mo.get("do"))
        if od is None or do is None or not (t < do and od < max(sp, t + DZIEN)):
            continue
        nazwa = mo.get("nazwa") or "martwy okres"
        zakres = R.okres_tekst(mo.get("od"), mo.get("do"))
        gdzie = "Decyzja w martwym okresie „%s” (%s)" % (nazwa, zakres) if od <= t else \
            "Martwy okres „%s” (%s) wypada przed oceną (%s)" % (nazwa, zakres, R.dzien(sp))
        out.append({"zasada": "W martwym okresie wyniki są zaniżone; umówienia trzeba zrobić przed nim.",
                    "zrodlo": ZR_MARTWY, "uwaga": gdzie + ": wynik oceny będzie niepewny."})
    return [{k: _czysc(v) for k, v in z.items()} for z in out][:REJ.LIMIT_ZGODNOSCI]


# ---------------------------------------------------------------- ocena decyzji

def _grupy_migawek(ctx, kn=None):
    """Migawki (bez konta) w grupach jednego obiektu: kampania z migawkami kampanii albo każda reklama osobno.
    Wynik zapamiętany w pamięci podręcznej kontekstu (reguly._cache: ta sama chwila i te same dane)."""
    pamiec = R._cache(ctx).setdefault("decyzje_grupy", {})
    if kn not in pamiec:
        pamiec[kn] = _grupy_licz(ctx, kn)
    return pamiec[kn]


def _grupy_licz(ctx, kn):
    idx = R.indeks(ctx)
    grupy = {}
    for x in idx["mig"]:
        p = x["m"].get("poziom")
        if p == "konto":
            continue
        kamp = x.get("kamp")
        if kn is not None and kamp != kn:
            continue
        if p != "kampania" and kamp and kamp in idx["kamp"]:
            continue                       # kampania ma własne migawki: reklamy liczone w nich
        grupy.setdefault((p, x.get("o")), []).append(x)
    return grupy


def _rozlaczne_grup(ctx, kn):
    """[(miara czasu włączenia, migawki rozłączne bez narastających)] dla grup obiektu, zapamiętane w kontekście."""
    pamiec = R._cache(ctx).setdefault("decyzje_rozl", {})
    if kn not in pamiec:
        out = []
        for lista in _grupy_migawek(ctx, kn).values():
            kamp = lista[0].get("kamp")
            p = {"czas": R._aktywnosc(ctx, kamp) if kamp else R.Czas()}   # podział na czas włączenia kampanii
            out.append((p, R.rozlaczne([x for x in lista if not x["m"].get("narastajaco")])))
        pamiec[kn] = out
    return pamiec[kn]


def _suma_migawek(ctx, pole, od, do, kn=None):
    """(suma pola w [od, do) z migawek rozłącznych, proporcjonalnie do czasu włączenia kampanii; liczba migawek
    w oknie).
    pole „kontakty” = rozmowy + zgloszenia. Migawki narastające pomijane (bez podziału na dni)."""
    suma, ile = 0.0, 0
    for p, rozl in _rozlaczne_grup(ctx, kn):
        for x in rozl:
            if not R.zachodzi(x["od"], x["do"], od, do):
                continue
            ile += 1
            v = R.kontakty_m(x["m"]) if pole == "kontakty" else R.num(x["m"].get(pole))
            if v is None:
                continue
            dl = R._miara(p, x["od"], x["do"], x) or 1.0
            czesc = R._miara(p, max(x["od"], od), min(x["do"], do), x)
            suma += v * max(0.0, min(1.0, czesc / dl))
    return suma, ile


def _leady_decyzji(dane, decyzja, k):
    """(leady oceny, zakres): leady wymienione w decyzji (#N w „co”), inaczej leady kampanii decyzji, inaczej
    wszystkie („cały marketing”)."""
    numery = set(_LEAD.findall((decyzja or {}).get("co") or ""))
    leady = [l for l in (dane or {}).get("leady") or [] if isinstance(l, dict)]
    if numery:
        return [l for l in leady if l.get("id") in numery], "leady"
    if k is not None:
        kn = R.K(k["nazwa"])
        kody = {R.K(r) for r in k.get("reklamy") or []}
        return [l for l in leady if R.K(l.get("kampania")) == kn or (l.get("kod") and R.K(l["kod"]) in kody)], \
            "kampania"
    return leady, "calosc"


def _doszedl_w(lead, etapy, od, do):
    for e in lead.get("etapy") or []:
        if isinstance(e, dict) and e.get("etap") in etapy:
            t = R.parse(e.get("kiedy"))
            return t is not None and od <= t < do
    return False


def _pomiar(ctx, k, leady, zakres, od, do):
    kn = R.K(k["nazwa"]) if k else None
    l_kont = sum(1 for lead in leady if od <= (R.parse(lead.get("pierwszy_kontakt")) or datetime.datetime.min) < do)
    m_kont, ile = _suma_migawek(ctx, "kontakty", od, do, kn)
    wyd, _ = R.wydatki_w(ctx, od, do, kn)
    zas, _ = _suma_migawek(ctx, "zasieg", od, do, kn)
    kontakty = l_kont if zakres == "leady" else max(l_kont, int(round(m_kont)))
    return {"od": _t(od), "do": _t(do), "kontakty": kontakty, "kontakty_leady": l_kont,
            "kontakty_migawki": round(m_kont, 1), "wydane": round(wyd, 2),
            "koszt_kontaktu": round(wyd / kontakty, 2) if kontakty else None,
            "ogledziny": sum(1 for lead in leady if _doszedl_w(lead, R.PO_OGLEDZINACH, od, do)),
            "klienci": sum(1 for lead in leady if _doszedl_w(lead, ("zadatek", "klient"), od, do)),
            "zasieg": int(round(zas)), "migawki": ile}


def _miernik_decyzji(decyzja, k):
    m = decyzja.get("miernik")
    if m in NAZWY_MIERNIKOW:
        return m
    n = W.norm(decyzja.get("co"))
    if k is None and "budzet" in n:
        return "wydane"
    return "kontakty"


def _dane_do(ctx, kn, teraz):
    """Ostatnia chwila danych obiektu (migawki obiektu albo wszystkie, leady), nie później niż teraz."""
    chwile = [R.parse(x["m"].get("do")) for lista in _grupy_migawek(ctx, kn).values() for x in lista]
    for lead in ctx["dane"].get("leady") or []:
        if isinstance(lead, dict):
            chwile += [R.parse(lead.get(p)) for p in ("pierwszy_kontakt", "pierwsza_odpowiedz", "ostatnia_wiadomosc")]
            chwile += [R.parse(e.get("kiedy")) for e in lead.get("etapy") or [] if isinstance(e, dict)]
    chwile = [c for c in chwile if c is not None and c <= teraz]
    return max(chwile) if chwile else None


def _wartosc_tekst(miernik, v):
    if v is None:
        return "brak kontaktów"
    if miernik in NIZEJ_LEPIEJ:
        return W.zl(v)
    return R.liczba_pl(v, 0)


def _kampania_decyzji(dane, decyzja):
    if decyzja.get("obiekt"):
        return _kampania(dane, decyzja["obiekt"])
    wsp = wspomniane_kampanie(dane, decyzja.get("co"))
    return wsp[0] if len(wsp) == 1 else None


def wykonanie(dane, decyzja, teraz=None):
    """{"stan","kiedy","zrodlo"}: stan wykonania decyzji. Oznaczenie właściciela (zrodlo wlasciciel) zostaje.
    Decyzja o kampanii (włącz, wyłącz, budżet) jest wykonana, gdy po jej „kiedy” (do teraz) w rejestrze są zdarzenia
    zgodne z każdym jej działaniem; inaczej czeka (inne decyzje oznacza właściciel)."""
    stare = (decyzja or {}).get("wykonanie")
    if isinstance(stare, dict) and stare.get("zrodlo") == "wlasciciel" and stare.get("stan") in ("wykonana", "niewykonana"):
        return dict(stare)
    czeka = {"stan": "czeka", "kiedy": None, "zrodlo": "rejestr"}
    t = R.parse((decyzja or {}).get("kiedy"))
    n = W.norm((decyzja or {}).get("co"))
    if t is None or n.startswith("nie robic"):
        return czeka
    teraz = _chwila(teraz)
    ctx = {"dane": dane or {}, "teraz": t}
    stan_k = {R.K(nazwa): (nazwa, s) for nazwa, s in _stan_przed(ctx, t).items()}
    dzialania = [dz for dz in _dzialania(dane or {}, decyzja, n, stan_k)
                 if dz["wylacz"] or dz["wlacz"] or dz["b"] is not None]
    if not dzialania:
        return czeka
    zdarzenia = []
    for z in (dane or {}).get("zdarzenia") or []:
        kz = R.parse(z.get("kiedy")) if isinstance(z, dict) else None
        if kz is not None and t <= kz <= min(teraz, t + OKNO_WYKONANIA):
            zdarzenia.append((kz, z))
    ostatnie = None
    for dz in dzialania:
        kn = R.K(dz["k"]["nazwa"])
        trafione = []
        for kz, z in zdarzenia:
            if R.K(z.get("obiekt")) != kn:
                continue
            if dz["wylacz"] and z.get("pole") == "stan" and z.get("na") == "wyl":
                trafione.append(kz)
            elif dz["wlacz"] and z.get("pole") == "stan" and z.get("na") == "wl":
                trafione.append(kz)
            elif dz["b"] is not None and not (dz["wlacz"] or dz["wylacz"]) and z.get("pole") == "budzet_dzienny":
                na = W.liczba(z.get("na"))
                if na is not None and abs(na - dz["b"]) <= max(0.05 * dz["b"], 0.5):
                    trafione.append(kz)
        if not trafione:
            return czeka
        ostatnie = max([ostatnie] + trafione) if ostatnie else max(trafione)
    return {"stan": "wykonana", "kiedy": _t(ostatnie), "zrodlo": "rejestr"}


def _za_malo(miernik, przed, po):
    """Minimalna próba: co najmniej 3 zdarzenia miernika przed i po razem albo zmiana o co najmniej 50%
    (od wartości przed większej od 0); dotyczy mierników liczonych w sztukach."""
    pole = "kontakty" if miernik == "koszt_kontaktu" else miernik
    if pole not in ("kontakty", "ogledziny", "klienci"):
        return False
    a, b = przed.get(pole) or 0, po.get(pole) or 0
    if a + b >= 3:
        return False
    return not (a > 0 and abs(b - a) / a >= 0.5)


_OSTATNI_CTX = {}


def _ctx_oceny(dane, teraz):
    """Kontekst oceny wspólny dla wielu decyzji tego samego rejestru i chwili (indeksy migawek liczone raz).
    Ten sam obiekt dane (is) i te same liczby wpisów: ten sam kontekst."""
    znak = (teraz, len(dane.get("wskazniki") or []), len(dane.get("leady") or []), len(dane.get("zdarzenia") or []),
            len(dane.get("kampanie") or []))
    o = _OSTATNI_CTX.get("o")
    if o is not None and o[0] is dane and o[1] == znak:
        return o[2]
    ctx = {"teraz": teraz, "dane": dane, "profil": {}, "kurs": {}, "progi": {}, "limit_dzienny": None,
           "stan": R.stan_na(dane, teraz)}
    _OSTATNI_CTX["o"] = (dane, znak, ctx)
    return ctx


def zasada_nie_dzialanie(dane, decyzja):
    """True dla decyzji, która jest zasadą, a nie działaniem („Bez gratisów i rabatów”, „Budżet reklam ok. 1 500 zł
    miesięcznie”): bez działania na kampanii (włącz, wyłącz, budżet dzienny), treść w postaci zasady."""
    n = W.norm((decyzja or {}).get("co"))
    if not n or n.startswith("nie robic") or not _ZASADA.search(n):
        return False
    t = R.parse((decyzja or {}).get("kiedy"))
    stan_k = {}
    if t is not None:
        stan_k = {R.K(nazwa): (nazwa, s) for nazwa, s in _stan_przed({"dane": dane or {}, "teraz": t}, t).items()}
    return not any(dz["wylacz"] or dz["wlacz"] or dz["b"] is not None
                   for dz in _dzialania(dane or {}, decyzja, n, stan_k))


def ocena_decyzji(dane, decyzja, teraz=None, okno_dni=7):
    """{"kiedy","swiatlo","zdanie","przed","po"}: miernik decyzji w oknie przed `kiedy` i po nim (tej samej długości,
    najwyżej okno_dni, do chwili ostatnich danych). Przed sprawdzic_po (bez niego: kiedy + okno) = za_wczesnie.
    Ocena skutku tylko dla decyzji wykonanej (wykonanie); czeka po terminie = zolte „Nie wiem, czy wykonana”.
    Leady: wymienione w decyzji (#N), inaczej z kampanii decyzji, inaczej cały marketing (dopisek). Za mała próba
    (_za_malo) = zolte „Za mało danych, by ocenić”. Poprawa = zielone, bez zmiany = zolte, pogorszenie = czerwone,
    brak danych albo migawek = brak_danych."""
    teraz = _chwila(teraz)
    out = {"kiedy": _t(teraz), "swiatlo": "brak_danych", "zdanie": "", "przed": {}, "po": {}}
    t = R.parse((decyzja or {}).get("kiedy"))
    if t is None:
        out["zdanie"] = "Decyzja bez daty: nie da się jej ocenić."
        return out
    if zasada_nie_dzialanie(dane, decyzja):
        out["swiatlo"] = "nie_dotyczy"
        out["zdanie"] = "Zasada, nie działanie: bez oceny skutku."
        return out
    okno = datetime.timedelta(days=okno_dni)
    sp = R.parse(decyzja.get("sprawdzic_po")) or t + okno
    wczesnie = teraz < sp
    dane = dane or {}
    k = _kampania_decyzji(dane, decyzja)
    miernik = _miernik_decyzji(decyzja, k)
    leady, zakres = _leady_decyzji(dane, decyzja, k)
    ctx = _ctx_oceny(dane, teraz)
    kn = R.K(k["nazwa"]) if k else None
    dd = _dane_do(ctx, kn, teraz)
    wyk = wykonanie(dane, decyzja, teraz)
    tw = R.parse(wyk.get("kiedy")) if wyk.get("stan") == "wykonana" else None
    t0 = tw if tw is not None and t <= tw <= teraz else t        # okno „po” od wykonania, gdy znane
    koniec = min(t0 + okno, teraz, dd) if dd is not None else None
    nazwa = NAZWY_MIERNIKOW[miernik] + {"kampania": " (%s)" % k["nazwa"] if k else "",
                                        "leady": " (%s)" % R.lista_tekst(sorted(
                                            set(_LEAD.findall(decyzja.get("co") or "")),
                                            key=lambda x: int(x[1:])), 8),
                                        "calosc": " (cały marketing)"}[zakres]
    termin = "sprawdzić po %s" % W.dzien_pl(decyzja.get("sprawdzic_po")) if decyzja.get("sprawdzic_po") else \
        "ocena po %s" % R.dz(sp)
    if koniec is None or koniec <= t0:
        out["swiatlo"] = "za_wczesnie" if wczesnie else "brak_danych"
        out["zdanie"] = ("Za wcześnie na ocenę (%s): brak danych po decyzji." % termin if wczesnie else
                         "Brak danych po decyzji (ostatnie dane: %s). Uzupełnij rejestr (migawki, leady) i oceń "
                         "ponownie." % (R.dz(dd) if dd else "brak"))
        return out
    L = koniec - t0
    przed = _pomiar(ctx, k, leady, zakres, t - L, t)
    po = _pomiar(ctx, k, leady, zakres, t0, t0 + L)
    out["przed"], out["po"] = przed, po
    dni_txt = R.dni(L.total_seconds() / 86400.0)
    a, b = przed[miernik], po[miernik]
    porownanie = "%s: %s w %s przed, %s w %s po." % (nazwa, _wartosc_tekst(miernik, a), dni_txt,
                                                     _wartosc_tekst(miernik, b), dni_txt)
    if miernik == "koszt_kontaktu":
        porownanie += " Wydane %s i %s, kontakty %d i %d." % (W.zl(przed["wydane"]), W.zl(po["wydane"]),
                                                              przed["kontakty"], po["kontakty"])
    if wczesnie:
        out["swiatlo"] = "za_wczesnie"
        out["zdanie"] = "Za wcześnie na ocenę (%s). Na razie: %s" % (termin, porownanie)
        return out
    if wyk["stan"] != "wykonana":
        out["swiatlo"] = "zolte"
        out["zdanie"] = ("Niewykonana (oznaczenie właściciela): bez oceny skutku. %s" % porownanie
                         if wyk["stan"] == "niewykonana" else
                         "Nie wiem, czy wykonana: w rejestrze nie ma zmiany, która ją potwierdza. Oznacz w panelu "
                         "wykonana albo niewykonana. %s" % porownanie)
        return out
    if L < okno / 2:
        out["zdanie"] = ("Dane po decyzji tylko do %s (%s z %s): za mało do oceny. Uzupełnij rejestr (migawki, "
                         "leady) i oceń ponownie." % (R.dz(koniec), R.minuty(L.total_seconds() / 60.0),
                                                      R.dni(okno_dni)))
        return out
    migawkowy = miernik in ("koszt_kontaktu", "wydane", "zasieg") or (miernik == "kontakty" and zakres != "leady")
    if po["migawki"] == 0 and (migawkowy or (po["kontakty_leady"] == 0 and po["ogledziny"] == 0)):
        out["zdanie"] = "Brak migawek po decyzji (od %s): uzupełnij rejestr i oceń ponownie." % R.dz(t0)
        return out
    if przed["migawki"] == 0 and migawkowy:
        out["zdanie"] = "Brak migawek przed decyzją: nie ma z czym porównać. %s" % porownanie
        return out
    if _za_malo(miernik, przed, po):
        out["swiatlo"] = "zolte"
        out["zdanie"] = "%s Za mało danych, by ocenić." % porownanie
        return out
    sw = _porownaj(miernik, przed, po)
    out["swiatlo"] = sw
    out["zdanie"] = "%s %s" % (porownanie, WERDYKT.get(sw, "")) if sw in WERDYKT else porownanie
    return out


def _porownaj(miernik, przed, po):
    a, b = przed[miernik], po[miernik]
    if miernik == "koszt_kontaktu":
        if a is None and b is None:
            return "zolte" if abs(po["wydane"] - przed["wydane"]) <= 0.1 * max(przed["wydane"], 1.0) else \
                ("zielone" if po["wydane"] < przed["wydane"] else "czerwone")
        if b is None:
            return "czerwone" if po["wydane"] > 0 else "zolte"
        if a is None:
            return "zielone"
    if a is None or b is None:
        return "brak_danych"
    ciagly = miernik in ("wydane", "koszt_kontaktu", "zasieg")
    if (ciagly and abs(b - a) <= 0.1 * max(abs(a), 1.0)) or (not ciagly and b == a):
        return "zolte"
    lepiej = b < a if miernik in NIZEJ_LEPIEJ else b > a
    return "zielone" if lepiej else "czerwone"


# ---------------------------------------------------------------- historia kontroli i kierunek

def historia_wpis(wynik_kontroli, postep_celow, teraz=None):
    """{"kiedy","swiatlo","licz":{"czerwone","zolte","zielone","brak_danych"},"reguly":{id: swiatlo},
    "cele":{id: wartość}} z wyniku kontrola.uruchom i kurs.postep_celow."""
    wk = wynik_kontroli or {}
    t = _chwila(teraz if teraz is not None else wk.get("teraz"))
    wyniki = [w for w in wk.get("wyniki") or [] if isinstance(w, dict) and w.get("id")]
    licz = {s: sum(1 for w in wyniki if w.get("swiatlo") == s) for s in ("czerwone", "zolte", "zielone", "brak_danych")}
    cele = {}
    for c in postep_celow or []:
        if isinstance(c, dict) and c.get("id"):
            v = c.get("wartosc")
            cele[str(c["id"])] = v if isinstance(v, (int, float)) and not isinstance(v, bool) and \
                W.liczba(v) is not None else None
    return {"kiedy": _t(t), "swiatlo": wk.get("swiatlo") or R.najgorsze({w.get("swiatlo") for w in wyniki}),
            "licz": licz, "reguly": {w["id"]: w.get("swiatlo") for w in wyniki}, "cele": cele}


def _nazwy_regul():
    return {r.id: r.nazwa for r in R.REGULY}


KPI_KIERUNKU = ("rozmowy_zapytania", "kontakty_7_dni", "koszt_kontaktu", "koszt_rozmowy", "koszt_zgloszenia",
                "ogledziny", "klienci_zadatek")
KPI_KOSZT = ("koszt_kontaktu", "koszt_rozmowy", "koszt_zgloszenia")


def _liczba_pl(v):
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return "brak"
    t = R.liczba_pl(v, 2)
    return t.rstrip("0").rstrip(",") if "," in t else t


def _trend_regul(rc, rz):
    if rc[1] != rc[0]:
        return "lepiej" if rc[1] < rc[0] else "gorzej"
    if rz[1] != rz[0]:
        return "lepiej" if rz[1] < rz[0] else "gorzej"
    return "bez_zmian"


def _zdanie_regul(t_ref, rc, rz, zmiany):
    nazwy = _nazwy_regul()
    lepsze = [_male(nazwy.get(z["regula"], z["regula"])) for z in zmiany
              if z["z"] in RANGA and z["na"] in RANGA and RANGA[z["na"]] < RANGA[z["z"]]]
    gorsze = [_male(nazwy.get(z["regula"], z["regula"])) for z in zmiany
              if z["z"] in RANGA and z["na"] in RANGA and RANGA[z["na"]] > RANGA[z["z"]]]
    nowe = [_male(nazwy.get(z["regula"], z["regula"])) for z in zmiany if z["z"] is None and z["na"] is not None]
    trend = _trend_regul(rc, rz)
    od = R.dz(t_ref)
    if trend == "bez_zmian":
        zdanie = "Reguły bez zmian od %s: czerwone %d, żółte %d." % (od, rc[1], rz[1])
    else:
        zdanie = "Reguły %s niż %s: czerwone %d → %d, żółte %d → %d." % (trend, od, rc[0], rc[1], rz[0], rz[1])
    if lepsze:
        zdanie += " Poprawa: %s." % R.lista_tekst(lepsze, 4)
    if gorsze:
        zdanie += " Pogorszenie: %s." % R.lista_tekst(gorsze, 4)
    if nowe:
        zdanie += " Nowe: %s." % R.lista_tekst(nowe, 4)
    return trend, _czysc(zdanie)


def _wartosc_okna(dane, kpi, od, do, ctx):
    """Wartość celu w oknie [od, do) z rejestru: kontakty, oględziny i klienci jako przyrost w oknie, koszt
    kontaktu jako wydane w oknie / kontakty w oknie (None bez kontaktów)."""
    leady = [l for l in (dane or {}).get("leady") or [] if isinstance(l, dict)]
    kontakty = sum(1 for l in leady if od <= (R.parse(l.get("pierwszy_kontakt")) or datetime.datetime.min) < do)
    if kpi in ("rozmowy_zapytania", "kontakty_7_dni"):
        return kontakty
    if kpi == "ogledziny":
        return sum(1 for l in leady if _doszedl_w(l, R.PO_OGLEDZINACH, od, do))
    if kpi == "klienci_zadatek":
        return sum(1 for l in leady if _doszedl_w(l, ("zadatek", "klient"), od, do))
    wyd, _ = R.wydatki_w(ctx, od, do)
    return round(wyd / kontakty, 2) if kontakty else None


def _punkt(wpisy, chwila):
    """Najnowszy wpis historii nie później niż chwila (albo None)."""
    lista = [h for t, h in wpisy if t <= chwila]
    return lista[-1] if lista else None


def _cele_kierunku(kurs, wpisy, teraz, dni, dane, od_kursu):
    """[{"id","nazwa","teraz","wczesniej","zmiana"}, ...]: wartość celu w ostatnich `dni` dniach wobec poprzednich
    `dni` dni. Z rejestrem (dane): liczone z rejestru w oknach. Bez rejestru: z historii jako przyrost wartości
    narastającej (teraz - 7 dni wobec 7 - 14 dni; przed startem kursu wartość 0), koszt: wartość teraz wobec 7 dni temu."""
    okno = datetime.timedelta(days=dni)
    ctx = _ctx_oceny(dane, teraz) if dane else None
    h0, h1, h2 = _punkt(wpisy, teraz), _punkt(wpisy, teraz - okno), _punkt(wpisy, teraz - 2 * okno)
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731

    def z_historii(h, chwila, cid):
        if h is not None and num((h.get("cele") or {}).get(cid)):
            return h["cele"][cid]
        return 0 if od_kursu is not None and chwila < od_kursu else None
    out = []
    for c in (kurs or {}).get("cele") or []:
        if not isinstance(c, dict) or c.get("kpi") not in KPI_KIERUNKU or not c.get("id"):
            continue
        koszt = c["kpi"] in KPI_KOSZT
        if dane:
            b = _wartosc_okna(dane, c["kpi"], teraz - okno, teraz, ctx)
            a = _wartosc_okna(dane, c["kpi"], teraz - 2 * okno, teraz - okno, ctx)
        elif koszt:
            b, a = z_historii(h0, teraz, c["id"]), z_historii(h1, teraz - okno, c["id"])
        else:
            v0, v1, v2 = (z_historii(h0, teraz, c["id"]), z_historii(h1, teraz - okno, c["id"]),
                          z_historii(h2, teraz - 2 * okno, c["id"]))
            b = v0 - v1 if num(v0) and num(v1) else None
            a = v1 - v2 if num(v1) and num(v2) else None
        if not (num(a) and num(b)):
            zmiana = None
        elif abs(b - a) < 1e-9:
            zmiana = "bez_zmian"
        else:
            nizej = koszt or c.get("kierunek") == "max"
            zmiana = "lepiej" if (b < a if nizej else b > a) else "gorzej"
        out.append({"id": c["id"], "nazwa": c.get("nazwa") or c["id"], "teraz": b if num(b) else None,
                    "wczesniej": a if num(a) else None, "zmiana": zmiana})
    return out


def kierunek(historia, teraz=None, dni=7, kurs=None, dane=None):
    """{"trend":"lepiej|gorzej|bez_zmian|za_malo_danych","trend_reguly","zdanie","zdanie_reguly","cele":[{"id",
    "nazwa","teraz","wczesniej","zmiana"}],"zmiany":[{"regula","z","na"}],"punkty":[{"dzien","czerwone","zolte",
    "zielone"}]}.
    Reguły: ostatni wpis wobec wpisu sprzed `dni` (najnowszy nie później niż teraz - dni, inaczej najstarszy);
    reguła, której wcześniej nie było: z = null („Nowe”).
    Z kursem i po starcie jego okresu: trend z celów (kontakty, koszt kontaktu, oględziny, klienci) jako wartość
    w ostatnich `dni` dniach wobec poprzednich `dni` dni (z rejestru `dane`, gdy podany, inaczej z historii);
    zdanie podaje cele i reguły, także gdy idą w różne strony. Przed startem okresu kursu i bez kursu: trend
    z reguł (liczba czerwonych, potem żółtych)."""
    teraz = _chwila(teraz)
    wpisy = []
    for h in historia or []:
        if isinstance(h, dict):
            t = R.parse(h.get("kiedy"))
            if t is not None and t <= teraz:
                wpisy.append((t, h))
    wpisy.sort(key=lambda x: x[0])
    po_dniu = {}
    for t, h in wpisy:
        if t >= teraz - datetime.timedelta(days=DNI_PUNKTOW):
            po_dniu[t.date()] = h
    licz = lambda h, s: int((h.get("licz") or {}).get(s) or 0)  # noqa: E731
    punkty = [{"dzien": d.strftime("%Y-%m-%d"), "czerwone": licz(h, "czerwone"), "zolte": licz(h, "zolte"),
               "zielone": licz(h, "zielone")} for d, h in sorted(po_dniu.items())]
    if len(wpisy) < 2:
        return {"trend": "za_malo_danych", "trend_reguly": "za_malo_danych",
                "zdanie": "Za mało kontroli w historii, żeby ocenić kierunek (%d)." % len(wpisy),
                "zdanie_reguly": "", "cele": [], "zmiany": [], "punkty": punkty}
    t_ost, ost = wpisy[-1]
    granica = teraz - datetime.timedelta(days=dni)
    wcz = [x for x in wpisy[:-1] if x[0] <= granica]
    t_ref, ref = wcz[-1] if wcz else wpisy[0]
    rc = (licz(ref, "czerwone"), licz(ost, "czerwone"))
    rz = (licz(ref, "zolte"), licz(ost, "zolte"))
    r_ref, r_ost = ref.get("reguly") or {}, ost.get("reguly") or {}
    zmiany = [{"regula": rid, "z": r_ref.get(rid), "na": r_ost.get(rid)}
              for rid in sorted(set(r_ref) | set(r_ost), key=R.priorytet) if r_ref.get(rid) != r_ost.get(rid)]
    trend_r, zdanie_reguly = _zdanie_regul(t_ref, rc, rz, zmiany)
    wynik = {"trend": trend_r, "trend_reguly": trend_r, "zdanie": zdanie_reguly, "zdanie_reguly": zdanie_reguly,
             "cele": [], "zmiany": zmiany, "punkty": punkty}
    if kurs is None:
        return wynik
    od_kursu = R.parse(((kurs or {}).get("okres") or {}).get("od"))
    if od_kursu is not None and teraz < od_kursu:
        wynik["zdanie"] = _czysc("Okres kursu zaczyna się %s, do tego czasu kierunek z reguł. %s"
                                 % (R.dzien(od_kursu), zdanie_reguly))
        return wynik
    cele = _cele_kierunku(kurs, wpisy, teraz, dni, dane, od_kursu)
    porown = [c for c in cele if c["zmiana"]]
    for c in cele:
        c["zmiana"] = c["zmiana"] or "bez_zmian"
    wynik["cele"] = cele
    if not porown:
        wynik["trend"] = "za_malo_danych"
        wynik["zdanie"] = _czysc("Cele kursu bez wartości do porównania (ostatnie %d dni wobec poprzednich). %s"
                                 % (dni, zdanie_reguly))
        return wynik
    lep = [c for c in porown if c["zmiana"] == "lepiej"]
    gor = [c for c in porown if c["zmiana"] == "gorzej"]
    trend = "lepiej" if len(lep) > len(gor) else "gorzej" if len(gor) > len(lep) else "bez_zmian"
    opis = lambda c: "%s %s → %s" % (_male(c["nazwa"]), _liczba_pl(c["wczesniej"]), _liczba_pl(c["teraz"]))  # noqa
    czesci = []
    if lep:
        czesci.append("lepiej: %s" % R.lista_tekst([opis(c) for c in lep], 4, "; "))
    if gor:
        czesci.append("gorzej: %s" % R.lista_tekst([opis(c) for c in gor], 4, "; "))
    slowo = {"lepiej": "lepiej", "gorzej": "gorzej", "bez_zmian": "bez zmian"}[trend]
    zdanie = "Cele %s (ostatnie %d dni wobec poprzednich %d): %s." % (slowo, dni, dni,
                                                                      "; ".join(czesci) or "bez zmian")
    wynik["trend"] = trend
    wynik["zdanie"] = _czysc("%s %s" % (zdanie, zdanie_reguly))
    return wynik


def katalog_projektu(rejestr, pid):
    """Katalog projektu w PANEL_MARKETING_DIR (ten sam co rejestr.json)."""
    return os.path.dirname(rejestr.sciezka(pid))


def _poza_repo(katalog):
    k, r = os.path.realpath(katalog), os.path.realpath(REJ.REPO)
    if k == r or k.startswith(r + os.sep):
        raise ValueError("Historia kontroli musi leżeć poza repozytorium: %s" % katalog)


_BLOKADA = threading.RLock()


@contextlib.contextmanager
def _blokada_historii(katalog_pid):
    with _BLOKADA:
        if fcntl is None:  # pragma: no cover
            yield
            return
        fd = os.open(os.path.join(katalog_pid, "historia.lock"), os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)


def _czytaj_linie(sciezka):
    out = []
    try:
        with open(sciezka, encoding="utf-8") as f:
            for linia in f:
                linia = linia.strip()
                if not linia:
                    continue
                try:
                    h = json.loads(linia, parse_constant=lambda _: None)
                except ValueError:
                    continue
                if isinstance(h, dict):
                    out.append(h)
    except FileNotFoundError:
        pass
    return out


def czytaj_historie(katalog_pid):
    """Wpisy historii kontroli (od najstarszego); uszkodzone wiersze pomijane, brak pliku = []."""
    return _czytaj_linie(os.path.join(katalog_pid, PLIK_HISTORII))


def dopisz_historie(katalog_pid, wpis, limit=LIMIT_HISTORII):
    """Dopisuje wpis (wpis z tą samą chwilą „kiedy” zastępuje poprzedni), zostawia najwyżej `limit` ostatnich.
    Katalog 0700, plik 0600, zapis atomowy (mkstemp + os.replace) pod blokadą flock. Zwraca liczbę wpisów."""
    if not isinstance(wpis, dict):
        raise ValueError("Wpis historii musi być obiektem.")
    _poza_repo(katalog_pid)
    os.makedirs(katalog_pid, mode=0o700, exist_ok=True)
    os.chmod(katalog_pid, 0o700)
    sciezka = os.path.join(katalog_pid, PLIK_HISTORII)
    linia = json.dumps(wpis, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    with _blokada_historii(katalog_pid):
        wpisy = [h for h in _czytaj_linie(sciezka) if h.get("kiedy") != wpis.get("kiedy")]
        linie = [json.dumps(h, ensure_ascii=False, allow_nan=False, separators=(",", ":")) for h in wpisy] + [linia]
        linie = linie[-max(1, int(limit)):]
        fd, tmp = tempfile.mkstemp(prefix=".historia-", suffix=".tmp", dir=katalog_pid)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write("\n".join(linie) + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.chmod(tmp, 0o600)
            os.replace(tmp, sciezka)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(tmp)
            raise
    return len(linie)


# ---------------------------------------------------------------- zapis przez Rejestr (dla api i harmonogramu)

def zapisz_propozycje(rejestr, pid, wynik_kontroli, teraz=None, nowe_z_rynku=None, profil=None, kurs=None):
    """propozycje (kontrola + rynek: propozycje_z_kontroli i scal_propozycje) na świeżym rejestrze i zapis pod jedną
    blokadą. (kod, blad, {"nowe": [propozycje z id], "zmienione": [id], "wygasle": [id]})."""
    def f(dane):
        nowe, zm, wyg = propozycje(dane, wynik_kontroli, nowe_z_rynku, profil, kurs, teraz)
        dane["propozycje"].extend(nowe)
        return 200, None, {"nowe": nowe, "zmienione": zm, "wygasle": wyg}
    return rejestr.transakcja(pid, f)


def zapisz_odpowiedz(rejestr, pid, id, teraz=None, przyjac=True, co=None, sprawdzic_po=None, powod=None,
                     profil=None, kurs=None):
    """Przyjęcie (przyjac=True) albo odrzucenie propozycji z zapisem decyzji i nowego stanu propozycji pod jedną
    blokadą; zwolnione miejsce zajmuje pierwsza z kolejki. (kod, blad, {"decyzja","propozycja"})."""
    def f(dane):
        try:
            if przyjac:
                d, p = przyjmij(dane, id, teraz, co, sprawdzic_po, profil=profil, kurs=kurs)
            else:
                d, p = odrzuc(dane, id, teraz, powod)
        except Blad as e:
            return e.kod, str(e), None
        dane["decyzje"].append(d)
        for i, x in enumerate(dane["propozycje"]):
            if isinstance(x, dict) and x.get("id") == id:
                dane["propozycje"][i] = p
        scal_propozycje(dane, [], [], profil, kurs, teraz)
        return 200, None, {"decyzja": d, "propozycja": p}
    return rejestr.transakcja(pid, f)


def zapisz_wykonanie(rejestr, pid, id, stan, teraz=None):
    """Oznaczenie właściciela: decyzja wykonana albo niewykonana (wykonanie.zrodlo = wlasciciel).
    (kod, blad, decyzja)."""
    if stan not in ("wykonana", "niewykonana"):
        return 400, "Stan wykonania: wykonana albo niewykonana.", None
    t = _t(_chwila(teraz))

    def f(dane):
        for d in dane["decyzje"]:
            if isinstance(d, dict) and d.get("id") == id:
                d["wykonanie"] = {"stan": stan, "kiedy": t, "zrodlo": "wlasciciel"}
                return 200, None, d
        return 404, "Nie ma decyzji %s." % id, None
    return rejestr.transakcja(pid, f)


def _termin_oceny(d):
    t = R.parse(d.get("kiedy"))
    return R.parse(d.get("sprawdzic_po")) or (t + R.TYDZIEN if t is not None else None)


def do_oceny(dane, teraz=None, dni_wstecz=30):
    """Decyzje do (ponownej) oceny: termin oceny (sprawdzic_po, bez niego kiedy + 7 dni) minął najwyżej dni_wstecz
    dni temu, bez wyniku, nie odrzucenie („Nie robić: …”): [decyzja]. Zapis tylko zmienionych robi zapisz_oceny."""
    teraz = _chwila(teraz)
    out = []
    for d in (dane or {}).get("decyzje") or []:
        if not isinstance(d, dict) or d.get("wynik") or W.norm(d.get("co")).startswith("nie robic"):
            continue
        sp = _termin_oceny(d)
        if sp is None or sp > teraz or teraz - sp > datetime.timedelta(days=dni_wstecz):
            continue
        out.append(d)
    return out


def _bez_kiedy(o):
    return {k: v for k, v in (o or {}).items() if k != "kiedy"} if isinstance(o, dict) else o


def zapisz_oceny(rejestr, pid, teraz=None, okno_dni=7):
    """Wykonanie (z rejestru) i ocena decyzji z do_oceny; zapis tylko zmienionych (ocena porównywana bez „kiedy”),
    jedną transakcją. (200, None, [{"id","ocena","wykonanie"}]); bez zmian (204, None, []) i bez zapisu pliku."""
    def f(dane):
        zmienione = {}
        for d in dane["decyzje"]:
            if not isinstance(d, dict) or d.get("wynik") or W.norm(d.get("co")).startswith("nie robic"):
                continue
            w = wykonanie(dane, d, teraz)
            if (d.get("wykonanie") is not None or w["stan"] != "czeka") and w != d.get("wykonanie"):
                d["wykonanie"] = w
                zmienione[d.get("id")] = d
        for d in do_oceny(dane, teraz):
            o = ocena_decyzji(dane, d, teraz, okno_dni)
            if _bez_kiedy(d.get("ocena")) != _bez_kiedy(o):
                d["ocena"] = o
                zmienione[d.get("id")] = d
            if d.get("wykonanie") is None and o["swiatlo"] == "zolte" and o["zdanie"].startswith("Nie wiem"):
                # panel pokazuje przyciski wykonana / niewykonana tylko przy polu wykonanie
                d["wykonanie"] = {"stan": "czeka", "kiedy": None, "zrodlo": "rejestr"}
                zmienione[d.get("id")] = d
        if not zmienione:
            return 204, None, []                       # nic się nie zmieniło: transakcja nie zapisuje pliku
        return 200, None, [{"id": i, "ocena": d.get("ocena"), "wykonanie": d.get("wykonanie")}
                           for i, d in zmienione.items()]
    return rejestr.transakcja(pid, f)
