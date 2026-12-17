"""Silnik „Marketing”: API panelu (umowa w marketing/UMOWA.md, sekcja api.py).

Wpięcie w server.py: api.polacz(load_projects, _write_lock, projekt.write_atomic, project_file, szukaj) przy imporcie,
GET przez api.api_get(ścieżka, zapytanie) (None = nie ta ścieżka), POST przez WRITES.update(api.writes()),
/api/data przez api.do_danych(projekty, index) (światło, następny krok, liczba propozycji do decyzji i kierunek na
projekt, bez wpisów rejestru). Harmonogram (kontrola o stałych porach, analiza, zbieranie konkurencji, powiadomienia):
api.start_harmonogram() ze startu server.py, nigdy przy imporcie; PANEL_MARKETING_HARMONOGRAM=0 wyłącza.

Zasady: silnik nic nie wysyła klientom, Meta i Google tylko do odczytu, w odpowiedziach nie ma danych osób ani tokenów.
Projekty przykładowe (bez rejestru projektów) dają 409 przy każdym zapisie.
"""
import datetime
import importlib
import inspect
import json
import os
import threading
import time

from . import harmonogram as H

GET_PATHS = ("/api/marketing", "/api/marketing/rejestr", "/api/marketing/dokumenty", "/api/marketing/wiedza",
             "/api/marketing/dokument", "/api/marketing/prywatny", "/api/marketing/decyzje", "/api/marketing/rynek",
             "/api/marketing/obserwacja")
RODZAJE = ("kampanie", "zdarzenia", "wskazniki", "leady", "decyzje", "tresci", "propozycje", "konkurencja")
ETAPY = ("zapytanie", "wycena", "termin", "ogledziny", "zadatek", "klient", "stracony")
# pola osób: nigdy w odpowiedzi rejestru (rejestr ich nie przyjmuje, to druga zapora)
POLA_OSOB = ("imie", "nazwisko", "telefon", "email", "osoba")
DOK_TYPY = (".md", ".csv", ".txt")
DOK_KATALOGI = ("marketing/dokumenty/", "marketing/raporty/")
BODY_LIMIT = 192 * 1024      # import CSV, kurs, profil i lista modeli w jednym zapisie
SYNC_CO = 600                # s: wskaźniki z Analizy Meta najwyżej raz na 10 min na projekt
DANE_TTL = 60                # s: światło w /api/data, najwyżej jedna kontrola na projekt w tym czasie
DANE_CZEKAJ = 0.2            # s: najdłużej czeka build_data na świeże światło (potem poprzednia wartość)

_S = {"load_projects": None, "lock": None, "write_atomic": None, "project_file": None, "szukaj": None}
_rlock = threading.Lock()        # zapisy rejestru z panelu (jeden naraz)
_ork_lock = threading.Lock()
_ORK = {}                        # pid → {"stan": "w_toku|gotowe|blad", "od", "do", "wynik", "blad"}
_SYNC = {}                       # pid → czas ostatniej synchronizacji wskaźników
_DANE = {"at": 0.0, "out": {}, "kiedy": {}, "watek": None}   # kiedy: pid → time.time() ostatniej kontroli
_dane_lock = threading.Lock()
_zb_lock = threading.Lock()
_ZBIER = {}                      # pid → {"stan": "w_toku|gotowe|blad", "od", "do", "wynik", "blad"} (konkurencja)
_HARM = {"obj": None}            # harmonogram (jeden na proces, start z server.py)

Brak = H.Brak                    # moduł silnika jeszcze niegotowy (ta sama klasa w api i harmonogramie)


def polacz(load_projects, lock, write_atomic, project_file=None, szukaj=None):
    """Funkcje serwera (bez importu server.py: przy uruchomieniu jest modułem __main__)."""
    _S.update(load_projects=load_projects, lock=lock, write_atomic=write_atomic, project_file=project_file,
              szukaj=szukaj)


def _m(nazwa):
    try:
        return importlib.import_module("marketing." + nazwa)
    except ImportError as e:
        raise Brak("Moduł marketingu %s nie jest gotowy (%s)." % (nazwa, e))


def _teraz():
    try:
        return _m("wspolne").teraz()
    except Brak:
        return datetime.datetime.now().replace(second=0, microsecond=0)


def _czysty(tekst):
    """Bez długich myślników w tekstach dla właściciela."""
    try:
        return _m("wspolne").bez_myslnikow(tekst)
    except (Brak, AttributeError):
        return str(tekst).replace("—", "-").replace("–", "-")


def _blad(kod, tekst):
    return kod, {"ok": False, "error": _czysty(tekst)}


def _projekt(pid):
    """{"pid","folder","sample","nazwa"} albo None. Folder = katalog prawdziwego KARTA.md (jak /api/plik)."""
    pid = str(pid or "")
    if not pid or _S["load_projects"] is None:
        return None
    data, index = _S["load_projects"](resolve=False)
    if pid not in index:
        return None
    folder = os.path.dirname(os.path.realpath(os.path.join(index[pid], "KARTA.md")))
    p = next((x for x in data.get("projects", []) if x.get("id") == pid), {})
    return {"pid": pid, "folder": folder, "sample": data.get("projectsSource") != "registry",
            "nazwa": p.get("name") or pid}


_REJ = {}


def _rejestr():
    """Jeden obiekt rejestru na katalog (PANEL_MARKETING_DIR może się zmienić, np. w testach). Katalog w repozytorium:
    Brak (rejestr odmawia zapisu danych w gicie)."""
    k = os.environ.get("PANEL_MARKETING_DIR", "").strip()
    if k not in _REJ:
        try:
            _REJ[k] = _m("rejestr").Rejestr()
        except ValueError as e:
            raise Brak(str(e))
    return _REJ[k]


def _bez_osob(obj):
    """Kopia rejestru bez pól osób (druga zapora; rejestr ich nie przyjmuje)."""
    if isinstance(obj, dict):
        return {k: _bez_osob(v) for k, v in obj.items() if k not in POLA_OSOB}
    if isinstance(obj, list):
        return [_bez_osob(v) for v in obj]
    return obj


def _ma_profil(folder):
    return os.path.isfile(os.path.join(folder, "marketing", "profil.json"))


# ---------- wskaźniki z Analizy Meta (meta_analiza.py na serwerze; brak modułu = nic) ----------

def _klucz_migawki(m):
    return tuple(str(m.get(k) or "") for k in ("od", "do", "kanal", "poziom", "obiekt"))


def dodaj_migawki(pid, migawki):
    """Migawki do rejestru idempotentnie (Rejestr.zasil: ten sam okres i obiekt zastępuje liczby, nowa dochodzi).
    (kod, blad, {"dodane","zmienione"})."""
    with _rlock:
        kod, blad, licz = _rejestr().zasil(pid, {"wskazniki": list(migawki or [])})
    return kod, blad, {"dodane": (licz or {}).get("dodane", 0), "zmienione": (licz or {}).get("zmienione", 0)}


def synchronizuj_wskazniki(pid, teraz=None, wymus=False):
    """wskazniki.csv z folderu Analizy Meta projektu (server.get_meta_analiza().folder(pid)) do rejestru, najwyżej raz
    na SYNC_CO s na projekt (wymus=True: zawsze, np. przed kontrolą). Bez modułu Analizy Meta, folderu albo pliku: nic.
    Zwraca liczby albo None."""
    t = time.time() if teraz is None else teraz
    if not wymus and t - _SYNC.get(pid, -1e9) < SYNC_CO:
        return None
    _SYNC[pid] = t
    szukaj = _S.get("szukaj")
    getter = szukaj("get_meta_analiza") if szukaj else None
    if not callable(getter):
        return None
    try:
        obj = getter()
        folder = obj.folder(pid) if hasattr(obj, "folder") else None
        if not folder:
            return None
        plik = os.path.join(folder, "wskazniki.csv")
        if not os.path.isfile(plik):
            return None
        with open(plik, encoding="utf-8") as f:
            tekst = f.read()
        migawki = _m("importy").wczytaj_wskazniki_csv(tekst)
        kod, _, licz = dodaj_migawki(pid, migawki)
        return licz if kod == 200 else None
    except Exception:  # noqa: BLE001  (synchronizacja nie blokuje widoku)
        return None


