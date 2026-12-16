"""Silnik „Marketing”: katalog reguł kontroli kierunku (umowa w marketing/UMOWA.md, sekcja reguly.py).

Reguła = funkcja (ctx) -> Wynik | None z atrybutami id, nazwa, zrodlo. None: reguła nie dotyczy projektu.
ctx = {"teraz": datetime, "dane": rejestr, "profil", "kurs", "progi", "limit_dzienny", "stan": stan_kampanii(teraz)}.
Wynik = {"id","nazwa","swiatlo","wniosek","dowody","nastepny_krok","zrodlo","liczby"}.

Reguły są ogólne (dowolna firma). Progi tylko z ctx["progi"], limit budżetu tylko z ctx["limit_dzienny"].
Kroki są dla właściciela: silnik niczego nie zmienia w reklamach i nic nie wysyła.
PRIORYTET: kolejność reguł według wpływu (domknięcie, dopływ, koszt, reszta); według niej kontrola wybiera krok.
Indeksy danych (migawki po kampanii, leady, zdarzenia) liczone raz na ctx (ctx["_cache"]), bez pętli O(n²).
"""
import bisect
import datetime
import functools
import statistics

try:
    from . import wspolne as _w
except ImportError:  # pragma: no cover  (uruchomienie poza pakietem)
    _w = None

try:
    from . import rejestr as _rejestr
except Exception:  # noqa: BLE001  (moduł rejestru niegotowy: własne odtworzenie stanu)
    _rejestr = None

SWIATLA = ("czerwone", "zolte", "brak_danych", "zielone")
KONTAKTOWE = ("rozmowy", "zgloszenia", "polaczenia")
ETAPY = ("zapytanie", "wycena", "termin", "ogledziny", "zadatek", "klient")
PO_OGLEDZINACH = ("ogledziny", "zadatek", "klient")
ZAMKNIETE = ("klient", "stracony")
DZIEN = datetime.timedelta(days=1)
TYDZIEN = datetime.timedelta(days=7)
MYSLNIKI = ("–", "—")
SPOTKANIE = "oględziny"
RYTM_DNI = (1, 3, 7, 14)

# kolejność według wpływu na klientów: domknięcie i follow-up, dopływ kontaktów, koszt i budżet, reszta
PRIORYTET = ["follow_up", "termin_w_odpowiedzi", "lejek", "czas_odpowiedzi", "martwy_okres",
             "kanal_wylaczony", "brak_kontaktow",
             "koszt_kontaktu", "koszt_klienta", "suma_budzetow",
             "kamienie_decyzje", "zmiany_agenta", "rozproszenie", "strona_docelowa", "wlaczona_bez_emisji",
             "czeste_zmiany", "przerwa_tresci"]


# ---------------------------------------------------------------- czas i liczby

@functools.lru_cache(maxsize=65536)
def _parse_tekst(t):
    if _w is not None:
        return _w.parse_kiedy(t)
    try:
        return datetime.datetime.fromisoformat(t.strip())
    except ValueError:
        return None


def parse(t):
    if isinstance(t, str):
        return _parse_tekst(t)
    if _w is not None:
        return _w.parse_kiedy(t)
    if t is None:
        return None
    if isinstance(t, datetime.datetime):
        return t
    if isinstance(t, datetime.date):
        return datetime.datetime(t.year, t.month, t.day)
    return None


def _sam_dzien(t):
    if _w is not None and hasattr(_w, "sam_dzien"):
        return _w.sam_dzien(t)
    return isinstance(t, str) and len(t.strip()) == 10


def koniec(t):
    """Koniec okresu: sam dzień „do” obejmuje cały dzień (następna północ)."""
    dt = parse(t)
    if dt is None:
        return None
    return dt + DZIEN if _sam_dzien(t) else dt


def num(x):
    if _w is not None:
        return _w.liczba(x)
    if x is None or isinstance(x, bool):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def zl(x):
    if _w is not None and hasattr(_w, "zl"):
        return _w.zl(x)
    v = round(float(x), 2)
    return ("%d zł" % v) if v == int(v) else ("%.2f zł" % v).replace(".", ",")


def proc(x):
    if _w is not None and hasattr(_w, "proc"):
        return _w.proc(x)
    return "%d%%" % round(float(x))


def dz(dt):
    """„10.12 21:30” albo „10.12” (północ)."""
    if _w is not None and hasattr(_w, "dzien_pl"):
        return _w.dzien_pl(dt)
    s = "%d.%02d" % (dt.day, dt.month)
    return s if (dt.hour, dt.minute) == (0, 0) else "%s %d:%02d" % (s, dt.hour, dt.minute)


def dzien(dt):
    """Sam dzień „21.12” (bez godziny)."""
    return "%d.%02d" % (dt.day, dt.month)


def liczba_pl(x, miejsca=1):
    v = round(float(x), miejsca)
    return ("%d" % v) if v == int(v) else ("%.*f" % (miejsca, v)).replace(".", ",")


def dni(x):
    """„1 dzień”, „5 dni”, „4,8 dnia”."""
    v = round(float(x), 1)
    if v == int(v):
        return "1 dzień" if int(v) == 1 else "%d dni" % v
    return "%s dnia" % liczba_pl(v)


def minuty(m):
    m = int(round(m))
    if m < 60:
        return "%d min" % m
    h, r = divmod(m, 60)
    if h >= 48:
        return "%s (%d min)" % (dni(m / 1440.0), m)
    return ("%d h" % h) if not r else "%d h %d min" % (h, r)


def odm(n, jeden, kilka, wiele):
    n = abs(int(n))
    if n == 1:
        return jeden
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return kilka
    return wiele


def z_przed(n):
    """„z” albo „ze” przed liczbą (ze 157, ze 7, z 48)."""
    n = abs(int(n))
    if n >= 1000:
        t = n // 1000
        return "z" if t == 1 else z_przed(t)
    if n >= 100:
        return "ze" if n // 100 in (1, 6, 7) else "z"
    if n >= 20:
        return "ze" if n // 10 in (6, 7) else "z"
    return "ze" if n in (6, 7, 16, 17) else "z"


def okres_tekst(od, do_raw):
    """„7-13.12”, „15.12”, „28.11-3.12”, „15.12 do 16:00”."""
    a = parse(od)
    b = parse(do_raw)
    if a is None or b is None:
        return "okres nieznany"
    godz = "" if _sam_dzien(do_raw) or (b.hour, b.minute) == (0, 0) else " do %d:%02d" % (b.hour, b.minute)
    if a.date() == b.date():
        return "%d.%02d%s" % (a.day, a.month, godz)
    if a.month == b.month:
        return "%d-%d.%02d%s" % (a.day, b.day, b.month, godz)
    return "%d.%02d-%d.%02d%s" % (a.day, a.month, b.day, b.month, godz)


def czysc(tekst):
    if _w is not None and hasattr(_w, "bez_myslnikow"):
        return _w.bez_myslnikow(tekst, " - ")     # długi myślnik bywa tylko w danych (nazwy kampanii)
    s = "" if tekst is None else str(tekst)
    for m in MYSLNIKI:
        s = s.replace(m, "-")
    return s


def _krotko(tekst, n=90):
    s = " ".join(str(tekst or "").split()).rstrip(".")
    return s if len(s) <= n else s[:n - 3].rstrip() + "..."


def i_inne(reszta):
    """„ i 3 inne”, „ i 1 inny”, „ i 12 innych” (dopisek obciętej listy); pusty, gdy nic nie obcięto."""
    return "" if reszta <= 0 else " i %d %s" % (reszta, odm(reszta, "inny", "inne", "innych"))


def lista_tekst(elementy, n=8, sep=", "):
    """Pierwsze n elementów połączonych sep, zawsze z dopiskiem „i N innych”, gdy lista obcięta."""
    elementy = [str(e) for e in elementy]
    return sep.join(elementy[:n]) + i_inne(len(elementy) - n)


def _obetnij(dowody, n, czego):
    """Najwyżej n dowodów; przy obcięciu ostatni wiersz mówi, ilu pominięto („I 3 inne obiekty pominięte.”)."""
    if len(dowody) <= n:
        return list(dowody)
    reszta = len(dowody) - (n - 1)
    return list(dowody[:n - 1]) + ["I %d %s (lista obcięta)." % (reszta, {"obiektów": odm(
        reszta, "inny obiekt", "inne obiekty", "innych obiektów")}.get(czego, czego))]


def lista_id(leady_, n=8):
    ids = [str(x.get("id")) for x in leady_ if x.get("id")]
    if not ids:
        return "leady bez numeru"
    return lista_tekst(ids, n)


def dzien_wpisu(raw):
    """Data wpisu do tekstu: sam dzień („10.12”) dla wpisu z samą datą, inaczej „10.12 21:30”; nigdy koniec dnia
    przesunięty na następną północ ani godzina z chwili raportu."""
    if _w is not None and hasattr(_w, "dzien_pl"):
        return _w.dzien_pl(raw)
    dt = parse(raw)
    return dz(dt) if dt else ""


def termin_wyslania(teraz):
    """Termin zaległej wiadomości: „dziś”, a przy kontroli od 18:00 „jutro do 10:00”."""
    return "dziś" if teraz.hour < 18 else "jutro do 10:00"


# ---------------------------------------------------------------- leady: kolejność i uzgodniony kontakt

def _ranga_etapu(etap):
    """Zaawansowanie etapu do kolejności kontaktu: wycena i termin razem, przed zapytaniem."""
    return {"zapytanie": 0, "wycena": 1, "termin": 1, "ogledziny": 2, "zadatek": 3}.get(etap, 0)


def kolejnosc_leadow(leady_, teraz):
    """Leady do kontaktu według dokumentów sprzedaży: najpierw najbardziej zaawansowany etap (wycena albo termin
    przed zapytaniem), potem wartość malejąco, potem najnowsza ostatnia wiadomość; numer na końcu (stabilnie)."""
    def klucz(lead):
        ost = parse(lead.get("ostatnia_wiadomosc")) or parse(lead.get("pierwszy_kontakt")) or datetime.datetime.min
        nr = str(lead.get("id") or "").lstrip("#")
        return (-_ranga_etapu(etap_na(lead, teraz)), -(num(lead.get("wartosc")) or 0.0),
                -ost.timestamp() if ost != datetime.datetime.min else 0.0, int(nr) if nr.isdigit() else 0)
    return sorted(leady_, key=klucz)


def odlozony(lead, teraz):
    """Chwila uzgodnionego następnego kontaktu, gdy jest po teraz (lead czeka na nią); inaczej None."""
    t = parse(lead.get("nastepny_kontakt"))
    return t if t is not None and t > teraz else None


def tekst_odlozonych(leady_):
    """„#3: kontakt 2.01” dla leadów z uzgodnionym późniejszym kontaktem."""
    return "; ".join("%s: kontakt %s" % (l.get("id") or "lead", dzien_wpisu(l.get("nastepny_kontakt")))
                     for l in leady_)


# ---------------------------------------------------------------- progi i kurs

def prog(ctx, nazwa, domyslny=None):
    v = num((ctx.get("progi") or {}).get(nazwa))
    return domyslny if v is None else v


def z_kursu(ctx, nazwa):
    return nazwa in (((ctx.get("kurs") or {}).get("progi")) or {})


def dopisek_progu(ctx, *nazwy):
    """„ (próg domyślny silnika)”, gdy kurs nie ustawia któregoś z progów."""
    return "" if all(z_kursu(ctx, n) for n in nazwy) else " (próg domyślny silnika)"


def spotkanie(ctx):
    """Nazwa etapu ogledziny w tekstach (kurs.etap_spotkania, domyślnie „oględziny”)."""
    s = (ctx.get("kurs") or {}).get("etap_spotkania")
    return s.strip() if isinstance(s, str) and s.strip() else SPOTKANIE


def do_spotkania(ctx):
    s = spotkanie(ctx)
    return "do oględzin" if s == SPOTKANIE else "do etapu „%s”" % s


def bez_spotkania(ctx):
    s = spotkanie(ctx)
    return "bez oględzin" if s == SPOTKANIE else "bez etapu „%s”" % s


# ---------------------------------------------------------------- dane rejestru

@functools.lru_cache(maxsize=65536)
def _klucz(nazwa):
    if _w is not None and hasattr(_w, "klucz_nazwy"):
        return _w.klucz_nazwy(nazwa)
    return " ".join(nazwa.lower().split())


def K(nazwa):
    """Klucz nazwy do porównań (bez wielkości liter, polskich znaków i różnic w myślnikach), jak w rejestrze."""
    if nazwa is None:
        return None
    return _klucz(str(nazwa))


def _kampanie(dane):
    return [k for k in (dane.get("kampanie") or []) if isinstance(k, dict) and k.get("nazwa")]


def kontaktowa(k):
    d = k.get("daje_kontakty")
    if d is not None:
        return bool(d)
    return k.get("cel") in KONTAKTOWE


def stan_na(dane, kiedy):
    """Stan kampanii na chwilę: rejestr.stan_kampanii, a bez modułu rejestru własne odtworzenie ze zdarzeń."""
    if _rejestr is not None and hasattr(_rejestr, "stan_kampanii"):
        return _rejestr.stan_kampanii(dane, kiedy)
    kiedy = parse(kiedy)
    out = {}
    zd = sorted(((parse(z.get("kiedy")), z) for z in dane.get("zdarzenia") or [] if parse(z.get("kiedy"))),
                key=lambda x: x[0])
    for k in _kampanie(dane):
        s = {"stan": k.get("stan") or "wyl", "budzet_dzienny": num(k.get("budzet_dzienny")) or 0.0,
             "kanal": k.get("kanal"), "cel": k.get("cel"), "przekaz": k.get("przekaz"),
             "daje_kontakty": kontaktowa(k)}
        kn = K(k["nazwa"])
        for t, z in zd:
            if t > kiedy:
                break
            if K(z.get("obiekt")) != kn:
                continue
            if z.get("pole") == "stan" and z.get("na") in ("wl", "wyl"):
                s["stan"] = z["na"]
            elif z.get("pole") == "budzet_dzienny" and num(z.get("na")) is not None:
                s["budzet_dzienny"] = num(z["na"])
            elif z.get("pole") == "cel" and z.get("na"):
                s["cel"] = z["na"]
        start, kon = parse(k.get("start")), koniec(k.get("koniec"))
        if (start and kiedy < start) or (kon and kiedy >= kon):
            s["stan"] = "wyl"
        out[k["nazwa"]] = s
    return out


def _wlaczone(stan):
    return {n: s for n, s in (stan or {}).items() if s.get("stan") == "wl"}


def migawki(dane, teraz=None):
    """Migawki z czasem: [{"m": wpis, "od": dt, "do": dt (koniec okresu), "dl": timedelta}] bez przyszłych."""
    out = []
    for m in dane.get("wskazniki") or []:
        if not isinstance(m, dict):
            continue
        a, b = parse(m.get("od")), koniec(m.get("do"))
        if a is None or b is None or b < a:
            continue
        # migawka z „do” po chwili kontroli (np. „dziś do 20:10” przy kontroli o 12:00) to dane z przyszłości
        if teraz is not None and (a > teraz or parse(m.get("do")) > teraz):
            continue
        out.append({"m": m, "od": a, "do": b, "dl": b - a})
    return out


def kontakty_m(m, pole=None):
    """Kontakty migawki: rozmowy + zgloszenia (albo jedno pole); None, gdy obu brak."""
    pola = (pole,) if pole else ("rozmowy", "zgloszenia")
    vals = [num(m.get(p)) for p in pola]
    vals = [v for v in vals if v is not None]
    return sum(vals) if vals else None


