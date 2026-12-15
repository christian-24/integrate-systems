"""Silnik „Marketing”: API panelu (umowa w marketing/UMOWA.md, sekcja api.py).

Wpięcie w server.py: api.polacz(load_projects, _write_lock, projekt.write_atomic, project_file, szukaj) przy imporcie,
GET przez api.api_get(ścieżka, zapytanie) (None = nie ta ścieżka), POST przez WRITES.update(api.writes()),
/api/data przez api.do_danych(projekty, index) (najwyżej światło i następny krok na projekt, bez wpisów rejestru).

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

GET_PATHS = ("/api/marketing", "/api/marketing/rejestr", "/api/marketing/dokumenty", "/api/marketing/wiedza",
             "/api/marketing/dokument", "/api/marketing/prywatny")
RODZAJE = ("kampanie", "zdarzenia", "wskazniki", "leady", "decyzje", "tresci")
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


class Brak(Exception):
    """Moduł silnika jeszcze niegotowy."""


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


def synchronizuj_wskazniki(pid, teraz=None):
    """wskazniki.csv z folderu Analizy Meta projektu (server.get_meta_analiza().folder(pid)) do rejestru, najwyżej raz
    na SYNC_CO s na projekt. Bez modułu Analizy Meta, folderu albo pliku: nic. Zwraca liczby albo None."""
    t = time.time() if teraz is None else teraz
    if t - _SYNC.get(pid, -1e9) < SYNC_CO:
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


def zasil_start(p):
    """Raz na projekt: gdy rejestru jeszcze nie ma (brak rejestr.json), a w folderze projektu leży
    marketing/rejestr-start.json, Rejestr.zasil(pid, dane, zastap=False). Znacznik <pid>/zasilono.json (0600) obok
    rejestru: po usunięciu wpisów zasilenie się nie powtarza. Zwraca liczby albo None."""
    if p["sample"]:
        return None
    rej = _rejestr()
    plik = rej.sciezka(p["pid"])
    znacznik = os.path.join(os.path.dirname(plik), "zasilono.json")
    start = os.path.join(p["folder"], START)
    if os.path.exists(znacznik) or os.path.exists(plik) or not os.path.isfile(start):
        return None
    try:
        with open(start, encoding="utf-8") as f:
            dane = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(dane, dict):
        return None
    with _rlock:
        if os.path.exists(plik):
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


def wpis(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    rodzaj = _rodzaj(body)
    if not rodzaj or not isinstance(body.get("wpis"), dict):
        return 400, "Podaj rodzaj i wpis."
    with _rlock:
        kod, blad, nowy = _rejestr().dodaj(p["pid"], rodzaj, body["wpis"])
    return (kod, "", {"wpis": _bez_osob(nowy)}) if kod == 200 else (kod, _czysty(blad))


def wpis_zmien(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    rodzaj = _rodzaj(body)
    if not rodzaj or not body.get("id") or not isinstance(body.get("zmiany"), dict):
        return 400, "Podaj rodzaj, id i zmiany."
    with _rlock:
        kod, blad, nowy = _rejestr().zmien(p["pid"], rodzaj, str(body["id"]), body["zmiany"])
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


def kontrola_teraz(body):
    p, err = _do_zapisu(body)
    if err:
        return err
    pk = _m("kurs").wczytaj(p["folder"])
    kontrola = _m("kontrola")
    wynik = kontrola.uruchom(_rejestr().wczytaj(p["pid"]), pk.get("profil") or {}, pk.get("kurs") or {}, _teraz())
    lock = _S.get("lock") or threading.Lock()
    try:
        with lock:
            sciezka = kontrola.zapisz_raport(p["folder"], wynik, p["nazwa"])
    except OSError:
        return 400, "Nie udało się zapisać raportu."
    rel = os.path.relpath(sciezka, p["folder"]).replace(os.sep, "/") if sciezka else ""
    with _dane_lock:             # świeży wynik od razu w /api/data, bez drugiej kontroli
        _DANE["out"] = dict(_DANE["out"], **{p["pid"]: _swiatlo(wynik)})
        _DANE["kiedy"][p["pid"]] = time.time()
    return 200, "", {"kontrola": wynik, "raport": rel}


def _analiza(pid, folder, nazwa):
    try:
        teraz = _teraz()
        pk = _m("kurs").wczytaj(folder)
        profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
        dane = _rejestr().wczytaj(pid)
        kontrola = _m("kontrola").uruchom(dane, profil, kurs, teraz)
        podsumowanie = _m("rejestr").podsumowanie(dane)
        szukaj = _S.get("szukaj")
        getter = szukaj("get_agents") if szukaj else None
        agenci = None
        if callable(getter):
            try:
                agenci = getter()
            except Exception:  # noqa: BLE001  (bez stanu limitów orkiestrator czyta stan.json)
                agenci = None
        wynik = _m("orkiestrator").analizuj(pid, nazwa, kontrola, kurs, podsumowanie, folder=folder, agenci=agenci)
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


def orkiestrator_start(body):
    """Analiza modelu w wątku w tle: 202 i stan; wynik w GET /api/marketing (pole orkiestrator)."""
    p, err = _do_zapisu(body)
    if err:
        return err
    _m("orkiestrator")
    with _ork_lock:
        cur = _ORK.get(p["pid"]) or {}
        if cur.get("stan") == "w_toku":
            return 409, "Analiza już trwa."
        _ORK[p["pid"]] = {"stan": "w_toku", "od": datetime.datetime.now().isoformat(timespec="seconds"),
                          "wynik": cur.get("wynik")}
        st = dict(_ORK[p["pid"]])
    threading.Thread(target=_analiza, args=(p["pid"], p["folder"], p["nazwa"]), daemon=True).start()
    return 202, "", {"orkiestrator": st}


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
         "/api/marketing/modele": modele_zapisz, "/api/marketing/import-wskaznikow": import_wskaznikow}
    return {k: _bezpiecznie(v) for k, v in w.items()}


# ---------- /api/data ----------

def _swiatlo(w):
    return {"swiatlo": (w or {}).get("swiatlo"), "nastepny_krok": _czysty((w or {}).get("nastepny_krok") or "")}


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
                wynik = _swiatlo(kontrola.uruchom(rej.wczytaj(pid), pk.get("profil") or {}, pk.get("kurs") or {}, teraz))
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
    """{pid: {"swiatlo","nastepny_krok"}} dla projektów z marketing/profil.json. Bez wpisów rejestru.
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
