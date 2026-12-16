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
_DO_DATY = re.compile(r"\bdo (\d{1,2})\.(\d{1,2})\.(\d{4})")
_STOP = {"po", "na", "do", "dla", "od", "w", "z", "i", "przy", "za", "o", "u", "ze", "we"}
_Z_NA = re.compile(r"\bz (\d+(?:[.,]\d+)?)(?: zl)? na (\d+(?:[.,]\d+)?) zl")
_NA_DZIEN = re.compile(r"(\d+(?:[.,]\d+)?) zl (?:dziennie|na dzien|/ ?dzien)")
_WYLACZ = re.compile(r"\b(wylacz|wstrzym|zatrzym|pauz)")
_WLACZ = re.compile(r"\b(wlacz|uruchom|wznow)")
_NOWA = re.compile(r"\b(now[aey]j? kampani|now[aąy] reklam|dodaj\w* kampani|drug[aą] kampani|uruchom\w* kampani)")
_BOOST = re.compile(r"\b(promuj|promowan\w* post|boost)")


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


def wspomniane_kampanie(dane, tekst):
    """Kampanie, których nazwa (klucz) występuje w tekście; najdłuższe nazwy pierwsze."""
    t = R.K(tekst) or ""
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
        if kn and wn.startswith(kn + ":"):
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

def _ma_dzialanie(w):
    if w.get("swiatlo") not in ("czerwone", "zolte"):
        return False
    krok = (w.get("nastepny_krok") or "").strip()
    if not krok:
        return False
    n = W.norm(krok)
    if n.startswith(("obserwuj", "bez zmian", "nic pilnego")):
        return False
    otw = (w.get("liczby") or {}).get("otwarte")
    return not (isinstance(otw, str) and re.fullmatch(r"d\d+", otw))     # krok odsyła do otwartej decyzji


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


def _propozycja_z_wyniku(dane, w, teraz):
    obiekt = _obiekt_wyniku(dane, w)
    miernik = MIERNIK_REGULY.get(w["id"], "inne")
    zr = (w.get("zrodlo") or "").strip()
    teoria = "%s: %s." % (zr.rstrip("."), w.get("nazwa") or w["id"]) if zr else ""
    p = {"kiedy": _t(teraz), "zrodlo_prop": "kontrola", "regula": w["id"], "obiekt": obiekt,
         "klucz": REJ.klucz_propozycji(w["id"], obiekt), "co": _skroc(w.get("nastepny_krok")),
         "dlaczego_teoria": _skroc(teoria), "dlaczego_rynek": _skroc(w.get("wniosek")),
         "oczekiwany_efekt": _skroc(_efekt(miernik, w)), "miernik": miernik, "stan": "czeka",
         "odpowiedz_kiedy": None, "decyzja": None, "powod_odrzucenia": None,
         "zrodlo": "kontrola %s, reguła %s" % (R.dz(teraz), w["id"]), "uwagi": None}
    prog = R.parse((w.get("liczby") or {}).get("prog_oceny_dnia"))
    if prog is not None and prog > teraz:
        p["uwagi"] = "Prognoza progu oceny: %s." % R.dzien(prog)
        p["ocena_po"] = prog.strftime("%Y-%m-%d")
    wpis, blad = REJ.waliduj("propozycje", {k: v for k, v in p.items() if k != "ocena_po"})
    if blad:
        return None
    if "ocena_po" in p:
        wpis["ocena_po"] = p["ocena_po"]
    return wpis


def _zablokowany(dane, klucz, teraz):
    """Klucz z propozycją przyjętą (decyzja przed oceną albo odpowiedź w 7 dniach) albo odrzuconą w 7 dniach."""
    for p in (dane or {}).get("propozycje") or []:
        if not isinstance(p, dict) or p.get("klucz") != klucz or p.get("stan") not in ("przyjeta", "odrzucona"):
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


