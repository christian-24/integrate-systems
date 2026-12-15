"""Silnik „Marketing”: kontrola kierunku (umowa w marketing/UMOWA.md, sekcja reguly.py i kontrola.py).

uruchom() ocenia rejestr regułami z reguly.REGULY, daje światło ogólne i następny krok dla właściciela.
raport_md() i zapisz_raport() zapisują wynik do marketing/raporty/kontrola-RRRR-MM-DD.md w folderze projektu.
Kontrola tylko czyta dane i proponuje: nic nie wysyła i niczego nie zmienia w reklamach.
"""
import datetime
import os
import tempfile

from . import reguly

try:
    from . import wspolne as _w
except ImportError:  # pragma: no cover
    _w = None

try:
    from . import kurs as _kurs
except Exception:  # noqa: BLE001  (moduł kursu niegotowy: progi domyślne z umowy)
    _kurs = None

DOMYSLNE_PROGI = {"koszt_rozmowy": 15, "koszt_zgloszenia": 25, "koszt_kontaktu": 25, "koszt_klienta": 250,
                  "czas_odpowiedzi_min": 15, "strona_docelowa_proc": 50, "przerwa_tresci_dni": 3,
                  "dni_bez_kontaktu": 2, "mnoznik_kosztu": 2, "min_wydatki_oceny": 50,
                  "termin_w_odpowiedzi_proc": 100, "zapytanie_ogledziny_proc": 40}
KOLEJNOSC = ("czerwone", "zolte", "brak_danych", "zielone")
NAZWY_SWIATEL = {"czerwone": "czerwone", "zolte": "żółte", "zielone": "zielone", "brak_danych": "brak danych"}
ZNAKI = {"czerwone": "🔴", "zolte": "🟡", "zielone": "🟢", "brak_danych": "⚪"}
SEKCJE = (("czerwone", "Czerwone"), ("zolte", "Żółte"), ("zielone", "Zielone"), ("brak_danych", "Brak danych"))
# fakty dla kurs.postep_celow: kpi z liczb reguł
KPI_Z_REGUL = {"czas_odpowiedzi_min": ("czas_odpowiedzi", "mediana_min"),
               "termin_w_odpowiedzi_proc": ("termin_w_odpowiedzi", "proc"),
               "zapytanie_ogledziny_proc": ("lejek", "proc"),
               "strona_docelowa_proc": ("strona_docelowa", "proc"),
               "koszt_rozmowy": ("koszt_kontaktu", "koszt_rozmowy"),
               "koszt_zgloszenia": ("koszt_kontaktu", "koszt_zgloszenia"),
               "koszt_kontaktu": ("koszt_kontaktu", "koszt_kontaktu"),
               "budzet_dzienny_suma": ("suma_budzetow", "suma_dzienna"),
               "dni_bez_kontaktu": ("brak_kontaktow", "dni_bez_kontaktu"),
               "przerwa_tresci_dni": ("przerwa_tresci", "biezaca_przerwa_dni"),
               "koszt_klienta": ("koszt_klienta", "koszt_klienta"),
               "koszt_ogledzin": ("koszt_klienta", "koszt_ogledzin")}


def _teraz(teraz):
    if teraz is None:
        if _w is not None:
            return _w.teraz()
        return datetime.datetime.now().replace(second=0, microsecond=0)
    t = reguly.parse(teraz)
    if t is None:
        raise ValueError("Nieczytelna chwila kontroli: %r" % (teraz,))
    return t


def _progi(kurs):
    if _kurs is not None and hasattr(_kurs, "progi"):
        return _kurs.progi(kurs)
    out = dict(DOMYSLNE_PROGI)
    for k, v in ((kurs or {}).get("progi") or {}).items():
        if k in out and isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0:
            out[k] = v
    return out


def _limit(profil, kurs):
    if _kurs is not None and hasattr(_kurs, "limit_dzienny"):
        return _kurs.limit_dzienny(profil, kurs)
    b = (kurs or {}).get("budzet") or {}
    if reguly.num(b.get("dzienny_limit")) is not None:
        return reguly.num(b.get("dzienny_limit"))
    for m in (b.get("miesieczny_limit"), (profil or {}).get("limit_budzetu_mies")):
        if reguly.num(m) is not None:
            return round(reguly.num(m) / 30, 2)
    return None


def kontekst(dane, profil, kurs, teraz):
    """ctx reguł: {"teraz","dane","profil","kurs","progi","limit_dzienny","stan"}."""
    dane = dane if isinstance(dane, dict) else {}
    profil = profil if isinstance(profil, dict) else {}
    kurs = kurs if isinstance(kurs, dict) else {}
    t = _teraz(teraz)
    return {"teraz": t, "dane": dane, "profil": profil, "kurs": kurs, "progi": _progi(kurs),
            "limit_dzienny": _limit(profil, kurs), "stan": reguly.stan_na(dane, t)}


