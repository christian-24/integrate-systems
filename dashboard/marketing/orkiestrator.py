"""Orkiestrator silnika „Marketing”: lista modeli, wybór modelu według limitów panelu, analiza z propozycją kroku.

Orkiestrator tylko proponuje. Nie zakłada zadań, nie pisze do klientów, nie zmienia reklam ani budżetów.
Model działa przez CLI `claude -p` bez narzędzi (`--tools ""`, bez MCP, bez zapisu sesji), więc nie może niczego
zmienić ani wysłać. Bez modelu (brak CLI, logowanie, limit, błąd, zła odpowiedź) zwraca wynik z reguł kontroli.

Lista modeli: `dashboard/marketing/modele.json` (domyślna, w repozytorium) i nadpisanie
`PANEL_MARKETING_DIR/modele.json` (domyślnie `~/dane/marketing/modele.json`, plik 0600, katalog 0700).

Limity: te same co reszta panelu (agents.Manager). `limity(agenci)` pyta obiekt panelu (limit_until, usage_state,
auto_reserve, needsLogin, tool_path); bez niego czyta `stan.json` z katalogu uruchomień (PANEL_RUNS_DIR albo
`uruchomienia/`). Nie importuje agents ani server. Sama biblioteka standardowa.
"""
import copy
import datetime
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

try:                                   # wspólne pomocniki pakietu (moduł rejestru); bez nich działają zamienniki niżej
    from . import wspolne as _wsp      # noqa: F401
except Exception:                      # pragma: no cover  (import jako moduł najwyższego poziomu albo brak pliku)
    _wsp = None

HERE = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.dirname(HERE)
ROOT = os.path.dirname(DASH)
DOMYSLNE_PLIK = os.path.join(HERE, "modele.json")
WIEDZA = os.path.join(HERE, "wiedza")
WINDOWS = os.name == "nt"
NO_WINDOW = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)} if WINDOWS else {}

EFFORTY = ("low", "medium", "high", "xhigh", "max")
DOSTAWCY = ("claude", "codex", "inny", "nieznany")
ID_RE = re.compile(r"^[a-z0-9.\-]{1,64}$")
TIMEOUT = 600                          # s: jedna analiza
ZABIJ_PO = 5                           # s: po SIGTERM do SIGKILL grupy procesu analizy
MAX_MODELI = 30
MAX_PROPOZYCJI = 5
# Analiza nie potrzebuje narzędzi: wyłączone wszystkie (--tools ""), a narzędzia zapisu i sieci zakazane wprost.
ZAKAZANE_NARZEDZIA = "Bash,Edit,Write,MultiEdit,NotebookEdit,WebFetch,WebSearch,Task,Agent"
LIMIT_RE = re.compile(r"usage limit|limit reached|rate.?limit|hit your limit|\b429\b", re.I)   # jak agents.LIMIT_RE
LOGIN_RE = re.compile(r"\b401\b|authenticat|not logged in|please log ?in|/login", re.I)
MYSLNIKI = "–—"
PRYWATNE = {"imie", "imię", "nazwisko", "telefon", "email", "e-mail", "mail", "osoba", "adres", "nr_telefonu"}
PRYWATNE |= {str(x).lower() for x in (getattr(_wsp, "PRYWATNE_POLA", None) or ())}
TELEFON = re.compile(r"(?<![\d,.])(?:\+?48[\s-]?)?\d{3}[\s-]?\d{3}[\s-]?\d{3}(?![\d,.])")

_zapis_lock = threading.Lock()


# ---------- pomocnicze ----------

def bez_myslnikow(tekst):
    """Długie myślniki (U+2013, U+2014) na zwykły łącznik."""
    if not isinstance(tekst, str):
        return tekst
    for znak in MYSLNIKI:
        tekst = tekst.replace(znak, "-")
    return tekst


def _czysc(x):
    """Rekurencyjnie: bez długich myślników w tekstach."""
    if isinstance(x, str):
        return bez_myslnikow(x)
    if isinstance(x, list):
        return [_czysc(v) for v in x]
    if isinstance(x, dict):
        return {k: _czysc(v) for k, v in x.items()}
    return x


def _krotko(tekst, limit):
    tekst = re.sub(r"\s+", " ", str(tekst or "")).strip()
    return tekst if len(tekst) <= limit else tekst[:limit - 1].rstrip() + "…"


def _katalog_danych():
    return os.path.expanduser((os.environ.get("PANEL_MARKETING_DIR") or "").strip() or "~/dane/marketing")


def plik_nadpisania():
    return os.path.join(_katalog_danych(), "modele.json")