def propozycje_z_kontroli(dane, wynik_kontroli, teraz=None):
    """(nowe, zmienione, wygasle): nowe propozycje (bez id, niedopisane), id propozycji zaktualizowanych i id
    wygasłych. Propozycje „czeka” w dane["propozycje"] są zmieniane w miejscu (zapis robi wołający)."""
    teraz = _chwila(teraz if teraz is not None else (wynik_kontroli or {}).get("teraz"))
    dane.setdefault("propozycje", [])
    wyniki = [w for w in (wynik_kontroli or {}).get("wyniki") or [] if isinstance(w, dict) and w.get("id")]
    po_id = {w["id"]: w for w in wyniki}
    znane = {r.id for r in R.REGULY}
    kandydaci = {}
    for w in wyniki:
        if not _ma_dzialanie(w):
            continue
        p = _propozycja_z_wyniku(dane, w, teraz)
        if p is None or (p["obiekt"] and otwarta_decyzja(dane, p["obiekt"], teraz)):
            continue
        kandydaci.setdefault(p["klucz"], p)
    nowe, zmienione, wygasle = [], [], []
    wygasle_klucze = set()
    kt = _t(teraz)
    for p in dane["propozycje"]:
        if not isinstance(p, dict) or p.get("stan") != "czeka":
            continue
        powod = None
        rid = p.get("regula")
        if rid in znane and (rid not in po_id or po_id[rid].get("swiatlo") == "zielone"):
            powod = "reguła %s zielona" % rid if rid in po_id else "reguła %s nie dotyczy" % rid
        elif p.get("obiekt"):
            d = otwarta_decyzja(dane, p["obiekt"], teraz, propozycja=p.get("id"))
            if d is not None:
                powod = "otwarta decyzja %s (ocena %s)" % (d.get("id") or "", W.dzien_pl(d.get("sprawdzic_po")))
        if powod:
            p["stan"] = "wygasla"
            p["odpowiedz_kiedy"] = kt
            p["uwagi"] = _skroc(("%s " % p["uwagi"] if p.get("uwagi") else "") +
                                "Wygasła %s: %s." % (R.dz(teraz), powod))
            wygasle.append(p.get("id"))
            wygasle_klucze.add(p.get("klucz"))
            continue
        k = kandydaci.pop(p.get("klucz"), None)
        if k is not None and (k["dlaczego_rynek"] != p.get("dlaczego_rynek") or k["co"] != p.get("co")):
            p["dlaczego_rynek"], p["co"], p["kiedy"] = k["dlaczego_rynek"], k["co"], kt
            zmienione.append(p.get("id"))
    for klucz, p in kandydaci.items():
        if klucz in wygasle_klucze:
            continue          # propozycja z tym kluczem właśnie wygasła: nie wraca w tej samej kontroli
        if not _zablokowany(dane, klucz, teraz):
            nowe.append(p)
    return nowe, zmienione, wygasle


# ---------------------------------------------------------------- przyjęcie i odrzucenie

def _znajdz(dane, id_):
    for p in (dane or {}).get("propozycje") or []:
        if isinstance(p, dict) and p.get("id") == id_:
            return p
    raise Blad("Nie ma propozycji %s." % id_, 404)


def _sprawdz_czeka(p):
    if p.get("stan") != "czeka":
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
         "uwagi": "Zmienione przy przyjęciu: %s" % _skroc(p.get("co"), 400) if zmiana_co and co != p.get("co") else None}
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
    mig, _ = _suma_migawek(dict(ctx, teraz=do, _cache=None), "kontakty", od, do, kn)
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
            out.append({"tekst": seg.strip(), "kody": set(_KOD.findall(seg)), "leady": set(_LEAD.findall(seg)),
                        "pary": pary, "do": do})
    return zakaz, out


def _pasuje_wyjatek(tekst, n, w):
    if any(re.search(r"(?<!\w)%s(?!\w)" % re.escape(k), tekst) for k in w["kody"]):
        return True
    if w["leady"] and set(_LEAD.findall(tekst)) & w["leady"]:
        return True
    slowa = re.findall(r"[a-z]+", n)
    pary = {(a[:5], b[:5]) for a, b in zip(slowa, slowa[1:])}
    pary |= {(a[:5], c[:5]) for a, b, c in zip(slowa, slowa[1:], slowa[2:]) if b in _STOP}
    return bool(pary & w["pary"])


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
    wygasle = []
    for w in wyjatki:
        if _pasuje_wyjatek(tekst, n, w):
            if w["do"] is not None and t.date() > w["do"]:
                wygasle.append(w)
                continue
            return None
    uwaga = "W decyzji: %s." % ", ".join("„%s”" % x for x in dict.fromkeys(trafienia))
    if wygasle:
        uwaga += " Wyjątek z profilu był ważny do %s: %s" % (wygasle[0]["do"].strftime("%d.%m.%Y"),
                                                           wygasle[0]["tekst"])
    elif wyjatki:
        uwaga += " Nie pasuje do wyjątków właściciela: %s" % "; ".join(w["tekst"] for w in wyjatki)
    zasada = ("Zasada właściciela: %s" % zakaz) if zakaz else \
        "Bez rabatów i gratisów przy usłudze premium: uczą czekania i targowania."
    zrodlo = ("zasady właściciela w profilu; " + ZR_RABAT) if zakaz else ZR_RABAT
    return {"zasada": _skroc(zasada), "zrodlo": zrodlo, "uwaga": _skroc(uwaga)}