def _dane_do(dane, teraz):
    """Najpóźniejsza chwila w rejestrze, nie późniejsza niż teraz."""
    chwile = []
    for m in dane.get("wskazniki") or []:
        chwile.append(reguly.parse(m.get("do")))
    for z in dane.get("zdarzenia") or []:
        chwile.append(reguly.parse(z.get("kiedy")))
    for lead in dane.get("leady") or []:
        chwile.append(reguly.parse(lead.get("pierwszy_kontakt")))
        chwile.append(reguly.parse(lead.get("pierwsza_odpowiedz")))
        for e in lead.get("etapy") or []:
            if isinstance(e, dict):
                chwile.append(reguly.parse(e.get("kiedy")))
    for x in (dane.get("tresci") or []) + (dane.get("decyzje") or []):
        if isinstance(x, dict):
            chwile.append(reguly.parse(x.get("kiedy")))
    chwile = [c for c in chwile if c is not None and c <= teraz]
    return max(chwile) if chwile else None


def _okres_kursu(kurs):
    o = (kurs or {}).get("okres") or {}
    return reguly.parse(o.get("od")), reguly.koniec(o.get("do"))


# reguły, z których liczby są KPI celów liczonymi tylko w okresie kursu
REGULY_KPI = ("czas_odpowiedzi", "termin_w_odpowiedzi", "lejek", "strona_docelowa", "koszt_kontaktu",
              "przerwa_tresci", "koszt_klienta")


def _dane_okresu(dane, od):
    """Rejestr ograniczony do okresu kursu: leady, migawki i treści od chwili od (kampanie i zdarzenia całe)."""
    out = dict(dane)
    out["leady"] = [x for x in dane.get("leady") or [] if isinstance(x, dict)
                    and (reguly.parse(x.get("pierwszy_kontakt")) or od) >= od]
    out["wskazniki"] = [x for x in dane.get("wskazniki") or [] if isinstance(x, dict)
                        and (reguly.parse(x.get("od")) or od) >= od]
    out["tresci"] = [x for x in dane.get("tresci") or [] if isinstance(x, dict)
                     and (reguly.parse(x.get("kiedy")) or od) >= od]
    return out


def _opinie(ctx, od):
    """Łączna liczba opinii z najnowszej migawki konta (pole „opinie”) w okresie."""
    najl = None
    for x in reguly.indeks(ctx)["konto"] + reguly.indeks(ctx)["mig"]:
        v = reguly.num(x["m"].get("opinie"))
        if v is None or (od is not None and x["od"] < od):
            continue
        if najl is None or x["do"] > najl[0]:
            najl = (x["do"], v, x["m"])
    return najl


def _fakty(ctx, wyniki):
    """Liczby do celów kursu ({kpi: wartość}, tylko z okresu kursu: od okres.od do teraz) i podsumowanie świateł."""
    teraz, dane = ctx["teraz"], ctx["dane"]
    out = {s: sum(1 for w in wyniki if w["swiatlo"] == s) for s in KOLEJNOSC}
    out["teraz"] = teraz.strftime("%Y-%m-%dT%H:%M")
    od, do = _okres_kursu(ctx["kurs"])
    po_id = {w["id"]: w.get("liczby") or {} for w in wyniki}
    for kpi, (rid, pole) in KPI_Z_REGUL.items():     # stan „teraz” (budżety, dni bez kontaktu)
        if rid in REGULY_KPI:
            continue
        v = po_id.get(rid, {}).get(pole)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out[kpi] = v
    if od is not None and teraz < od:
        out["okres_od"] = od.strftime("%Y-%m-%d")
        return out                                      # okres jeszcze się nie zaczął: KPI celów bez wartości
    if od is not None:
        out["okres_od"] = od.strftime("%Y-%m-%d")
        ctx_o = dict(ctx, dane=_dane_okresu(dane, od), _cache=None)
        po_id_o = {}
        for r in reguly.REGULY:
            if r.id in REGULY_KPI:
                try:
                    w = r(ctx_o)
                except Exception:  # noqa: BLE001
                    w = None
                po_id_o[r.id] = (w or {}).get("liczby") or {}
    else:
        ctx_o, po_id_o = ctx, po_id
    lista = [lead for t, lead in reguly.indeks(ctx_o)["leady"] if do is None or t < do]
    out["rozmowy_zapytania"] = len(lista)
    out["ogledziny"] = sum(1 for lead in lista if reguly.doszedl(lead, reguly.PO_OGLEDZINACH, teraz))
    out["klienci_zadatek"] = sum(1 for lead in lista if reguly.doszedl(lead, ("zadatek", "klient"), teraz))
    out["kontakty_7_dni"] = sum(1 for t, _ in reguly.indeks(ctx)["leady"] if t >= teraz - reguly.TYDZIEN)
    for kpi, (rid, pole) in KPI_Z_REGUL.items():
        if rid not in REGULY_KPI:
            continue
        v = po_id_o.get(rid, {}).get(pole)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out[kpi] = v
    op = _opinie(ctx, od)
    if op is not None:
        out["opinie"] = op[1]
        if "google" in reguly.K(op[2].get("obiekt") or "") or op[2].get("kanal") in ("google", "wizytowka"):
            out["opinie_google"] = op[1]
    return out