def zachodzi(a_od, a_do, b_od, b_do):
    return a_od < b_do and b_od < a_do


def rozlaczne(lista):
    """Okresy bez nachodzenia: przy nachodzeniu wygrywa narastająca, potem dłuższy okres, potem nowszy.
    Jedno sortowanie i wyszukiwanie binarne wśród wybranych (rozłącznych, w kolejności początku)."""
    starty, wybrane = [], []
    for x in sorted(lista, key=lambda x: (bool(x["m"].get("narastajaco")), x["dl"], x["do"]), reverse=True):
        a, b = x["od"], x["do"]
        i = bisect.bisect_left(starty, a)
        j = i - 1
        kolizja = False
        while j >= 0:                                   # wcześniejsze (przy równych początkach kilka)
            if wybrane[j]["do"] > a and zachodzi(a, b, wybrane[j]["od"], wybrane[j]["do"]):
                kolizja = True
                break
            if starty[j] < a:
                break
            j -= 1
        j = i
        while not kolizja and j < len(wybrane) and wybrane[j]["od"] < b:
            if zachodzi(a, b, wybrane[j]["od"], wybrane[j]["do"]):
                kolizja = True
            j += 1
        if not kolizja:
            starty.insert(i, a)
            wybrane.insert(i, x)
    return wybrane


def leady(dane, teraz=None):
    out = []
    for lead in dane.get("leady") or []:
        if not isinstance(lead, dict):
            continue
        t = parse(lead.get("pierwszy_kontakt"))
        if t is None or (teraz is not None and t > teraz):
            continue
        out.append((t, lead))
    return sorted(out, key=lambda x: x[0])


def zdarzenia(dane, teraz=None):
    out = []
    for z in dane.get("zdarzenia") or []:
        if not isinstance(z, dict):
            continue
        t = parse(z.get("kiedy"))
        if t is None or (teraz is not None and t > teraz):
            continue
        out.append((t, z))
    return sorted(out, key=lambda x: x[0])


def _historia(lead):
    out = []
    for i, e in enumerate(lead.get("etapy") or []):
        if isinstance(e, dict) and e.get("etap"):
            t = parse(e.get("kiedy"))
            if t is not None:
                out.append((t, i, e["etap"]))
    return out


def etap_na(lead, teraz=None):
    """Etap leada na chwilę teraz z historii „etapy” (kiedy <= teraz); bez historii pole „etap”."""
    hist = _historia(lead)
    etap = lead.get("etap") or "zapytanie"
    if not hist or teraz is None:
        return etap
    przed = [h for h in hist if h[0] <= teraz]
    if not przed:
        return "zapytanie"
    if etap not in {h[2] for h in hist} and len(przed) == len(hist):
        return etap                                     # bieżący etap bez daty, późniejszy niż historia
    return max(przed, key=lambda h: (h[0], h[1]))[2]


def doszedl(lead, etapy, teraz=None):
    """Czy lead doszedł do któregoś z etapów (na chwilę teraz, z historii)."""
    if etap_na(lead, teraz) in etapy:
        return True
    return any(e in etapy and (teraz is None or t <= teraz) for t, _, e in _historia(lead))


def _slowa_kontaktu(cel, biernik=False):
    """(1, 2-4, 5+) dla liczby kontaktów; biernik dla „za N …” (za 1 rozmowę)."""
    s = {"zgloszenia": ("zgłoszenie", "zgłoszenia", "zgłoszeń"),
         "rozmowy": ("rozmowa", "rozmowy", "rozmów"),
         "polaczenia": ("połączenie", "połączenia", "połączeń")}.get(cel, ("kontakt", "kontakty", "kontaktów"))
    if biernik and cel == "rozmowy":
        s = ("rozmowę",) + s[1:]
    return s


def ile(n, cel, biernik=False):
    n = int(round(n))
    return "%d %s" % (n, odm(n, *_slowa_kontaktu(cel, biernik)))


# ---------------------------------------------------------------- indeksy (raz na ctx)

def _cache(ctx):
    c = ctx.get("_cache")
    if c is None or c.get("_dane") is not ctx.get("dane") or c.get("_teraz") != ctx.get("teraz"):
        c = ctx["_cache"] = {"_dane": ctx.get("dane"), "_teraz": ctx.get("teraz")}
    return c


def _kod_migawki(m):
    """Kod reklamy migawki: pole „kod”, inaczej pierwsze słowo nazwy („F1 Drzwi od 1590” → F1)."""
    if m.get("kod"):
        return K(m["kod"])
    o = str(m.get("obiekt") or "").split()
    return K(o[0]) if o else None


def indeks(ctx):
    """Migawki, leady i zdarzenia pogrupowane raz: kampania → migawki kampanii i jej reklam (po kodzie)."""
    c = _cache(ctx)
    if "idx" in c:
        return c["idx"]
    dane, teraz = ctx["dane"], ctx["teraz"]
    kampanie = _kampanie(dane)
    nazwy = {K(k["nazwa"]): k for k in kampanie}
    kod_kampanii = {}
    for k in kampanie:
        for r in k.get("reklamy") or []:
            kod_kampanii.setdefault(K(r), K(k["nazwa"]))
    mig = migawki(dane, teraz)
    kamp, rekl, luzne, konto = {}, {}, {}, []
    for x in mig:
        m = x["m"]
        p, o = m.get("poziom"), K(m.get("obiekt"))
        x["o"] = o
        if p == "kampania":
            kamp.setdefault(o, []).append(x)
            x["kamp"] = o
        elif p in ("reklama", "post"):
            kk = kod_kampanii.get(o) or kod_kampanii.get(_kod_migawki(m)) or (o if o in nazwy else None)
            x["kamp"] = kk
            if kk:
                rekl.setdefault(kk, []).append(x)
            else:
                luzne.setdefault((p, o), []).append(x)
        else:
            konto.append(x)
    ld = leady(dane, teraz)
    po_kamp = {}
    for t, lead in ld:
        if lead.get("kampania"):
            po_kamp.setdefault(K(lead["kampania"]), []).append(t)
    zd = zdarzenia(dane, teraz)
    zd_ob = {}
    for t, z in zd:
        zd_ob.setdefault(K(z.get("obiekt")), []).append((t, z))
    c["idx"] = idx = {"najnowszy": najnowszy_fakt(dane), "mig": mig, "kampanie": nazwy, "kamp": kamp, "rekl": rekl, "luzne": luzne, "konto": konto,
                      "leady": ld, "leady_t": [t for t, _ in ld], "leady_kamp": po_kamp, "zd": zd, "zd_ob": zd_ob}
    return idx


def najnowszy_fakt(dane):
    """Najpóźniejsza chwila w rejestrze (bez względu na chwilę kontroli): stan pól bez daty (np. „szkic”)
    odnosi się do tej chwili."""
    chwile = []
    for rodzaj, pola in (("wskazniki", ("do",)), ("zdarzenia", ("kiedy",)), ("decyzje", ("kiedy",)),
                         ("tresci", ("kiedy",)), ("leady", ("pierwszy_kontakt", "pierwsza_odpowiedz",
                                                            "ostatnia_wiadomosc"))):
        for x in dane.get(rodzaj) or []:
            if isinstance(x, dict):
                chwile.extend(parse(x.get(p)) for p in pola)
                if rodzaj == "leady":
                    chwile.extend(t for t, _, _ in _historia(x))
    chwile = [c for c in chwile if c is not None]
    return max(chwile) if chwile else None


def _ile_w(lista_t, od, do):
    """Liczba chwil z posortowanej listy w [od, do)."""
    return bisect.bisect_left(lista_t, do) - bisect.bisect_left(lista_t, od)


def migawki_obiektu(ctx, kn):
    """Wszystkie migawki kampanii kn: poziom kampania i jej reklamy (po kodzie albo nazwie)."""
    idx = indeks(ctx)
    return idx["kamp"].get(kn, []) + idx["rekl"].get(kn, [])


def migawki_kampanii(ctx, k):
    """Migawki poziomu kampania tej kampanii; bez nich suma migawek jej reklam z tego samego okresu."""
    c = _cache(ctx).setdefault("mk", {})
    kn = K(k["nazwa"])
    if kn in c:
        return c[kn]
    idx = indeks(ctx)
    if idx["kamp"].get(kn):
        c[kn] = idx["kamp"][kn]
        return c[kn]
    grupy = {}
    for x in idx["rekl"].get(kn, []):
        klucz = (x["od"], x["do"], bool(x["m"].get("narastajaco")))
        g = grupy.setdefault(klucz, {"m": {"narastajaco": klucz[2], "od": x["m"].get("od"),
                                           "do": x["m"].get("do"), "obiekt": k["nazwa"]},
                                     "od": x["od"], "do": x["do"], "dl": x["dl"]})
        for p in ("wydane", "klikniecia", "wyswietlenia_strony", "rozmowy", "zgloszenia", "wyswietlenia"):
            v = num(x["m"].get(p))
            if v is not None:
                g["m"][p] = (num(g["m"].get(p)) or 0.0) + v
    c[kn] = list(grupy.values())
    return c[kn]


# ---------------------------------------------------------------- wydatki w okresie

class Czas:
    """Miara czasu obiektu: sekundy, w których kampania była włączona (start, zdarzenia stanu, koniec).
    Bez kampanii albo przy migawce z samych okresów wyłączenia: zwykłe sekundy. Suma prefiksowa i bisect."""

    def __init__(self, przedzialy=None):
        self.st, self.kon, self.cum = [], [], [0.0]
        for a, b in przedzialy or []:
            self.st.append(a)
            self.kon.append(b)
            self.cum.append(self.cum[-1] + _sek(b - a))
        self.pelny = przedzialy is None

    def _f(self, t):
        i = bisect.bisect_right(self.st, t) - 1
        if i < 0:
            return 0.0
        return self.cum[i] + max(0.0, _sek(min(t, self.kon[i]) - self.st[i]))

    def ile(self, a, b):
        if b <= a:
            return 0.0
        if self.pelny:
            return _sek(b - a)
        return self._f(b) - self._f(a)


def _aktywnosc(ctx, kn):
    """Przedziały włączenia kampanii kn (od startu, według zdarzeń stanu, do końca); None bez kampanii."""
    c = _cache(ctx).setdefault("akt", {})
    if kn in c:
        return c[kn]
    k = indeks(ctx)["kampanie"].get(kn)
    if not k:
        c[kn] = Czas()
        return c[kn]
    start = parse(k.get("start")) or datetime.datetime.min
    kon = koniec(k.get("koniec")) or datetime.datetime.max
    stan = (k.get("stan") or "wl") == "wl"
    przedzialy, od = [], start if stan else None
    for t, z in indeks(ctx)["zd_ob"].get(kn, []):
        if z.get("pole") != "stan" or z.get("na") not in ("wl", "wyl") or t < start or t >= kon:
            continue
        if z["na"] == "wl" and od is None:
            od = t
        elif z["na"] == "wyl" and od is not None:
            if t > od:
                przedzialy.append((od, t))
            od = None
    if od is not None and kon > od:
        przedzialy.append((od, kon))
    c[kn] = Czas(przedzialy)
    return c[kn]


def _przygotuj(lista, czas=None):
    """Migawki jednego obiektu do liczenia wydatków: rozłączne zwykłe (posortowane) i narastające;
    czas: miara czasu włączenia kampanii (wydatki rozkładane tylko na czas, gdy kampania była włączona)."""
    zwykle = rozlaczne([x for x in lista if num(x["m"].get("wydane")) is not None and not x["m"].get("narastajaco")])
    nar = rozlaczne([x for x in lista if num(x["m"].get("wydane")) is not None and x["m"].get("narastajaco")])
    return {"zw": zwykle, "starty": [x["od"] for x in zwykle], "nar": nar, "czas": czas or Czas()}


def _sek(td):
    return td.total_seconds()


def _miara(p, a, b, x):
    """Długość [a, b) w czasie włączenia; gdy migawka x wypada cała poza włączeniem, zwykłe sekundy."""
    if p["czas"].ile(x["od"], x["do"]) > 0:
        return p["czas"].ile(a, b)
    return _sek(b - a) if b > a else 0.0


def _pokrycie(p, od, do):
    """(długość, kwota) zwykłych migawek w [od, do), przycięte proporcjonalnie do czasu włączenia."""
    i = max(0, bisect.bisect_left(p["starty"], od) - 1)
    sek, kw = 0.0, 0.0
    zw = p["zw"]
    while i < len(zw) and zw[i]["od"] < do:
        x = zw[i]
        i += 1
        if not zachodzi(x["od"], x["do"], od, do):
            continue
        dl = _miara(p, x["od"], x["do"], x) or 1.0
        czesc = _miara(p, max(x["od"], od), min(x["do"], do), x)
        sek += czesc
        kw += num(x["m"]["wydane"]) * max(0.0, min(1.0, czesc / dl))
    return sek, kw


def _wydatki_obiektu(p, od, do):
    """Wydatki obiektu w [od, do): zwykłe migawki przycięte proporcjonalnie; narastająca dokłada resztę
    (jej kwota minus zwykłe w jej okresie) rozłożoną na czas, którego zwykłe nie pokrywają. (kwota, ile migawek)."""
    sek, kw = _pokrycie(p, od, do)
    ile_m = sum(1 for x in p["zw"] if zachodzi(x["od"], x["do"], od, do))
    for c in p["nar"]:
        if not zachodzi(c["od"], c["do"], od, do):
            continue
        c_sek, c_kw = _pokrycie(p, c["od"], c["do"])
        reszta = max(0.0, num(c["m"]["wydane"]) - c_kw)
        wolne = _miara(p, c["od"], c["do"], c) - c_sek
        if reszta <= 0 or wolne <= 0:
            continue
        a, b = max(c["od"], od), min(c["do"], do)
        w_sek, _ = _pokrycie(p, a, b)
        wolne_okna = max(0.0, _miara(p, a, b, c) - w_sek)
        kw += reszta * min(1.0, wolne_okna / wolne)
        ile_m += 1
    return kw, ile_m


def _obiekty_wydatkow(ctx):
    """{klucz: (nazwa, kampania|None, przygotowane migawki)}: kampania z migawkami kampanii albo każda jej reklama
    osobno; reklamy bez kampanii osobno; konto pominięte (bez dublowania reklam i kampanii)."""
    c = _cache(ctx)
    if "ow" in c:
        return c["ow"]
    idx = indeks(ctx)
    out = {}
    for kn, lista in idx["kamp"].items():
        out[("k", kn)] = (lista[0]["m"].get("obiekt"), kn, _przygotuj(lista, _aktywnosc(ctx, kn)))
    for kn, lista in idx["rekl"].items():
        if kn in idx["kamp"]:
            continue
        po = {}
        for x in lista:
            po.setdefault(x["o"], []).append(x)
        for o, l2 in po.items():
            out[("r", kn, o)] = (l2[0]["m"].get("obiekt"), kn, _przygotuj(l2, _aktywnosc(ctx, kn)))
    for (p, o), lista in idx["luzne"].items():
        out[("l", p, o)] = (lista[0]["m"].get("obiekt"), None, _przygotuj(lista))
    c["ow"] = out
    return out


def wydatki_w(ctx, od, do, kampania=None):
    """Wydatki w [od, do) (od None: od początku): suma obiektów, opcjonalnie tylko kampanii (klucz K).
    (kwota, ile migawek)."""
    od = od or datetime.datetime.min
    suma, ile_m = 0.0, 0
    for _, (_, kn, p) in _obiekty_wydatkow(ctx).items():
        if kampania is not None and kn != kampania:
            continue
        kw, n = _wydatki_obiektu(p, od, do)
        suma += kw
        ile_m += n
    return suma, ile_m