def _zdania(n):
    """Części decyzji (średnik, kropka kończąca zdanie, „ i ”, „ oraz ”): działanie przypisane do kampanii
    z tej samej części („Formularz z 12 na 42 zł i wyłączenie promowania elastomeru”)."""
    return [z.strip() for z in re.split(r";|\.(?!\d)| i | oraz ", n) if z.strip()]


def _dzialania(dane, decyzja, n, stan_k):
    """[{"k": kampania, "wylacz", "wlacz", "a": budżet przed|None, "b": budżet po|None}] dla kampanii decyzji
    (pole obiekt albo nazwy w treści). Bez nazwy kampanii w treści przy polu obiekt: cała treść dotyczy obiektu."""
    if decyzja.get("obiekt"):
        k = _kampania(dane, decyzja["obiekt"])
        kampanie = [k] if k else []
    else:
        kampanie = wspomniane_kampanie(dane, decyzja.get("co"))
    zdania = _zdania(n)
    out = []
    for k in kampanie:
        kn = R.K(k["nazwa"])
        moje = [z for z in zdania if kn and kn in (R.K(z) or "")]
        if not moje and decyzja.get("obiekt"):
            moje = [n]
        if not moje:
            continue
        tekst = " ".join(moje)
        wylacz = bool(_WYLACZ.search(tekst))
        a = b = None
        m = _Z_NA.search(tekst)
        if m:
            a, b = _num(m.group(1)), _num(m.group(2))
        else:
            m = _NA_DZIEN.search(tekst)
            if m:
                b = _num(m.group(1))
                a = W.liczba((stan_k.get(kn) or (None, {}))[1].get("budzet_dzienny"))
        out.append({"k": k, "wylacz": wylacz, "wlacz": bool(_WLACZ.search(tekst)) and not wylacz, "a": a, "b": b})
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
        # budżet: „z A na B zł”, inaczej „B zł dziennie” wobec budżetu kampanii przed decyzją
        if a and b is not None and abs(b - a) / a > 0.2:
            out.append({"zasada": "Budżet zmieniaj najwyżej o ok. 20% na raz; większa zmiana zaczyna naukę od nowa.",
                        "zrodlo": ZR_BUDZET,
                        "uwaga": "%s: z %s na %s dziennie (%s)." % (k["nazwa"], W.zl(a), W.zl(b),
                                                                    _znak_proc((b - a) / a * 100))})
        # zmiana kampanii przed oceną otwartej decyzji o niej
        if b is not None or dz["wylacz"] or dz["wlacz"]:
            d = otwarta_decyzja(dane, k["nazwa"], t, pomin=decyzja.get("id"))
            if d is not None and d.get("propozycja") != decyzja.get("propozycja") and R.parse(d.get("kiedy")) < t:
                out.append({"zasada": "Decyzje co 7 dni: nie zmieniaj kampanii przed oceną poprzedniej decyzji.",
                            "zrodlo": ZR_BUDZET,
                            "uwaga": _skroc("Decyzja %s z %s o %s ma ocenę %s." % (
                                d.get("id") or "", W.dzien_pl(d.get("kiedy")), k["nazwa"],
                                W.dzien_pl(d.get("sprawdzic_po"))))})

    # suma budżetów po decyzji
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
        if po > limit + 0.005 and po >= przed:
            out.append({"zasada": "Suma budżetów dziennych w limicie z kursu.", "zrodlo": ZR_SUMA,
                        "uwaga": "Po decyzji suma budżetów włączonych kampanii %s dziennie (ok. %s miesięcznie), "
                                 "limit %s." % (W.zl(po), W.zl(po * 30), W.zl(limit))})

    # nowa kampania albo promowany post przy działającej kampanii kontaktowej
    posty = [dz for dz in dzialania if dz["wlacz"] and dz["k"].get("typ") == "promowany_post"]
    nowa = any(_NOWA.search(z) and not _WYLACZ.search(z) for z in zdania) or bool(posty)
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
    if any(_BOOST.search(z) and not _WYLACZ.search(z) for z in zdania) or posty:
        out.append({"zasada": "Nie promuj postów przyciskiem Promuj, gdy celem są kontakty.", "zrodlo": ZR_BOOST,
                    "uwaga": "Promowanie optymalizuje pod zaangażowanie, nie pod zapytania."})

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
    """Migawki (bez konta) w grupach jednego obiektu: kampania z migawkami kampanii albo każda reklama osobno."""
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


