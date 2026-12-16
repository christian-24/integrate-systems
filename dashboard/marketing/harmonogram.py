"""Silnik „Marketing”: harmonogram (umowa w marketing/UMOWA.md, Runda 4, „harmonogram.py i api.py”).

Harmonogram(get_projekty, notify, ...).start(): wątek daemon, co 60 s tick(teraz) w czasie polskim. Projekty aktywne
z marketing/profil.json (bez wstrzymanych, wyłączonych i przykładowych). Zadania z kurs.harmonogram:
- kontrola o godzinach `kontrola`: raport (kontrola.zapisz_raport), wiersz historii, propozycje w rejestrze
  (decyzje.propozycje_z_kontroli), ocena decyzji po `sprawdzic_po` (decyzje.ocena_decyzji, zapis w decyzji);
  potem jedno powiadomienie na projekt, tylko gdy coś się zmieniło;
- analiza modelem o `analiza` (gdy CLI claude dostępne);
- zbieranie konkurencji w dniu i godzinie z `konkurencja` (gdy są konkurenci w profilu i CLI dostępne).
Stan: PANEL_MARKETING_DIR/<pid>/harmonogram.json (0600): ostatni wykonany termin każdego zadania. Zaległe zadanie
z tego samego dnia rusza raz po restarcie (termin zaznaczony przed uruchomieniem: nigdy dwa razy), z dni
poprzednich nie rusza.

Silnik tylko proponuje i informuje: nic nie wysyła klientom, niczego nie zmienia w reklamach. Powiadomienie (ntfy)
jest tylko dla właściciela, bez danych osób i bez kwot leadów, link #marketing.
"""
import contextlib
import datetime
import importlib
import inspect
import json
import os
import re
import tempfile
import threading

from . import wspolne as W

DOMYSLNY = {"kontrola": ["07:00", "15:00"], "analiza": "07:15", "konkurencja": {"dzien": "pon", "godzina": "06:00"},
            "powiadomienia": True}
ZADANIA = ("kontrola", "analiza", "konkurencja")
DNI = ("pon", "wt", "sr", "czw", "pt", "sob", "nd")
DNI_INNE = {"poniedzialek": "pon", "pn": "pon", "wto": "wt", "wtorek": "wt", "sro": "sr", "sroda": "sr",
            "cz": "czw", "czwartek": "czw", "pi": "pt", "piatek": "pt", "so": "sob", "sobota": "sob",
            "n": "nd", "nie": "nd", "ndz": "nd", "niedziela": "nd"}
CO = 60                          # s między tickami wątku
PLIK = "harmonogram.json"
HISTORIA = "historia-kontroli.jsonl"
HISTORIA_MAX = 2000
LINK = "#marketing"
TRENDY = {"lepiej": "lepiej", "gorzej": "gorzej", "bez_zmian": "bez zmian"}
OCENY = {"zielone": "zadziałała", "zolte": "bez wyraźnej zmiany", "czerwone": "nie zadziałała",
         "brak_danych": "brak danych do oceny"}
_GODZINA = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")

_plik_lock = threading.RLock()   # harmonogram.json i historia w tym procesie


class Brak(Exception):
    """Moduł silnika jeszcze niegotowy."""


def _m(nazwa):
    try:
        return importlib.import_module("marketing." + nazwa)
    except ImportError as e:
        raise Brak("Moduł marketingu %s nie jest gotowy (%s)." % (nazwa, e))


def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M") if dt else None


def _dzien(kiedy):
    dt = W.parse_kiedy(kiedy)
    return "%d.%02d" % (dt.day, dt.month) if dt else ""


def _czysty(tekst):
    return W.bez_myslnikow(str(tekst or ""))


# ---------- ustawienia (kurs.harmonogram) ----------

def _godzina(x):
    if not isinstance(x, str):
        return None
    m = _GODZINA.match(x.strip())
    return "%02d:%02d" % (int(m.group(1)), int(m.group(2))) if m else None


def _dzien_tyg(x):
    if not isinstance(x, str):
        return None
    k = W.norm(x).strip(" .")
    if k in DNI:
        return k
    return DNI_INNE.get(k)