LUKA_MIGAWEK = datetime.timedelta(hours=12)


def luki_migawek(ctx, od, do):
    """Kampanie z budżetem, które w [od, do) były włączone dłużej niż LUKA_MIGAWEK bez migawek wydatków
    (poziom kampania albo jej reklamy): suma wydatków w tym okresie jest niepełna. Lista nazw."""
    od = od or datetime.datetime.min
    out = []
    for kn, k in indeks(ctx)["kampanie"].items():
        budzety = [num(k.get("budzet_dzienny")) or 0.0] + [num(z.get("na")) or 0.0 for _, z in indeks(ctx)["zd_ob"].get(kn, [])
                                                           if z.get("pole") == "budzet_dzienny"]
        if max(budzety) <= 0:
            continue
        czas = _aktywnosc(ctx, kn)
        if czas.pelny:
            continue
        wlaczona = []
        for a, b in zip(czas.st, czas.kon):
            a, b = max(a, od), min(b, do)
            if b > a:
                wlaczona.append((a, b))
        if not wlaczona:
            continue
        pokryte = sorted((x["od"], x["do"]) for x in migawki_obiektu(ctx, kn) if num(x["m"].get("wydane")) is not None)
        luka = datetime.timedelta(0)
        for a, b in wlaczona:
            t = a
            for p_od, p_do in pokryte:
                if p_do <= t:
                    continue
                if p_od >= b:
                    break
                if p_od > t:
                    luka += p_od - t
                t = max(t, p_do)
                if t >= b:
                    break
            if t < b:
                luka += b - t
        if luka > LUKA_MIGAWEK:
            out.append(k["nazwa"])
    return sorted(out)


def dopisek_luk(ctx, od, do):
    """„; suma niepełna: brak migawek dla A, B” albo pusty tekst."""
    luki = luki_migawek(ctx, od, do)
    return "; suma niepełna: brak migawek dla %s" % lista_tekst(luki, 5) if luki else ""


def prognoza_progu(ctx, k, prog_oceny):
    """Kiedy wydatki kampanii od ostatniej zmiany budżetu (albo włączenia) osiągną prog_oceny przy obecnym budżecie
    dziennym. (tekst do dowodów, krótki tekst do kroku, liczby) albo (None, None, {}) bez budżetu."""
    teraz = ctx["teraz"]
    kn = K(k["nazwa"])
    s = {K(n): v for n, v in (ctx.get("stan") or {}).items()}.get(kn) or {}
    budzet = num(s.get("budzet_dzienny")) or 0.0
    if s.get("stan") != "wl" or budzet <= 0 or not prog_oceny:
        return None, None, {}
    zmiany = [t for t, z in indeks(ctx)["zd_ob"].get(kn, []) if z.get("pole") == "budzet_dzienny"
              or (z.get("pole") == "stan" and z.get("na") == "wl")]
    od = max(zmiany) if zmiany else parse(k.get("start"))
    if od is None:
        return None, None, {}
    wyd, _ = wydatki_w(ctx, od, teraz, kn)
    liczby = {"od_zmiany": od.strftime("%Y-%m-%dT%H:%M"), "wydane_od_zmiany": round(wyd, 2),
              "prog_oceny": prog_oceny}
    if wyd >= prog_oceny:
        krotki = "próg oceny %s już osiągnięty" % zl(prog_oceny)
        return "od zmiany %s wydane ok. %s, %s" % (dz(od), zl(wyd), krotki), krotki, liczby
    kiedy = teraz + datetime.timedelta(days=(prog_oceny - wyd) / budzet)
    liczby["prog_oceny_dnia"] = kiedy.strftime("%Y-%m-%d")
    krotki = "przy %s dziennie próg oceny %s wypada ok. %s" % (zl(budzet), zl(prog_oceny), dzien(kiedy))
    return "od zmiany %s wydane ok. %s; %s" % (dz(od), zl(wyd), krotki), krotki, liczby


# ---------------------------------------------------------------- otwarte decyzje i kamienie kursu

def _pasuje(kn, tekst):
    if not kn:
        return False
    t = K(tekst) or ""
    return kn in t


def otwarte(ctx, nazwa):
    """Otwarta decyzja (sprawdzic_po > teraz, bez wyniku) albo kamień kursu (otwarty, termin w przyszłości)
    dotyczący obiektu. {"typ","kiedy","do","opis","id"} albo None; decyzja ma pierwszeństwo."""
    teraz = ctx["teraz"]
    kn = K(nazwa)
    najl = None
    for d in ctx["dane"].get("decyzje") or []:
        if not isinstance(d, dict) or d.get("wynik"):
            continue
        t, sp = parse(d.get("kiedy")), parse(d.get("sprawdzic_po"))
        if t is None or sp is None or t > teraz or sp <= teraz:
            continue
        ok = K(d["obiekt"]) == kn if d.get("obiekt") else _pasuje(kn, d.get("co"))
        if ok and (najl is None or t > najl["kiedy"]):
            najl = {"typ": "decyzja", "kiedy": t, "do": sp, "opis": _krotko(d.get("co")), "id": d.get("id")}
    if najl:
        return najl
    czesc = kn.split(" - ")[0] if kn and " - " in kn else None
    if czesc and (len(czesc) < 5 or sum(1 for n in indeks(ctx)["kampanie"] if n.split(" - ")[0] == czesc) > 1):
        czesc = None
    kam = None
    for k in (ctx["kurs"] or {}).get("kamienie") or []:
        if not isinstance(k, dict) or (k.get("stan") or "otwarty") != "otwarty":
            continue
        kon = koniec(k.get("termin"))
        if kon is None or kon <= teraz:
            continue
        tekst = "%s %s" % (k.get("nazwa") or "", k.get("kryterium") or "")
        if _pasuje(kn, tekst) or (czesc and (K(k.get("nazwa")) or "").startswith(czesc)):
            if kam is None or kon < kam["do"]:
                kam = {"typ": "kamien", "kiedy": None, "do": parse(k.get("termin")), "opis": _krotko(k.get("nazwa")),
                       "kryterium": _krotko(k.get("kryterium")), "id": k.get("id")}
    return kam


def tekst_otwartego(o):
    if o["typ"] == "decyzja":
        return "Decyzja z %s obowiązuje (%s), ocena %s." % (dzien(o["kiedy"]), o["opis"], dzien(o["do"]))
    kr = ": %s" % o["kryterium"] if o.get("kryterium") else ""
    return "Kamień kursu „%s” ma termin %s%s." % (o["opis"], dzien(o["do"]), kr)


def _na_otwarte(ctx, w, nazwa, krok_czekaj, obniz=True):
    """Obiekt z otwartą decyzją albo kamieniem: krok odsyła do jej daty. Decyzja obniża czerwone do żółtego
    (obniz=False: zostaje czerwone, np. koszt 3× celu); kamień zmienia tylko krok."""
    o = otwarte(ctx, nazwa)
    if not o:
        return w
    w["nastepny_krok"] = "%s %s" % (tekst_otwartego(o), krok_czekaj % {"data": dzien(o["do"]), "obiekt": nazwa})
    w["dowody"].append("Otwarta %s dla %s: %s" % ("decyzja" if o["typ"] == "decyzja" else "pozycja kursu", nazwa,
                                                   tekst_otwartego(o)))
    w["liczby"]["otwarte"] = o.get("id")
    w["liczby"]["otwarte_do"] = o["do"].strftime("%Y-%m-%d")
    if o["typ"] == "decyzja" and obniz and w["swiatlo"] == "czerwone":
        w["swiatlo"] = "zolte"
        w["dowody"].append("Światło obniżone do żółtego do dnia oceny decyzji.")
    return w


# ---------------------------------------------------------------- wynik

def regula(id_, nazwa, zrodlo):
    def dek(f):
        f.id, f.nazwa, f.zrodlo = id_, nazwa, zrodlo
        return f
    return dek


def wynik(f, swiatlo, wniosek, dowody=(), krok="", liczby=None):
    if not krok:
        krok = "Bez zmian." if swiatlo == "zielone" else ""
    return {"id": f.id, "nazwa": f.nazwa, "swiatlo": swiatlo, "wniosek": wniosek, "dowody": list(dowody),
            "nastepny_krok": krok, "zrodlo": f.zrodlo, "liczby": dict(liczby or {})}


def brak(f, zdanie, krok=None, liczby=None):
    return wynik(f, "brak_danych", zdanie, krok=krok or "Uzupełnij rejestr: %s" % _male(zdanie), liczby=liczby)


def _male(s):
    return s[:1].lower() + s[1:] if s else s


def najgorsze(swiatla):
    for s in ("czerwone", "zolte", "zielone", "brak_danych"):
        if s in swiatla:
            return s
    return "brak_danych"


# ---------------------------------------------------------------- 1. kanal_wylaczony

@regula("kanal_wylaczony", "Wyłączony kanał, który dawał kontakty",
        "wiedza/zasady-rynku.md, Czego nie robić 1 i zasada 4; wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 1; "
        "wiedza/zasady-meta.md, reguły 3 i 19")
def kanal_wylaczony(ctx):
    f = kanal_wylaczony
    dane, teraz = ctx["dane"], ctx["teraz"]
    kampanie = _kampanie(dane)
    if not kampanie:
        return brak(f, "Brak kampanii w rejestrze.")
    kontaktowe = [k for k in kampanie if kontaktowa(k)]
    if not kontaktowe:
        return None
    idx = indeks(ctx)
    zd, zd_ob = idx["zd"], idx["zd_ob"]
    if not zd and not any(koniec(k.get("koniec")) and koniec(k.get("koniec")) <= teraz for k in kontaktowe):
        return brak(f, "Brak zdarzeń zmiany stanu kampanii, więc nie wiadomo, kiedy co wyłączono.",
                    krok="Uzupełnij rejestr: dopisz zdarzenia włączenia i wyłączenia kampanii z historii zmian konta.")
    prog_dni = prog(ctx, "dni_bez_kontaktu", 2) or 2
    ow = _obiekty_wydatkow(ctx)
    trafienia, uwagi = [], []
    for k in kontaktowe:
        nazwa = k["nazwa"]
        kn = K(nazwa)
        moje = zd_ob.get(kn, [])
        wyl = [(t, z) for t, z in moje if z.get("pole") == "stan" and z.get("na") == "wyl"]
        kon = koniec(k.get("koniec"))
        if kon and kon <= teraz:
            wyl.append((kon, {"kto": "plan", "id": None, "_etyk": dzien_wpisu(k.get("koniec"))}))
        if not wyl:
            continue
        w_t, w_z = max(wyl, key=lambda x: x[0])
        w_txt = w_z.get("_etyk") or dz(w_t)               # koniec z planu z samą datą: ten dzień, nie następny
        wl = [t for t, z in moje if z.get("pole") == "stan" and z.get("na") == "wl" and t > w_t]
        r_t = min(wl) if wl else None
        if r_t is not None and teraz - r_t > TYDZIEN:
            continue
        end = r_t or teraz
        # kontakty w 7 dniach przed wyłączeniem
        przed_od = w_t - TYDZIEN
        n_leady = _ile_w(idx["leady_kamp"].get(kn, []), przed_od, w_t)
        przed_m = []
        for x in migawki_obiektu(ctx, kn):
            c = kontakty_m(x["m"])
            if c and zachodzi(x["od"], x["do"], przed_od, w_t):
                przed_m.append((x, c))
        if not n_leady and not przed_m:
            uwagi.append("%s wyłączona %s, ale w 7 dniach przed wyłączeniem nie dała kontaktów." % (nazwa, w_txt))
            continue
        przerwa = (end - w_t).total_seconds() / 86400.0
        if przerwa < prog_dni:
            uwagi.append("%s wyłączona %s, przerwa %s, za krótka do oceny (próg %s)."
                         % (nazwa, w_txt, dni(przerwa), dni(prog_dni)))
            continue
        kanal = k.get("kanal")
        i0, i1 = bisect.bisect_left(idx["leady_t"], w_t), bisect.bisect_left(idx["leady_t"], end)
        nowe_l = sum(1 for _, lead in idx["leady"][i0:i1]
                     if not kanal or not lead.get("kanal") or lead.get("kanal") == kanal)
        nowe_m = sum(kontakty_m(x["m"]) or 0 for lista in idx["kamp"].values() for x in lista
                     if x["od"] >= w_t and x["do"] <= end)
        nowe = max(nowe_l, nowe_m)
        if nowe > 0:
            uwagi.append("%s wyłączona %s, ale w przerwie przyszło %d nowych kontaktów z innych źródeł."
                         % (nazwa, w_txt, nowe))
            continue
        inne, z_migawkami = {}, set()
        for klucz, (o_nazwa, o_kamp, p) in ow.items():
            if o_kamp == kn or klucz[0] == "l":
                continue
            if any(zachodzi(x["od"], x["do"], w_t, end) for x in p["zw"] + p["nar"]):
                z_migawkami.add(o_kamp)
            kw, _ = _wydatki_obiektu(p, w_t, end)
            if kw >= 0.005:
                n = idx["kampanie"][o_kamp]["nazwa"] if o_kamp in idx["kampanie"] else o_nazwa
                inne[n] = (inne.get(n) or 0.0) + kw
        for chwila in (w_t + datetime.timedelta(minutes=1), end - datetime.timedelta(minutes=1)):
            for n, s in _wlaczone(stan_na(dane, chwila)).items():
                if K(n) != kn and K(n) not in z_migawkami and (num(s.get("budzet_dzienny")) or 0) > 0:
                    inne.setdefault(n, None)
        if not inne:
            uwagi.append("%s wyłączona %s, ale inne kampanie w przerwie nie wydawały." % (nazwa, w_txt))
            continue
        trafienia.append({"k": k, "w": w_t, "wt": w_txt, "wz": w_z, "r": r_t, "end": end, "przerwa": przerwa,
                          "n_leady": n_leady, "przed_m": przed_m, "inne": inne,
                          "swiatlo": "czerwone" if r_t is None else "zolte"})
    if not trafienia:
        return wynik(f, "zielone", "Żadna kampania, która dawała kontakty, nie stoi wyłączona bez zastępstwa.",
                     uwagi, liczby={"wylaczone": 0})
    trafienia.sort(key=lambda t: (SWIATLA.index(t["swiatlo"]), -t["przerwa"]))
    dowody = []
    for t in trafienia:
        nazwa = t["k"]["nazwa"]
        kto = t["wz"].get("kto")
        dowody.append("%s: wyłączona %s%s." % (nazwa, t["wt"], " (kto: %s)" % kto if kto and kto != "plan"
                                                 else " (koniec z planu)" if kto == "plan" else ""))
        przed = []
        if t["n_leady"]:
            przed.append("%d %s z rejestru leadów w 7 dniach przed wyłączeniem"
                         % (t["n_leady"], odm(t["n_leady"], "kontakt", "kontakty", "kontaktów")))
        for x, c in t["przed_m"][:3]:
            przed.append("migawka %s: %s" % (okres_tekst(x["m"].get("od"), x["m"].get("do")),
                                             ile(c, t["k"].get("cel"))))
        if len(t["przed_m"]) > 3:
            przed[-1] += i_inne(len(t["przed_m"]) - 3)
        dowody.append("Przed wyłączeniem: %s." % "; ".join(przed))
        dowody.append("Przerwa: od %s do %s, %s, 0 nowych kontaktów."
                      % (t["wt"], dz(t["end"]) if t["r"] else "teraz (%s)" % dz(t["end"]), dni(t["przerwa"])))
        if t["r"]:
            dowody.append("Włączona ponownie %s." % dz(t["r"]))
        inne = ", ".join("%s (ok. %s w migawkach)" % (n, zl(v)) if v else "%s (włączona z budżetem)" % n
                         for n, v in sorted(t["inne"].items()))
        dowody.append("W tym czasie wydawały (kwoty przycięte do przerwy): %s%s." % (
            inne, dopisek_luk(ctx, t["w"], t["end"])))
    dowody.extend(uwagi)
    g = trafienia[0]
    nazwa = g["k"]["nazwa"]
    if g["swiatlo"] == "czerwone":
        wniosek = ("%s wyłączona %s; przerwa %s, 0 nowych kontaktów, a inne kampanie wydawały. "
                   "To przyczyna braku kontaktów." % (nazwa, g["wt"], dni(g["przerwa"])))
        krok = ("Włącz z powrotem %s albo wskaż inny kanał, który ma dawać kontakty (decyzja właściciela). "
                "Nie wyłączaj kanału z kontaktami, zanim nowy się sprawdzi." % nazwa)
    else:
        wniosek = ("%s wyłączona %s, włączona ponownie %s; przerwa %s, 0 nowych kontaktów, a inne kampanie wydawały. "
                   "To przyczyna braku kontaktów w przerwie, obserwuj powrót kontaktów."
                   % (nazwa, g["wt"], dz(g["r"]), dni(g["przerwa"])))
        krok = ("Obserwuj kontakty z %s przez %s i nie oceniaj innych kampanii po okresie przerwy."
                % (nazwa, dni(prog_dni)))
    w = wynik(f, g["swiatlo"], wniosek, dowody, krok,
              {"wylaczone": len(trafienia), "kampania": nazwa, "wylaczona": g["w"].strftime("%Y-%m-%dT%H:%M"),
               "dni_przerwy": round(g["przerwa"], 1), "nowe_kontakty": 0})
    if g["swiatlo"] == "czerwone":
        # kanał stoi wyłączony: kamień kursu nie odracza włączenia, odracza tylko świadoma decyzja z datą oceny
        o = otwarte(ctx, nazwa)
        if o and o["typ"] == "decyzja":
            return _na_otwarte(ctx, w, nazwa, "Do %(data)s nie oceniaj innych kampanii po okresie bez kontaktów.")
        if o:
            w["dowody"].append("Pozycja kursu dla %s: %s" % (nazwa, tekst_otwartego(o)))
        return w
    return _na_otwarte(ctx, w, nazwa, "Obserwuj kontakty z %(obiekt)s do %(data)s bez kolejnych zmian.")