def _suma_migawek(ctx, pole, od, do, kn=None):
    """(suma pola w [od, do) z migawek rozłącznych, proporcjonalnie do czasu włączenia kampanii; liczba migawek
    w oknie).
    pole „kontakty” = rozmowy + zgloszenia. Migawki narastające pomijane (bez podziału na dni)."""
    suma, ile = 0.0, 0
    for lista in _grupy_migawek(ctx, kn).values():
        kamp = lista[0].get("kamp")
        p = {"czas": R._aktywnosc(ctx, kamp) if kamp else R.Czas()}   # podział na czas włączenia kampanii
        for x in R.rozlaczne([x for x in lista if not x["m"].get("narastajaco")]):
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


def _leady_obiektu(dane, k):
    out = []
    kn = R.K(k["nazwa"]) if k else None
    kody = {R.K(r) for r in (k or {}).get("reklamy") or []}
    for lead in (dane or {}).get("leady") or []:
        if not isinstance(lead, dict):
            continue
        if k is None or R.K(lead.get("kampania")) == kn or (lead.get("kod") and R.K(lead["kod"]) in kody):
            out.append(lead)
    return out


def _doszedl_w(lead, etapy, od, do):
    for e in lead.get("etapy") or []:
        if isinstance(e, dict) and e.get("etap") in etapy:
            t = R.parse(e.get("kiedy"))
            return t is not None and od <= t < do
    return False


def _pomiar(ctx, k, od, do):
    kn = R.K(k["nazwa"]) if k else None
    leady = _leady_obiektu(ctx["dane"], k)
    l_kont = sum(1 for lead in leady if od <= (R.parse(lead.get("pierwszy_kontakt")) or datetime.datetime.min) < do)
    m_kont, ile = _suma_migawek(ctx, "kontakty", od, do, kn)
    wyd, _ = R.wydatki_w(ctx, od, do, kn)
    zas, _ = _suma_migawek(ctx, "zasieg", od, do, kn)
    kontakty = max(l_kont, int(round(m_kont)))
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