# ---------- pierwsze zasilenie z marketing/rejestr-start.json ----------

START = os.path.join("marketing", "rejestr-start.json")


def _rejestr_pusty(rej, pid, plik):
    """Brak rejestr.json albo rejestr bez żadnego wpisu (np. założony przez kontrolę przed pierwszym otwarciem
    widoku: propozycje i historia nie są danymi startowymi)."""
    if not os.path.exists(plik):
        return True
    try:
        dane = rej.wczytaj(pid)
    except Exception:  # noqa: BLE001  (uszkodzony rejestr: nie zasilamy, zapis i tak odmówi)
        return False
    return not any(dane.get(r) for r in RODZAJE[:6])   # propozycje i obserwacje zakłada sama kontrola


def zasil_start(p):
    """Raz na projekt: gdy rejestru jeszcze nie ma (brak rejestr.json), a w folderze projektu leży
    marketing/rejestr-start.json, Rejestr.zasil(pid, dane, zastap=False). Znacznik <pid>/zasilono.json (0600) obok
    rejestru: po usunięciu wpisów zasilenie się nie powtarza. Zwraca liczby albo None."""
    if p.get("sample"):
        return None
    rej = _rejestr()
    plik = rej.sciezka(p["pid"])
    znacznik = os.path.join(os.path.dirname(plik), "zasilono.json")
    start = os.path.join(p["folder"], START)
    if os.path.exists(znacznik) or not os.path.isfile(start) or not _rejestr_pusty(rej, p["pid"], plik):
        return None
    try:
        with open(start, encoding="utf-8") as f:
            dane = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(dane, dict):
        return None
    with _rlock:
        if not _rejestr_pusty(rej, p["pid"], plik):
            return None
        kod, _, licz = rej.zasil(p["pid"], {k: v for k, v in dane.items() if k in RODZAJE})
        if kod != 200:
            return None
        tmp = znacznik + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"zasilono_z": START.replace(os.sep, "/"),
                       "kiedy": datetime.datetime.now().isoformat(timespec="seconds"), "liczby": licz}, f,
                      ensure_ascii=False)
        os.replace(tmp, znacznik)
    return licz


def import_cen_rynku(p):
    """Runda 6 D, jednorazowo na projekt: ceny z marketing/ceny-rynku-*.json jako obserwacje `konkurencja`
    (co: cena, zbieranie: null, zrodlo: „raport rynku D.MM.RRRR”) i brakujące firmy (firmy.csv i firmy z cen) dopisane
    do profil.konkurenci (priorytet zwykly). Powtórka nic nie dopisuje. {"obserwacje": n, "konkurenci": m} albo None."""
    if p.get("sample"):
        return None
    kon, km = _m("konkurencja"), _m("kurs")
    ceny = kon.ceny_rynku(p["folder"])
    if not ceny:
        return None
    rej = _rejestr()
    pk = km.wczytaj(p["folder"])
    profil = pk.get("profil") or {}
    firmy = kon.firmy_z_csv(p["folder"])
    obs, nowi = kon.import_raportu(rej.wczytaj(p["pid"]), profil, ceny, firmy)
    dodane = [0]
    if obs:
        def f(dane):
            o2, _ = kon.import_raportu(dane, profil, ceny)
            if not o2:
                return 409, "Już zaimportowano.", None
            dane.setdefault("konkurencja", []).extend(o2)
            dodane[0] = len(o2)
            return 200, None, None
        rej.transakcja(p["pid"], f)
    if nowi and not pk.get("bledy"):
        nowy = dict(profil, konkurenci=list(profil.get("konkurenci") or []) + nowi)
        lock = _S.get("lock") or threading.Lock()
        with lock:
            kod, _, _ = km.zapisz(p["folder"], "profil", nowy, str((pk.get("wersja") or {}).get("profil") or ""))
        if kod != 200:
            nowi = []
    return {"obserwacje": dodane[0], "konkurenci": len(nowi)}


# ---------- odczyt ----------

def _orkiestrator_stan(pid):
    with _ork_lock:
        st = dict(_ORK.get(pid) or {})
    return st or None


def _raporty(folder):
    d = os.path.join(folder, "marketing", "raporty")
    try:
        names = sorted((n for n in os.listdir(d) if n.endswith(".md")), reverse=True)
    except OSError:
        return []
    return ["marketing/raporty/" + n for n in names[:20]]


def _modele():
    try:
        orch = _m("orkiestrator")
    except Brak:
        return None
    try:
        return orch.modele()
    except Exception:  # noqa: BLE001
        return None


def stan(pid, teraz=None):
    """GET /api/marketing: profil, kurs, wersje, kontrola, podsumowanie rejestru, cele, modele, orkiestrator."""
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    zasil_start(p)
    synchronizuj_wskazniki(p["pid"])
    kurs_m = _m("kurs")
    teraz = teraz or _teraz()
    pk = kurs_m.wczytaj(p["folder"])
    profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
    dane = _rejestr().wczytaj(p["pid"])
    out = {"ok": True, "project": p["pid"], "nazwa": p["nazwa"], "przyklad": p["sample"], "bledy": pk.get("bledy") or [],
           "ma_profil": _ma_profil(p["folder"]), "profil": profil, "kurs": kurs, "wersja": pk.get("wersja") or {},
           "progi": None, "limit_dzienny": None, "kontrola": None, "podsumowanie": None, "cele": [],
           "modele": _modele(), "orkiestrator": _orkiestrator_stan(p["pid"]), "raporty": _raporty(p["folder"])}
    try:
        out["progi"] = kurs_m.progi(kurs)
        out["limit_dzienny"] = kurs_m.limit_dzienny(profil, kurs)
    except Exception:  # noqa: BLE001
        pass
    try:
        out["podsumowanie"] = _m("rejestr").podsumowanie(dane)
    except Brak:
        pass
    try:
        out["kontrola"] = _m("kontrola").uruchom(dane, profil, kurs, teraz)
    except Brak as e:
        out["kontrola_blad"] = str(e)
    try:
        fakty = dict((out["kontrola"] or {}).get("liczby") or {})
        out["cele"] = postep_celow(kurs_m, kurs, fakty, teraz)
    except Exception:  # noqa: BLE001  (postęp celów nie blokuje widoku)
        out["cele"] = []
    return 200, out


def _przyjmuje_teraz(fn):
    try:
        par = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False
    return "teraz" in par or len(par) >= 3 or any(p.kind == p.VAR_POSITIONAL for p in par.values())


def postep_celow(kurs_m, kurs, fakty, teraz):
    """kurs.postep_celow z chwilą `teraz` (oczekiwany postęp do dziś), gdy funkcja ją przyjmuje; starsza wersja bez."""
    fn = kurs_m.postep_celow
    if _przyjmuje_teraz(fn):
        return fn(kurs, fakty, teraz)
    return fn(kurs, fakty)


def lejek(dane):
    """Liczba leadów na etap (bez danych osób)."""
    licz = {e: 0 for e in ETAPY}
    for lead in dane.get("leady") or []:
        e = lead.get("etap") or "zapytanie"
        licz[e] = licz.get(e, 0) + 1
    return [{"etap": e, "liczba": licz[e]} for e in licz]