# ---------------------------------------------------------------- 2. koszt_kontaktu

def _prog_kosztu(ctx, cel):
    klucz = {"zgloszenia": "koszt_zgloszenia", "rozmowy": "koszt_rozmowy"}.get(cel, "koszt_kontaktu")
    v = prog(ctx, klucz)
    return (v, klucz) if v else (prog(ctx, "koszt_kontaktu"), "koszt_kontaktu")


def koszt_kampanii(ctx, k):
    """Wydane i kontakty kampanii: najnowsza migawka narastająco, inaczej suma rozłącznych migawek.
    Kontakty z pola celu; bez liczby w migawkach (Meta nie liczy rozmów) z leadów tej kampanii w tych okresach."""
    lista = [x for x in migawki_kampanii(ctx, k) if num(x["m"].get("wydane")) is not None]
    if not lista:
        return None
    nar = [x for x in lista if x["m"].get("narastajaco")]
    if nar:
        wybrane = [max(nar, key=lambda x: x["do"])]
        opis = "narastająco %s" % okres_tekst(wybrane[0]["m"].get("od"), wybrane[0]["m"].get("do"))
    else:
        wybrane = rozlaczne(lista)
        opis = ("migawka %s" % okres_tekst(wybrane[0]["m"].get("od"), wybrane[0]["m"].get("do"))
                if len(wybrane) == 1 else "suma %d rozłącznych migawek %s" % (
                    len(wybrane), lista_tekst([okres_tekst(x["m"].get("od"), x["m"].get("do")) for x in wybrane], 6)))
    wydane = sum(num(x["m"].get("wydane")) or 0.0 for x in wybrane)
    cel = k.get("cel")
    pole = {"zgloszenia": "zgloszenia", "rozmowy": "rozmowy"}.get(cel)
    vals = [kontakty_m(x["m"], pole) for x in wybrane]
    pomiar = True
    if any(v is not None for v in vals):
        kontakty = sum(v or 0 for v in vals)
        skad = "z migawek"
    else:
        czasy = indeks(ctx)["leady_kamp"].get(K(k["nazwa"]), [])
        kontakty = sum(_ile_w(czasy, x["od"], x["do"]) for x in wybrane)
        skad = "z rejestru leadów (migawki bez tej liczby)"
        # rozmowy liczy się w skrzynce (rejestr leadów to pomiar); zgłoszenia i połączenia bez liczby w migawkach
        # to brak pomiaru konwersji, nie fakt „0”
        pomiar = cel == "rozmowy"
        if not pomiar:
            skad = "z rejestru leadów; brak pomiaru konwersji w migawkach"
    return {"wydane": wydane, "kontakty": kontakty, "opis": opis, "skad": skad, "pomiar": pomiar,
            "od": min(x["od"] for x in wybrane), "do": max(x["do"] for x in wybrane)}


@regula("koszt_kontaktu", "Koszt kontaktu na tle celu",
        "wiedza/zasady-meta.md, reguła 19; wiedza/meta-jak-to-dziala.md, sekcja 4 pkt 5; próg z kursu")
def koszt_kontaktu(ctx):
    f = koszt_kontaktu
    dane = ctx["dane"]
    kampanie = [k for k in _kampanie(dane) if kontaktowa(k)]
    if not kampanie:
        return None if _kampanie(dane) else brak(f, "Brak kampanii w rejestrze.")
    mnoz = prog(ctx, "mnoznik_kosztu", 2) or 2
    min_w = prog(ctx, "min_wydatki_oceny", 0) or 0
    oceny, dowody, za_malo = [], [], []
    suma = {}
    teraz = ctx["teraz"]
    stan = {K(n): s for n, s in (ctx.get("stan") or {}).items()}
    for k in kampanie:
        kk = koszt_kampanii(ctx, k)
        if kk is None:
            continue
        kn = K(k["nazwa"])
        # wniosek główny tylko dla kampanii włączonej teraz albo z wydatkami w ostatnich 7 dniach;
        # wyłączona z historią kosztów zostaje dowodem, najwyżej żółta
        aktywna = (stan.get(kn) or {}).get("stan") == "wl" or wydatki_w(ctx, teraz - TYDZIEN, teraz, kn)[0] > 0.005
        cel = k.get("cel")
        for klucz in ({"zgloszenia": "koszt_zgloszenia", "rozmowy": "koszt_rozmowy"}.get(cel), "koszt_kontaktu"):
            if klucz:
                a = suma.setdefault(klucz, [0.0, 0])
                a[0] += kk["wydane"]
                a[1] += kk["kontakty"]
        pr, klucz_progu = _prog_kosztu(ctx, cel)
        n, wyd = kk["kontakty"], kk["wydane"]
        koszt = wyd / n if n else None
        bez_pomiaru = not kk.get("pomiar", True) and n == 0
        opis = "%s: wydane %s (%s), %s" % (k["nazwa"], zl(wyd), kk["opis"],
                                           "brak pomiaru %s w migawkach (w rejestrze leadów 0)"
                                           % _slowa_kontaktu(cel)[2] if bez_pomiaru
                                           else "%s %s" % (ile(n, cel), kk["skad"]))
        if not aktywna:
            wyl = [t for t, z in indeks(ctx)["zd_ob"].get(kn, []) if z.get("pole") == "stan" and z.get("na") == "wyl"]
            opis = "%s (wyłączona%s)" % (opis, " %s" % dzien(max(wyl)) if wyl else "")
        if koszt is not None:
            opis += ", koszt %s" % zl(koszt)
        opis += (", cel %s%s." % (zl(pr), dopisek_progu(ctx, klucz_progu))) if pr else ", brak progu kosztu."
        dowody.append(opis)
        if not pr:
            continue
        if wyd <= min_w:
            za_malo.append((k, wyd))
            dowody[-1] = dowody[-1][:-1] + "; za mało wydatków do oceny (ocena od %s)." % zl(min_w)
            continue
        krotnosc = (koszt / pr) if koszt is not None else None
        if bez_pomiaru:
            sw = "zolte"
            wn = "%s: %s wydane, brak pomiaru %s (w rejestrze leadów 0), cel %s za %s" % (
                k["nazwa"], zl(wyd), _slowa_kontaktu(cel)[2], zl(pr), _slowa_kontaktu(cel, True)[0])
            wylacz = False
        elif n == 0:
            sw = "czerwone" if wyd > pr * mnoz else "zolte"
            wn = "%s: %s wydane i 0 %s, cel %s za %s" % (k["nazwa"], zl(wyd), _slowa_kontaktu(cel)[2], zl(pr),
                                                        _slowa_kontaktu(cel, True)[0])
            wylacz = wyd > 3 * pr
        else:
            wn = "%s: %s za %s, cel %s" % (k["nazwa"], zl(koszt), ile(n, cel, True), zl(pr))
            sw = "czerwone" if koszt > mnoz * pr else "zolte" if koszt > pr else "zielone"
            wylacz = koszt > 3 * pr
        if not aktywna and sw == "czerwone":
            sw = "zolte"
        oceny.append({"k": k, "sw": sw, "wn": wn, "wylacz": wylacz and sw == "czerwone", "krotnosc": krotnosc,
                      "koszt": koszt, "n": n, "wyd": wyd, "prog": pr, "aktywna": aktywna,
                      "bez_pomiaru": bez_pomiaru})
    if not dowody:
        return brak(f, "Brak migawek z wydatkami kampanii, które mają dawać kontakty.",
                    krok="Uzupełnij rejestr: dopisz migawki wydatków i kontaktów tych kampanii.")
    if not oceny:
        if za_malo:
            return brak(f, "Za mało wydatków do oceny kosztu kontaktu (najwięcej %s, ocena od %s)."
                        % (zl(max(w for _, w in za_malo)), zl(min_w)), krok="Obserwuj wydatki do progu oceny.")
        return brak(f, "Brak progów kosztu kontaktu w kursie.")
    oceny.sort(key=lambda o: (not o["aktywna"], SWIATLA.index(o["sw"]), -(o["krotnosc"] or 99)))
    g = oceny[0]
    koszty = {klucz: round(w / n, 2) for klucz, (w, n) in suma.items() if n}
    nazwa = g["k"]["nazwa"]
    if g["sw"] == "czerwone":
        wniosek = g["wn"] + (". Koszt %s× celu." % liczba_pl(g["krotnosc"]) if g["krotnosc"] else ".")
        if g["wylacz"]:
            wniosek += " Można wyłączyć przed 7 dniami (koszt ponad 3× celu)."
            krok = ("Zdecyduj, czy wyłączyć %s, czy zmienić kreację, formularz albo ofertę: koszt ponad 3× celu "
                    "pozwala wyłączyć przed 7 dniami (decyzja właściciela)." % nazwa)
            czekaj = ("Poczekaj do %(data)s bez zmian w %(obiekt)s; koszt ponad 3× celu pozwala ją wyłączyć "
                      "wcześniej (decyzja właściciela).")
        else:
            krok = ("Zdecyduj o zmianie %s (kreacja, formularz, oferta) przy ocenie 7-dniowej "
                    "(decyzja właściciela)." % nazwa)
            czekaj = "Poczekaj do %(data)s bez zmian w %(obiekt)s, potem oceń koszt kontaktu (decyzja właściciela)."
    elif g["sw"] == "zolte" and g["bez_pomiaru"]:
        wniosek = g["wn"] + "."
        krok = ("Sprawdź pomiar konwersji %s (formularz, połączenia) przed oceną kosztu; bez pomiaru nie "
                "oceniaj po kliknięciach (decyzja właściciela)." % nazwa)
        czekaj = "Do %(data)s sprawdź pomiar konwersji %(obiekt)s, bez zmian w kampanii."
    elif g["sw"] == "zolte" and not g["aktywna"]:
        wniosek = g["wn"] + ". Kampania wyłączona, wynik tylko jako historia."
        krok = "Bez zmian: %s jest wyłączona; przy ponownym włączeniu zacznij od pomiaru konwersji." % nazwa
        czekaj = None
    elif g["sw"] == "zolte":
        wniosek = g["wn"] + ". Koszt ponad celem, w granicy %s×." % liczba_pl(mnoz)
        krok = "Obserwuj %s do końca 7 dni od ostatniej zmiany, potem zdecyduj (decyzja właściciela)." % nazwa
        czekaj = "Obserwuj %(obiekt)s do %(data)s bez zmian, potem zdecyduj (decyzja właściciela)."
    else:
        wniosek = "Koszt kontaktu w normie. " + g["wn"] + "."
        krok = "Bez zmian."
        czekaj = None
    w = wynik(f, g["sw"], wniosek, dowody, krok,
              dict(koszty, kampania=nazwa, koszt=round(g["koszt"], 2) if g["koszt"] is not None else None,
                   kontakty=g["n"], wydane=round(g["wyd"], 2), prog=g["prog"],
                   krotnosc=round(g["krotnosc"], 2) if g["krotnosc"] else None))
    if czekaj:
        # koszt co najmniej 3× celu zostaje czerwony także przy otwartej decyzji (zasady-meta.md, reguła 19)
        w = _na_otwarte(ctx, w, nazwa, czekaj, obniz=not (g["krotnosc"] and g["krotnosc"] >= 3 or
                                                           (g["n"] == 0 and g["wyd"] > 3 * g["prog"])))
        o = otwarte(ctx, nazwa)
        if o and o["typ"] == "decyzja":
            prog_oceny = max(mnoz * g["prog"], min_w)
            tekst, krotki, lp = prognoza_progu(ctx, g["k"], prog_oceny)
            if tekst:
                w["dowody"].append("Prognoza: %s; decyzja z %s, ocena %s." % (tekst, dzien(o["kiedy"]), dzien(o["do"])))
                w["nastepny_krok"] += " Prognoza: %s; decyzja z %s, ocena %s." % (krotki, dzien(o["kiedy"]),
                                                                                 dzien(o["do"]))
                w["liczby"].update(lp)
    return w


# ---------------------------------------------------------------- 3. brak_kontaktow

@regula("brak_kontaktow", "Dni bez nowych kontaktów przy wydatkach",
        "wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 1 i sekcja 4 pkt 3-4; wiedza/zasady-rynku.md, zasada 4")