def waliduj(dane):
    """Ustawienia harmonogramu z panelu: (ustawienia, None) albo (None, błąd). Brak pola = wartość domyślna;
    `analiza` i `konkurencja` null = wyłączone, `kontrola` [] = bez kontroli z harmonogramu."""
    if not isinstance(dane, dict):
        return None, "Harmonogram musi być obiektem."
    out = ustawienia({"harmonogram": {}})
    if "kontrola" in dane:
        lista = dane["kontrola"]
        if isinstance(lista, str):
            lista = [x for x in re.split(r"[,; ]+", lista) if x]
        if not isinstance(lista, list) or len(lista) > 12:
            return None, "Kontrola: lista godzin GG:MM (najwyżej 12)."
        godziny = []
        for x in lista:
            g = _godzina(x)
            if g is None:
                return None, "Kontrola: zła godzina %s (GG:MM)." % _czysty(x)[:20]
            if g not in godziny:
                godziny.append(g)
        out["kontrola"] = sorted(godziny)
    if "analiza" in dane:
        if dane["analiza"] in (None, ""):
            out["analiza"] = None
        else:
            g = _godzina(dane["analiza"])
            if g is None:
                return None, "Analiza: zła godzina (GG:MM)."
            out["analiza"] = g
    if "konkurencja" in dane:
        k = dane["konkurencja"]
        if k in (None, ""):
            out["konkurencja"] = None
        elif not isinstance(k, dict):
            return None, "Konkurencja: podaj dzień i godzinę."
        else:
            dz, g = _dzien_tyg(k.get("dzien", "pon")), _godzina(k.get("godzina", "06:00"))
            if dz is None:
                return None, "Konkurencja: zły dzień (pon, wt, sr, czw, pt, sob, nd)."
            if g is None:
                return None, "Konkurencja: zła godzina (GG:MM)."
            out["konkurencja"] = {"dzien": dz, "godzina": g}
    if "powiadomienia" in dane:
        if not isinstance(dane["powiadomienia"], bool):
            return None, "Powiadomienia: tak albo nie."
        out["powiadomienia"] = dane["powiadomienia"]
    return out, None


def ustawienia(kurs):
    """kurs.harmonogram z wartościami domyślnymi (brak pola = domyślne, błędna wartość = domyślna)."""
    h = (kurs or {}).get("harmonogram") if isinstance(kurs, dict) else None
    h = h if isinstance(h, dict) else {}
    out = {"kontrola": list(DOMYSLNY["kontrola"]), "analiza": DOMYSLNY["analiza"],
           "konkurencja": dict(DOMYSLNY["konkurencja"]), "powiadomienia": DOMYSLNY["powiadomienia"]}
    if "kontrola" in h:
        lista = h["kontrola"] if isinstance(h["kontrola"], list) else [h["kontrola"]]
        godziny = sorted({g for g in (_godzina(x) for x in lista) if g})
        if godziny or h["kontrola"] == []:
            out["kontrola"] = godziny
    if "analiza" in h:
        out["analiza"] = None if h["analiza"] is None else (_godzina(h["analiza"]) or DOMYSLNY["analiza"])
    if "konkurencja" in h:
        k = h["konkurencja"]
        if k is None:
            out["konkurencja"] = None
        elif isinstance(k, dict):
            out["konkurencja"] = {"dzien": _dzien_tyg(k.get("dzien")) or DOMYSLNY["konkurencja"]["dzien"],
                                  "godzina": _godzina(k.get("godzina")) or DOMYSLNY["konkurencja"]["godzina"]}
    if isinstance(h.get("powiadomienia"), bool):
        out["powiadomienia"] = h["powiadomienia"]
    return out


def _na_dzien(dzien, godzina):
    g = _godzina(godzina)
    if g is None:
        return None
    hh, mm = (int(x) for x in g.split(":"))
    return datetime.datetime(dzien.year, dzien.month, dzien.day, hh, mm)


def terminy_dnia(ust, zadanie, dzien):
    """Chwile zadania w danym dniu (datetime, rosnąco)."""
    if zadanie == "kontrola":
        out = [_na_dzien(dzien, g) for g in ust.get("kontrola") or []]
    elif zadanie == "analiza":
        out = [_na_dzien(dzien, ust["analiza"])] if ust.get("analiza") else []
    elif zadanie == "konkurencja":
        k = ust.get("konkurencja")
        out = [_na_dzien(dzien, k["godzina"])] if k and DNI.index(k["dzien"]) == dzien.weekday() else []
    else:
        out = []
    return sorted(x for x in out if x is not None)