def _zapisz_atomowo(sciezka, tekst, tryb=0o600):
    """Plik tymczasowy w tym samym katalogu, potem os.replace (jak wyniki.Wyniki._write_json)."""
    katalog = os.path.dirname(sciezka)
    os.makedirs(katalog, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", suffix=".part", dir=katalog)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, tryb)
        os.replace(tmp, sciezka)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _czytaj_json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


# ---------- lista modeli ----------

def _model_norm(m):
    """(model, błąd) dla jednej pozycji listy."""
    if not isinstance(m, dict):
        return None, "Pozycja listy modeli musi być obiektem."
    mid = m.get("id")
    if not isinstance(mid, str) or not ID_RE.match(mid):
        return None, "Identyfikator modelu %r: tylko małe litery, cyfry, kropka i łącznik (do 64 znaków)." % (mid,)
    nazwa = m.get("nazwa", mid)
    if not isinstance(nazwa, str) or not nazwa.strip() or len(nazwa) > 60:
        return None, "Model %s: nazwa musi być tekstem do 60 znaków." % mid
    dostawca = m.get("dostawca", "claude")
    if dostawca not in DOSTAWCY:
        return None, "Model %s: dostawca musi być jednym z: %s." % (mid, ", ".join(DOSTAWCY))
    effort = m.get("effort", [])
    if not isinstance(effort, list) or any(e not in EFFORTY for e in effort):
        return None, "Model %s: effort tylko z listy %s." % (mid, ", ".join(EFFORTY))
    dostepny = m.get("dostepny", True)
    if not isinstance(dostepny, bool):
        return None, "Model %s: dostepny musi być true albo false." % mid
    uwagi = m.get("uwagi", "")
    if not isinstance(uwagi, str) or len(uwagi) > 300:
        return None, "Model %s: uwagi do 300 znaków." % mid
    return {"id": mid, "nazwa": bez_myslnikow(nazwa.strip()), "dostawca": dostawca, "dostepny": dostepny,
            "effort": [e for e in EFFORTY if e in effort], "uwagi": bez_myslnikow(uwagi.strip())}, None


def waliduj_modele(dane):
    """(konfiguracja znormalizowana, błąd|None). Główny musi być na liście, dostępny i uruchamiany przez claude."""
    if not isinstance(dane, dict):
        return None, "Konfiguracja modeli musi być obiektem."
    lista = dane.get("modele")
    if not isinstance(lista, list) or not lista:
        return None, "Lista modeli jest pusta."
    if len(lista) > MAX_MODELI:
        return None, "Najwyżej %d modeli." % MAX_MODELI
    modele_, ids = [], set()
    for m in lista:
        norm, blad = _model_norm(m)
        if blad:
            return None, blad
        if norm["id"] in ids:
            return None, "Model %s jest na liście dwa razy." % norm["id"]
        ids.add(norm["id"])
        modele_.append(norm)
    katalog = {m["id"]: m for m in modele_}
    glowny = dane.get("glowny")
    if not isinstance(glowny, str) or glowny not in katalog:
        return None, "Model główny %r nie jest na liście modeli." % (glowny,)
    if not katalog[glowny]["dostepny"]:
        return None, "Model główny %s jest oznaczony jako niedostępny." % glowny
    if katalog[glowny]["dostawca"] != "claude":
        return None, "Model główny musi być modelem Claude (analizę uruchamia polecenie claude)."
    effort = dane.get("effort", "high")
    if effort not in EFFORTY:
        return None, "Effort musi być jednym z: %s." % ", ".join(EFFORTY)
    if katalog[glowny]["effort"] and effort not in katalog[glowny]["effort"]:
        return None, "Model %s nie obsługuje effort %s." % (glowny, effort)
    zapasowe = dane.get("zapasowe", [])
    if not isinstance(zapasowe, list) or len(zapasowe) > 5:
        return None, "Zapasowe: lista do 5 identyfikatorów."
    for z in zapasowe:
        if not isinstance(z, str) or z not in katalog:
            return None, "Zapasowy model %r nie jest na liście modeli." % (z,)
        if z == glowny:
            return None, "Model główny nie może być też zapasowym."
    if len(set(zapasowe)) != len(zapasowe):
        return None, "Zapasowy model powtarza się."
    return {"glowny": glowny, "effort": effort, "zapasowe": list(zapasowe), "modele": modele_}, None


def _polacz(baza, nad):
    """Nadpisanie: glowny, effort i zapasowe zastępują domyślne; modele łączone po id (pozycja nadpisania wygrywa)."""
    wynik = copy.deepcopy(baza)
    if not isinstance(nad, dict):
        return wynik
    for klucz in ("glowny", "effort", "zapasowe"):
        if klucz in nad:
            wynik[klucz] = copy.deepcopy(nad[klucz])
    if isinstance(nad.get("modele"), list):
        lista = list(wynik.get("modele") or [])
        pozycje = {m.get("id"): i for i, m in enumerate(lista) if isinstance(m, dict)}
        for m in nad["modele"]:
            mid = m.get("id") if isinstance(m, dict) else None
            if mid in pozycje:
                lista[pozycje[mid]] = copy.deepcopy(m)
            else:
                pozycje[mid] = len(lista)
                lista.append(copy.deepcopy(m))
        wynik["modele"] = lista
    return wynik


def domyslne():
    return _czytaj_json(DOMYSLNE_PLIK)


def modele():
    """Konfiguracja modeli: domyślna z repozytorium połączona z nadpisaniem właściciela.
    Pole `zrodlo`: „domyślna” albo „nadpisanie”; przy złym nadpisaniu `uwaga` i lista domyślna."""
    baza, _ = waliduj_modele(domyslne())
    sciezka = plik_nadpisania()
    if not os.path.isfile(sciezka):
        return dict(baza, zrodlo="domyślna")
    try:
        nad = _czytaj_json(sciezka)
    except (OSError, ValueError):
        return dict(baza, zrodlo="domyślna", uwaga="Nie da się odczytać pliku nadpisania listy modeli.")
    konf, blad = waliduj_modele(_polacz(baza, nad))
    if blad:
        return dict(baza, zrodlo="domyślna", uwaga="Nadpisanie listy modeli pominięte: %s" % blad)
    return dict(konf, zrodlo="nadpisanie")


def zapisz_modele(dane):
    """(kod, błąd): 200 i None po zapisie; 400 przy złych danych; 500 przy błędzie zapisu.
    Dane mogą być pełne albo częściowe (łączone z listą domyślną jak przy odczycie)."""
    try:
        baza, _ = waliduj_modele(domyslne())
        if isinstance(dane, dict):
            dane = {k: v for k, v in dane.items() if k not in ("zrodlo", "uwaga")}
        konf, blad = waliduj_modele(_polacz(baza, dane) if isinstance(dane, dict) else dane)
        if blad:
            return 400, blad
        sciezka = plik_nadpisania()
        with _zapis_lock:
            os.makedirs(os.path.dirname(sciezka), mode=0o700, exist_ok=True)
            _zapisz_atomowo(sciezka, json.dumps(konf, ensure_ascii=False, indent=2) + "\n", 0o600)
        return 200, None
    except OSError as e:
        return 500, "Nie udało się zapisać listy modeli: %s" % e.strerror if getattr(e, "strerror", None) else \
            "Nie udało się zapisać listy modeli."
    except Exception:
        return 500, "Nie udało się zapisać listy modeli."


# ---------- limity panelu ----------

def _sciezka_claude(env):
    """Jak agents.Manager.tool_path("claude"): PANEL_CLAUDE, potem PATH, potem ~/.local/bin."""
    jawna = (env.get("PANEL_CLAUDE") or "").strip()
    if jawna:
        jawna = os.path.expanduser(jawna)
        return jawna if os.path.isfile(jawna) else (shutil.which(jawna, path=env.get("PATH")) or "")
    znaleziona = shutil.which("claude", path=env.get("PATH"))
    if znaleziona:
        return znaleziona
    for nazwa in (("claude.exe", "claude.cmd") if WINDOWS else ("claude",)):
        zgadniete = os.path.join(os.path.expanduser("~"), ".local", "bin", nazwa)
        if os.path.isfile(zgadniete):
            return zgadniete
    return ""


def _ulamek(wartosc, domyslna):
    try:
        return max(0.1, min(1.0, int(str(wartosc).strip()) / 100.0))
    except (TypeError, ValueError):
        return domyslna


def _okno(okna, klucz, chwila, odnowienie, godziny, teraz):
    """Zużycie okna 0-1 jak agents.Manager.usage_state: po odnowieniu 0, bez odnowienia ważne tyle godzin."""
    wartosc, stamp, renew = okna.get(klucz), okna.get(chwila), okna.get(odnowienie)
    if not isinstance(wartosc, (int, float)) or not isinstance(stamp, (int, float)) or not stamp:
        return None
    if isinstance(renew, (int, float)) and renew:
        return 0.0 if renew <= teraz else float(wartosc)
    return float(wartosc) if teraz < stamp + godziny * 3600 else None


def limity(agenci=None, env=None):
    """Stan limitu Claude bez skutków ubocznych. Nigdy nie rzuca wyjątku.
    {"claude": ścieżka|"", "uzytkownik": PANEL_AGENT_USER|"", "logowanie": bool, "limit_do": ISO|None,
     "piec_godzin": 0-1|None, "siedem_dni": 0-1|None, "prog": 0-1 (PANEL_AUTOMAT_DO_PROC)}"""
    env = dict(os.environ if env is None else env)
    wynik = {"claude": "", "uzytkownik": (env.get("PANEL_AGENT_USER") or "").strip(), "logowanie": False,
             "limit_do": None, "piec_godzin": None, "siedem_dni": None,
             "prog": _ulamek(env.get("PANEL_AUTOMAT_DO_PROC"), 0.8)}
    teraz_iso = datetime.datetime.now().isoformat(timespec="seconds")
    try:
        if agenci is not None:
            stan = agenci.usage_state()
            wynik.update(claude=agenci.tool_path("claude") or "", limit_do=agenci.limit_until(),
                         piec_godzin=stan.get("five"), siedem_dni=stan.get("seven"),
                         prog=float(getattr(agenci, "auto_reserve", wynik["prog"])),
                         uzytkownik=getattr(agenci, "agent_user", "") or "",
                         logowanie=bool((getattr(agenci, "_state", None) or {}).get("needsLogin")))
            return wynik
        wynik["claude"] = _sciezka_claude(env)
        runs = (env.get("PANEL_RUNS_DIR") or "").strip() or os.path.join(ROOT, "uruchomienia")
        stan = _czytaj_json(os.path.join(runs, "stan.json"))
        if not isinstance(stan, dict):
            return wynik
        do = stan.get("limitUntil")
        if isinstance(do, str) and do > teraz_iso:
            wynik["limit_do"] = do
        wynik["logowanie"] = stan.get("needsLogin") is True
        okna = ((stan.get("limits") or {}).get("claude")) or {}
        if isinstance(okna, dict):
            import time
            teraz = time.time()
            wynik["piec_godzin"] = _okno(okna, "five", "at", "resetsAt", 5, teraz)
            wynik["siedem_dni"] = _okno(okna, "seven", "sevenAt", "sevenReset", 168, teraz)
    except Exception:
        pass
    return wynik


# ---------- wybór modelu i polecenie ----------

def _proc(x):
    return "%d%%" % round(x * 100)


def _godzina(iso):
    iso = str(iso or "")
    return iso[11:16] if len(iso) >= 16 else iso


def _effort_dla(model, effort):
    lista = model.get("effort") or []
    if not lista:
        return None
    if effort in lista:
        return effort
    return "high" if "high" in lista else lista[-1]


def wybierz_model(konf, limity_stan):
    """{"model": id|None, "nazwa", "effort", "zapas": id|None, "claude", "uzytkownik", "dlaczego"}.
    Główny, chyba że limit Claude (aktywny limit panelu albo zużycie okna 5 h / 7 dni od progu Automatu) albo model
    niedostępny: wtedy pierwszy dostępny zapasowy. Wybieralny = na liście, `dostepny` true, dostawca claude.
    Bez CLI albo przy wymaganym logowaniu: model None (wynik z reguł)."""
    konf = konf or modele()
    lim = limity_stan or {}
    katalog = {m["id"]: m for m in konf.get("modele") or [] if isinstance(m, dict) and m.get("id")}
    glowny = konf.get("glowny")
    kolejnosc = []
    for mid in [glowny] + list(konf.get("zapasowe") or []):
        if mid and mid not in kolejnosc:
            kolejnosc.append(mid)
    wynik = {"model": None, "nazwa": "", "effort": None, "zapas": None, "claude": lim.get("claude") or "",
             "uzytkownik": lim.get("uzytkownik") or "", "dlaczego": ""}

    def powod(mid):
        m = katalog.get(mid)
        if not m:
            return "nie ma go na liście modeli"
        if not m.get("dostepny", True):
            return "oznaczony jako niedostępny" + (" (%s)" % m["uwagi"] if m.get("uwagi") else "")
        if m.get("dostawca", "claude") != "claude":
            return "dostawca %s, a analizę uruchamia tylko polecenie claude" % m.get("dostawca")
        return ""

    def nazwa(mid):
        return (katalog.get(mid) or {}).get("nazwa") or mid

    if not wynik["claude"]:
        wynik["dlaczego"] = "Brak polecenia claude na tej maszynie (PANEL_CLAUDE albo ~/.local/bin/claude); wynik z reguł."
        return wynik
    if lim.get("logowanie"):
        wynik["dlaczego"] = "Claude wymaga logowania; wynik z reguł."
        return wynik
    dostepne = [mid for mid in kolejnosc if not powod(mid)]
    if not dostepne:
        wynik["dlaczego"] = "Żaden model z listy nie jest dostępny; wynik z reguł."
        return wynik

    prog = lim.get("prog") if isinstance(lim.get("prog"), (int, float)) else 0.8
    limit = ""
    if lim.get("limit_do"):
        limit = "limit subskrypcji Claude do %s" % _godzina(lim["limit_do"])
    else:
        for klucz, opis in (("piec_godzin", "limitu 5 godzin"), ("siedem_dni", "limitu tygodniowego")):
            v = lim.get(klucz)
            if isinstance(v, (int, float)) and v >= prog:
                limit = "zużycie %s %s (próg %s)" % (opis, _proc(v), _proc(prog))
                break

    wybrany = dostepne[0]
    if wybrany != glowny:
        wynik["dlaczego"] = "Model główny %s pominięty: %s. Zapasowy: %s." % (nazwa(glowny), powod(glowny), nazwa(wybrany))
    elif limit and len(dostepne) > 1:
        wybrany = dostepne[1]
        wynik["dlaczego"] = "Zapasowy %s zamiast %s: %s." % (nazwa(wybrany), nazwa(glowny), limit)
    elif limit:
        wynik["dlaczego"] = "Model główny %s mimo ograniczenia (%s): brak dostępnego zapasowego." % (nazwa(glowny), limit)
    else:
        wynik["dlaczego"] = "Model główny %s." % nazwa(glowny)
    i = dostepne.index(wybrany)
    wynik.update(model=wybrany, nazwa=nazwa(wybrany), effort=_effort_dla(katalog[wybrany], konf.get("effort")),
                 zapas=dostepne[i + 1] if i + 1 < len(dostepne) else None)
    for mid in kolejnosc:
        if powod(mid) and mid != glowny:
            wynik["dlaczego"] += " Pominięty %s: %s." % (nazwa(mid), powod(mid))
    return wynik


def _polecenie_bazowe(sciezka):
    """Atrapy testowe to skrypty .py: bieżący interpreter (jak agents._command)."""
    return [sys.executable, sciezka] if sciezka.lower().endswith(".py") else [sciezka]


def polecenie(wybor, prompt=None):
    """Lista argumentów (bez powłoki). Prompt idzie na standardowe wejście (jak wybór wykonawcy w agents.py: bez
    limitu długości wiersza poleceń Windows i bez treści na liście procesów); podany tu trafia za `-p`.
    Bez narzędzi: `--tools ""`, zakaz narzędzi zapisu i sieci, bez MCP, bez zapisu sesji."""
    args = _polecenie_bazowe(wybor["claude"]) + ["-p"]
    if prompt is not None:
        args.append(prompt)
    args += ["--output-format", "json", "--model", wybor["model"]]
    if wybor.get("effort"):
        args += ["--effort", wybor["effort"]]
    if wybor.get("zapas") and wybor["zapas"] != wybor["model"]:
        args += ["--fallback-model", wybor["zapas"]]
    args += ["--tools", "", "--disallowedTools", ZAKAZANE_NARZEDZIA, "--strict-mcp-config",
             "--no-session-persistence", "--permission-mode", "default"]
    if wybor.get("uzytkownik") and not WINDOWS:       # jak agents.Manager.as_agent: logowanie użytkownika agentów
        args = ["sudo", "-n", "-u", wybor["uzytkownik"], "--"] + args
    return args


# ---------- prompt ----------

def _prywatne(klucz):
    return str(klucz).lower() in PRYWATNE


def _bez_osob(x, glebokosc=0):
    """Kopia danych bez pól osób i bez numerów telefonów w tekstach."""
    if glebokosc > 6:
        return None
    if isinstance(x, dict):
        return {k: _bez_osob(v, glebokosc + 1) for k, v in x.items() if not _prywatne(k)}
    if isinstance(x, list):
        return [_bez_osob(v, glebokosc + 1) for v in x[:40]]
    if isinstance(x, str):
        return bez_myslnikow(TELEFON.sub("[numer usunięty]", _krotko(x, 300)))
    return x


def _liczby(x, glebokosc=0):
    """Z podsumowania tylko liczby (i krótkie etykiety struktury: daty, nazwy kampanii)."""
    if glebokosc > 5:
        return None
    if isinstance(x, bool) or isinstance(x, (int, float)) or x is None:
        return x
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if _prywatne(k):
                continue
            v = _liczby(v, glebokosc + 1)
            if v is not None and v != {} and v != []:
                out[k] = v
        return out
    if isinstance(x, list):
        return [v for v in (_liczby(v, glebokosc + 1) for v in x[:30]) if v is not None]
    if isinstance(x, str) and len(x) <= 60 and not TELEFON.search(x):
        return bez_myslnikow(x)
    return None


def _json_krotko(dane, limit):
    tekst = json.dumps(dane, ensure_ascii=False, separators=(",", ":"))
    return tekst if len(tekst) <= limit else tekst[:limit] + " …(ucięte)"


def pliki_wiedzy():
    try:
        return sorted(n for n in os.listdir(WIEDZA) if n.endswith(".md") and not n.startswith("."))
    except OSError:
        return []


def _kontrola_do_promptu(wynik_kontroli):
    w = wynik_kontroli if isinstance(wynik_kontroli, dict) else {}
    kolej = {"czerwone": 0, "zolte": 1, "brak_danych": 2, "zielone": 3}
    wyniki = [r for r in w.get("wyniki") or [] if isinstance(r, dict)]
    wyniki.sort(key=lambda r: kolej.get(r.get("swiatlo"), 4))
    return {"swiatlo": w.get("swiatlo"), "nastepny_krok": w.get("nastepny_krok"),
            "reguly": [{"id": r.get("id"), "nazwa": r.get("nazwa"), "swiatlo": r.get("swiatlo"),
                        "wniosek": r.get("wniosek"), "dowody": (r.get("dowody") or [])[:5],
                        "nastepny_krok": r.get("nastepny_krok"), "zrodlo": r.get("zrodlo")} for r in wyniki[:15]]}


def _kurs_do_promptu(kurs):
    k = kurs if isinstance(kurs, dict) else {}
    return {"okres": k.get("okres"), "budzet": k.get("budzet"), "progi": k.get("progi"),
            "cele": [{x: c.get(x) for x in ("nazwa", "kpi", "cel", "jednostka", "kierunek", "do_dnia")}
                     for c in (k.get("cele") or [])[:10] if isinstance(c, dict)],
            "kamienie": [{x: c.get(x) for x in ("nazwa", "termin", "kryterium", "stan")}
                         for c in (k.get("kamienie") or [])[:10] if isinstance(c, dict)],
            "plan": [{x: c.get(x) for x in ("nr", "co", "kto", "termin", "stan")}
                     for c in (k.get("plan") or [])[:12] if isinstance(c, dict)]}


def prompt(projekt, wynik_kontroli, kurs, podsumowanie):
    """Polecenie dla modelu po polsku. Dane: światła i wnioski reguł, cele i progi kursu, liczby z podsumowania.
    Bez danych osób (pola imie, nazwisko, telefon, email, osoba i numery telefonów są usuwane)."""
    nazwa = projekt.get("nazwa") or projekt.get("name") or projekt.get("id") if isinstance(projekt, dict) else projekt
    wiedza = pliki_wiedzy()
    wiersze = [
        "Jesteś kierownikiem marketingu projektu „%s”. Twoja praca to tylko analiza i propozycje dla właściciela."
        % _krotko(nazwa or "projekt", 80),
        "",
        "Zakazy (bezwzględne):",
        "- Nie piszesz do klientów ani leadów i nie proponujesz, by agent to zrobił. Kontakt z klientem robi właściciel.",
        "- Nie zmieniasz reklam, kampanii ani budżetów i nie proponujesz, by agent to zrobił. To decyzja właściciela.",
        "- Nie zakładasz kont, nie podajesz haseł, nie korzystasz z narzędzi.",
        "- Nie zmyślasz liczb: używaj tylko danych poniżej. Gdy czegoś brakuje, napisz, czego brakuje.",
        "- Piszesz po polsku, rzeczowo, krótkimi zdaniami, bez długich myślników (tylko zwykły łącznik -).",
        "",
        "Zadanie: oceń kierunek marketingu na podstawie wyników kontroli reguł, celów kursu i liczb. Wskaż jeden",
        "najważniejszy następny krok i najwyżej %d propozycji. Propozycja „kto: agent” może być tylko pracą"
        % MAX_PROPOZYCJI,
        "wewnętrzną (analiza, szkic tekstu do akceptacji, zestawienie). Wszystko, co wychodzi na zewnątrz albo",
        "zmienia reklamy i budżet, ma „kto: ty” i zaczyna się od „Zdecyduj:”.",
        "",
        "Kontrola reguł (światła, wnioski, dowody, źródła):",
        _json_krotko(_bez_osob(_kontrola_do_promptu(wynik_kontroli)), 9000),
        "",
        "Kurs (cele, progi, budżet, kamienie, plan):",
        _json_krotko(_bez_osob(_kurs_do_promptu(kurs)), 5000),
        "",
        "Liczby z rejestru (bez danych osób):",
        _json_krotko(_liczby(podsumowanie if isinstance(podsumowanie, dict) else {}), 4000),
        "",
        "Pliki wiedzy ogólnej panelu (dashboard/marketing/wiedza/; powołuj się na nazwę, gdy z nich korzystasz): %s."
        % (", ".join(wiedza) if wiedza else "brak"),
        "",
        "Odpowiedz wyłącznie obiektem JSON, bez innego tekstu:",
        '{"nastepny_krok": "jedno zdanie", "analiza": ["zdanie z liczbą", "..."], '
        '"propozycje": [{"tytul": "od czasownika", "kto": "ty|agent", "dlaczego": "jedno zdanie"}]}',
    ]
    return bez_myslnikow("\n".join(wiersze))


# ---------- odpowiedź modelu ----------

def _json_z_tekstu(tekst):
    """Pierwszy obiekt JSON w tekście (także w bloku ```json); preferuje obiekt z polem nastepny_krok."""
    tekst = str(tekst or "").strip()
    try:
        obj = json.loads(tekst)
        if isinstance(obj, dict):
            return obj
    except ValueError:
        pass
    dekoder = json.JSONDecoder()
    pierwszy = None
    for m in re.finditer(r"\{", tekst):
        try:
            obj, _ = dekoder.raw_decode(tekst, m.start())
        except ValueError:
            continue
        if isinstance(obj, dict):
            if "nastepny_krok" in obj:
                return obj
            pierwszy = pierwszy or obj
    return pierwszy


def odczytaj(stdout):
    """(dane|None, błąd). Obsługuje wynik `--output-format json` ({"type":"result","result":"…"}), listę zdarzeń
    i sam obiekt odpowiedzi."""
    tekst = str(stdout or "").strip()
    if not tekst:
        return None, "Pusta odpowiedź polecenia claude."
    try:
        obj = json.loads(tekst)
    except ValueError:
        obj = _json_z_tekstu(tekst)
        if obj is None:
            return None, "Odpowiedź nie jest JSON: %s" % _krotko(tekst, 200)
    if isinstance(obj, list):
        wyniki = [e for e in obj if isinstance(e, dict) and e.get("type") == "result"]
        obj = wyniki[-1] if wyniki else None
    if not isinstance(obj, dict):
        return None, "Odpowiedź bez obiektu JSON."
    if "nastepny_krok" in obj:
        return obj, ""
    if obj.get("type") == "result" or "result" in obj:
        wynik = str(obj.get("result") or "")
        if obj.get("is_error"):
            return None, _krotko(wynik or obj.get("subtype") or "Błąd polecenia claude.", 300)
        dane = _json_z_tekstu(wynik)
        if isinstance(dane, dict) and "nastepny_krok" in dane:
            return dane, ""
        return None, "Model nie zwrócił JSON z polem nastepny_krok: %s" % _krotko(wynik, 200)
    return None, "Odpowiedź bez pola nastepny_krok."


# Reguła filtra propozycji: propozycja dla agenta, która każe kontaktować się z klientem/leadem (wyślij, napisz do,
# odpisz, odpowiedz, zadzwoń, skontaktuj się…), zmieniać reklamy, kampanie, budżety, stawki (zmień, zwiększ, wyłącz,
# włącz, wstrzymaj, uruchom, utwórz, opublikuj…) albo zakładać konta, przechodzi do właściciela: kto „ty”, tytuł
# „Zdecyduj: …”. Szkice i analizy („Przygotuj szkic odpowiedzi”, „Porównaj koszt”) zostają u agenta, bo rzeczowniki
# (odpowiedzi, zmiany) nie są rozkazami.
_KONTAKT_CZ = re.compile(
    r"\b(wyślij|wyslij|wysłać|wyslac|napisz\s+do|napisać\s+do|odpisz|odpisać|odpowiedz|odpowiedzieć|zadzwoń|zadzwon|"
    r"zadzwonić|oddzwoń|oddzwonić|skontaktuj|skontaktować|przypomnij\s+się|wyślij\s+sms)\b", re.I)
_KONTAKT_CEL = re.compile(r"(klient|lead|#\d|kontakt|wiadomo|sms|e-?mail|\bmail|ofert|komentarz|rozmów|rozmow)", re.I)
_REKLAMY_CZ = re.compile(
    r"\b(zmień|zmien|zmienić|zmienic|zwiększ|zwieksz|zwiększyć|zmniejsz|zmniejszyć|podnieś|podnies|podnieść|obniż|"
    r"obniz|obniżyć|wyłącz|wylacz|wyłączyć|włącz|wlacz|włączyć|wstrzymaj|wstrzymać|wznów|wznow|wznowić|uruchom|"
    r"uruchomić|utwórz|utworz|utworzyć|załóż|zaloz|założyć|dodaj|dodać|usuń|usun|usunąć|edytuj|edytować|ustaw|"
    r"ustawić|przenieś|przenieść|opublikuj|opublikować|przesuń|przesunąć|skopiuj|zduplikuj|podbij|promuj)\b", re.I)
_REKLAMY_CEL = re.compile(r"(reklam|kampani|budżet|budzet|zestaw|stawk|kreacj|grup\w*\s+odbiorc|post\w*\s+promowan)",
                          re.I)
_KONTO = re.compile(r"\b(załóż|zaloz|założyć|utwórz|utworz|utworzyć|zarejestruj|zarejestrować)\b.*\bkont", re.I)


def wymaga_wlasciciela(tytul, dlaczego=""):
    """Rodzaj sprawy, której agent nie może zrobić sam: „kontakt z klientem”, „zmiana reklam lub budżetu”,
    „założenie konta”; '' gdy może."""
    tekst = "%s %s" % (tytul or "", dlaczego or "")
    sam_tytul = str(tytul or "")
    if _KONTAKT_CZ.search(sam_tytul) and _KONTAKT_CEL.search(tekst):
        return "kontakt z klientem"
    if _REKLAMY_CZ.search(sam_tytul) and _REKLAMY_CEL.search(sam_tytul):
        return "zmiana reklam lub budżetu"
    if _KONTO.search(sam_tytul):
        return "założenie konta"
    return ""


def filtruj_propozycje(propozycje):
    """Najwyżej 5 propozycji {"tytul","kto":"ty|agent","dlaczego"}; zakazane dla agenta → „Zdecyduj: …” dla ty."""
    out = []
    for p in propozycje if isinstance(propozycje, list) else []:
        if isinstance(p, str):
            p = {"tytul": p}
        if not isinstance(p, dict):
            continue
        tytul = _krotko(bez_myslnikow(p.get("tytul") or p.get("tytuł") or ""), 160)
        if not tytul:
            continue
        kto = str(p.get("kto") or "").strip().lower()
        kto = "agent" if kto == "agent" else "ty"
        dlaczego = _krotko(bez_myslnikow(p.get("dlaczego") or ""), 300)
        rodzaj = wymaga_wlasciciela(tytul, dlaczego)
        if rodzaj and kto == "agent":
            kto = "ty"
            if not tytul.lower().startswith("zdecyduj"):
                tytul = "Zdecyduj: " + tytul[:1].lower() + tytul[1:]
            dlaczego = _krotko(("%s " % dlaczego if dlaczego else "") +
                               "Wymaga decyzji właściciela (%s); agent tego nie robi." % rodzaj, 300)
        out.append({"tytul": tytul, "kto": kto, "dlaczego": dlaczego})
        if len(out) >= MAX_PROPOZYCJI:
            break
    return out


# ---------- wynik zastępczy i raport ----------

def z_regul(wynik_kontroli, dlaczego):
    """Wynik z reguł kontroli, gdy model nie działa: następny krok kontroli, wnioski czerwonych i żółtych reguł,
    ich kroki jako propozycje dla właściciela."""
    w = wynik_kontroli if isinstance(wynik_kontroli, dict) else {}
    kolej = {"czerwone": 0, "zolte": 1}
    wazne = sorted([r for r in w.get("wyniki") or [] if isinstance(r, dict) and r.get("swiatlo") in kolej],
                   key=lambda r: kolej[r["swiatlo"]])
    analiza = [_krotko(r.get("wniosek"), 400) for r in wazne if r.get("wniosek")][:5]
    propozycje = filtruj_propozycje([{"tytul": r.get("nastepny_krok"), "kto": "ty",
                                      "dlaczego": r.get("wniosek") or ""} for r in wazne if r.get("nastepny_krok")])
    return _czysc({"model": "reguły", "nazwa": "Reguły kontroli", "effort": None,
                   "dlaczego": dlaczego or "Wynik z reguł.", "swiatlo": w.get("swiatlo"),
                   "nastepny_krok": _krotko(w.get("nastepny_krok") or "Brak pilnych kroków według reguł.", 400),
                   "analiza": analiza, "propozycje": propozycje})


def raport_md(wynik, nazwa_projektu, teraz):
    model = wynik.get("model")
    opis = "reguły kontroli (bez modelu)" if model == "reguły" else "%s (%s), effort %s" % (
        wynik.get("nazwa") or model, model, wynik.get("effort") or "domyślny")
    wiersze = ["# Orkiestrator marketingu: %s, %s" % (nazwa_projektu or "projekt", teraz.strftime("%d.%m.%Y %H:%M")),
               "", "Model: %s. %s" % (opis, wynik.get("dlaczego") or ""), "",
               "## Następny krok", "", wynik.get("nastepny_krok") or "Brak.", "", "## Analiza", ""]
    wiersze += ["- %s" % a for a in wynik.get("analiza") or []] or ["- Brak."]
    wiersze += ["", "## Propozycje", ""]
    wiersze += ["- **%s** (%s): %s" % (p["tytul"], p["kto"], p.get("dlaczego") or "")
                for p in wynik.get("propozycje") or []] or ["- Brak."]
    wiersze += ["", "Orkiestrator tylko proponuje: nic nie wysłano, reklamy i budżety bez zmian."]
    return bez_myslnikow("\n".join(wiersze) + "\n")


def zapisz_raport(folder, wynik, nazwa_projektu, teraz):
    """marketing/raporty/orkiestrator-RRRR-MM-DD.md w folderze projektu (nadpisuje ten dzień); ścieżka."""
    baza = os.path.realpath(folder)
    katalog = os.path.join(baza, "marketing", "raporty")
    os.makedirs(katalog, exist_ok=True)
    if not os.path.realpath(katalog).startswith(baza + os.sep):
        raise OSError("Katalog raportów poza folderem projektu.")
    sciezka = os.path.join(katalog, "orkiestrator-%s.md" % teraz.strftime("%Y-%m-%d"))
    _zapisz_atomowo(sciezka, raport_md(wynik, nazwa_projektu, teraz), 0o644)
    return sciezka


# ---------- analiza ----------

def _srodowisko():
    """Jak agents.child_env: bez kluczy API i zmiennych sesji nadrzędnej, więc praca idzie na subskrypcję."""
    env = {}
    for k, v in os.environ.items():
        up = k.upper()
        if up in ("CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CONFIG_DIR"):
            env[k] = v
        elif up.startswith("ANTHROPIC_") or up.startswith("CLAUDE") or up in ("OPENAI_API_KEY", "PANEL_TOKEN",
                                                                              "PANEL_NTFY_URL"):
            continue
        else:
            env[k] = v
    return env


def _grupa_zyje(pgid):
    try:
        os.killpg(pgid, 0)
        return True
    except ProcessLookupError:
        return False
    except OSError:          # EPERM: w grupie jest proces innego użytkownika (np. sudo), więc grupa żyje
        return True


def _zabij(proc, po=None):
    """Jak agents.Agents._kill: cała grupa procesu (claude, sudo i ich dzieci). SIGTERM, po ZABIJ_PO s SIGKILL.
    Czeka, aż grupa zniknie (najwyżej ZABIJ_PO s po SIGTERM), więc po powrocie nic z analizy nie zostaje."""
    po = ZABIJ_PO if po is None else po
    if WINDOWS:
        try:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, **NO_WINDOW)
        except (OSError, subprocess.SubprocessError):
            pass
        try:
            proc.kill()
        except OSError:
            pass
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        try:
            proc.kill()
        except OSError:
            pass
        return
    koniec = time.monotonic() + po
    while time.monotonic() < koniec:
        proc.poll()                      # zbiera zombie głównego procesu, inaczej grupa „żyje” do końca
        if not _grupa_zyje(proc.pid):
            return
        time.sleep(0.05)
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        pass
    try:
        proc.kill()
    except OSError:
        pass