def brak_kontaktow(ctx):
    f = brak_kontaktow
    teraz = ctx["teraz"]
    lista = indeks(ctx)["leady"]
    if not lista:
        return brak(f, "Brak leadów w rejestrze, więc nie wiadomo, kiedy był ostatni kontakt.",
                    krok="Uzupełnij rejestr: dopisz kontakty (leady) z datą pierwszego kontaktu.")
    prog_dni = prog(ctx, "dni_bez_kontaktu", 2) or 2
    ostatni = lista[-1][0]
    przerwa = (teraz - ostatni).total_seconds() / 86400.0
    liczby = {"ostatni_kontakt": ostatni.strftime("%Y-%m-%dT%H:%M"), "dni_bez_kontaktu": round(przerwa, 1)}
    dowody = ["Ostatni nowy kontakt: %s (lead %s)." % (dz(ostatni), lista[-1][1].get("id") or "bez numeru"),
              "Próg: %s bez kontaktu%s." % (dni(prog_dni), dopisek_progu(ctx, "dni_bez_kontaktu"))]
    if przerwa < prog_dni:
        return wynik(f, "zielone", "Ostatni nowy kontakt %s, %s temu." % (dz(ostatni), dni(przerwa)), dowody,
                     liczby=liczby)
    wyd, ile_m = wydatki_w(ctx, ostatni, teraz)
    liczby["wydane"] = round(wyd, 2)
    if not ile_m:
        return brak(f, "Brak migawek wydatków po ostatnim kontakcie (%s), więc nie wiadomo, czy reklamy wydawały."
                    % dz(ostatni), krok="Uzupełnij rejestr: dopisz migawki wydatków od ostatniego kontaktu.",
                    liczby=liczby)
    dowody.append("Wydatki od ostatniego kontaktu: ok. %s (migawki przycięte do okresu, bez dublowania reklam "
                  "i kampanii, %d%s)." % (zl(wyd), ile_m, dopisek_luk(ctx, ostatni, teraz)))
    if wyd > 0:
        return wynik(f, "czerwone", "Od %s (%s) 0 nowych kontaktów, a reklamy wydały ok. %s."
                     % (dz(ostatni), dni(przerwa), zl(wyd)), dowody,
                     "Sprawdź, która kampania ma dawać kontakty i czy jest włączona, potem zdecyduj o zmianie "
                     "(decyzja właściciela).", liczby)
    return wynik(f, "zolte", "Od %s (%s) 0 nowych kontaktów; reklamy w tym czasie nic nie wydały."
                 % (dz(ostatni), dni(przerwa)), dowody,
                 "Sprawdź, czy brak kontaktów nie wynika z wyłączonych albo niewyświetlanych reklam.", liczby)


# ---------------------------------------------------------------- 4. suma_budzetow

@regula("suma_budzetow", "Suma budżetów dziennych na tle limitu",
        "wiedza/meta-jak-to-dziala.md, sekcja 4 pkt 1 i 6; wiedza/zasady-rynku.md, Czego nie robić 6; "
        "limit z kursu")
def suma_budzetow(ctx):
    f = suma_budzetow
    dane = ctx["dane"]
    if not _kampanie(dane):
        return brak(f, "Brak kampanii w rejestrze.")
    limit = num(ctx.get("limit_dzienny"))
    wl = sorted(((n, num(s.get("budzet_dzienny")) or 0.0) for n, s in _wlaczone(ctx["stan"]).items()),
                key=lambda x: -x[1])
    suma = sum(b for _, b in wl)
    dowody = ["%s: %s dziennie." % (n, zl(b)) for n, b in wl if b > 0]
    if not dowody:
        dowody.append("Żadna kampania nie jest teraz włączona z budżetem.")
    dowody.append("Suma: %s dziennie, ok. %s miesięcznie (×30)." % (zl(suma), zl(suma * 30)))
    liczby = {"suma_dzienna": round(suma, 2), "miesiecznie": round(suma * 30, 2), "wlaczone": len(wl),
              "limit_dzienny": limit}
    if not limit:
        return brak(f, "Brak limitu budżetu w kursie i profilu (suma włączonych: %s dziennie)." % zl(suma),
                    krok="Uzupełnij kurs: wpisz dzienny albo miesięczny limit budżetu.", liczby=liczby)
    dowody.append("Limit: %s dziennie (%s miesięcznie)." % (zl(limit), zl(limit * 30)))
    if suma <= limit:
        return wynik(f, "zielone", "Suma budżetów %s dziennie mieści się w limicie %s." % (zl(suma), zl(limit)),
                     dowody, liczby=liczby)
    ponad = (suma / limit - 1) * 100
    sw = "zolte" if suma <= limit * 1.2 else "czerwone"
    return wynik(f, sw, "Suma budżetów włączonych kampanii %s dziennie (ok. %s miesięcznie), limit %s: %s ponad."
                 % (zl(suma), zl(suma * 30), zl(limit), proc(ponad)), dowody,
                 "Zdecyduj, które kampanie zmniejszyć albo wyłączyć, żeby zejść do %s dziennie; zostaw tę, która "
                 "daje kontakty (decyzja właściciela)." % zl(limit), liczby)


# ---------------------------------------------------------------- 5. strona_docelowa

@regula("strona_docelowa", "Kliknięcia, które dochodzą na stronę",
        "wiedza/zasady-rynku.md, Czego nie robić 2; wiedza/meta-jak-to-dziala.md, sekcja 1 (Liczby); "
        "wiedza/zasady-google-opinie.md, reguła 18")
def strona_docelowa(ctx):
    f = strona_docelowa
    dane = ctx["dane"]
    pr = prog(ctx, "strona_docelowa_proc", 50) or 50
    idx = indeks(ctx)
    z_danymi = [x for x in idx["mig"] if num(x["m"].get("wyswietlenia_strony")) is not None
                and (num(x["m"].get("klikniecia")) or 0) > 0]
    klik_kamp = [k for k in _kampanie(dane) if k.get("cel") == "klikniecia"]
    if not z_danymi:
        if klik_kamp:
            return brak(f, "%s ma cel kliknięcia, ale brak danych o wyświetleniach strony docelowej."
                        % klik_kamp[0]["nazwa"],
                        krok="Uzupełnij rejestr: dopisz wyświetlenia strony docelowej do migawek kampanii z kliknięciami.")
        return None
    # na obiekt: okres z największą liczbą kliknięć (najpewniejszy udział)
    obiekty = {}
    for x in z_danymi:
        o = x["m"].get("obiekt") or "konto"
        if o not in obiekty or num(x["m"]["klikniecia"]) > num(obiekty[o]["m"]["klikniecia"]):
            obiekty[o] = x
    oceny = []
    for o, x in obiekty.items():
        wy, kl = num(x["m"]["wyswietlenia_strony"]), num(x["m"]["klikniecia"])
        p = wy / kl * 100
        sw = "czerwone" if p < pr / 2 else "zolte" if p < pr else "zielone"
        oceny.append((SWIATLA.index(sw), p, o, x, wy, kl, sw))
    oceny.sort(key=lambda t: (t[0], t[1]))
    dowody = ["Ocena na okresie z największą liczbą kliknięć, dla którego są dane o stronie (osobno na obiekt)."]
    for _, p, o, x, wy, kl, _sw in oceny:
        dowody.append("%s, %s: %d %s %d kliknięć (%s)." % (o, okres_tekst(x["m"].get("od"), x["m"].get("do")),
                                                        wy, z_przed(kl), kl, proc(p)))
    dowody.append("Próg: %s kliknięć dochodzi do strony%s." % (proc(pr), dopisek_progu(ctx, "strona_docelowa_proc")))
    _, p, o, x, wy, kl, sw = oceny[0]
    liczby = {"obiekt": o, "wyswietlenia_strony": int(wy), "klikniecia": int(kl), "proc": round(p, 1)}
    if sw == "zielone":
        return wynik(f, "zielone", "Do strony dochodzi %s kliknięć lub więcej (najsłabiej %s: %s)."
                     % (proc(pr), o, proc(p)), dowody, liczby=liczby)
    kamp = idx["kampanie"].get(x.get("kamp") or K(o))
    nazwa = kamp["nazwa"] if kamp else o
    wn = "%s: do strony doszło %d %s %d kliknięć (%s), próg %s. Reszta kliknięć nie widzi oferty." % (
        o, wy, z_przed(kl), kl, proc(p), proc(pr))
    if kamp and not kontaktowa(kamp):
        kon = koniec(kamp.get("koniec"))
        kiedy = "przed końcem kampanii %s" % dzien(kon - datetime.timedelta(minutes=1)) if kon else \
            "przed oceną 7-dniową"
        krok = ("Sprawdź wynik %s (sprzedaż, kontakty) %s; nie oceniaj jej po kliknięciach, udział wejść na stronę "
                "to tylko dowód pomocniczy (decyzja właściciela)." % (nazwa, kiedy))
        czekaj = ("Sprawdź wynik %(obiekt)s (sprzedaż, kontakty) do %(data)s; nie oceniaj jej po kliknięciach "
                  "(decyzja właściciela).")
    else:
        krok = ("Sprawdź stronę docelową na telefonie (czas ładowania, właściwa podstrona) i kontakty z niej, "
                "potem zdecyduj o kampanii (decyzja właściciela).")
        czekaj = "Do %(data)s sprawdź stronę docelową na telefonie (czas ładowania, właściwa podstrona), bez zmian w kampanii."
    return _na_otwarte(ctx, wynik(f, sw, wn, dowody, krok, liczby), nazwa, czekaj)


# ---------------------------------------------------------------- 6. termin_w_odpowiedzi

@regula("termin_w_odpowiedzi", "Termin w pierwszej odpowiedzi",
        "wiedza/zasady-sprzedaz.md, reguła 4; wiedza/zasady-rynku.md, zasada 2; "
        "wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 3")
def termin_w_odpowiedzi(ctx):
    f = termin_w_odpowiedzi
    teraz = ctx["teraz"]
    pr = prog(ctx, "termin_w_odpowiedzi_proc")
    pr = 100.0 if pr is None else pr
    wszystkie = [lead for _, lead in indeks(ctx)["leady"]]
    znane = [lead for lead in wszystkie if lead.get("odpowiedz_termin") is not None]
    if not znane:
        return brak(f, "Brak zapytań z oceną, czy pierwsza odpowiedź miała termin.",
                    krok="Uzupełnij rejestr: przy leadach zaznacz, czy pierwsza odpowiedź proponowała termin.")
    n = len(znane)
    z = sum(1 for lead in znane if lead.get("odpowiedz_termin"))
    p = z / n * 100
    bez = [lead for lead in znane if not lead.get("odpowiedz_termin")]
    dowody = ["%d %s %d %s z terminem w pierwszej odpowiedzi (%s), próg %s%s."
              % (z, z_przed(n), n, odm(n, "zapytania", "zapytań", "zapytań"), proc(p), proc(pr),
                 dopisek_progu(ctx, "termin_w_odpowiedzi_proc"))]
    zrodla = sorted({lead.get("zrodlo") or "inne" for lead in znane})
    dowody.append("Źródła zapytań: %s." % ", ".join(zrodla))
    if bez:
        dowody.append("Bez terminu: %s." % lista_id(bez, 12))
    if len(wszystkie) > n:
        dowody.append("Pominięte zapytania bez oceny: %d." % (len(wszystkie) - n))
    liczby = {"z_terminem": z, "zapytania": n, "rozmowy": n, "proc": round(p, 1)}
    wn = "%d %s %d zapytań z terminem w pierwszej odpowiedzi" % (z, z_przed(n), n)
    if p >= pr:
        return wynik(f, "zielone", wn + ".", dowody, liczby=liczby)
    sw = "czerwone" if p < 50 else "zolte"
    otw = [lead for lead in bez if etap_na(lead, teraz) not in ZAMKNIETE and not doszedl(lead, PO_OGLEDZINACH, teraz)]
    # uzgodniony późniejszy kontakt: w liczniku zostaje (fakt historyczny), w liście do zrobienia go nie ma
    odl = [lead for lead in otw if odlozony(lead, teraz)]
    otw = kolejnosc_leadow([lead for lead in otw if not odlozony(lead, teraz)], teraz)
    if odl:
        dowody.append("Uzgodniony późniejszy kontakt, poza listą do zrobienia: %s." % tekst_odlozonych(odl))
    if otw:
        krok = ("Wyślij odpowiedzi z ceną i dwoma terminami (%s) do wyboru do otwartych zapytań bez terminu: %s "
                "(szkice przygotowuje agent, wysyła tylko właściciel)." % (spotkanie(ctx), lista_id(otw)))
    else:
        krok = ("Sprawdź szkice odpowiedzi: każda pierwsza odpowiedź kończy się dwoma konkretnymi terminami "
                "(%s) do wyboru (wysyła tylko właściciel)." % spotkanie(ctx))
    if odl:
        krok += " %s." % tekst_odlozonych(odl)
    return wynik(f, sw, wn + ": problem domknięcia.", dowody, krok, liczby)


# ---------------------------------------------------------------- 7. przerwa_tresci

@regula("przerwa_tresci", "Przerwy w publikacjach",
        "próg z kursu (przerwa_tresci_dni); wiedza ogólna nie podaje progu przerwy w publikacjach")
def przerwa_tresci(ctx):
    f = przerwa_tresci
    dane, teraz = ctx["dane"], ctx["teraz"]
    pr = prog(ctx, "przerwa_tresci_dni", 3) or 3
    # treść z samą datą = koniec dnia (godzina nieznana; nie północ), najpóźniej teraz
    # w tekstach data wpisu: sam dzień („10.12”), nie następna północ ani godzina chwili raportu
    pary = []
    for x in dane.get("tresci") or []:
        if not isinstance(x, dict):
            continue
        a = parse(x.get("kiedy"))
        if a is None or a > teraz:
            continue
        pary.append((min(koniec(x.get("kiedy")), teraz) if _sam_dzien(x.get("kiedy")) else a,
                     dzien_wpisu(x.get("kiedy"))))
    pary.sort(key=lambda p: p[0])
    t = [p[0] for p in pary]
    etyk = [p[1] for p in pary]
    if not t:
        return brak(f, "Brak publikacji w rejestrze.", krok="Uzupełnij rejestr: dopisz publikacje (treści) z datą.")
    okno = teraz - 2 * TYDZIEN
    zamkniete = [(t[i + 1] - t[i], etyk[i], etyk[i + 1]) for i in range(len(t) - 1) if t[i + 1] >= okno]
    biezaca = (teraz - t[-1]).total_seconds() / 86400.0
    w_oknie = sum(1 for x in t if x >= okno)
    ost = etyk[-1]
    dowody = ["Publikacji w ostatnich 14 dniach: %d, ostatnia %s." % (w_oknie, ost),
              "Bieżąca przerwa: %s (od %s do teraz)." % (dni(biezaca), ost)]
    liczby = {"biezaca_przerwa_dni": round(biezaca, 1), "publikacje_14_dni": w_oknie}
    if zamkniete:
        najw, a, b = max(zamkniete, key=lambda x: x[0])
        d = najw.total_seconds() / 86400.0
        dowody.append("Najdłuższa zamknięta przerwa w 14 dniach: %s (od %s do %s)." % (dni(d), a, b))
        liczby["najdluzsza_przerwa_dni"] = round(d, 1)
    dowody.append("Próg: %s%s. Publikacja z samą datą liczona jako koniec dnia." % (
        dni(pr), dopisek_progu(ctx, "przerwa_tresci_dni")))
    if biezaca <= pr:
        return wynik(f, "zielone", "Ostatnia publikacja %s, %s temu (próg %s)." % (ost, dni(biezaca), dni(pr)),
                     dowody, liczby=liczby)
    sw = "czerwone" if biezaca > 2 * pr else "zolte"
    return wynik(f, sw, "Od ostatniej publikacji (%s) minęło %s, próg %s." % (ost, dni(biezaca), dni(pr)),
                 dowody, "Zaplanuj kolejną publikację i zatwierdź ją w oknie publikacji (decyzja właściciela).",
                 liczby)


# ---------------------------------------------------------------- 8. czas_odpowiedzi

@regula("czas_odpowiedzi", "Czas pierwszej odpowiedzi",
        "wiedza/zasady-sprzedaz.md, reguła 1; wiedza/zasady-meta.md, reguła 1; wiedza/zasady-rynku.md, zasada 1")