def ocena_decyzji(dane, decyzja, teraz=None, okno_dni=7):
    """{"kiedy","swiatlo","zdanie","przed","po"}: miernik decyzji w oknie przed `kiedy` i po nim (tej samej długości,
    najwyżej okno_dni, do chwili ostatnich danych). Poprawa = zielone, bez zmiany = żółte, pogorszenie = czerwone,
    przed sprawdzic_po = za_wczesnie, za mało danych albo brak migawek = brak_danych."""
    teraz = _chwila(teraz)
    out = {"kiedy": _t(teraz), "swiatlo": "brak_danych", "zdanie": "", "przed": {}, "po": {}}
    t = R.parse((decyzja or {}).get("kiedy"))
    if t is None:
        out["zdanie"] = "Decyzja bez daty: nie da się jej ocenić."
        return out
    okno = datetime.timedelta(days=okno_dni)
    sp = R.parse(decyzja.get("sprawdzic_po")) or t + okno
    wczesnie = teraz < sp
    dane = dane or {}
    k = _kampania(dane, decyzja["obiekt"]) if decyzja.get("obiekt") else None
    if k is None and not decyzja.get("obiekt"):
        wsp = wspomniane_kampanie(dane, decyzja.get("co"))
        k = wsp[0] if len(wsp) == 1 else None
    miernik = _miernik_decyzji(decyzja, k)
    ctx = {"teraz": teraz, "dane": dane, "profil": {}, "kurs": {}, "progi": {}, "limit_dzienny": None,
           "stan": R.stan_na(dane, teraz)}
    kn = R.K(k["nazwa"]) if k else None
    dd = _dane_do(ctx, kn, teraz)
    koniec = min(t + okno, teraz, dd) if dd is not None else None
    nazwa = NAZWY_MIERNIKOW[miernik] + (" (%s)" % k["nazwa"] if k else "")
    termin = "sprawdzić po %s" % W.dzien_pl(decyzja.get("sprawdzic_po")) if decyzja.get("sprawdzic_po") else \
        "ocena po %s" % R.dz(sp)
    if koniec is None or koniec <= t:
        out["swiatlo"] = "za_wczesnie" if wczesnie else "brak_danych"
        out["zdanie"] = ("Za wcześnie na ocenę (%s): brak danych po decyzji." % termin if wczesnie else
                         "Brak danych po decyzji (ostatnie dane: %s). Uzupełnij rejestr (migawki, leady) i oceń "
                         "ponownie." % (R.dz(dd) if dd else "brak"))
        return out
    L = koniec - t
    przed = _pomiar(ctx, k, t - L, t)
    po = _pomiar(ctx, k, t, t + L)
    out["przed"], out["po"] = przed, po
    dni_txt = R.dni(L.total_seconds() / 86400.0)
    a, b = przed[miernik], po[miernik]
    porownanie = "%s: %s w %s przed, %s w %s po." % (nazwa, _wartosc_tekst(miernik, a), dni_txt,
                                                     _wartosc_tekst(miernik, b), dni_txt)
    if miernik == "koszt_kontaktu":
        porownanie += " Wydane %s i %s, kontakty %d i %d." % (W.zl(przed["wydane"]), W.zl(po["wydane"]),
                                                              przed["kontakty"], po["kontakty"])
    if L < okno / 2:
        out["swiatlo"] = "za_wczesnie" if wczesnie else "brak_danych"
        out["zdanie"] = ("Za wcześnie na ocenę (%s). Na razie: %s" % (termin, porownanie) if wczesnie else
                         "Dane po decyzji tylko do %s (%s z %s): za mało do oceny. Uzupełnij rejestr (migawki, "
                         "leady) i oceń ponownie." % (R.dz(koniec), R.minuty(L.total_seconds() / 60.0),
                                                      R.dni(okno_dni)))
        return out
    migawkowy = miernik in ("kontakty", "koszt_kontaktu", "wydane", "zasieg")
    if po["migawki"] == 0 and (migawkowy or (po["kontakty_leady"] == 0 and po["ogledziny"] == 0)):
        out["swiatlo"] = "za_wczesnie" if wczesnie else "brak_danych"
        out["zdanie"] = ("Za wcześnie na ocenę (%s); brak migawek po decyzji." % termin if wczesnie else
                         "Brak migawek po decyzji (od %s): uzupełnij rejestr i oceń ponownie." % R.dz(t))
        return out
    if przed["migawki"] == 0 and migawkowy:
        out["swiatlo"] = "za_wczesnie" if wczesnie else "brak_danych"
        out["zdanie"] = "Brak migawek przed decyzją: nie ma z czym porównać. %s" % porownanie
        return out
    sw = _porownaj(miernik, przed, po)
    if wczesnie:
        out["swiatlo"] = "za_wczesnie"
        out["zdanie"] = "Za wcześnie na ocenę (%s). Na razie: %s" % (termin, porownanie)
        return out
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