def _uruchom(args, wejscie, timeout):
    """Model w osobnej sesji (start_new_session, jak agents.py): przy przekroczeniu czasu znika cała grupa procesów
    (także dziecko sudo albo claude), potem TimeoutExpired."""
    p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         cwd=tempfile.gettempdir(), env=_srodowisko(), encoding="utf-8", errors="replace",
                         start_new_session=not WINDOWS, **NO_WINDOW)
    try:
        out, err = p.communicate(wejscie, timeout=timeout)
    except subprocess.TimeoutExpired:
        _zabij(p)
        try:
            p.communicate(timeout=2)
        except (subprocess.TimeoutExpired, OSError, ValueError):
            pass
        raise
    except BaseException:
        _zabij(p)
        raise
    return p.returncode, out or "", err or ""


def _blad_powod(tekst):
    if LIMIT_RE.search(tekst):
        return "Limit subskrypcji Claude przy uruchomieniu"
    if LOGIN_RE.search(tekst):
        return "Claude wymaga logowania"
    return "Błąd modelu"


def _modul(nazwa):
    import importlib
    return importlib.import_module("%s.%s" % (__package__ or "marketing", nazwa))


def dane_projektu(pid, folder, teraz):
    """(wynik_kontroli, kurs, podsumowanie) z plików projektu i rejestru (moduły kurs, rejestr, kontrola).
    Brakujący moduł albo plik daje pustą część; nigdy nie rzuca."""
    profil, kurs, dane, kontrola, podsumowanie = {}, {}, None, None, {}
    try:
        pk = _modul("kurs").wczytaj(folder)
        profil, kurs = pk.get("profil") or {}, pk.get("kurs") or {}
    except Exception:
        pass
    try:
        rej = _modul("rejestr")
        dane = rej.Rejestr().wczytaj(pid)
        podsumowanie = rej.podsumowanie(dane)
    except Exception:
        pass
    try:
        if dane is not None:
            kontrola = _modul("kontrola").uruchom(dane, profil, kurs, teraz)
    except Exception:
        pass
    return kontrola, kurs, podsumowanie