def czas_odpowiedzi(ctx):
    f = czas_odpowiedzi
    pr = prog(ctx, "czas_odpowiedzi_min", 15) or 15
    czasy = []
    for t, lead in indeks(ctx)["leady"]:
        o = parse(lead.get("pierwsza_odpowiedz"))
        if o is None or o < t or o > ctx["teraz"]:
            continue
        czasy.append(((o - t).total_seconds() / 60.0, lead.get("id")))
    if not czasy:
        return brak(f, "Brak leadów z czasem pierwszej odpowiedzi.",
                    krok="Uzupełnij rejestr: przy leadach wpisz chwilę pierwszej odpowiedzi.")
    med = statistics.median(c for c, _ in czasy)
    w_progu = sum(1 for c, _ in czasy if c <= pr)
    najd = max(czasy, key=lambda x: x[0])
    dowody = ["Mediana %s z %d %s." % (minuty(med), len(czasy), odm(len(czasy), "leada", "leadów", "leadów")),
              "W %s: %d %s %d%s." % (minuty(pr), w_progu, z_przed(len(czasy)), len(czasy),
                                     dopisek_progu(ctx, "czas_odpowiedzi_min")),
              "Najdłużej: %s (%s)." % (minuty(najd[0]), najd[1] or "lead bez numeru")]
    liczby = {"mediana_min": round(med, 1), "leady": len(czasy), "w_progu": w_progu}
    if med <= pr:
        return wynik(f, "zielone", "Mediana czasu pierwszej odpowiedzi %s, próg %s." % (minuty(med), minuty(pr)),
                     dowody, liczby=liczby)
    sw = "czerwone" if med > 60 else "zolte"
    return wynik(f, sw, "Mediana czasu pierwszej odpowiedzi %s, próg %s." % (minuty(med), minuty(pr)), dowody,
                 "Sprawdź powiadomienia o nowych wiadomościach na telefonie i odpowiadaj w %s (odpowiada właściciel)."
                 % minuty(pr), liczby)


# ---------------------------------------------------------------- 9. lejek

@regula("lejek", "Zapytania do oględzin",
        "wiedza/zasady-rynku.md, zasada 2; wiedza/zasady-sprzedaz.md, reguły 5 i 23")
def lejek(ctx):
    f = lejek
    teraz = ctx["teraz"]
    pr = prog(ctx, "zapytanie_ogledziny_proc", 40) or 40
    lista = [lead for _, lead in indeks(ctx)["leady"]]
    n = len(lista)
    if n < 5:
        return brak(f, "Za mało zapytań do oceny lejka: %d, potrzeba co najmniej 5." % n,
                    krok="Obserwuj lejek do 5 zapytań.", liczby={"zapytania": n})
    og = sum(1 for lead in lista if doszedl(lead, PO_OGLEDZINACH, teraz))
    zad = sum(1 for lead in lista if doszedl(lead, ("zadatek", "klient"), teraz))
    kl = sum(1 for lead in lista if doszedl(lead, ("klient",), teraz))
    st = sum(1 for lead in lista if etap_na(lead, teraz) == "stracony")
    p = og / n * 100
    sp = spotkanie(ctx)
    dowody = ["Zapytania: %d, %s: %d (%s), zadatek: %d, klient: %d, stracone: %d (etapy na %s)."
              % (n, sp, og, proc(p), zad, kl, st, dz(teraz)),
              "Próg: %s zapytań %s%s." % (proc(pr), do_spotkania(ctx), dopisek_progu(ctx, "zapytanie_ogledziny_proc"))]
    liczby = {"zapytania": n, "ogledziny": og, "zadatki": zad, "klienci": kl, "proc": round(p, 1)}
    wn = "%d %s %d zapytań doszło %s (%s), cel %s." % (og, z_przed(n), n, do_spotkania(ctx), proc(p), proc(pr))
    if p >= pr:
        return wynik(f, "zielone", wn, dowody, liczby=liczby)
    sw = "czerwone" if p < pr / 2 else "zolte"
    return wynik(f, sw, wn, dowody,
                 "Sprawdź, czy odpowiedzi proponują %s z dwoma terminami, i zdecyduj o zmianie sposobu "
                 "odpowiadania (decyzja właściciela)." % sp, liczby)


# ---------------------------------------------------------------- 10. rozproszenie

@regula("rozproszenie", "Rozproszenie budżetu i przekazu",
        "wiedza/zasady-meta.md, reguła 5; wiedza/zasady-rynku.md, Czego nie robić 1 i 6")
def rozproszenie(ctx):
    f = rozproszenie
    if not _kampanie(ctx["dane"]):
        return brak(f, "Brak kampanii w rejestrze.")
    wl = _wlaczone(ctx["stan"])
    if not wl:
        return None
    kontaktowe = sorted(n for n, s in wl.items() if s.get("daje_kontakty") or s.get("cel") in KONTAKTOWE)
    przekazy = sorted({(s.get("przekaz") or "").strip().lower() for s in wl.values() if s.get("przekaz")})
    dowody = ["Włączone kampanie z celem kontaktowym (%d): %s." % (len(kontaktowe), ", ".join(kontaktowe) or "brak"),
              "Przekazy wśród włączonych (%d): %s." % (len(przekazy), ", ".join(przekazy) or "brak danych")]
    liczby = {"kontaktowe": len(kontaktowe), "przekazy": len(przekazy), "wlaczone": len(wl)}
    powody = []
    if len(kontaktowe) > 1:
        powody.append("%d %s z celem kontaktowym" % (len(kontaktowe), odm(len(kontaktowe), "kampania", "kampanie",
                                                                           "kampanii")))
    if len(przekazy) > 2:
        powody.append("%d %s" % (len(przekazy), odm(len(przekazy), "przekaz", "różne przekazy", "różnych przekazów")))
    if not powody:
        return wynik(f, "zielone", "Budżet skupiony: %d %s z celem kontaktowym, %d %s."
                     % (len(kontaktowe), odm(len(kontaktowe), "kampania", "kampanie", "kampanii"), len(przekazy),
                        odm(len(przekazy), "przekaz", "przekazy", "przekazów")), dowody, liczby=liczby)
    # która kampania już daje kontakty: najwięcej kontaktów, przy remisie najniższy koszt kontaktu
    po_nazwie = {K(k["nazwa"]): k for k in _kampanie(ctx["dane"])}
    wyniki_k = []
    for n in kontaktowe:
        k = po_nazwie.get(K(n))
        kk = koszt_kampanii(ctx, k) if k else None
        if kk is None:
            kontakty = len(indeks(ctx)["leady_kamp"].get(K(n), []))
            wyniki_k.append((kontakty, None, n))
        else:
            wyniki_k.append((kk["kontakty"], kk["wydane"] / kk["kontakty"] if kk["kontakty"] else None, n))
    for kontakty, koszt, n in sorted(wyniki_k, key=lambda x: (-x[0], x[1] if x[1] is not None else 1e9)):
        dowody.append("%s: %d %s%s." % (n, kontakty, odm(kontakty, "kontakt", "kontakty", "kontaktów"),
                                        ", koszt kontaktu %s" % zl(koszt) if koszt is not None else ""))
    # którą zostawić: według wiedzy wiadomości przed formularzem (niższy próg wejścia: zasady-rynku.md zasada 4,
    # meta-jak-to-dziala.md sekcja 3 pkt 2), spośród wszystkich kampanii kontaktowych z kontaktami, także wyłączonych
    kandydaci = []
    for k in _kampanie(ctx["dane"]):
        if not kontaktowa(k):
            continue
        kk = koszt_kampanii(ctx, k)
        if kk is None:
            kandydaci.append((len(indeks(ctx)["leady_kamp"].get(K(k["nazwa"]), [])), None, k))
        else:
            kandydaci.append((kk["kontakty"], kk["wydane"] / kk["kontakty"] if kk["kontakty"] else None, k))
    kandydaci = [x for x in kandydaci if x[0] > 0]
    kandydaci.sort(key=lambda x: (x[2].get("cel") != "rozmowy", -x[0], x[1] if x[1] is not None else 1e9))
    najl = kandydaci[0] if kandydaci else None
    if najl:
        nazwa = najl[2]["nazwa"]
        liczby["zostaw"] = nazwa
        wl_k = {K(n) for n in wl}
        wiad = " (wiadomości mają niższy próg niż formularz)" if najl[2].get("cel") == "rozmowy" else ""
        wlacz = "" if K(nazwa) in wl_k else "; jest wyłączona: najpierw włącz ją ponownie"
        krok = ("Zdecyduj, czy zostawić jedną kampanię kontaktową: zostaw %s%s, która dawała kontakty (%d%s)%s, "
                "i nie wyłączaj jej, zanim inna się sprawdzi; ogranicz przekazy do 1-2 (decyzja właściciela)."
                % (nazwa, wiad, najl[0], ", %s za kontakt" % zl(najl[1]) if najl[1] is not None else "", wlacz))
    else:
        krok = "Zdecyduj, czy zostawić jedną kampanię kontaktową i 1-2 przekazy (decyzja właściciela)."
    return wynik(f, "zolte", "Budżet rozproszony: %s jednocześnie. Każda dzieli małą liczbę zdarzeń."
                 % " i ".join(powody), dowody, krok, liczby)


# ---------------------------------------------------------------- 11. wlaczona_bez_emisji

@regula("wlaczona_bez_emisji", "Włączona kampania bez emisji",
        "wiedza/meta-jak-to-dziala.md, sekcja 4 pkt 6 i sekcja 1 (Miejsca)")
def wlaczona_bez_emisji(ctx):
    f = wlaczona_bez_emisji
    dane, teraz = ctx["dane"], ctx["teraz"]
    if not _kampanie(dane):
        return brak(f, "Brak kampanii w rejestrze.")
    wl = {n: s for n, s in _wlaczone(ctx["stan"]).items() if (num(s.get("budzet_dzienny")) or 0) > 0}
    if not wl:
        return None
    po_kamp = {k["nazwa"]: k for k in _kampanie(dane)}
    zd_ob = indeks(ctx)["zd_ob"]
    trafienia, bez_danych, dowody = [], [], []
    for n, s in sorted(wl.items()):
        k = po_kamp.get(n) or {"nazwa": n}
        wlacz = [t for t, z in zd_ob.get(K(n), []) if z.get("pole") == "stan" and z.get("na") == "wl"]
        od = max(wlacz) if wlacz else parse(k.get("start"))
        if od is None or teraz - od < datetime.timedelta(hours=4):
            dowody.append("%s: włączona %s, mniej niż 4 h temu albo bez daty." % (n, dz(od) if od else "bez daty"))
            continue
        lista = [x for x in migawki_kampanii(ctx, k) if num(x["m"].get("wydane")) is not None and x["do"] > od]
        if not lista:
            bez_danych.append(n)
            continue
        ost = max(lista, key=lambda x: (x["do"], -x["dl"].total_seconds()))
        wyd = num(ost["m"]["wydane"])
        okres = okres_tekst(ost["m"].get("od"), ost["m"].get("do"))
        dowody.append("%s: włączona %s, budżet %s dziennie, ostatnia migawka %s: %s."
                      % (n, dz(od), zl(s.get("budzet_dzienny")), okres, zl(wyd)))
        if wyd == 0:
            trafienia.append((n, od, s, okres))
    for n in bez_danych:
        dowody.append("%s: brak migawek po włączeniu." % n)
    if trafienia:
        n, od, s, okres = trafienia[0]
        inne = "" if len(trafienia) == 1 else " Takich kampanii: %d." % len(trafienia)
        w = wynik(f, "zolte", "%s włączona %s z budżetem %s dziennie, a ostatnia migawka (%s) pokazuje 0 zł: "
                  "nie emituje.%s" % (n, dz(od), zl(s.get("budzet_dzienny")), okres, inne), dowody,
                  "Sprawdź w menedżerze reklam stan i odrzucenia %s i zdecyduj, czy ją zostawić, skoro zajmuje "
                  "%s budżetu dziennie (decyzja właściciela)." % (n, zl(s.get("budzet_dzienny"))),
                  {"bez_emisji": len(trafienia)})
        return _na_otwarte(ctx, w, n, "Do %(data)s sprawdź w menedżerze reklam stan i odrzucenia %(obiekt)s, "
                                      "bez zmian w kampanii.")
    if bez_danych and len(bez_danych) == len(wl):
        return brak(f, "Brak migawek wydatków po włączeniu kampanii: %s." % ", ".join(bez_danych))
    return wynik(f, "zielone", "Włączone kampanie wydają budżet.", dowody, liczby={"bez_emisji": 0})


# ---------------------------------------------------------------- 12. czeste_zmiany

@regula("czeste_zmiany", "Częste zmiany kampanii",
        "wiedza/zasady-meta.md, reguła 7; wiedza/zasady-rynku.md, Czego nie robić 6")
def czeste_zmiany(ctx):
    f = czeste_zmiany
    dane, teraz = ctx["dane"], ctx["teraz"]
    if not dane.get("zdarzenia"):
        if not _kampanie(dane):
            return brak(f, "Brak kampanii i zdarzeń (zmian kampanii) w rejestrze.",
                        krok="Uzupełnij rejestr: dopisz kampanie i zmiany stanu i budżetu z historii zmian konta.")
        return wynik(f, "zielone", "Brak zmian stanu i budżetu kampanii w rejestrze.",
                     ["Zdarzeń w rejestrze: 0."], liczby={"zmiany_7_dni": 0, "obiekty": 0})
    od = teraz - TYDZIEN
    ostatnie = [(t, z) for t, z in indeks(ctx)["zd"] if t > od and z.get("pole") in ("stan", "budzet_dzienny")]
    # ta sama kampania zapisana różnie (myślnik, wielkość liter): jedna grupa pod pierwszą pisownią
    scalone = {}
    for t, z in ostatnie:
        g = scalone.setdefault(K(z.get("obiekt") or "bez nazwy"), [z.get("obiekt") or "bez nazwy", []])
        g[1].append((t, z))
    po_obiekcie = {o: lista for o, lista in scalone.values()}
    trafienia, dowody = [], []
    for o, lista in sorted(po_obiekcie.items()):
        opis = "; ".join("%s %s z %s na %s" % (dz(t), "budżet" if z.get("pole") == "budzet_dzienny" else "stan",
                                                _wart(z.get("z"), z.get("pole")), _wart(z.get("na"), z.get("pole")))
                         for t, z in lista[-10:])
        dowody.append("%s: %s%s." % (o, opis, "" if len(lista) <= 10 else " (ostatnie 10 z %d)" % len(lista)))
        duze = []
        for t, z in lista:
            a, b = num(z.get("z")), num(z.get("na"))
            if z.get("pole") == "budzet_dzienny" and a and b is not None and abs(b - a) / a > 0.2:
                duze.append((t, a, b))
        if len(lista) >= 3 or duze:
            trafienia.append((o, lista, duze))
    liczby = {"zmiany_7_dni": len(ostatnie), "obiekty": len(trafienia)}
    if not trafienia:
        return wynik(f, "zielone", "W ostatnich 7 dniach %d %s stanu i budżetu, bez dużych skoków budżetu."
                     % (len(ostatnie), odm(len(ostatnie), "zmiana", "zmiany", "zmian")),
                     _obetnij(dowody, 20, "obiektów"), liczby=liczby)
    trafienia.sort(key=lambda x: (-len(x[1]), -len(x[2])))
    o, lista, duze = trafienia[0]
    czesci = []
    if len(lista) >= 3:
        czesci.append("%d %s stanu i budżetu w 7 dniach" % (len(lista), odm(len(lista), "zmiana", "zmiany", "zmian")))
    if duze:
        t, a, b = max(duze, key=lambda d: abs(d[2] - d[1]) / d[1])
        czesci.append("zmiana budżetu %s z %s na %s (%s)" % (dz(t), zl(a), zl(b), proc((b - a) / a * 100)))
    inne = "" if len(trafienia) == 1 else " Podobnie: %s." % lista_tekst([x[0] for x in trafienia[1:]], 5)
    w = wynik(f, "zolte", "%s: %s. Każda taka zmiana zaczyna naukę od nowa.%s" % (o, ", ".join(czesci), inne),
              _obetnij(dowody, 20, "obiektów"), "Zdecyduj o zmianach raz na 7 dni i zmieniaj budżet najwyżej o ok. 20% na raz "
              "(decyzja właściciela).", liczby)
    # zmiana < 7 dni temu i decyzja z terminem oceny: nie zalecaj kolejnej zmiany, poczekaj do oceny
    return _na_otwarte(ctx, w, o, "Poczekaj do %(data)s bez kolejnych zmian %(obiekt)s: każda zmiana zaczyna "
                                  "naukę od nowa, budżet najwyżej o ok. 20%% na raz.")