def rejestr_widok(pid):
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    dane = _bez_osob(_rejestr().wczytaj(p["pid"]))
    out = {"ok": True, "project": p["pid"], "przyklad": p["sample"], "lejek": lejek(dane)}
    for k in RODZAJE:
        out[k] = dane.get(k) or []
    return 200, out


def dokumenty_widok(pid):
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    dok = _m("dokumenty")
    dok.odbierz_prywatne(p["pid"])     # pliki prywatne wysłane z Maca do skrzynki (marketing-wysylka)
    out = {"ok": True, "project": p["pid"], "dokumenty": dok.lista(p["folder"]), "wiedza": dok.wiedza(), "prywatne": []}
    try:
        out["prywatne"] = [{k: d.get(k) for k in ("nazwa", "tytul", "grupa", "stan", "rozmiar")}
                           for d in dok.prywatne(p["pid"]) or []]
    except Exception:  # noqa: BLE001  (brak katalogu prywatnego = pusta lista)
        out["prywatne"] = []
    return 200, out


def _nazwa_ok(nazwa, podkatalog=False):
    return bool(nazwa) and (podkatalog or "/" not in nazwa) and "\\" not in nazwa and ".." not in nazwa and "\x00" not in nazwa \
        and not nazwa.startswith(".")


def wiedza_tekst(nazwa):
    nazwa = str(nazwa or "").strip()
    if not _nazwa_ok(nazwa):
        return _blad(400, "Zła nazwa pliku wiedzy.")
    tekst = _m("dokumenty").czytaj_wiedze(nazwa)
    if tekst is None:
        return _blad(404, "Nie ma takiego pliku wiedzy.")
    return 200, {"ok": True, "nazwa": nazwa, "tekst": tekst}


def dokument_tekst(pid, sciezka):
    """Plik z marketing/dokumenty/ albo marketing/raporty/ projektu (.md, .csv, .txt), jak /api/plik."""
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    rel = str(sciezka or "").strip().replace("\\", "/")
    parts = rel.split("/")
    if (not rel or "\x00" in rel or rel.startswith(("/", "~")) or ".." in parts or not rel.startswith(DOK_KATALOGI)
            or not rel.lower().endswith(DOK_TYPY)):
        return _blad(400, "Zła ścieżka dokumentu.")
    path = None
    if _S.get("project_file"):
        path, err = _S["project_file"](p["pid"], rel)
        if not path:
            return _blad(404, err or "Nie ma takiego pliku.")
    else:
        path = os.path.realpath(os.path.join(p["folder"], rel))
    root = os.path.realpath(os.path.join(p["folder"], "marketing"))
    if os.path.commonpath([root, os.path.realpath(path)]) != root or not os.path.isfile(path):
        return _blad(404, "Nie ma takiego pliku.")
    try:
        with open(path, encoding="utf-8") as f:
            tekst = f.read()
    except (OSError, UnicodeDecodeError):
        return _blad(404, "Nie udało się odczytać pliku.")
    return 200, {"ok": True, "sciezka": rel, "tekst": tekst, "rodzaj": "csv" if rel.lower().endswith(".csv") else "md"}


def prywatny_tekst(pid, nazwa):
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    nazwa = str(nazwa or "").strip()
    if not _nazwa_ok(nazwa, podkatalog=True) or nazwa.startswith("/"):
        return _blad(400, "Zła nazwa pliku.")
    tekst = _m("dokumenty").czytaj_prywatny(p["pid"], nazwa)
    if tekst is None:
        return _blad(404, "Nie ma takiego pliku.")
    return 200, {"ok": True, "nazwa": nazwa, "tekst": tekst,
                 "rodzaj": "csv" if nazwa.lower().endswith(".csv") else "md"}


# ---------- decyzje, kierunek, harmonogram, rynek (Runda 4) ----------

def _iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M") if dt else None


def _decyzje_m():
    try:
        return _m("decyzje")
    except Brak:
        return None


def _harmonogram_dziala():
    h = _HARM.get("obj")
    return bool(h is not None and h.dziala())


def _w_pamieci(pid, zadanie):
    """Zadanie w tle trwa w tym procesie (analiza: _ORK, zbieranie: _ZBIER)."""
    if zadanie == "analiza":
        return (_orkiestrator_stan(pid) or {}).get("stan") == "w_toku"
    if zadanie == "konkurencja":
        return (_zbieranie_stan(pid) or {}).get("stan") == "w_toku"
    return False


def _bez_martwych(pid, ostatnie):
    """Zapisane „w toku” (analiza, zbieranie) bez pracy w tym procesie = przerwane (restart panelu)."""
    out = {}
    for z, o in (ostatnie or {}).items():
        if isinstance(o, dict) and z in ("analiza", "konkurencja") and o.get("stan") in H.STANY_W_TOKU \
                and not _w_pamieci(pid, z):
            o = dict(o, stan="przerwane")
        out[z] = o
    return out


def harmonogram_widok(pid, kurs, teraz):
    """{"ustawienia","wlaczony","ostatnie","nastepne"} (ostatnie i następne: kontrola, analiza, konkurencja)."""
    st = H.stan_czytaj(H.katalog(_rejestr(), pid))
    st["ostatnie"] = _bez_martwych(pid, st.get("ostatnie"))
    return H.widok(H.ustawienia(kurs), st, teraz, wlaczony=_harmonogram_dziala())


STAN_KOLEJNOSC = {"czeka": 0, "czeka_weto": 1, "kolejka": 2}


def _od_najnowszych(lista):
    return sorted((x for x in lista or [] if isinstance(x, dict)), key=lambda x: str(x.get("kiedy") or ""),
                  reverse=True)


def decyzje_widok(pid):
    """GET /api/marketing/decyzje: propozycje (czekające najpierw), decyzje od najnowszej (z oceną i zgodnością),
    kierunek w czasie, harmonogram."""
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    teraz = _teraz()
    pk = _m("kurs").wczytaj(p["folder"])
    profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
    rej = _rejestr()
    surowe = rej.wczytaj(p["pid"])
    dane = _bez_osob(surowe)
    prop = _od_najnowszych(dane.get("propozycje"))
    prop.sort(key=lambda x: (STAN_KOLEJNOSC.get(x.get("stan"), 3),) +
              (H._kolejnosc_propozycji(x) if x.get("stan") in ("czeka", "czeka_weto", "kolejka") else (99, "")))
    dec = _decyzje_m()
    decyzje = _od_najnowszych(dane.get("decyzje"))
    bez = [d for d in decyzje if not isinstance(d.get("zgodnosc"), list)]
    if bez and dec is not None:              # starsze decyzje: zgodność wyliczona przy odczycie, bez zapisu
        try:
            ctx = _m("kontrola").kontekst(surowe, profil, kurs, teraz)
            for d in bez:
                try:
                    z = dec.zgodnosc(d, ctx)
                    if isinstance(z, list):
                        d["zgodnosc"] = z
                        d["zgodnosc_przy_odczycie"] = True
                except Exception:  # noqa: BLE001
                    pass
        except Exception:  # noqa: BLE001
            pass
    out = {"ok": True, "project": p["pid"], "przyklad": p["sample"], "propozycje": prop,
           "czeka": sum(1 for x in prop if x.get("stan") == "czeka"),
           "kolejka": sum(1 for x in prop if x.get("stan") == "kolejka"),
           "decyzje": decyzje,
           "kierunek": H.kierunek(dec, H.katalog(rej, p["pid"]), teraz, kurs, dane),
           "harmonogram": harmonogram_widok(p["pid"], kurs, teraz), "analiza": _orkiestrator_stan(p["pid"])}
    km = _m("kurs")
    out["autonomia"] = km.autonomia(kurs) if hasattr(km, "autonomia") else "zgoda"
    out["weto"] = sum(1 for x in prop if x.get("stan") == "czeka_weto")
    try:                                     # runda 6 B: plan dostaw leadów tydzień po tygodniu
        out["plan_leadow"] = km.plan_leadow(kurs, surowe, teraz) if hasattr(km, "plan_leadow") else []
    except Exception:  # noqa: BLE001  (plan nie blokuje widoku)
        out["plan_leadow"] = []
    if dane.get("_blad"):
        out["blad_rejestru"] = _czysty(dane["_blad"])
    return 200, out