def kierunek(historia, teraz=None, dni=7):
    """{"trend":"lepiej|gorzej|bez_zmian|za_malo_danych","zdanie","zmiany":[{"regula","z","na"}],
    "punkty":[{"dzien","czerwone","zolte","zielone"}]}: ostatni wpis wobec wpisu sprzed `dni` (najnowszy nie później
    niż teraz - dni, inaczej najstarszy); trend według liczby czerwonych, potem żółtych."""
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
        return {"trend": "za_malo_danych", "zdanie": "Za mało kontroli w historii, żeby ocenić kierunek (%d)." % len(wpisy),
                "zmiany": [], "punkty": punkty}
    t_ost, ost = wpisy[-1]
    granica = teraz - datetime.timedelta(days=dni)
    wcz = [x for x in wpisy[:-1] if x[0] <= granica]
    t_ref, ref = wcz[-1] if wcz else wpisy[0]
    rc = (licz(ref, "czerwone"), licz(ost, "czerwone"))
    rz = (licz(ref, "zolte"), licz(ost, "zolte"))
    if rc[1] != rc[0]:
        trend = "lepiej" if rc[1] < rc[0] else "gorzej"
    elif rz[1] != rz[0]:
        trend = "lepiej" if rz[1] < rz[0] else "gorzej"
    else:
        trend = "bez_zmian"
    r_ref, r_ost = ref.get("reguly") or {}, ost.get("reguly") or {}
    zmiany = [{"regula": rid, "z": r_ref.get(rid), "na": r_ost.get(rid)}
              for rid in sorted(set(r_ref) | set(r_ost), key=R.priorytet) if r_ref.get(rid) != r_ost.get(rid)]
    nazwy = _nazwy_regul()
    lepsze = [_male(nazwy.get(z["regula"], z["regula"])) for z in zmiany
              if z["z"] in RANGA and z["na"] in RANGA and RANGA[z["na"]] < RANGA[z["z"]]]
    gorsze = [_male(nazwy.get(z["regula"], z["regula"])) for z in zmiany
              if z["z"] in RANGA and z["na"] in RANGA and RANGA[z["na"]] > RANGA[z["z"]]]
    od = R.dz(t_ref)
    if trend == "bez_zmian":
        zdanie = "Bez zmian od %s: czerwone %d, żółte %d." % (od, rc[1], rz[1])
    else:
        zdanie = "%s niż %s: czerwone %d → %d, żółte %d → %d." % ("Lepiej" if trend == "lepiej" else "Gorzej", od,
                                                                 rc[0], rc[1], rz[0], rz[1])
    if lepsze:
        zdanie += " Poprawa: %s." % R.lista_tekst(lepsze, 4)
    if gorsze:
        zdanie += " Pogorszenie: %s." % R.lista_tekst(gorsze, 4)
    return {"trend": trend, "zdanie": _czysc(zdanie), "zmiany": zmiany, "punkty": punkty}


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

def zapisz_propozycje(rejestr, pid, wynik_kontroli, teraz=None):
    """propozycje_z_kontroli na świeżym rejestrze i zapis pod jedną blokadą.
    (kod, blad, {"nowe": [propozycje z id], "zmienione": [id], "wygasle": [id]})."""
    def f(dane):
        nowe, zm, wyg = propozycje_z_kontroli(dane, wynik_kontroli, teraz)
        dane["propozycje"].extend(nowe)
        return 200, None, {"nowe": nowe, "zmienione": zm, "wygasle": wyg}
    return rejestr.transakcja(pid, f)


def zapisz_odpowiedz(rejestr, pid, id, teraz=None, przyjac=True, co=None, sprawdzic_po=None, powod=None,
                     profil=None, kurs=None):
    """Przyjęcie (przyjac=True) albo odrzucenie propozycji z zapisem decyzji i nowego stanu propozycji pod jedną
    blokadą. (kod, blad, {"decyzja","propozycja"})."""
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
        return 200, None, {"decyzja": d, "propozycja": p}
    return rejestr.transakcja(pid, f)


def do_oceny(dane, teraz=None, dni_wstecz=30):
    """Decyzje z sprawdzic_po <= teraz (najwyżej dni_wstecz dni temu), bez wyniku, bez oceny albo z oceną
    brak_danych/za_wczesnie: [decyzja]."""
    teraz = _chwila(teraz)
    out = []
    for d in (dane or {}).get("decyzje") or []:
        if not isinstance(d, dict) or d.get("wynik"):
            continue
        sp = R.parse(d.get("sprawdzic_po"))
        if sp is None or sp > teraz or teraz - sp > datetime.timedelta(days=dni_wstecz):
            continue
        o = d.get("ocena")
        if not o or (isinstance(o, dict) and o.get("swiatlo") in ("brak_danych", "za_wczesnie")):
            out.append(d)
    return out


def zapisz_oceny(rejestr, pid, teraz=None, okno_dni=7):
    """Ocena decyzji z do_oceny i zapis pola „ocena” pod jedną blokadą. (kod, blad, [{"id","ocena"}])."""
    def f(dane):
        wynik = []
        for d in do_oceny(dane, teraz):
            o = ocena_decyzji(dane, d, teraz, okno_dni)
            if d.get("ocena") != o:
                d["ocena"] = o
                wynik.append({"id": d.get("id"), "ocena": o})
        return 200, None, wynik
    return rejestr.transakcja(pid, f)