def _wart(v, pole):
    if pole == "budzet_dzienny" and num(v) is not None:
        return zl(v)
    return {"wl": "włączona", "wyl": "wyłączona"}.get(v, str(v) if v is not None else "brak")


# ---------------------------------------------------------------- 13. follow_up

RYTM_PROB = (1, 3, 7, 14)        # ciepły lead: kolejne próby po 1, 3, 7 i 14 dniach, najwyżej 4
DNI_DO_ZAMKNIECIA = 7            # po ostatniej próbie bez odpowiedzi: propozycja zamknięcia


def cieply(lead, teraz=None):
    """Ciepły lead: podał auto i zakres albo dostał już cenę (odpowiedź z ceną, etap wycena lub dalej)."""
    return bool(lead.get("auto_i_zakres") or lead.get("odpowiedz_cena")
                or _ranga_etapu(etap_na(lead, teraz)) >= 1)


def nastepna_proba(lead, teraz):
    """Co dostaje lead z kolejką klienta (runda 6 C): "cena" (zimny, nigdy nie dostał ceny: jedna wiadomość z ceną),
    "proba" (ciepły: kolejna próba w rytmie 1, 3, 7, 14 dni), "ostatnia" (ciepły, czwarta próba: ostatnie
    przypomnienie), "zamknij" (po ostatniej próbie minęło 7 dni) albo None (jeszcze nie czas)."""
    proby = sorted(t for t in (parse(x) for x in lead.get("proby") or []) if t is not None and t <= teraz)
    ost = proby[-1] if proby else None
    baza = [t for t in (parse(lead.get("ostatnia_wiadomosc")), parse(lead.get("nastepny_kontakt")), ost)
            if t is not None and t <= teraz]
    od = max(baza) if baza else parse(lead.get("pierwszy_kontakt"))
    dni_od = (teraz - od).total_seconds() / 86400.0 if od else 0.0
    if not cieply(lead, teraz):
        if not proby:
            return "cena"
        return "zamknij" if dni_od >= DNI_DO_ZAMKNIECIA else None
    n = len(proby)
    if n >= len(RYTM_PROB):
        return "zamknij" if dni_od >= DNI_DO_ZAMKNIECIA else None
    przerwa = RYTM_PROB[n] - (RYTM_PROB[n - 1] if n else 0)
    if n and dni_od < przerwa:
        return None
    return "ostatnia" if n == len(RYTM_PROB) - 1 else "proba"


def _cena_od(ctx):
    ceny = [num(c.get("cena_od")) for c in (ctx.get("profil") or {}).get("cennik") or [] if isinstance(c, dict)]
    ceny = [c for c in ceny if c]
    return zl(min(ceny)) if ceny else None


def krok_prob(ctx, grupy, kiedy):
    """Krok follow_up z grup leadów (bez zamknięć: te idą osobną propozycją do weta)."""
    teraz = ctx["teraz"]
    czesci = []
    if grupy.get("cena"):
        cena = _cena_od(ctx)
        czesci.append("%s nigdy nie %s ceny: jedna wiadomość z ceną%s" % (
            lista_id(kolejnosc_leadow(grupy["cena"], teraz)), "dostał" if len(grupy["cena"]) == 1 else "dostali",
            " od %s" % cena if cena else ""))
    if grupy.get("proba"):
        czesci.append("%s: kolejna próba z nową wartością (film, przykład, termin)"
                      % lista_id(kolejnosc_leadow(grupy["proba"], teraz)))
    if grupy.get("ostatnia"):
        czesci.append("%s: jedno przypomnienie, potem zamknąć" % lista_id(kolejnosc_leadow(grupy["ostatnia"], teraz)))
    if not czesci:
        return ("Zamknij jako stracony (brak odpowiedzi): %s."
                % lista_id(kolejnosc_leadow(grupy.get("zamknij") or [], teraz)))
    return "Wyślij %s (wysyła tylko właściciel): %s." % (kiedy, "; ".join(czesci))



@regula("follow_up", "Kto czeka na odpowiedź i kolejne próby",
        "wiedza/zasady-sprzedaz.md, reguły 3 i 15, sekcja 3.2 (rytm 1/3/7/14 dni); wiedza/zasady-rynku.md, zasada 3")
def follow_up(ctx):
    f = follow_up
    teraz = ctx["teraz"]
    lista = indeks(ctx)["leady"]
    if not lista:
        return brak(f, "Brak leadów w rejestrze.", krok="Uzupełnij rejestr: dopisz kontakty (leady).")
    otwarte_l = [lead for _, lead in lista if etap_na(lead, teraz) not in ZAMKNIETE]
    if not otwarte_l:
        return wynik(f, "zielone", "Brak otwartych leadów: każdy jest klientem albo stracony.",
                     ["Leadów: %d, otwartych: 0." % len(lista)], liczby={"otwarte": 0})
    z_polami = [lead for lead in otwarte_l if lead.get("kolej") in ("wlasciciel", "klient")
                or lead.get("szkic") is not None or lead.get("ostatnia_wiadomosc")]
    if not z_polami:
        return brak(f, "Brak pól kolej i ostatnia_wiadomosc przy otwartych leadach, więc nie wiadomo, kto czeka "
                       "na odpowiedź.",
                    krok="Uzupełnij rejestr: przy otwartych leadach wpisz, czyja kolej (studio albo klient), kiedy "
                         "była ostatnia wiadomość i czy szkic czeka na wysłanie.",
                    liczby={"otwarte": len(otwarte_l)})
    pr_min = prog(ctx, "czas_odpowiedzi_min", 15) or 15
    # „szkic”, „kolej” i „ostatnia_wiadomosc” nie mają historii: to stan z chwili najnowszego wpisu rejestru.
    # Szkic liczy się tylko przy kontroli nie wcześniejszej niż 1 dzień przed tym wpisem (kontrola wsteczna szkiców
    # nie widzi); przy kontroli wcześniejszej niż ten wpis dowody mówią, z jakiego dnia jest stan rozmów.
    najn = indeks(ctx)["najnowszy"]
    szkic_aktualny = najn is None or teraz >= najn - DZIEN
    studio, klient, szkice, bez, odlozone = [], [], [], [], []
    proby_grupy = {}                                     # runda 6 C: cena | proba | ostatnia | zamknij -> leady
    for lead in otwarte_l:
        if odlozony(lead, teraz):
            odlozone.append(lead)                        # uzgodniony późniejszy kontakt: nie ma go w liście do zrobienia
            continue
        ost = parse(lead.get("ostatnia_wiadomosc"))
        if ost is not None and ost > teraz:
            continue                                     # stan z przyszłości względem chwili kontroli
        if lead.get("szkic") is True and szkic_aktualny:
            szkice.append(lead)
        kolej = lead.get("kolej")
        nk = parse(lead.get("nastepny_kontakt"))         # uzgodniony kontakt już nadszedł: rytm liczony od niego
        if kolej == "wlasciciel":
            od = ost or parse(lead.get("pierwszy_kontakt"))
            m = (teraz - od).total_seconds() / 60.0
            if m > pr_min:
                studio.append((m, lead))
        elif kolej == "klient":
            if ost is None and nk is None:
                bez.append(lead)
                continue
            od = max(t for t in (ost, nk) if t is not None)
            d = (teraz - od).total_seconds() / 86400.0
            co = nastepna_proba(lead, teraz)
            if co is not None and (d >= 1 or (nk is not None and od == nk and d >= 0)):
                klient.append((d, lead))
                proby_grupy.setdefault(co, []).append(lead)
        elif (lead.get("etap") or "zapytanie") != etap_na(lead, teraz):
            continue                                     # etap zmienił się po teraz (np. stracony później): kolej nieznana
        else:
            bez.append(lead)
    studio.sort(key=lambda x: -x[0])
    po_kolei = {id(l): i for i, l in enumerate(kolejnosc_leadow([l for _, l in klient], teraz))}
    klient.sort(key=lambda x: po_kolei[id(x[1])])
    szkice = kolejnosc_leadow(szkice, teraz)
    sw = "zielone"
    czesci, dowody = [], []
    if najn is not None and teraz < najn:
        dowody.append("Stan rozmów z dnia ostatniego wpisu rejestru (%s): kolej, ostatnia wiadomość i szkice nie "
                      "mają historii." % dzien(najn))
    if studio:
        sw = "czerwone" if studio[0][0] > 60 else "zolte"
        czesci.append("%d %s czeka na odpowiedź studia (najdłużej %s: %s)"
                      % (len(studio), odm(len(studio), "lead", "leady", "leadów"), studio[0][1].get("id") or "lead",
                         minuty(studio[0][0])))
        dowody.append("Czeka na odpowiedź studia: %s; próg %s, czerwone po 1 h%s."
                      % (lista_tekst(["%s %s" % (l.get("id") or "lead", minuty(m)) for m, l in studio], 8, "; "),
                         minuty(pr_min), dopisek_progu(ctx, "czas_odpowiedzi_min")))
    if klient:
        najd = max(klient, key=lambda x: x[0])
        sw_k = "czerwone" if najd[0] >= 5 else "zolte"
        sw = najgorsze({sw, sw_k})
        czesci.append("%d %s bez kolejnej próby od co najmniej 1 dnia (najdłużej %s: %s)"
                      % (len(klient), odm(len(klient), "lead", "leady", "leadów"), najd[1].get("id") or "lead",
                         dni(najd[0])))
        dowody.append("Kolej klienta, bez kolejnej próby (kolejność kontaktu: etap, wartość, ostatnia wiadomość): %s; "
                      "rytm prób 1, 3, 7 i 14 dni, czerwone od 5 dni."
                      % lista_tekst(["%s %s (ostatnia %s)" % (l.get("id") or "lead", dni(d),
                                                              dzien_wpisu(l.get("ostatnia_wiadomosc"))
                                                              if l.get("ostatnia_wiadomosc") else "brak")
                                     for d, l in klient], 8, "; "))
    if szkice:
        sw = najgorsze({sw, "zolte"})
        czesci.append("%d %s czeka na wysłanie przez właściciela (%s)"
                      % (len(szkice), odm(len(szkice), "szkic", "szkice", "szkiców"), lista_id(szkice)))
        dowody.append("Szkice czekają na wysłanie przez właściciela: %s." % lista_id(szkice, 12))
    if bez:
        dowody.append("Otwarte leady bez kolei albo daty ostatniej wiadomości: %s." % lista_id(bez, 12))
    if odlozone:
        dowody.append("Uzgodniony późniejszy kontakt, poza listą do zrobienia: %s." % tekst_odlozonych(odlozone))
    liczby = {"otwarte": len(otwarte_l), "czeka_studio": len(studio), "czeka_klient": len(klient),
              "szkice": len(szkice), "najdluzej_dni": round(max(d for d, _ in klient), 1) if klient else 0,
              "odlozone": len(odlozone), "kolejnosc": [l.get("id") for l in (szkice or [l for _, l in klient])]}
    if sw == "zielone":
        wn = ("Żaden otwarty lead nie czeka: studio odpisało, a kolejne próby są w rytmie 1, 3, 7 i 14 dni."
              if not odlozone else
              "Żaden otwarty lead nie czeka teraz; %s." % tekst_odlozonych(odlozone))
        return wynik(f, "zielone", wn, dowody, liczby=liczby)
    wn = "; ".join(czesci) + "."
    wn = wn[:1].upper() + wn[1:]
    kiedy = termin_wyslania(teraz)
    zalegle_szkice = [l for l in szkice if any(l is x for _, x in klient) or any(l is x for _, x in studio)]
    if szkice:
        krok = ("Wyślij szkice%s: %s (wysyła tylko właściciel); potem kolejne próby po 1, 3, 7 i 14 dniach, każda "
                "z nową wartością i terminem." % (" " + kiedy if zalegle_szkice else "", lista_id(szkice)))
    elif studio:
        krok = ("Odpowiedz %s (%s): cena dla tego auta i dwa terminy (%s) do wyboru (odpowiada właściciel)."
                % (lista_id([l for _, l in studio]), kiedy, spotkanie(ctx)))
    else:
        krok = krok_prob(ctx, proby_grupy, kiedy)
    zamknij = kolejnosc_leadow(proby_grupy.get("zamknij") or [], teraz)
    liczby["do_zamkniecia"] = [l.get("id") for l in zamknij if l.get("id")]
    liczby["tylko_zamkniecie"] = bool(zamknij) and not studio and not szkice and \
        not any(proby_grupy.get(g) for g in ("cena", "proba", "ostatnia"))
    if odlozone:
        krok += " %s." % tekst_odlozonych(odlozone)
    liczby["termin_wyslania"] = kiedy
    return wynik(f, sw, wn, dowody, krok, liczby)


# ---------------------------------------------------------------- 14. koszt_klienta

@regula("koszt_klienta", "Koszt oględzin i klienta",
        "wiedza/zasady-meta.md, reguła 2; wiedza/zasady-rynku.md, Czego nie robić 2; próg z kursu (koszt_klienta)")
def koszt_klienta(ctx):
    f = koszt_klienta
    dane, teraz = ctx["dane"], ctx["teraz"]
    if not _kampanie(dane) and not dane.get("wskazniki"):
        return None
    wyd, ile_m = wydatki_w(ctx, None, teraz)
    if not ile_m:
        return brak(f, "Brak migawek wydatków reklam, więc nie da się policzyć kosztu klienta.",
                    krok="Uzupełnij rejestr: dopisz migawki wydatków kampanii.")
    pr = prog(ctx, "koszt_klienta")
    mnoz = prog(ctx, "mnoznik_kosztu", 2) or 2
    lista = [lead for _, lead in indeks(ctx)["leady"]]
    og = sum(1 for lead in lista if doszedl(lead, PO_OGLEDZINACH, teraz))
    kl = sum(1 for lead in lista if doszedl(lead, ("zadatek", "klient"), teraz))
    sp = spotkanie(ctx)
    dowody = ["Wydatki reklam do %s: ok. %s (migawki przycięte, bez dublowania reklam i kampanii, %d%s)."
              % (dz(teraz), zl(wyd), ile_m, dopisek_luk(ctx, None, teraz)),
              "Zapytania: %d, %s: %d%s, klienci z zadatkiem: %d." % (
                  len(lista), sp, og, " (ok. %s na jedno)" % zl(wyd / og) if og else "", kl)]
    liczby = {"wydane": round(wyd, 2), "ogledziny": og, "klienci": kl,
              "koszt_ogledzin": round(wyd / og, 2) if og else None,
              "koszt_klienta": round(wyd / kl, 2) if kl else None}
    if not pr:
        return brak(f, "Brak progu kosztu klienta w kursie.", krok="Uzupełnij kurs: wpisz próg koszt_klienta.",
                    liczby=liczby)
    dowody.append("Próg: %s za klienta%s; czerwone ponad %s×." % (zl(pr), dopisek_progu(ctx, "koszt_klienta"),
                                                                  liczba_pl(mnoz)))
    if kl:
        koszt = wyd / kl
        sw = "czerwone" if koszt > mnoz * pr else "zolte" if koszt > pr else "zielone"
        wn = "Koszt klienta ok. %s (%s na %d %s), próg %s." % (zl(koszt), zl(wyd), kl,
                                                                 odm(kl, "klienta", "klientów", "klientów"), zl(pr))
    else:
        if wyd <= pr:
            return brak(f, "Za mało wydatków do oceny kosztu klienta (ok. %s, próg %s) i jeszcze 0 klientów."
                        % (zl(wyd), zl(pr)), krok="Obserwuj koszt klienta do wydatków powyżej progu.",
                        liczby=liczby)
        sw = "czerwone" if wyd > mnoz * pr else "zolte"
        wn = "Ok. %s wydane na reklamy i 0 klientów z zadatkiem (%s: %d), próg %s za klienta." % (
            zl(wyd), sp, og, zl(pr))
    if sw == "zielone":
        return wynik(f, sw, wn, dowody, liczby=liczby)
    return wynik(f, sw, wn, dowody,
                 "Sprawdź domknięcie (odpowiedź z ceną i terminem, follow-up, %s), zanim dołożysz budżet: liczy się "
                 "koszt klienta, nie kliknięć ani kontaktów (decyzja właściciela)." % sp, liczby)