def _zbieranie_stan(pid):
    with _zb_lock:
        st = dict(_ZBIER.get(pid) or {})
    return st or None


def rynek_widok(pid):
    """GET /api/marketing/rynek: konkurenci z profilu, obserwacje (bez pola surowe), co nowego od ostatniego
    zbierania, virale, stan zbierania. Błąd jednej części: pusta lista i opis w "bledy"."""
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    teraz = _teraz()
    pk = _m("kurs").wczytaj(p["folder"])
    profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
    rej = _rejestr()
    dane = rej.wczytaj(p["pid"])
    obs = _od_najnowszych(dane.get("konkurencja"))
    kat = H.katalog(rej, p["pid"])
    st = H.stan_czytaj(kat)
    ostatnie = (st.get("ostatnie") or {}).get("konkurencja")
    zb = _zbieranie_stan(p["pid"]) or {}
    bledy = []
    zmiany, virale = [], []
    try:
        zmiany = _m("konkurencja").zmiany(dane, H.od_zbierania(ostatnie, obs, teraz)) or []
    except Exception as e:  # noqa: BLE001  (część widoku)
        bledy.append(_czysty(str(e) if isinstance(e, Brak) else "Zmiany u konkurencji: błąd (%s)." % type(e).__name__))
    try:
        vm = _m("virale")
        try:
            virale = vm.wykryj(dane, kurs, teraz, folder=p["folder"], profil=profil) or []
        except TypeError:
            virale = vm.wykryj(dane, kurs, teraz, p["folder"]) or []
    except Exception as e:  # noqa: BLE001
        bledy.append(_czysty(str(e) if isinstance(e, Brak) else "Virale: błąd (%s)." % type(e).__name__))
    ceny = []
    try:
        fn = getattr(_m("konkurencja"), "porownanie_cen", None)
        if callable(fn):
            ceny = fn(dane, profil) or []
    except Brak:
        pass                                   # brak modułu konkurencji: zgłoszony już przy zmianach
    except Exception as e:  # noqa: BLE001
        bledy.append(_czysty("Porównanie cen: błąd (%s)." % type(e).__name__))
    ranking, slabe, raport = [], [], None
    try:
        km = _m("konkurencja")
        cr = km.ceny_rynku(p["folder"]) if hasattr(km, "ceny_rynku") else None
        if cr:
            ranking, slabe = km.ranking(dane, profil, cr), km.slabe(cr)
            raport = {"stan": cr.get("stan"), "zrodlo": _czysty(str(cr.get("zrodlo") or "")), "plik": cr.get("plik"),
                      "uwagi": _czysty(str(cr.get("uwagi") or ""))}
    except Brak:
        pass
    except Exception as e:  # noqa: BLE001
        bledy.append(_czysty("Ranking cen: błąd (%s)." % type(e).__name__))
    if ostatnie is not None:
        ostatnie = _bez_martwych(p["pid"], {"konkurencja": ostatnie})["konkurencja"]
    konkurenci = profil.get("konkurenci") if isinstance(profil.get("konkurenci"), list) else []
    out = {"ok": True, "project": p["pid"], "przyklad": p["sample"], "konkurenci": konkurenci,
           "obserwacje": [dict({k: v for k, v in o.items() if k != "surowe"}, ma_surowe=bool(o.get("surowe")))
                          for o in obs],
           "zmiany": zmiany, "virale": virale, "ceny": ceny, "ranking": ranking, "slabe": slabe,
           "raport_cen": raport,
           "zbieranie": {"ostatnie": H.ostatnie_widok(ostatnie),
                         "nastepne": H.nastepny(H.ustawienia(kurs), "konkurencja", teraz,
                                                (st.get("sloty") or {}).get("konkurencja")),
                         "stan": zb.get("stan") or (ostatnie or {}).get("stan"), "wynik": zb.get("wynik")},
           "bledy": bledy}
    if dane.get("_blad"):
        out["blad_rejestru"] = _czysty(dane["_blad"])
    return 200, _bez_osob(out)


def obserwacja_widok(pid, oid):
    """GET /api/marketing/obserwacja?project=&id=: jedna obserwacja konkurencji z polem surowe."""
    p = _projekt(pid)
    if not p:
        return _blad(404, "Nie ma takiego projektu.")
    oid = str(oid or "").strip()
    for o in _rejestr().wczytaj(p["pid"]).get("konkurencja") or []:
        if isinstance(o, dict) and oid and o.get("id") == oid:
            return 200, {"ok": True, "project": p["pid"], "obserwacja": _bez_osob(o)}
    return _blad(404, "Nie ma takiej obserwacji.")


def api_get(path, query):
    """GET: (kod, obiekt) albo None, gdy ścieżka nie należy do silnika marketingu. query z parse_qs."""
    if path not in GET_PATHS:
        return None
    one = lambda k: (query.get(k) or [""])[0]  # noqa: E731
    try:
        if path == "/api/marketing":
            return stan(one("project"))
        if path == "/api/marketing/rejestr":
            return rejestr_widok(one("project"))
        if path == "/api/marketing/dokumenty":
            return dokumenty_widok(one("project"))
        if path == "/api/marketing/wiedza":
            return wiedza_tekst(one("nazwa"))
        if path == "/api/marketing/dokument":
            return dokument_tekst(one("project"), one("sciezka"))
        if path == "/api/marketing/decyzje":
            return decyzje_widok(one("project"))
        if path == "/api/marketing/rynek":
            return rynek_widok(one("project"))
        if path == "/api/marketing/obserwacja":
            return obserwacja_widok(one("project"), one("id"))
        return prywatny_tekst(one("project"), one("nazwa"))
    except Brak as e:
        return _blad(503, str(e))


# ---------- zapis ----------

def _do_zapisu(body):
    """(projekt, None) albo (None, (kod, blad)). Projekty przykładowe: 409."""
    p = _projekt(body.get("project"))
    if not p:
        return None, (404, "Nie ma takiego projektu.")
    if p["sample"]:
        return None, (409, "Projekty przykładowe")
    return p, None


def _rodzaj(body):
    r = str(body.get("rodzaj") or "")
    return r if r in RODZAJE else None


def _ze_zgodnoscia(p, decyzja, dane=None, teraz=None):
    """Decyzja bez ręcznych pól zgodnosc i ocena, z zgodnością wyliczoną przez decyzje.zgodnosc(decyzja, ctx)
    (ctx = kontrola.kontekst). Bez modułu decyzji albo przy błędzie: bez pola zgodnosc."""
    w = {k: v for k, v in decyzja.items() if k not in ("zgodnosc", "ocena")}
    try:
        dec = _m("decyzje")
        pk = _m("kurs").wczytaj(p["folder"])
        dane = dane if dane is not None else _rejestr().wczytaj(p["pid"])
        ctx = _m("kontrola").kontekst(dane, pk.get("profil") or {}, pk.get("kurs") or {}, teraz or _teraz())
        z = dec.zgodnosc(w, ctx)
        if isinstance(z, list):
            w["zgodnosc"] = z
    except Exception:  # noqa: BLE001  (zgodność nie blokuje zapisu decyzji)
        pass
    return w