def analizuj(pid, nazwa_projektu=None, wynik_kontroli=None, kurs=None, podsumowanie=None, folder=None, uruchom=None,
             teraz=None, konf=None, limity_stan=None, agenci=None, timeout=TIMEOUT, nazwa=None):
    """{"model","nazwa","effort","dlaczego","nastepny_krok","analiza","propozycje","raport"}. Nigdy nie rzuca.
    Bez wynik_kontroli, kurs i podsumowanie (wywołanie `analizuj(pid, folder=…, nazwa=…)`) dane bierze sam
    z folderu projektu i rejestru (dane_projektu). nazwa: to samo co nazwa_projektu.
    konf: lista modeli (domyślnie modele()); limity_stan: wynik limity() (domyślnie limity(agenci));
    uruchom(args, wejscie, timeout) -> (kod, stdout[, stderr]) do testów."""
    teraz = teraz or datetime.datetime.now()
    nazwa_projektu = nazwa_projektu or nazwa or pid
    try:
        if wynik_kontroli is None and kurs is None and podsumowanie is None and folder:
            wynik_kontroli, kurs, podsumowanie = dane_projektu(pid, folder, teraz)
        konf = konf or modele()
        lim = limity_stan if limity_stan is not None else limity(agenci)
        wybor = wybierz_model(konf, lim)
        if not wybor.get("model"):
            wynik = z_regul(wynik_kontroli, wybor.get("dlaczego"))
        else:
            tresc = prompt({"id": pid, "nazwa": nazwa_projektu}, wynik_kontroli, kurs, podsumowanie)
            try:
                odp = (uruchom or _uruchom)(polecenie(wybor), tresc, timeout)
                kod, stdout = odp[0], odp[1]
                stderr = odp[2] if len(odp) > 2 else ""
                dane, blad = odczytaj(stdout)
                if dane is None:
                    powod = _blad_powod("%s %s" % (blad, stderr))
                    wynik = z_regul(wynik_kontroli, "%s (%s): %s. Wynik z reguł." % (
                        powod, wybor["nazwa"], _krotko(blad or stderr or "kod %s" % kod, 200)))
                else:
                    analiza = dane.get("analiza")
                    analiza = [analiza] if isinstance(analiza, str) else analiza if isinstance(analiza, list) else []
                    wynik = _czysc({
                        "model": wybor["model"], "nazwa": wybor["nazwa"], "effort": wybor.get("effort"),
                        "dlaczego": wybor["dlaczego"], "swiatlo": (wynik_kontroli or {}).get("swiatlo")
                        if isinstance(wynik_kontroli, dict) else None,
                        "nastepny_krok": _krotko(dane.get("nastepny_krok") or
                                                 (wynik_kontroli or {}).get("nastepny_krok") or "", 400),
                        "analiza": [_krotko(a, 400) for a in analiza if isinstance(a, str) and a.strip()][:8],
                        "propozycje": filtruj_propozycje(dane.get("propozycje"))})
                    if not wynik["nastepny_krok"]:
                        wynik["nastepny_krok"] = "Brak następnego kroku w odpowiedzi modelu."
            except subprocess.TimeoutExpired:
                wynik = z_regul(wynik_kontroli, "Przekroczony czas analizy (%d s, %s). Wynik z reguł."
                                % (timeout, wybor["nazwa"]))
            except OSError as e:
                wynik = z_regul(wynik_kontroli, "Nie udało się uruchomić claude (%s). Wynik z reguł."
                                % (e.strerror or e.__class__.__name__))
    except Exception as e:
        try:
            wynik = z_regul(wynik_kontroli, "Błąd orkiestratora (%s). Wynik z reguł." % e.__class__.__name__)
        except Exception:
            wynik = {"model": "reguły", "nazwa": "Reguły kontroli", "effort": None, "swiatlo": None,
                     "dlaczego": "Błąd orkiestratora.", "nastepny_krok": "Brak.", "analiza": [], "propozycje": []}
    wynik["raport"] = None
    if folder:
        try:
            wynik["raport"] = zapisz_raport(folder, wynik, nazwa_projektu, teraz)
        except Exception:
            wynik["raport_blad"] = "Nie udało się zapisać raportu orkiestratora."
    return wynik