# ---------------------------------------------------------------- 15. kamienie_decyzje

@regula("kamienie_decyzje", "Kamienie kursu i decyzje do oceny",
        "wiedza/zasady-meta.md, reguła 7 (decyzje co 7 dni); wiedza/zasady-sprzedaz.md, reguła 23; kamienie z kursu")
def kamienie_decyzje(ctx):
    f = kamienie_decyzje
    teraz = ctx["teraz"]
    kamienie = [k for k in (ctx["kurs"] or {}).get("kamienie") or [] if isinstance(k, dict) and k.get("termin")]
    decyzje = [d for d in ctx["dane"].get("decyzje") or [] if isinstance(d, dict) and d.get("sprawdzic_po")
               and parse(d.get("kiedy")) and parse(d.get("kiedy")) <= teraz]
    if not kamienie and not decyzje:
        return brak(f, "Brak kamieni kursu z terminem i decyzji z datą oceny.",
                    krok="Uzupełnij kurs i rejestr: kamienie z terminem i decyzje z datą oceny (sprawdzic_po).")
    po_terminie = sorted((k for k in kamienie if (k.get("stan") or "otwarty") == "otwarty"
                          and koniec(k.get("termin")) and koniec(k.get("termin")) <= teraz),
                         key=lambda k: parse(k["termin"]))
    do_oceny = sorted((d for d in decyzje if not d.get("wynik") and parse(d.get("sprawdzic_po"))
                       and parse(d.get("sprawdzic_po")) <= teraz), key=lambda d: parse(d["sprawdzic_po"]))
    dowody = []
    for k in po_terminie[:8]:
        dowody.append("Kamień „%s”: termin %s, stan otwarty (kryterium: %s)." % (
            _krotko(k.get("nazwa")), dzien(parse(k["termin"])), _krotko(k.get("kryterium")) or "brak"))
    if len(po_terminie) > 8:
        dowody.append("I %d %s po terminie." % (len(po_terminie) - 8, odm(len(po_terminie) - 8, "inny kamień",
                                                                          "inne kamienie", "innych kamieni")))
    for d in do_oceny[:8]:
        dowody.append("Decyzja z %s (%s): ocena %s, wynik niewpisany." % (
            dzien(parse(d["kiedy"])), _krotko(d.get("co")), dz(parse(d["sprawdzic_po"]))))
    if len(do_oceny) > 8:
        dowody.append("I %d %s do oceny." % (len(do_oceny) - 8, odm(len(do_oceny) - 8, "inna decyzja",
                                                                     "inne decyzje", "innych decyzji")))
    nast_k = [k for k in kamienie if (k.get("stan") or "otwarty") == "otwarty" and koniec(k["termin"])
              and koniec(k["termin"]) > teraz]
    nast_d = [d for d in decyzje if not d.get("wynik") and parse(d["sprawdzic_po"]) and parse(d["sprawdzic_po"]) > teraz]
    if nast_k:
        k = min(nast_k, key=lambda k: parse(k["termin"]))
        dowody.append("Najbliższy kamień: „%s”, %s." % (_krotko(k.get("nazwa")), dzien(parse(k["termin"]))))
    if nast_d:
        d = min(nast_d, key=lambda d: parse(d["sprawdzic_po"]))
        dowody.append("Najbliższa ocena decyzji: %s (%s)." % (dz(parse(d["sprawdzic_po"])), _krotko(d.get("co"))))
    liczby = {"kamienie_po_terminie": len(po_terminie), "decyzje_do_oceny": len(do_oceny)}
    if not po_terminie and not do_oceny:
        return wynik(f, "zielone", "Brak kamieni po terminie i decyzji czekających na ocenę.", dowody, liczby=liczby)
    czesci = []
    if po_terminie:
        czesci.append("%d %s kursu po terminie bez oceny" % (len(po_terminie), odm(len(po_terminie), "kamień",
                                                                                     "kamienie", "kamieni")))
    if do_oceny:
        czesci.append("%d %s z minioną datą oceny bez wyniku" % (len(do_oceny), odm(len(do_oceny), "decyzja",
                                                                                     "decyzje", "decyzji")))
    if do_oceny:
        d = do_oceny[0]
        krok = ("Oceń decyzję z %s (%s): wpisz wynik w rejestrze i zdecyduj, co dalej (decyzja właściciela)."
                % (dzien(parse(d["kiedy"])), _krotko(d.get("co"))))
    else:
        k = po_terminie[0]
        krok = ("Oceń kamień „%s” (termin %s): zaznacz w kursie, czy osiągnięty, i zdecyduj, co dalej "
                "(decyzja właściciela)." % (_krotko(k.get("nazwa")), dzien(parse(k["termin"]))))
    return wynik(f, "zolte", "Do oceny: %s." % " i ".join(czesci), dowody, krok, liczby)


# ---------------------------------------------------------------- 16. martwy_okres

@regula("martwy_okres", "Umówienie przed martwym okresem",
        "wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 5 (święta to martwy okres, umówić w tygodniu przed nimi); "
        "martwe okresy z kursu")
def martwy_okres(ctx):
    f = martwy_okres
    teraz = ctx["teraz"]
    okresy = []
    for o in (ctx["kurs"] or {}).get("martwe_okresy") or []:
        if not isinstance(o, dict):
            continue
        a, b = parse(o.get("od")), koniec(o.get("do"))
        if a is None or b is None or b <= a:
            continue
        okresy.append((a, b, o.get("nazwa") or "martwy okres"))
    if not okresy:
        return None
    sp = spotkanie(ctx)
    trwa = [x for x in okresy if x[0] <= teraz < x[1]]
    if trwa:
        a, b, nazwa = trwa[0]
        return wynik(f, "zielone", "Trwa martwy okres „%s” (%s-%s): kontakty i odpowiedzi wracają po nim."
                     % (nazwa, dzien(a), dzien(b - DZIEN)), ["Koniec: %s." % dz(b)], liczby={"trwa": True})
    przed = sorted(x for x in okresy if x[0] > teraz)
    if not przed:
        return wynik(f, "zielone", "Brak martwych okresów przed nami w kursie.", liczby={"dni_do": None})
    a, b, nazwa = przed[0]
    dni_do = (a - teraz).total_seconds() / 86400.0
    dowody = ["Martwy okres „%s”: %s-%s, zostało %s." % (nazwa, dzien(a), dzien(b - DZIEN), dni(dni_do))]
    liczby = {"dni_do": round(dni_do, 1), "nazwa": nazwa}
    if dni_do > 10:
        return wynik(f, "zielone", "Do martwego okresu „%s” (%s) zostało %s." % (nazwa, dzien(a), dni(dni_do)),
                     dowody, liczby=liczby)
    kandydaci = [lead for _, lead in indeks(ctx)["leady"]
                 if etap_na(lead, teraz) in ("wycena", "termin") and not doszedl(lead, PO_OGLEDZINACH, teraz)]
    # lead z uzgodnionym kontaktem po teraz (np. „po nowym roku”) nie jest do umówienia przed okresem
    odl = [lead for lead in kandydaci if odlozony(lead, teraz)]
    do_umowienia = kolejnosc_leadow([lead for lead in kandydaci if not odlozony(lead, teraz)], teraz)
    liczby["do_umowienia"] = len(do_umowienia)
    if odl:
        dowody.append("Uzgodniony późniejszy kontakt, poza listą: %s." % tekst_odlozonych(odl))
    if not do_umowienia:
        return wynik(f, "zielone", "Do martwego okresu „%s” (%s) zostało %s; brak leadów w etapie wycena albo "
                     "termin %s do umówienia." % (nazwa, dzien(a), dni(dni_do), bez_spotkania(ctx)), dowody,
                     liczby=liczby)
    dowody.append("W etapie wycena albo termin, %s: %s." % (bez_spotkania(ctx), lista_id(do_umowienia, 12)))
    ostatni = a - DZIEN
    return wynik(f, "zolte", "Do martwego okresu „%s” (od %s) zostało %s, a %d %s w etapie wycena albo termin "
                 "nie ma umówionych: %s." % (nazwa, dzien(a), dni(dni_do), len(do_umowienia),
                                             odm(len(do_umowienia), "lead", "leady", "leadów"), lista_id(do_umowienia)),
                 dowody, "Umów %s przed okresem „%s” (najpóźniej %s): %s (wiadomości wysyła tylko właściciel).%s"
                 % (sp, nazwa, dzien(ostatni), lista_id(do_umowienia),
                    " %s." % tekst_odlozonych(odl) if odl else ""), liczby)


# ---------------------------------------------------------------- 17. zmiany_agenta

@regula("zmiany_agenta", "Zmiany w reklamach zrobione przez agenta",
        "wiedza/meta-jak-to-dziala.md, sekcja 4 pkt 7 i sekcja 1 (Kto zmienił reklamę); zasady właściciela w profilu")
def zmiany_agenta(ctx):
    f = zmiany_agenta
    dane, teraz = ctx["dane"], ctx["teraz"]
    if not _kampanie(dane) and not dane.get("zdarzenia"):
        return None
    agent = [(t, z) for t, z in indeks(ctx)["zd"] if (z.get("kto") or "").strip().lower() == "agent"]
    okno = teraz - 2 * TYDZIEN
    swieze = [(t, z) for t, z in agent if t >= okno]
    # zmiana na wyraźną prośbę właściciela (na_prosbe: true) to tylko informacja; bez potwierdzonej prośby: żółte
    bez_prosby = [(t, z) for t, z in swieze if z.get("na_prosbe") is not True]
    na_prosbe = [(t, z) for t, z in swieze if z.get("na_prosbe") is True]

    def opis(t, z):
        return "%s %s: %s z %s na %s." % (dz(t), z.get("obiekt") or "obiekt", {"budzet_dzienny": "budżet"}.get(
            z.get("pole"), z.get("pole") or "zmiana"), _wart(z.get("z"), z.get("pole")), _wart(z.get("na"), z.get("pole")))

    dowody = []
    if bez_prosby:
        dowody.append("Bez potwierdzonej prośby właściciela%s: %s" % (
            "" if len(bez_prosby) <= 10 else " (ostatnie 10 z %d)" % len(bez_prosby),
            " ".join(opis(t, z) for t, z in bez_prosby[-10:])))
    if na_prosbe:
        dowody.append("Na wyraźną prośbę właściciela (informacja)%s: %s" % (
            "" if len(na_prosbe) <= 10 else " (ostatnie 10 z %d)" % len(na_prosbe),
            " ".join(opis(t, z) for t, z in na_prosbe[-10:])))
    zasady = [s for s in (ctx["profil"] or {}).get("zasady_wlasciciela") or []
              if isinstance(s, str) and ("odczyt" in s.lower() or "agent" in s.lower())]
    if zasady:
        dowody.append("Zasada właściciela: %s" % _krotko(zasady[0], 200))
    liczby = {"zmiany_agenta_14_dni": len(swieze), "bez_prosby_14_dni": len(bez_prosby),
              "na_prosbe_14_dni": len(na_prosbe), "zmiany_agenta": len(agent)}
    if not bez_prosby:
        if not swieze and agent:
            dowody.append("Ostatnia zmiana agenta: %s (ponad 14 dni temu)." % dz(agent[-1][0]))
        wn = ("W ostatnich 14 dniach brak zmian w reklamach zrobionych przez agenta." if not swieze else
              "W ostatnich 14 dniach %d %s agenta w reklamach, %s na wyraźną prośbę właściciela."
              % (len(swieze), odm(len(swieze), "zmiana", "zmiany", "zmian"),
                 "zrobiona" if len(swieze) == 1 else "wszystkie"))
        return wynik(f, "zielone", wn, dowody, liczby=liczby)
    obiekty = sorted({z.get("obiekt") or "obiekt" for _, z in bez_prosby})
    dni_zmian = sorted({t.date() for t, _ in bez_prosby})
    return wynik(f, "zolte", "%d %s w reklamach zrobione przez agenta w 14 dniach bez potwierdzonej prośby właściciela "
                 "(%s); silnik i agenci mają tylko odczyt." % (len(bez_prosby), odm(len(bez_prosby), "zmiana", "zmiany",
                                                                                   "zmian"), lista_tekst(obiekty, 4)),
                 dowody, "Sprawdź, czy zmiany agenta z %s były na Twoją wyraźną prośbę, i zaznacz to w rejestrze "
                 "(pole „na prośbę”); kolejne zmiany w reklamach i budżetach tylko na Twoją wyraźną prośbę (silnik ma "
                 "tylko odczyt)." % lista_tekst(["%d.%02d" % (d.day, d.month) for d in dni_zmian], 5), liczby)


# ---------------------------------------------------------------- katalog

REGULY = [kanal_wylaczony, koszt_kontaktu, brak_kontaktow, suma_budzetow, strona_docelowa, termin_w_odpowiedzi,
          przerwa_tresci, czas_odpowiedzi, lejek, rozproszenie, wlaczona_bez_emisji, czeste_zmiany,
          follow_up, koszt_klienta, kamienie_decyzje, martwy_okres, zmiany_agenta]


def priorytet(rid):
    """Miejsce reguły według wpływu (PRIORYTET); reguły spoza listy na końcu."""
    return PRIORYTET.index(rid) if rid in PRIORYTET else len(PRIORYTET)


def _czysty_wynik(w):
    w["wniosek"] = czysc(w.get("wniosek"))
    w["nastepny_krok"] = czysc(w.get("nastepny_krok"))
    w["dowody"] = [czysc(d) for d in w.get("dowody") or []]
    return w


def ocen(ctx):
    """Wyniki wszystkich reguł w kolejności REGULY (reguły, które nie dotyczą, pomijane).
    Błąd reguły na nietypowych danych nie zatrzymuje reszty: wynik brak_danych z nazwą błędu."""
    out = []
    for r in REGULY:
        try:
            w = r(ctx)
        except Exception as e:  # noqa: BLE001
            w = brak(r, "Reguła nie zadziałała na tych danych (%s)." % type(e).__name__,
                     krok="Sprawdź wpisy rejestru, których dotyczy ta reguła.")
        if w is not None:
            out.append(_czysty_wynik(w))
    return out