def wpis(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    rodzaj = _rodzaj(body)
    if not rodzaj or not isinstance(body.get("wpis"), dict):
        return 400, "Podaj rodzaj i wpis."
    nowy_wpis = _ze_zgodnoscia(p, body["wpis"]) if rodzaj == "decyzje" else body["wpis"]
    with _rlock:
        kod, blad, nowy = _rejestr().dodaj(p["pid"], rodzaj, nowy_wpis)
    return (kod, "", {"wpis": _bez_osob(nowy)}) if kod == 200 else (kod, _czysty(blad))


def wpis_zmien(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    rodzaj = _rodzaj(body)
    if not rodzaj or not body.get("id") or not isinstance(body.get("zmiany"), dict):
        return 400, "Podaj rodzaj, id i zmiany."
    zmiany = body["zmiany"]
    rej = _rejestr()
    if rodzaj == "decyzje":               # zgodność liczona od nowa (przed blokadą), ocenę wpisuje tylko kontrola
        dane = rej.wczytaj(p["pid"])
        stary = next((x for x in dane.get("decyzje") or [] if x.get("id") == str(body["id"])), None)
        zmiany = {k: v for k, v in zmiany.items() if k not in ("zgodnosc", "ocena")}
        if stary is not None:
            z = _ze_zgodnoscia(p, dict(stary, **zmiany), dane).get("zgodnosc")
            if z is not None:
                zmiany["zgodnosc"] = z
    with _rlock:
        kod, blad, nowy = rej.zmien(p["pid"], rodzaj, str(body["id"]), zmiany)
    return (kod, "", {"wpis": _bez_osob(nowy)}) if kod == 200 else (kod, _czysty(blad))


def wpis_usun(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    rodzaj = _rodzaj(body)
    if not rodzaj or not body.get("id"):
        return 400, "Podaj rodzaj i id."
    with _rlock:
        kod, blad = _rejestr().usun(p["pid"], rodzaj, str(body["id"]))
    return (kod, "") if kod == 200 else (kod, _czysty(blad))


def _zapisz_plik(co):
    def fn(body):
        p, err = _do_zapisu(body)
        if err:
            return err
        if not isinstance(body.get("dane"), dict):
            return 400, "Brak danych do zapisu."
        lock = _S.get("lock") or threading.Lock()
        try:
            with lock:
                kod, blad, wersja = _m("kurs").zapisz(p["folder"], co, body["dane"], str(body.get("wersja") or ""))
        except OSError:
            return 400, "Nie udało się zapisać zmiany."
        return (200, "", {"wersja": wersja}) if kod == 200 else (kod, _czysty(blad))
    return fn


def _kontrola(p, teraz, tryb=None):
    """Kontrola projektu jak w harmonogramie (raport, historia, propozycje, ocena decyzji), świeży wynik od razu
    w /api/data (bez drugiej kontroli). Zapisy przez Rejestr.transakcja, bez _rlock (liczenie nie blokuje zapisów
    panelu). tryb="reczna": wpis w harmonogram.json ostatnie.kontrola. Błąd zapisu raportu: OSError do wołającego."""
    rej = _rejestr()
    zasil_start(p)   # nowy projekt: dane startowe przed pierwszą kontrolą (kontrola zakłada rejestr)
    synchronizuj_wskazniki(p["pid"], wymus=True)   # świeże liczby Meta (8:00/14:00/20:00, Mac) przed liczeniem
    try:
        import_cen_rynku(p)   # runda 6 D: ceny z raportu rynku jako obserwacje (raz), firmy do listy konkurentów
    except Exception:  # noqa: BLE001  (import nie blokuje kontroli)
        pass
    if tryb:
        _ostatnie(p["pid"], "kontrola", {"od": _iso(teraz), "do": None, "stan": "w_toku", "tryb": tryb, "blad": None})
    try:
        info = H.kontrola_projektu(p, rej, teraz, zapis_lock=_S.get("lock"))
    except Exception as e:
        if tryb:
            _ostatnie(p["pid"], "kontrola", {"do": _iso(teraz), "stan": "blad",
                                             "blad": _czysty("Kontrola nie powiodła się (%s)." % type(e).__name__)})
        raise
    if tryb:
        _ostatnie(p["pid"], "kontrola", {"do": _iso(_teraz()), "stan": "ok", "swiatlo": info["wynik"].get("swiatlo"),
                                         "nowe_propozycje": len(info.get("nowe") or []),
                                         "oceny": len(info.get("oceny") or [])})
    try:
        kurs = _m("kurs").wczytaj(p["folder"]).get("kurs") or {}
        wpis_d = _dane_wpis(p["pid"], info["wynik"], rej.wczytaj(p["pid"]), teraz, kurs)
    except Exception:  # noqa: BLE001
        wpis_d = _swiatlo(info["wynik"])
    with _dane_lock:
        _DANE["out"] = dict(_DANE["out"], **{p["pid"]: wpis_d})
        _DANE["kiedy"][p["pid"]] = time.time()
    return info


def kontrola_teraz(body):
    """„Sprawdź teraz”: to samo co kontrola z harmonogramu (historia, propozycje, ocena decyzji), bez powiadomienia."""
    p, err = _do_zapisu(body)
    if err:
        return err
    try:
        info = _kontrola(p, _teraz(), tryb="reczna")
    except OSError:
        return 400, "Nie udało się zapisać raportu."
    sciezka = info.get("raport")
    rel = os.path.relpath(sciezka, p["folder"]).replace(os.sep, "/") if sciezka else ""
    return 200, "", {"kontrola": info["wynik"], "raport": rel,
                     "propozycje": {"nowe": len(info.get("nowe") or []), "wygasle": len(info.get("wygasle") or [])},
                     "oceny": info.get("oceny") or [], "kierunek": info.get("kierunek"),
                     "uwagi": [_czysty(b) for b in info.get("bledy") or []]}


def _agenci():
    """Zarządca agentów serwera (stan limitów) albo None."""
    szukaj = _S.get("szukaj")
    getter = szukaj("get_agents") if szukaj else None
    if callable(getter):
        try:
            return getter()
        except Exception:  # noqa: BLE001  (bez stanu limitów orkiestrator czyta stan.json)
            return None
    return None


def _ostatnie(pid, zadanie, zmiany):
    """Stan ostatniego uruchomienia zadania w harmonogram.json projektu (termin z harmonogramu zostaje)."""
    try:
        kat = H.katalog(_rejestr(), pid)

        def fn(s):
            o = dict((s.get("ostatnie") or {}).get(zadanie) or {})
            o.update(zmiany)
            s["ostatnie"][zadanie] = o
        H.stan_zmien(kat, fn)
    except Exception:  # noqa: BLE001  (stan harmonogramu nie blokuje zadania)
        pass


def _analiza(pid, folder, nazwa):
    _ostatnie(pid, "analiza", {"od": _iso(_teraz()), "do": None, "stan": "w_toku", "blad": None})
    try:
        teraz = _teraz()
        pk = _m("kurs").wczytaj(folder)
        profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
        dane = _rejestr().wczytaj(pid)
        kontrola = _m("kontrola").uruchom(dane, profil, kurs, teraz)
        podsumowanie = _m("rejestr").podsumowanie(dane)
        wynik = _m("orkiestrator").analizuj(pid, nazwa, kontrola, kurs, podsumowanie, folder=folder,
                                            agenci=_agenci())
        wynik = dict(wynik or {})
        r = wynik.get("raport")
        if isinstance(r, str) and os.path.isabs(r):
            wynik["raport"] = os.path.relpath(r, folder).replace(os.sep, "/")
        st = {"stan": "gotowe", "wynik": _bez_osob(wynik)}
    except Exception as e:  # noqa: BLE001  (błąd analizy pokazany w panelu)
        st = {"stan": "blad", "blad": _czysty("Analiza nie powiodła się (%s)." % type(e).__name__)}
    st["do"] = datetime.datetime.now().isoformat(timespec="seconds")
    with _ork_lock:
        _ORK[pid] = dict(_ORK.get(pid) or {}, **st)
    _ostatnie(pid, "analiza", {"do": _iso(_teraz()), "stan": st["stan"], "blad": st.get("blad"),
                               "model": (st.get("wynik") or {}).get("model")})


def analiza_start(p):
    """Analiza modelu w wątku w tle (panel i harmonogram): (202, "", stan) albo (409, błąd, None)."""
    _m("orkiestrator")
    with _ork_lock:
        cur = _ORK.get(p["pid"]) or {}
        if cur.get("stan") == "w_toku":
            return 409, "Analiza już trwa.", None
        _ORK[p["pid"]] = {"stan": "w_toku", "od": datetime.datetime.now().isoformat(timespec="seconds"),
                          "wynik": cur.get("wynik")}
        st = dict(_ORK[p["pid"]])
    threading.Thread(target=_analiza, args=(p["pid"], p["folder"], p["nazwa"]), daemon=True).start()
    return 202, "", st


def orkiestrator_start(body):
    """Analiza modelu w wątku w tle: 202 i stan; wynik w GET /api/marketing (pole orkiestrator)."""
    p, err = _do_zapisu(body)
    if err:
        return err
    kod, blad, st = analiza_start(p)
    return (202, "", {"orkiestrator": st}) if kod == 202 else (kod, blad)


def modele_zapisz(body):
    if not isinstance(body.get("dane"), dict):
        return 400, "Brak listy modeli."
    if _S["load_projects"] is not None:
        data, _ = _S["load_projects"](resolve=False)
        if data.get("projectsSource") != "registry":
            return 409, "Projekty przykładowe"
    kod, blad = _m("orkiestrator").zapisz_modele(body["dane"])
    return (200, "") if kod == 200 else (kod, _czysty(blad))


def import_wskaznikow(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    tekst = body.get("csv")
    if not isinstance(tekst, str) or not tekst.strip():
        return 400, "Wklej treść wskazniki.csv."
    try:
        migawki = _m("importy").wczytaj_wskazniki_csv(tekst)
    except ValueError as e:
        return 400, _czysty("Nie odczytano pliku: %s" % e)
    if not migawki:
        return 400, "W pliku nie ma wierszy wskaźników."
    kod, blad, licz = dodaj_migawki(p["pid"], migawki)
    return (200, "", {"liczby": licz}) if kod == 200 else (kod, _czysty(blad))


def _odpowiedz(body, przyjmij):
    """Przyjęcie albo odrzucenie propozycji: decyzja (kto = właściciel, z zgodnością) i odpowiedź w propozycji
    w jednej Rejestr.transakcja (pod blokadą rejestru i zapisów panelu). Odrzucenie też jest decyzją."""
    p, err = _do_zapisu(body)
    if err:
        return err
    id_ = body.get("id")
    if not isinstance(id_, str) or not id_.strip():
        return 400, "Podaj id propozycji."
    id_ = id_.strip()
    co = sp = powod = None
    if przyjmij:
        co = body.get("co")
        if co is not None and not isinstance(co, str):
            return 400, "Co: tekst."
        co = (co or "").strip() or None
        sp = body.get("sprawdzic_po")
        if sp in (None, ""):
            sp = None
        elif not isinstance(sp, str) or _m("wspolne").parse_kiedy(sp) is None:
            return 400, "Sprawdzić po: data RRRR-MM-DD."
    else:
        powod = body.get("powod")
        if not isinstance(powod, str) or not powod.strip():
            return 400, "Podaj powód odrzucenia (tekst)."
        powod = powod.strip()
    dec, kontrola = _m("decyzje"), _m("kontrola")
    pk = _m("kurs").wczytaj(p["folder"])
    profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
    teraz = _teraz()
    rej = _rejestr()
    if not hasattr(rej, "transakcja"):
        return 503, "Rejestr marketingu nie obsługuje jeszcze transakcji."
    wynik = {}

    def f(dane):
        prop = next((x for x in dane.get("propozycje") or [] if isinstance(x, dict) and x.get("id") == id_), None)
        if prop is None:
            return 404, "Nie ma propozycji %s." % id_, None
        if prop.get("stan") not in ("czeka", "czeka_weto"):
            return 409, "Propozycja %s ma już odpowiedź (%s)." % (id_, prop.get("stan")), None
        ctx = kontrola.kontekst(dane, profil, kurs, teraz)
        try:
            if przyjmij:
                kw = {"profil": profil, "kurs": kurs} if _przyjmuje_kw(dec.przyjmij, "kurs") else {}
                decyzja, propozycja = dec.przyjmij(dane, id_, teraz, zmiana_co=co, sprawdzic_po=sp, **kw)
            else:
                decyzja, propozycja = dec.odrzuc(dane, id_, teraz, powod)
        except (ValueError, LookupError) as e:
            kod = getattr(e, "kod", 400)
            return (kod if kod in (400, 404, 409) else 400), str(e), None
        if not isinstance(decyzja, dict):
            return 500, "Moduł decyzji nie zwrócił decyzji.", None
        lista = dane.setdefault("decyzje", [])
        if not any(x is decyzja for x in lista):
            lista.append(decyzja)
        if not decyzja.get("id"):
            decyzja["id"] = H.nastepne_id(dane, "decyzje", "d")
        decyzja.setdefault("propozycja", id_)
        decyzja.pop("ocena", None)
        if not isinstance(decyzja.get("zgodnosc"), list):     # moduł decyzji zwykle liczy ją sam (z profilem i kursem)
            try:
                z = dec.zgodnosc({k: v for k, v in decyzja.items() if k != "zgodnosc"}, ctx)
                if isinstance(z, list):
                    decyzja["zgodnosc"] = z
            except Exception:  # noqa: BLE001  (zgodność nie blokuje decyzji)
                pass
        if isinstance(propozycja, dict) and propozycja is not prop:
            prop.update({k: v for k, v in propozycja.items() if k != "id"})
        if przyjmij and ((decyzja.get("wykonanie") or {}).get("zrodlo") == "silnik"):
            wyk = getattr(dec, "_wykonaj_wewnetrzna", None)     # decyzja wewnętrzna: silnik wykonuje w rejestrze
            if callable(wyk):
                zam = wyk(dane, prop, teraz)
                if zam:
                    decyzja["wynik"] = "Zamknięte: %s." % ", ".join(zam)
        prop["stan"] = "przyjeta" if przyjmij else "odrzucona"
        prop["odpowiedz_kiedy"] = prop.get("odpowiedz_kiedy") or _iso(teraz)
        prop["decyzja"] = decyzja["id"]
        if not przyjmij:
            prop["powod_odrzucenia"] = prop.get("powod_odrzucenia") or powod
        wynik.update(decyzja=decyzja, propozycja=prop)
        return 200, None, None

    kod, blad, _ = rej.transakcja(p["pid"], f)       # blokada rejestru; _rlock nie obejmuje liczenia
    if kod != 200:
        return kod, _czysty(blad or "Nie udało się zapisać odpowiedzi.")
    _odswiez_czeka(p["pid"], rej)
    return 200, "", {"decyzja": _bez_osob(wynik["decyzja"]), "propozycja": _bez_osob(wynik["propozycja"])}


def _przyjmuje_kw(fn, nazwa):
    try:
        return nazwa in inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False


WYKONANIE = ("wykonana", "niewykonana")


def decyzja_wykonanie(body):
    """POST /api/marketing/decyzja/wykonanie {"project","id","stan":"wykonana|niewykonana"}: właściciel oznacza,
    czy decyzję wykonano (pole wykonanie: {"stan","kiedy","zrodlo":"wlasciciel"}), jedną transakcją."""
    p, err = _do_zapisu(body)
    if err:
        return err
    id_, st = body.get("id"), body.get("stan")
    if not isinstance(id_, str) or not id_.strip():
        return 400, "Podaj id decyzji."
    if st not in WYKONANIE:
        return 400, "Stan: wykonana albo niewykonana."
    teraz = _teraz()
    wynik = {}

    def f(dane):
        d = next((x for x in dane.get("decyzje") or [] if isinstance(x, dict) and x.get("id") == id_.strip()), None)
        if d is None:
            return 404, "Nie ma decyzji %s." % id_.strip(), None
        d["wykonanie"] = {"stan": st, "kiedy": _iso(teraz), "zrodlo": "wlasciciel"}
        wynik["decyzja"] = d
        return 200, None, None
    rej = _rejestr()
    if not hasattr(rej, "transakcja"):
        return 503, "Rejestr marketingu nie obsługuje jeszcze transakcji."
    kod, blad, _ = rej.transakcja(p["pid"], f)
    if kod != 200:
        return kod, _czysty(blad or "Nie udało się zapisać.")
    return 200, "", {"decyzja": _bez_osob(wynik["decyzja"])}


def propozycja_przyjmij(body):
    return _odpowiedz(body, True)


def propozycja_odrzuc(body):
    return _odpowiedz(body, False)


def _konkurenci(profil):
    return [k for k in (profil or {}).get("konkurenci") or [] if isinstance(k, dict) and k.get("nazwa")]


def _zbieranie(p, wszystkie=False):
    try:
        profil = _m("kurs").wczytaj(p["folder"]).get("profil") or {}
        km = _m("konkurencja")
        kw = {"wszystkie": wszystkie} if _przyjmuje_kw(km.zbierz, "wszystkie") else {}
        wynik = km.zbierz(p["pid"], profil, _rejestr(), _teraz(), agenci=_agenci(), **kw)
        wynik = _bez_osob(dict(wynik or {}))
        st = {"stan": "blad" if wynik.get("blad") else "gotowe", "wynik": wynik,
              "blad": _czysty(wynik["blad"]) if wynik.get("blad") else None}
    except Exception as e:  # noqa: BLE001  (błąd zbierania pokazany w panelu)
        st = {"stan": "blad", "blad": _czysty("Zbieranie nie powiodło się (%s)." % type(e).__name__)}
    st["do"] = datetime.datetime.now().isoformat(timespec="seconds")
    with _zb_lock:
        _ZBIER[p["pid"]] = dict(_ZBIER.get(p["pid"]) or {}, **st)
    w = st.get("wynik") or {}
    firmy = w.get("firmy") if isinstance(w.get("firmy"), list) else []
    brak = [b for b in w.get("brak_dostepu") or [] if isinstance(b, dict)]
    _ostatnie(p["pid"], "konkurencja", {
        "do": _iso(_teraz()), "stan": st["stan"], "blad": st.get("blad"), "nowe": w.get("nowe"),
        "duplikaty": w.get("duplikaty"), "wszystkie": bool(wszystkie), "firmy": len(firmy),
        "brak_dostepu": len(brak),
        "brak_dostepu_gdzie": [{"firma": _czysty(b.get("firma") or "")[:80], "kanal": _czysty(b.get("kanal") or "")[:40]}
                               for b in brak[:20]]})


def konkurencja_start(p, wszystkie=False):
    """Zbieranie obserwacji konkurencji w wątku w tle (panel i harmonogram): (202, "", stan) albo (kod, błąd, None).
    Harmonogram: tylko firmy należne (wszystkie=False); „Zbierz teraz” z panelu: wszystkie=True.
    Tylko publiczne strony, wynik do rejestru (konkurencja.zbierz); nic nie jest wysyłane konkurencji."""
    _m("konkurencja")
    with _zb_lock:
        cur = _ZBIER.get(p["pid"]) or {}
        if cur.get("stan") == "w_toku":
            return 409, "Zbieranie już trwa.", None
        _ZBIER[p["pid"]] = {"stan": "w_toku", "od": datetime.datetime.now().isoformat(timespec="seconds"),
                            "wynik": cur.get("wynik")}
        st = dict(_ZBIER[p["pid"]])
    _ostatnie(p["pid"], "konkurencja", {"od": _iso(_teraz()), "do": None, "stan": "w_toku", "blad": None})
    threading.Thread(target=_zbieranie, args=(p, wszystkie), daemon=True, name="marketing-konkurencja").start()
    return 202, "", st


def konkurencja_zbierz(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    if not _konkurenci(_m("kurs").wczytaj(p["folder"]).get("profil") or {}):
        return 400, "Dodaj konkurentów w profilu (konkurenci)."
    kod, blad, st = konkurencja_start(p, wszystkie=True)   # właściciel klika: sprawdzić wszystkie firmy teraz
    return (202, "", {"zbieranie": st}) if kod == 202 else (kod, blad)


def harmonogram_zapisz(body):
    """Ustawienia harmonogramu do kurs.harmonogram przez kurs.zapisz z wersją (bez wersji: bieżąca)."""
    p, err = _do_zapisu(body)
    if err:
        return err
    ust, blad = H.waliduj(body.get("dane"))
    if blad:
        return 400, blad
    kurs_m = _m("kurs")
    lock = _S.get("lock") or threading.Lock()
    try:
        with lock:
            pk = kurs_m.wczytaj(p["folder"])
            if pk.get("bledy"):
                return 409, _czysty("Popraw najpierw plik kursu: %s" % "; ".join(pk["bledy"]))
            kurs = dict(pk.get("kurs") or {}, harmonogram=ust)
            wersja = body.get("wersja")
            wersja = str(wersja) if wersja is not None else (pk.get("wersja") or {}).get("kurs") or ""
            kod, blad, nowa = kurs_m.zapisz(p["folder"], "kurs", kurs, wersja)
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    if kod != 200:
        return kod, _czysty(blad)
    return 200, "", {"wersja": nowa, "harmonogram": harmonogram_widok(p["pid"], kurs, _teraz())}


def _bezpiecznie(fn):
    def wrap(body):
        try:
            return fn(body)
        except Brak as e:
            return 503, str(e)
    return wrap


def writes():
    """Ścieżki POST silnika: {ścieżka: funkcja(body) -> (kod, blad[, dodatki])}."""
    w = {"/api/marketing/wpis": wpis, "/api/marketing/wpis/zmien": wpis_zmien, "/api/marketing/wpis/usun": wpis_usun,
         "/api/marketing/profil": _zapisz_plik("profil"), "/api/marketing/kurs": _zapisz_plik("kurs"),
         "/api/marketing/kontrola": kontrola_teraz, "/api/marketing/orkiestrator": orkiestrator_start,
         "/api/marketing/modele": modele_zapisz, "/api/marketing/import-wskaznikow": import_wskaznikow,
         "/api/marketing/propozycja/przyjmij": propozycja_przyjmij,
         "/api/marketing/propozycja/odrzuc": propozycja_odrzuc,
         "/api/marketing/konkurencja/zbierz": konkurencja_zbierz, "/api/marketing/harmonogram": harmonogram_zapisz,
         "/api/marketing/decyzja/wykonanie": decyzja_wykonanie}
    return {k: _bezpiecznie(v) for k, v in w.items()}


# ---------- /api/data ----------

def _swiatlo(w):
    return {"swiatlo": (w or {}).get("swiatlo"), "nastepny_krok": _czysty((w or {}).get("nastepny_krok") or "")}


def _czeka(dane):
    return sum(1 for x in (dane or {}).get("propozycje") or [] if isinstance(x, dict) and x.get("stan") == "czeka")


def _dane_wpis(pid, wynik, dane, teraz, kurs=None):
    """Wpis projektu w /api/data: światło, następny krok, liczba propozycji do decyzji, trend kierunku (same
    liczby i słowa, bez wpisów rejestru)."""
    out = _swiatlo(wynik)
    out["propozycje_czeka"] = _czeka(dane)
    out["kierunek"] = H.kierunek(_decyzje_m(), H.katalog(_rejestr(), pid), teraz, kurs, dane).get("trend") or \
        "za_malo_danych"
    return out


def _odswiez_czeka(pid, rej):
    """Po odpowiedzi na propozycję: nowa liczba czekających od razu w /api/data (bez ponownej kontroli)."""
    try:
        n = _czeka(rej.wczytaj(pid))
    except Exception:  # noqa: BLE001
        return
    with _dane_lock:
        cur = _DANE["out"].get(pid)
        if cur is not None:
            _DANE["out"] = dict(_DANE["out"], **{pid: dict(cur, propozycje_czeka=n)})


def _folder(index, pid):
    return os.path.dirname(os.path.realpath(os.path.join(index[pid], "KARTA.md")))


def _licz_swiatla(zadania):
    """Wątek w tle: kontrola projektów z listy [(pid, folder)], każdy wynik od razu do _DANE."""
    try:
        _licz(zadania)
    finally:
        with _dane_lock:
            _DANE["at"] = time.time()
            _DANE["watek"] = None


def _licz(zadania):
    try:
        kurs_m, kontrola, rej = _m("kurs"), _m("kontrola"), _rejestr()
        teraz = _teraz()
    except Exception:  # noqa: BLE001  (moduł niegotowy: spróbuje po DANE_TTL)
        kurs_m = None
    for pid, folder in zadania:
        wynik = None
        if kurs_m is not None:
            try:
                pk = kurs_m.wczytaj(folder)
                dane = rej.wczytaj(pid)
                wynik = _dane_wpis(pid, kontrola.uruchom(dane, pk.get("profil") or {}, pk.get("kurs") or {}, teraz),
                                   dane, teraz, pk.get("kurs") or {})
            except Exception:  # noqa: BLE001  (jeden projekt nie psuje reszty)
                wynik = None
        with _dane_lock:
            _DANE["kiedy"][pid] = time.time()
            if wynik is not None:
                _DANE["out"] = dict(_DANE["out"], **{pid: wynik})


def wyczysc_dane():
    """Pusta pamięć świateł (testy, zmiana katalogu rejestru); czeka na trwające liczenie."""
    w = _DANE.get("watek")
    if w is not None:
        w.join(30)
    with _dane_lock:
        _DANE.update(at=0.0, out={}, kiedy={}, watek=None)


def do_danych(projekty, index, czekaj=None):
    """{pid: {"swiatlo","nastepny_krok","propozycje_czeka","kierunek"}} dla projektów z marketing/profil.json.
    Bez wpisów rejestru.
    Kontrola projektu najwyżej raz na DANE_TTL s; liczona w wątku w tle, build_data czeka najwyżej DANE_CZEKAJ s,
    potem dostaje poprzednią wartość (nowa trafi do następnego /api/data)."""
    teraz = time.time()
    z_profilem, stare = [], []
    for p in projekty or []:
        pid = p.get("id")
        if not pid or pid not in index:
            continue
        folder = _folder(index, pid)
        if not _ma_profil(folder):
            continue
        z_profilem.append(pid)
        if teraz - _DANE["kiedy"].get(pid, -1e9) >= DANE_TTL:
            stare.append((pid, folder))
    watek = None
    with _dane_lock:
        if stare and _DANE["watek"] is None:
            for pid, _ in stare:            # zajęte od razu: drugi /api/data w tym czasie nie liczy ponownie
                _DANE["kiedy"][pid] = teraz
            _DANE["watek"] = threading.Thread(target=_licz_swiatla, args=(stare,), daemon=True,
                                              name="marketing-swiatla")
            _DANE["watek"].start()          # wątek czeka na _dane_lock, więc stan jest spójny
        watek = _DANE["watek"]
    if watek is not None:
        watek.join(DANE_CZEKAJ if czekaj is None else czekaj)
    with _dane_lock:
        out = _DANE["out"]
    return {pid: out[pid] for pid in z_profilem if pid in out}


# ---------- harmonogram (start z server.py) ----------

def _projekty_harmonogramu():
    """[{"pid","folder","nazwa","sample","aktywny"}] projektów z marketing/profil.json. Aktywny = nie zatrzymany
    według projekt.is_quiet (wstrzymany, wyłączony, backlog); przykładowe (bez rejestru projektów) = sample."""
    if _S["load_projects"] is None:
        return []
    data, index = _S["load_projects"](resolve=False)
    sample = data.get("projectsSource") != "registry"
    try:
        cichy = importlib.import_module("projekt").is_quiet
    except (ImportError, AttributeError):
        def cichy(p):
            return True                  # bez standardu projektu nie wiemy, czy projekt działa: nic nie ruszamy
    out = []
    for p in data.get("projects") or []:
        pid = p.get("id")
        if not pid or pid not in index:
            continue
        folder = _folder(index, pid)
        if not _ma_profil(folder):
            continue
        out.append({"pid": pid, "folder": folder, "nazwa": p.get("name") or pid, "sample": sample,
                    "aktywny": not cichy(p)})
    return out


def _powiadom(tekst, link=H.LINK):
    """ntfy tylko do właściciela (agents._send_ntfy); bez serwera: nic."""
    szukaj = _S.get("szukaj")
    getter = szukaj("get_agents") if szukaj else None
    if callable(getter):
        getter()._send_ntfy(tekst, link)


def start_harmonogram():
    """Wątek harmonogramu (jeden na proces). Domyślnie tylko na serwerze (PANEL_MACHINE=cloud), żeby panel na Macu
    albo PC nie dublował kontroli i powiadomień; PANEL_MARKETING_HARMONOGRAM=1 włącza gdzie indziej, =0 wyłącza.
    Nigdy nie rzuca."""
    wl = os.environ.get("PANEL_MARKETING_HARMONOGRAM", "").strip()
    if wl == "0" or (wl != "1" and os.environ.get("PANEL_MACHINE", "").strip().lower() != "cloud"):
        return None
    h = _HARM.get("obj")
    if h is not None and h.dziala():
        return h
    try:
        h = H.Harmonogram(_projekty_harmonogramu, _powiadom, uruchom_kontrole=_kontrola,
                          uruchom_analize=lambda p, teraz: analiza_start(p),
                          uruchom_zbieranie=lambda p, teraz: konkurencja_start(p), rejestr=_rejestr,
                          zapis_lock=_S.get("lock"), w_pamieci=_w_pamieci)
        _HARM["obj"] = h.start()
    except Exception:  # noqa: BLE001  (harmonogram nie może zatrzymać startu panelu)
        return None
    return _HARM["obj"]