def uruchom(dane, profil, kurs, teraz):
    """{"teraz","dane_do","swiatlo","nastepny_krok","wyniki","liczby"}; wyniki: czerwone, żółte, brak danych,
    zielone, w każdym świetle według wpływu (reguly.PRIORYTET). Krok ogólny: najważniejsza czerwona według
    wpływu, inaczej najważniejsza żółta (otwarte decyzje i kamienie są już w krokach reguł)."""
    ctx = kontekst(dane, profil, kurs, teraz)
    wyniki = reguly.ocen(ctx)
    wyniki.sort(key=lambda w: (KOLEJNOSC.index(w["swiatlo"]), reguly.priorytet(w["id"])))
    swiatla = {w["swiatlo"] for w in wyniki}
    swiatlo = reguly.najgorsze(swiatla)
    krok = ""
    for s in ("czerwone", "zolte"):
        pierwsze = [w for w in wyniki if w["swiatlo"] == s]
        if pierwsze:
            krok = pierwsze[0]["nastepny_krok"]
            break
    if not krok:
        braki = [w for w in wyniki if w["swiatlo"] == "brak_danych"]
        krok = braki[0]["nastepny_krok"] if braki and swiatlo == "brak_danych" else \
            "Nic pilnego. Kolejna ocena za 7 dni od ostatniej zmiany."
    dd = _dane_do(ctx["dane"], ctx["teraz"])
    return {"teraz": ctx["teraz"].strftime("%Y-%m-%dT%H:%M"),
            "dane_do": dd.strftime("%Y-%m-%dT%H:%M") if dd else None,
            "swiatlo": swiatlo, "nastepny_krok": reguly.czysc(krok), "wyniki": wyniki,
            "liczby": _fakty(ctx, wyniki)}


def _data_pl(t, z_godzina=True):
    dt = reguly.parse(t)
    if dt is None:
        return "brak danych"
    s = "%d.%02d.%d" % (dt.day, dt.month, dt.year)
    if z_godzina and (dt.hour, dt.minute) != (0, 0):
        s += " %d:%02d" % (dt.hour, dt.minute)
    return s


def raport_md(wynik, projekt_nazwa):
    """Raport markdown: nagłówek, Dane do, ## Stan, potem sekcje świateł; każdy punkt z dowodami i źródłem."""
    sw = wynik.get("swiatlo") or "brak_danych"
    linie = ["# Kontrola kierunku: %s, %s" % (projekt_nazwa, _data_pl(wynik.get("teraz"), False)), "",
             "Dane do: %s" % (_data_pl(wynik["dane_do"]) if wynik.get("dane_do") else "brak danych w rejestrze"), "",
             "## Stan", "",
             "- Światło: %s %s" % (ZNAKI.get(sw, ""), NAZWY_SWIATEL.get(sw, sw)),
             "- Następny krok: %s" % (wynik.get("nastepny_krok") or "brak"),
             "- Reguły: %s" % ", ".join("%s %d" % (NAZWY_SWIATEL[s], sum(1 for w in wynik.get("wyniki") or []
                                                                         if w.get("swiatlo") == s))
                                        for s in KOLEJNOSC)]
    for s, tytul in SEKCJE:
        lista = [w for w in wynik.get("wyniki") or [] if w.get("swiatlo") == s]
        if not lista:
            continue
        linie += ["", "## %s" % tytul]
        for w in lista:
            linie += ["", "### %s" % w.get("nazwa", w.get("id")), "", w.get("wniosek") or ""]
            dowody = w.get("dowody") or []
            if dowody:
                linie.append("")
                linie += ["- %s" % d for d in dowody]
            linie.append("")
            if s != "zielone" and w.get("nastepny_krok"):
                linie.append("Następny krok: %s  " % w["nastepny_krok"])
            linie.append("Źródło: %s" % w.get("zrodlo", ""))
    return reguly.czysc("\n".join(linie).rstrip() + "\n")


def _zapis_atomowy(sciezka, tekst):
    katalog = os.path.dirname(sciezka)
    fd, tmp = tempfile.mkstemp(dir=katalog, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(tekst)
        try:
            mode = os.stat(sciezka).st_mode & 0o7777
        except OSError:
            umask = os.umask(0)
            os.umask(umask)
            mode = 0o666 & ~umask
        os.chmod(tmp, mode)
        os.replace(tmp, sciezka)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def zapisz_raport(folder, wynik, nazwa):
    """Zapisuje raport do <folder>/marketing/raporty/kontrola-RRRR-MM-DD.md (data z wynik["teraz"]),
    nadpisuje raport z tego dnia. Zwraca ścieżkę."""
    t = reguly.parse(wynik.get("teraz")) or _teraz(None)
    katalog = os.path.join(os.path.realpath(folder), "marketing", "raporty")
    os.makedirs(katalog, exist_ok=True)
    sciezka = os.path.join(katalog, "kontrola-%s.md" % t.strftime("%Y-%m-%d"))
    _zapis_atomowy(sciezka, raport_md(wynik, nazwa))
    return sciezka