def nalezny(ust, zadanie, teraz, ostatni):
    """Termin do uruchomienia teraz albo None: najpóźniejszy termin z dzisiaj, nie późniejszy niż teraz, jeszcze
    niewykonany (ostatni: „RRRR-MM-DDTGG:MM” ostatnio wykonanego terminu). Kilka zaległych z dzisiaj = jeden raz;
    zaległe z dni poprzednich nie ruszają."""
    sl = [s for s in terminy_dnia(ust, zadanie, teraz.date()) if s <= teraz]
    if not sl:
        return None
    s = sl[-1]
    if isinstance(ostatni, str) and ostatni >= _iso(s):
        return None
    return s


def nastepny(ust, zadanie, teraz, ostatni):
    """Najbliższy termin zadania (zaległy z dzisiaj = zaraz), „RRRR-MM-DDTGG:MM” albo None."""
    s = nalezny(ust, zadanie, teraz, ostatni)
    if s is not None:
        return _iso(s)
    for d in range(0, 8):
        dzien = teraz.date() + datetime.timedelta(days=d)
        for t in terminy_dnia(ust, zadanie, dzien):
            if t > teraz:
                return _iso(t)
    return None


# ---------- pliki stanu i historii ----------

def katalog(rej, pid):
    """Katalog projektu w PANEL_MARKETING_DIR (ten sam co rejestr.json)."""
    return os.path.dirname(rej.sciezka(pid))


def _katalog_0700(kat):
    for d in (os.path.dirname(kat), kat):
        os.makedirs(d, mode=0o700, exist_ok=True)
        with contextlib.suppress(OSError):
            os.chmod(d, 0o700)


def _zapisz_0600(sciezka, tekst):
    kat = os.path.dirname(sciezka)
    _katalog_0700(kat)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=kat)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(tekst)
        os.chmod(tmp, 0o600)
        os.replace(tmp, sciezka)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def stan_czytaj(kat):
    """{"sloty": {zadanie: termin}, "ostatnie": {zadanie: {...}}, "powiadomienie": {...}|None}."""
    try:
        with open(os.path.join(kat, PLIK), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    d = d if isinstance(d, dict) else {}
    out = {"wersja": 1, "sloty": d.get("sloty") if isinstance(d.get("sloty"), dict) else {},
           "ostatnie": d.get("ostatnie") if isinstance(d.get("ostatnie"), dict) else {},
           "powiadomienie": d.get("powiadomienie") if isinstance(d.get("powiadomienie"), dict) else None}
    return out


def stan_zmien(kat, fn):
    """Odczyt, zmiana (fn(stan)), zapis 0600 pod blokadą procesu. Zwraca nowy stan."""
    with _plik_lock:
        st = stan_czytaj(kat)
        fn(st)
        _zapisz_0600(os.path.join(kat, PLIK), json.dumps(st, ensure_ascii=False, indent=1) + "\n")
        return st


def historia_czytaj(kat, limit=HISTORIA_MAX):
    """Wiersze historii kontroli (najstarszy pierwszy), najwyżej `limit` ostatnich."""
    out = []
    try:
        with open(os.path.join(kat, HISTORIA), encoding="utf-8") as f:
            for linia in f:
                linia = linia.strip()
                if not linia:
                    continue
                try:
                    w = json.loads(linia)
                except ValueError:
                    continue
                if isinstance(w, dict):
                    out.append(w)
    except OSError:
        return []
    return out[-limit:]


def historia_dopisz(kat, wpis):
    """Jeden wiersz na kontrolę, plik 0600, najwyżej HISTORIA_MAX wierszy (najstarsze odpadają)."""
    with _plik_lock:
        lista = historia_czytaj(kat) + [wpis]
        tekst = "".join(json.dumps(w, ensure_ascii=False) + "\n" for w in lista[-HISTORIA_MAX:])
        _zapisz_0600(os.path.join(kat, HISTORIA), tekst)


def czytaj_historie(dec, kat):
    """Historia przez decyzje.czytaj_historie(katalog), gdy moduł ją ma (blokada i format modułu decyzji),
    inaczej z pliku (ten sam plik i format)."""
    fn = getattr(dec, "czytaj_historie", None)
    return fn(kat) if callable(fn) else historia_czytaj(kat)


def dopisz_historie(dec, kat, wpis):
    fn = getattr(dec, "dopisz_historie", None)
    if callable(fn):
        fn(kat, wpis)
    else:
        historia_dopisz(kat, wpis)


def kierunek(dec, kat, teraz):
    """decyzje.kierunek(historia, teraz); bez modułu albo historii: za_malo_danych."""
    try:
        k = dec.kierunek(czytaj_historie(dec, kat), teraz)
        if isinstance(k, dict) and k.get("trend"):
            return k
    except Exception:  # noqa: BLE001  (kierunek nie blokuje kontroli)
        pass
    return {"trend": "za_malo_danych", "zdanie": "Za mało kontroli, żeby ocenić kierunek.", "zmiany": [], "punkty": []}


# ---------- kontrola projektu (z harmonogramu i z przycisku „Sprawdź teraz”) ----------

def postep_celow(kurs_m, kurs, fakty, teraz):
    try:
        return kurs_m.postep_celow(kurs, fakty, teraz)
    except TypeError:
        return kurs_m.postep_celow(kurs, fakty)


def nastepne_id(dane, rodzaj, prefiks):
    """Kolejne id wpisu nadane z góry (wewnątrz Rejestr.transakcja, gdy inny wpis ma się do niego odwołać);
    ta sama zasada co w rejestrze: licznik w pliku albo największy numer, plus jeden."""
    licznik = dane.setdefault("licznik", {})
    nr = [licznik.get(rodzaj, 0) if isinstance(licznik.get(rodzaj), int) else 0]
    for w in dane.get(rodzaj) or []:
        i = str((w or {}).get("id") or "")
        if i.startswith(prefiks) and i[len(prefiks):].isdigit():
            nr.append(int(i[len(prefiks):]))
    n = max(nr) + 1
    licznik[rodzaj] = n
    return prefiks + str(n)


def zapisz_propozycje(rej, pid, dec, wynik, teraz):
    """decyzje.propozycje_z_kontroli i zapis w jednej Rejestr.transakcja (pod blokadą rejestru): nowe propozycje
    dochodzą (id nadaje rejestr), wygasłe dostają stan „wygasla”. Zakładamy, że zmienione (i ewentualnie wygasłe)
    funkcja poprawia w `dane` na miejscu, a nowe zwraca jako osobne wpisy (dopisane już do dane albo nie)."""
    wynik_f = {}

    def f(dane):
        nowe, zmienione, wygasle = dec.propozycje_z_kontroli(dane, wynik, teraz)
        lista = dane.setdefault("propozycje", [])
        po_id = {x.get("id"): x for x in lista if isinstance(x, dict) and x.get("id")}
        for i in wygasle or []:
            if i in po_id and po_id[i].get("stan") in (None, "czeka", "wygasla"):
                po_id[i]["stan"] = "wygasla"
        dodane = []
        for w in nowe or []:
            if not isinstance(w, dict):
                continue
            if not any(x is w for x in lista):
                w.pop("id", None)
                lista.append(w)
            dodane.append(w)
        wynik_f.update(nowe=dodane, zmienione=[i for i in zmienione or [] if i in po_id],
                       wygasle=[i for i in wygasle or [] if i in po_id])
        return 200, None, None

    kod, blad, _ = rej.transakcja(pid, f)
    if kod != 200:
        raise RuntimeError(_czysty(blad or "kod %s" % kod))
    return {"nowe": [dict(w) for w in wynik_f.get("nowe") or []], "zmienione": wynik_f.get("zmienione") or [],
            "wygasle": wynik_f.get("wygasle") or [], "bledy": []}


def _do_oceny(dec, dane, teraz):
    """Decyzje do oceny: decyzje.do_oceny, gdy moduł ją ma; inaczej `sprawdzic_po` minęło, a ocena jeszcze nie
    zapadła (brak, za_wczesnie albo brak_danych)."""
    fn = getattr(dec, "do_oceny", None)
    if callable(fn):
        return [d for d in fn(dane, teraz) or [] if isinstance(d, dict) and d.get("id")]
    out = []
    for d in dane.get("decyzje") or []:
        if not isinstance(d, dict) or not d.get("id"):
            continue
        sp = W.parse_kiedy(d.get("sprawdzic_po"))
        o = d.get("ocena")
        if sp is None or sp > teraz or (isinstance(o, dict) and o.get("swiatlo") not in (None, "za_wczesnie",
                                                                                         "brak_danych")):
            continue
        out.append(d)
    return out


def ocen_decyzje(rej, pid, dec, teraz):
    """Ocena decyzji po `sprawdzic_po` (decyzje.ocena_decyzji), zapis w polu `ocena` decyzji (Rejestr.zmien).
    [{"id","kiedy","swiatlo"}] ocen nowych albo zmienionych; „za wcześnie” nie jest zapisywane."""
    dane = rej.wczytaj(pid)
    out = []
    for d in _do_oceny(dec, dane, teraz):
        ocena = dec.ocena_decyzji(dane, d, teraz)
        if not isinstance(ocena, dict) or ocena.get("swiatlo") in (None, "za_wczesnie") or ocena == d.get("ocena"):
            continue
        kod, _, _ = rej.zmien(pid, "decyzje", d["id"], {"ocena": ocena})
        if kod == 200:
            out.append({"id": d["id"], "kiedy": d.get("kiedy"), "swiatlo": ocena.get("swiatlo")})
    return out


def kontrola_projektu(p, rej, teraz, blokada=None, zapis_lock=None):
    """Kontrola projektu p ({"pid","folder","nazwa"}): raport, historia, propozycje, ocena decyzji.
    blokada: blokada zapisów rejestru panelu (propozycje i oceny pod nią); zapis_lock: blokada zapisu plików
    projektu (raport). Błąd raportu (OSError) przechodzi do wołającego; błędy pozostałych kroków trafiają do
    "bledy". {"wynik","raport","historia","nowe","zmienione","wygasle","oceny","kierunek","bledy"}."""
    kurs_m, kontrola_m = _m("kurs"), _m("kontrola")
    pid, folder = p["pid"], p["folder"]
    try:   # nowy projekt: dane startowe (marketing/rejestr-start.json) przed pierwszą kontrolą z harmonogramu
        _m("api").zasil_start(p)
    except Exception:  # noqa: BLE001  (api niepołączone, np. w testach modułu)
        pass
    pk = kurs_m.wczytaj(folder)
    profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
    wynik = kontrola_m.uruchom(rej.wczytaj(pid), profil, kurs, teraz)
    with (zapis_lock or contextlib.nullcontext()):
        raport = kontrola_m.zapisz_raport(folder, wynik, p.get("nazwa") or pid)
    out = {"wynik": wynik, "raport": raport, "historia": None, "nowe": [], "zmienione": [], "wygasle": [],
           "oceny": [], "kierunek": None, "bledy": []}
    try:
        dec = _m("decyzje")
    except Brak as e:
        out["bledy"].append(str(e))
        return out
    kat = katalog(rej, pid)
    try:
        cele = postep_celow(kurs_m, kurs, dict(wynik.get("liczby") or {}), teraz)
        wpis = dec.historia_wpis(wynik, cele, teraz)
        dopisz_historie(dec, kat, wpis)
        out["historia"] = wpis
    except Exception as e:  # noqa: BLE001  (historia nie zatrzymuje kontroli)
        out["bledy"].append("Historia kontroli nie zapisana (%s)." % type(e).__name__)
    with (blokada or contextlib.nullcontext()):
        try:
            z = zapisz_propozycje(rej, pid, dec, wynik, teraz)
            out["bledy"] += z.pop("bledy")
            out.update(z)
        except Exception as e:  # noqa: BLE001
            out["bledy"].append("Propozycje nie odświeżone (%s)." % type(e).__name__)
        try:
            out["oceny"] = ocen_decyzje(rej, pid, dec, teraz)
        except Exception as e:  # noqa: BLE001
            out["bledy"].append("Decyzje nie ocenione (%s)." % type(e).__name__)
    out["kierunek"] = kierunek(dec, kat, teraz)
    return out


# ---------- powiadomienie ----------

def _odmiana(n, jedna, kilka, wiele):
    if n == 1:
        return jedna
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return kilka
    return wiele


def _lista(nazwy, ile=3):
    nazwy = [x for x in nazwy if x]
    if len(nazwy) <= ile:
        return ", ".join(nazwy)
    reszta = len(nazwy) - ile
    return "%s i %d %s" % (", ".join(nazwy[:ile]), reszta, _odmiana(reszta, "inna", "inne", "innych"))


_LEADY = re.compile(r"#\d+(?:\s*(?:,|\bi\b)\s*#\d+)*(?:\s+i\s+\d+\s+inn\w*)?")


def _bez_osob_tekst(tekst, limit=60):
    """Krótki tekst decyzji: bez numerów telefonów, numerów leadów („#4, #7 i 3 inne” = „leady”) i długich
    myślników, przycięty."""
    t = re.sub(r"\s+", " ", _LEADY.sub("leady", _czysty(tekst))).strip()
    if W.ma_telefon(t):
        return "[opis z numerem pominięty]"
    return t if len(t) <= limit else t[:limit - 3].rstrip() + "..."


def _czerwone(wynik):
    return [w for w in (wynik or {}).get("wyniki") or [] if w.get("swiatlo") == "czerwone"]


def _nazwa_reguly(w):
    n = str(w.get("nazwa") or w.get("id") or "")
    return n[:1].lower() + n[1:] if n[:2] != n[:2].upper() else n


def tekst_powiadomienia(nazwa, info, poprzednie, decyzje):
    """(tekst albo None, nowy stan powiadomienia). poprzednie: stan z ostatniego powiadomienia albo None
    (pierwsze: tylko punkt odniesienia dla kierunku i decyzji). decyzje: lista decyzji rejestru."""
    wynik = info.get("wynik") or {}
    czerw = _czerwone(wynik)
    trend = (info.get("kierunek") or {}).get("trend") or "za_malo_danych"
    ids = [d.get("id") for d in decyzje if isinstance(d, dict) and d.get("id")]
    nowy = {"trend": trend, "czerwone": len(czerw), "reguly_czerwone": sorted(w.get("id") for w in czerw),
            "decyzje": ids}
    czesci = []
    if poprzednie is not None:
        przed_n = poprzednie.get("czerwone")
        przed_r = set(poprzednie.get("reguly_czerwone") or [])
        # „bez zmian” po „za mało danych” nic nie mówi; zgłaszamy go tylko po „lepiej” albo „gorzej”
        zmiana_trendu = trend in TRENDY and trend != poprzednie.get("trend") and \
            (trend != "bez_zmian" or poprzednie.get("trend") in ("lepiej", "gorzej"))
        zmiana_licz = isinstance(przed_n, int) and przed_n != len(czerw)
        if zmiana_trendu or zmiana_licz:
            s = "kierunek %s" % TRENDY[trend] if trend in TRENDY else ""
            if zmiana_licz:
                if len(czerw) > przed_n:
                    nazwy = [_nazwa_reguly(w) for w in czerw if w.get("id") not in przed_r]
                    d = "czerwone %d → %d" % (przed_n, len(czerw)) + (": " + _lista(nazwy) if nazwy else "")
                else:
                    teraz_r = {w.get("id") for w in czerw}
                    nazwy = [_nazwa_reguly(w) for w in wynik.get("wyniki") or []
                             if w.get("id") in przed_r and w.get("id") not in teraz_r]
                    d = "czerwone %d → %d" % (przed_n, len(czerw)) + (", poprawa: " + _lista(nazwy) if nazwy else "")
                s = "%s (%s)" % (s, d) if s else d
            czesci.append(s + ".")
    n = len(info.get("nowe") or [])
    if n:
        czesci.append("%d %s do decyzji." % (n, _odmiana(n, "nowa propozycja", "nowe propozycje", "nowych propozycji")))
    for o in info.get("oceny") or []:
        czesci.append("Decyzja z %s oceniona: %s." % (_dzien(o.get("kiedy")) or "?",
                                                       OCENY.get(o.get("swiatlo"), "ocena gotowa")))
    if poprzednie is not None:
        znane = set(poprzednie.get("decyzje") or [])
        nowe_d = [d for d in decyzje if isinstance(d, dict) and d.get("id") and d["id"] not in znane]
        if nowe_d:
            opisy = ["%s (%s)" % (_bez_osob_tekst(d.get("co")), _dzien(d.get("kiedy"))) if _dzien(d.get("kiedy"))
                     else _bez_osob_tekst(d.get("co")) for d in nowe_d]
            czesci.append("Nowe decyzje: %s." % _lista(opisy).rstrip("."))
    if not czesci:
        return None, nowy
    tekst = "Marketing %s: %s" % (_bez_osob_tekst(nazwa, 80), " ".join(czesci))
    return _czysty(tekst), nowy


# ---------- harmonogram ----------

def _cli_dostepne():
    try:
        ork = _m("orkiestrator")
        return bool(ork._sciezka_claude(dict(os.environ)))
    except Exception:  # noqa: BLE001
        return False


def _przyjmuje(fn, n):
    try:
        par = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return True
    return len(par) >= n or any(x.kind == x.VAR_POSITIONAL for x in par.values())


class Harmonogram:
    """get_projekty() -> [{"pid","folder","nazwa","aktywny": bool,"sample": bool}]; notify(tekst, link).
    uruchom_kontrole(p, teraz) -> info jak kontrola_projektu (domyślnie kontrola_projektu z rejestrem);
    uruchom_analize(p, teraz) i uruchom_zbieranie(p, teraz): start w tle (wynik nieistotny).
    rejestr: obiekt Rejestr albo funkcja zwracająca go (domyślnie rejestr.Rejestr()); cli_dostepne() -> bool."""

    def __init__(self, get_projekty, notify, teraz=None, uruchom_kontrole=None, uruchom_analize=None,
                 uruchom_zbieranie=None, rejestr=None, cli_dostepne=None, co=CO):
        self.get_projekty = get_projekty
        self.notify = notify
        self.teraz = teraz or W.teraz
        self.uruchom_kontrole = uruchom_kontrole
        self.uruchom_analize = uruchom_analize
        self.uruchom_zbieranie = uruchom_zbieranie
        self._rejestr = rejestr
        self.cli_dostepne = cli_dostepne or _cli_dostepne
        self.co = co
        self._tick_lock = threading.Lock()
        self._stop = threading.Event()
        self._watek = None
        self.ostatni_tick = None

    def rejestr(self):
        r = self._rejestr
        if r is None:
            r = self._rejestr = _m("rejestr").Rejestr()
        return r() if callable(r) and not hasattr(r, "wczytaj") else r

    def dziala(self):
        return self._watek is not None and self._watek.is_alive()

    def start(self):
        if self.dziala():
            return self
        self._stop.clear()

        def petla():
            while not self._stop.is_set():
                try:
                    self.tick()
                except Exception:  # noqa: BLE001  (wątek harmonogramu nie może się zatrzymać)
                    pass
                self._stop.wait(self.co)
        self._watek = threading.Thread(target=petla, daemon=True, name="marketing-harmonogram")
        self._watek.start()
        return self

    def zatrzymaj(self):
        self._stop.set()

    def tick(self, teraz=None):
        """Jedno przejście: należne zadania aktywnych projektów. [(pid, zadanie, stan)]. Równoległy tick = []."""
        if not self._tick_lock.acquire(blocking=False):
            return []
        try:
            teraz = teraz or self.teraz()
            self.ostatni_tick = _iso(teraz)
            try:
                projekty = list(self.get_projekty() or [])
            except Exception:  # noqa: BLE001
                return []
            out = []
            for p in projekty:
                try:
                    if not self._do_harmonogramu(p):
                        continue
                    out += self._projekt(p, teraz)
                except Exception as e:  # noqa: BLE001  (błąd projektu nie zatrzymuje pozostałych)
                    out.append((p.get("pid"), "projekt", "blad: %s" % type(e).__name__))
            return out
        finally:
            self._tick_lock.release()

    @staticmethod
    def _do_harmonogramu(p):
        if not isinstance(p, dict) or not p.get("pid") or not p.get("folder"):
            return False
        if p.get("sample") or not p.get("aktywny", True):
            return False
        return os.path.isfile(os.path.join(p["folder"], "marketing", "profil.json"))

    def _projekt(self, p, teraz):
        pk = _m("kurs").wczytaj(p["folder"])
        kurs, profil = pk.get("kurs") or {}, pk.get("profil") or {}
        ust = ustawienia(kurs)
        rej = self.rejestr()
        kat = katalog(rej, p["pid"])
        st = stan_czytaj(kat)
        out = []
        for zad in ZADANIA:
            termin = nalezny(ust, zad, teraz, st["sloty"].get(zad))
            if termin is None:
                continue
            powod = self._pomin(zad, profil)
            klucz = _iso(termin)

            def zaznacz(s, zad=zad, klucz=klucz, powod=powod):
                s["sloty"][zad] = klucz
                s["ostatnie"][zad] = {"termin": klucz, "od": _iso(teraz), "do": None,
                                      "stan": "pominiete" if powod else "w_toku", "powod": powod}
            stan_zmien(kat, zaznacz)          # przed uruchomieniem: ten termin nigdy drugi raz
            if powod:
                out.append((p["pid"], zad, "pominiete"))
                continue
            info, blad = None, None
            try:
                info = self._uruchom(zad, p, teraz)
            except Exception as e:  # noqa: BLE001
                blad = _czysty("%s nie powiodła się (%s)." % ({"kontrola": "Kontrola", "analiza": "Analiza",
                                                              "konkurencja": "Zbieranie"}[zad], type(e).__name__))
            if zad != "kontrola" and isinstance(info, tuple) and info and info[0] not in (200, 202):
                blad = _czysty(info[1] if len(info) > 1 and info[1] else "Nie uruchomiono (kod %s)." % info[0])

            def zakoncz(s, zad=zad, blad=blad, info=info):
                o = dict(s["ostatnie"].get(zad) or {})
                if blad:
                    o.update(do=_iso(teraz), stan="blad", blad=blad)
                elif zad == "kontrola":
                    o.update(do=_iso(teraz), stan="ok", blad=None)
                    if isinstance(info, dict):
                        o["swiatlo"] = (info.get("wynik") or {}).get("swiatlo")
                        o["nowe_propozycje"] = len(info.get("nowe") or [])
                        o["oceny"] = len(info.get("oceny") or [])
                elif o.get("stan") == "w_toku":       # analiza i zbieranie w tle: koniec zapisze zadanie
                    o["stan"] = "uruchomione"
                s["ostatnie"][zad] = o
            stan_zmien(kat, zakoncz)
            out.append((p["pid"], zad, "blad" if blad else "ok"))
            if zad == "kontrola" and not blad and isinstance(info, dict):
                try:
                    self._powiadom(p, rej, kat, info, ust)
                except Exception:  # noqa: BLE001  (powiadomienie nie zatrzymuje harmonogramu)
                    pass
        return out

    def _pomin(self, zad, profil):
        if zad == "kontrola":
            return None
        if zad == "konkurencja" and not [k for k in profil.get("konkurenci") or [] if isinstance(k, dict)
                                          and k.get("nazwa")]:
            return "Brak konkurentów w profilu."
        if not self.cli_dostepne():
            return "Brak dostępu do claude (CLI)."
        if zad == "analiza" and self.uruchom_analize is None:
            return "Analiza niepodłączona."
        if zad == "konkurencja" and self.uruchom_zbieranie is None:
            return "Zbieranie niepodłączone."
        return None

    def _uruchom(self, zad, p, teraz):
        if zad == "kontrola":
            if self.uruchom_kontrole is not None:
                return self.uruchom_kontrole(p, teraz)
            return kontrola_projektu(p, self.rejestr(), teraz)
        fn = self.uruchom_analize if zad == "analiza" else self.uruchom_zbieranie
        return fn(p, teraz) if _przyjmuje(fn, 2) else fn(p)

    def _powiadom(self, p, rej, kat, info, ust):
        dane = rej.wczytaj(p["pid"])
        if dane.get("_blad"):
            return None
        st = stan_czytaj(kat)
        tekst, nowy = tekst_powiadomienia(p.get("nazwa") or p["pid"], info, st.get("powiadomienie"),
                                          dane.get("decyzje") or [])
        nowy["kiedy"] = (info.get("wynik") or {}).get("teraz")
        stan_zmien(kat, lambda s: s.__setitem__("powiadomienie", nowy))
        if tekst and ust.get("powiadomienia", True) and self.notify is not None:
            self.notify(tekst, LINK)
            return tekst
        return None


def ostatnie_widok(o):
    """Ostatnie uruchomienie zadania dla panelu: {"kiedy","stan"} (kiedy = koniec, inaczej start) i pola
    pomocnicze (termin, blad, powod, liczby); brak uruchomienia: None."""
    if not isinstance(o, dict) or not o:
        return None
    out = {"kiedy": o.get("do") or o.get("od") or o.get("termin"), "stan": o.get("stan")}
    out.update({k: v for k, v in o.items() if k not in out and v is not None})
    return out


def nastepne_widok(ust, zadanie, teraz, ostatni):
    """Następne uruchomienie: {"kiedy": termin|None, "stan": "zalegle|zaplanowane|wylaczone"}."""
    if nalezny(ust, zadanie, teraz, ostatni) is not None:
        return {"kiedy": _iso(nalezny(ust, zadanie, teraz, ostatni)), "stan": "zalegle"}
    kiedy = nastepny(ust, zadanie, teraz, ostatni)
    return {"kiedy": kiedy, "stan": "zaplanowane" if kiedy else "wylaczone"}


def widok(ust, st, teraz, wlaczony=None):
    """Harmonogram do panelu: {"ustawienia","wlaczony","ostatnie","nastepne"}; ostatnie i nastepne:
    {zadanie: {"kiedy","stan"}} dla kontrola, analiza, konkurencja (ostatnie None, gdy jeszcze nie było)."""
    return {"ustawienia": ust, "wlaczony": wlaczony,
            "ostatnie": {z: ostatnie_widok((st.get("ostatnie") or {}).get(z)) for z in ZADANIA},
            "nastepne": {z: nastepne_widok(ust, z, teraz, (st.get("sloty") or {}).get(z)) for z in ZADANIA}}
