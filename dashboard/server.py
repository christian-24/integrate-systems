#!/usr/bin/env python3
"""Panel projektów: raport PM, monitor zadań, agenci, kampanie, kalendarz, standard.

Mały serwer, tylko biblioteka standardowa Pythona:
  GET  /                      strona panelu (panel.html)
  GET  /podglad               ta sama strona z samymi danymi przykładowymi
  GET  /wejscie               strona hasła dla połączeń spoza tego komputera (POST: pole haslo)
  GET  /api/data              projekty, etapy, zadania, kampanie, kalendarz i blok agents
                              (projekt z częściami, pole karty „część projektu:”: partOf, partLabel, parts;
                              git: repo, remote, url, host, unpushed, branch)
  POST /api/task/update       zmienia pola zadania w ZADANIA.md albo w pliku kampanii
  POST /api/task/state        zmienia sam stan zadania (z "count": wynik licznika do kampanii)
  POST /api/task/cancel       zatrzymuje agenta i anuluje zadanie (opcjonalny powód)
  POST /api/task/restore      przywraca anulowane zadanie do zrobienia
  POST /api/task/skip-cancelled-dependency  usuwa wskazany fragment po: na anulowanym zadaniu
  POST /api/task/count        dopisuje wynik licznika zadania do kampanii projektu („Wyniki i wnioski”)
  POST /api/task/close-checked  zamyka zadanie potwierdzone kontrolą serwera (pole sprawdza:)
  POST /api/task/detail      jeden klucz szczegółów zadania (cel, gotowe gdy, materiał, wynik…, poprawka, następne, krok)
  GET  /api/post/stan         okno publikacji: kontrola grafiki po miejscach publikacji, kontrola.md, recenzje
  POST /api/post/usun         „Usuń treść”: folder posta do stare/posty/, publikacja anulowana (nic nie kasuje)
  POST /api/post/recenzja     recenzja właściciela (marketing/recenzje.md; odrzucam: DECYZJE.md; do poprawy: zadanie)
  POST /api/post/sprawdz      zadanie agenta „Sprawdź post na …” (wynik w kontrola.md w folderze posta)
  POST /api/task/add          dopisuje zadanie do etapu, do „Do rozplanowania” albo do harmonogramu kampanii
  POST /api/stage/update      zmienia termin etapu
  POST /api/campaign/update   zmienia wynik i stan kampanii
  POST /api/calendar/connect  prosi macOS o zgodę na odczyt kalendarza
  POST /api/agent/run         uruchamia agenta dla jednego zadania
  POST /api/agent/pm          uruchamia raport PM
  POST /api/agent/check       test połączenia z Claude Code albo Codex
  POST /api/agent/stop        zatrzymuje uruchomienie albo zdejmuje je z kolejki
  POST /api/agent/restart     „Zatrzymaj i uruchom z poprawką”: zatrzymuje zadanie i uruchamia je ponownie
  GET  /api/agent/przebieg    przebieg uruchomienia na żywo (?id=&od=numer ostatniego wiersza) i zrzuty strony
  GET  /api/agent/zrzut       zrzut PNG z .zrzuty/ katalogu roboczego uruchomienia (?id=&plik=telefon.png)
  GET  /api/task/chat         historia dawnej rozmowy o zadaniu (?id=), tylko do odczytu; nowe wiadomości o zadaniu idą
                              przez POST /api/project/chat z "task"
  GET  /api/odbior            strona „Odbiór pracy” (?id=): zadanie, wersje wyniku, uruchomienie, odebrane warianty
  GET  /api/odbior/plik       plik wersji wyniku (?id=&v=&path=), z Range
  POST /api/odbior/popraw     poprawka ze znacznikami pod zadaniem i od razu uruchomienie agenta
  POST /api/odbior/akceptuj   odbiór całości albo wybranych wariantów (zadanie zrobione)
  POST /api/project/chat      wiadomość w Rozmowie w projekcie (Claude czyta, zmienia ZADANIA/DECYZJE/kampanie na prośbę,
                              uruchamia zadania przez run_task); "task": id zadania („Zapytaj o to zadanie”, kontekst
                              zadania), "execute": true (polecenie pod zadaniem i uruchomienie agenta, bez modelu),
                              "attach": {"kind": "strona", …} (uwaga do strony z zakładki Strona, bez modelu)
  GET  /api/project/chat      historia Rozmowy w projekcie (?project=)
  POST /api/asystent          wiadomość do asystenta (wszystkie projekty, może przełączyć widok: „Pokaż: #adres”)
  GET  /api/asystent          historia rozmowy z asystentem (z odpowiedzią w trakcie pisania); POST /api/asystent/nowa
                               czyści rozmowę
  GET  /api/asystent/karty     biblioteka kart asystenta (zapisane, wbudowane, przypięte, ukryte);
  POST /api/asystent/karty     {"zapisz": karta} | {"usun": id} | {"przypiete": [id]} | {"ukryj": id} | {"pokaz": id}
  POST /api/asystent/glos      nagranie (audio/webm, audio/mp4) -> wiadomość do asystenta albo tekst (?draft=1);
                               POST /api/asystent/glos/start wczytuje model mowy w tle
  GET  /api/media/drive       pliki z Google Drive projektu stronami (?project=, offset=, limit= do 300)
  GET  /api/drive             Google Drive projektu: połączony, zamontowany, logowanie w toku (?project=)
  POST /api/drive/start|finish|montuj|anuluj|odlacz   podłączenie Drive tylko do odczytu (drive.py)
  GET  /api/drive/konta       połączone konta Google (jedno logowanie na konto), logowanie w toku
  GET  /api/drive/foldery     foldery konta przypisanego do projektu (?project=, account=, odswiez=1)
  GET  /api/drive/powrot      powrót z Google przy własnym kliencie OAuth (bez sesji, chroni jednorazowy state)
  POST /api/drive/konto/start|finish|anuluj|usun|przypisz|odlacz|migracja   konta i przypisania
  POST /api/drive/wybierz    wybór folderu dla projektu
  POST /api/agent/merge       scala gałąź uruchomienia do bazy (git merge --no-ff, bez push)
  POST /api/repo/zatwierdz    zatwierdza niezatwierdzone zmiany w repozytorium projektu jako zmiany agenta
  POST /api/repo/odloz        odkłada niezatwierdzone zmiany do schowka git (z opisem); /api/repo/przywroc przywraca
  POST /api/agent/rownolegle  ile uruchomień agentów naraz (1–4), zapis w stan.json
  GET  /api/agent/diff        diff gałęzi uruchomienia względem bazy (?id=, najwyżej 200 KB)
  POST /api/agent/automat     włącza i wyłącza Automat
  POST /api/project/add       dopisuje folder do rejestru projektów (opcjonalnie zakłada pliki standardu)
  POST /api/project/remove    usuwa projekt z rejestru; pliki zostają
  POST /api/project/meta      zmienia pola karty projektu: faza, klient, próg, stan, wznowienie (KARTA.md)
  POST /api/session/logout-all  unieważnia wszystkie sesje (nowy klucz sesji w ../uruchomienia/stan.json)
  GET  /api/plik              tekst pliku .md/.txt/.csv z folderu projektu albo jego karty (?project=&path=&anchor=;
                              pobierz=1: sam plik do pobrania)
  GET  /api/pliki             folder projektu albo karty do przeglądania (?project=&root=projekt|karta&path=): pozycje bez
                              ukrytych i sekretów, z rozmiarem, datą i rodzajem podglądu (pliki.py)
  GET  /api/pliki/plik        bajty pliku do podglądu (?project=&root=&path=&branch=&pobierz=1), typ ustawia serwer,
                              Range; HTML w piaskownicy CSP bez sieci; GET /api/pliki/info: nazwa, rozmiar, data, rodzaj
  GET  /api/pliki/zip         „Pobierz folder” (?project=&root=&path=), najwyżej 128 MB
  GET  /api/informacje        pliki opisowe repozytorium dla widoku Informacje: lista albo ?plik=<id> z treścią
  GET  /api/wersje            wersje panelu (wdrożenia) z listą zmian, najnowsza pierwsza (wersje.py)
  GET  /terminy.ics           terminy etapów i publikacje jako kalendarz do subskrypcji (?k=klucz spoza komputera)

Projekty pochodzą z rejestru ../projekty.json (python3 ../standard/projekt.py dodaj <folder>)
i z decyzji zbieracza na tym komputerze (system/zbieracz.py). Gdy obu brak, panel pokazuje projekty
przykładowe z folderu przyklad/. Dzienny stan zadań zapisuje historia.py (../historia/).
Uruchamianie agentów, ustawienia (panel.env) i dostęp z innych urządzeń opisuje AGENCI.md.

Uruchomienie:  python3 server.py
Podgląd bez serwera (dane przykładowe):  python3 server.py --export podglad.html
"""
import collections
import contextlib
import datetime
import glob
import errno
import hashlib
import hmac
import html
import io
import json
import os
import posixpath
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
for _stream in ("stdout", "stderr"):            # pythonw na Windows: brak konsoli, strumienie to None
    if getattr(sys, _stream) is None:
        setattr(sys, _stream, open(os.devnull, "w", encoding="utf-8"))
    elif hasattr(getattr(sys, _stream), "reconfigure"):
        try:                                     # konsola bez polskich znaków nie może przerwać komunikatu
            getattr(sys, _stream).reconfigure(errors="replace")
        except (OSError, ValueError):
            pass


def load_env_file(path):
    """panel.env: wiersze NAZWA=wartość, # to komentarz. Zmienna środowiska wygrywa z plikiem; pusty wpis to brak wartości."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
    except OSError:
        return
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name, value = name.strip(), value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if value and re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name) and not os.environ.get(name):
            os.environ[name] = value


load_env_file(os.path.join(HERE, "panel.env"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "standard"))
sys.path.insert(0, HERE)
import projekt  # noqa: E402  (standard projektu: odczyt, kontrola zgodności, zapis stanu zadań)
import historia  # noqa: E402  (dzienny stan zadań projektów, PULPIT.md sekcja 3)
import agents  # noqa: E402  (uruchamianie Claude Code i Codex, kontrakt w AGENCI.md)
import kopie_robocze  # noqa: E402  (sprzątanie kopii roboczych wt-* zleceń rozwoju, ROZWOJ.md)
import koszty  # noqa: E402  (koszty Hetznera z API Hetzner Cloud)
import publikacja  # noqa: E402  (publikacja postów: Facebook, LinkedIn)
import wyniki  # noqa: E402  (wyniki marketingu: klienci, posty, reklamy; wyniki.py)
import meta_analiza  # noqa: E402  (analiza Meta i leadów: raporty z Maca albo z serwera, poza /api/data)
import meta_odczyt  # noqa: E402  (analiza Meta wariant B: odczyt Graph API tylko GET, 8:00/14:00/20:00)
import konta  # noqa: E402  (logowanie Meta, Google Ads, LinkedIn przez OAuth; konta.py)
import film  # noqa: E402  (nagrywanie filmów ze scenariusza)
import scenariusz  # noqa: E402  (scenariusz nagrania filmu właściciela: scenariusz.md w folderze posta)
import strategia  # noqa: E402  (Marketing → Strategia: cel, grupa, przekaz, rytm, kierunek, wygląd, wyniki)
import wersje  # noqa: E402  (wersje panelu: numer i zmiany wdrożeń z historii git)
import kontrola  # noqa: E402  (okno publikacji: twarda kontrola grafiki, kontrola.md, recenzje właściciela)
import pola  # noqa: E402  (pola formularza zadań właściciela: propozycja modelu, przejście)
import zasoby  # noqa: E402  (pamięć, dysk i rozmiary folderów serwera)
import drive  # noqa: E402  (Google Drive projektu tylko do odczytu, rclone)
import glos  # noqa: E402  (rozpoznawanie mowy dla asystenta, pracownik glos_stt.py)
import udostepnij  # noqa: E402  (ręczne udostępnienie posta przez rozszerzenie Chrome: IG, FB, LinkedIn, TikTok)
import grafiki  # noqa: E402  (grafiki do postów przez Codex: warianty w folderze posta)
import miniatury  # noqa: E402  (zmniejszone podglądy grafik: okno publikacji, oś czasu, warianty)
import wyslane  # noqa: E402  (wysłana wersja posta: wyslane.json, archiwum wariantów)
import kopie  # noqa: E402  (kopia projektu a GitHub: stan, wysłanie, klon, kosz)
import stan_projektu  # noqa: E402  (projekty wstrzymane i wyłączone: pomijanie i odmowa startu)
import pliki  # noqa: E402  (podgląd plików: bezpieczne ścieżki, typy, lista folderu; GET /api/pliki*)
from marketing import api as marketing_api  # noqa: E402  (Marketing: silnik; rejestr, kurs, kontrola, marketing/UMOWA.md)
SHARES = udostepnij.Shares()
COSTS = koszty.Costs()
HOST = os.environ.get("PANEL_HOST", "").strip() or "127.0.0.1"
PORT = int(os.environ.get("PANEL_PORT", "").strip() or "4801")
# Dodatkowe nazwy hosta, pod którymi panel może być otwierany (np. adres Tailscale).
EXTRA_HOSTS = [h.strip() for h in os.environ.get("PANEL_ALLOWED_HOSTS", "").split(",") if h.strip()]
# Hasło panelu dla połączeń spoza tego komputera. Bez hasła takie połączenia są odrzucane.
TOKEN = os.environ.get("PANEL_TOKEN", "").strip()
# Klucz zapisu dla żądań z tego komputera bez sesji (nagłówek X-Panel-Klucz). Plik czytelny tylko dla użytkownika
# panelu i root; agent (PANEL_AGENT_USER) nie może go przeczytać.
LOCAL_KEY_FILE = os.path.expanduser(os.environ.get("PANEL_LOKALNY_KLUCZ_PLIK", "").strip())
LOCAL_KEY_HEADER = "X-Panel-Klucz"
DAY_MINUTES_DEFAULT = 120
# Inne położenie rejestru projektów (testy, osobny zestaw projektów). Domyślnie ../projekty.json.
if os.environ.get("PANEL_REGISTRY", "").strip():
    projekt.REGISTRY = os.path.abspath(os.path.expanduser(os.environ["PANEL_REGISTRY"].strip()))

PAGE = os.path.join(HERE, "panel.html")
SAMPLES = os.path.join(HERE, "przyklad")
SAMPLE_CAL = os.path.join(HERE, "kalendarz-przyklad.json")
SAMPLE_AGENTS = os.path.join(HERE, "agenci-przyklad.json")
SAMPLE_NOTE = os.path.join(SAMPLES, "raport.md")
SAMPLE_HISTORY = os.path.join(HERE, "historia-przyklad.json")
NOTES = os.path.join(os.path.dirname(HERE), "raporty")
APP = os.path.join(HERE, "build", "PanelKalendarz.app")
CACHE = os.path.join(HERE, "build", "kalendarz.json")
DAYS_BACK, DAYS_AHEAD = 7, 45
CAL_TTL = 60  # sekundy między odczytami kalendarza

REL = re.compile(r"^([+-]\d+)(T\d\d:\d\d)?$")


def resolve_date(value, today=None):
    """'+3' -> '2026-11-12', '+0T09:30' -> '2026-11-09T09:30'. Daty bezwzględne bez zmian."""
    m = REL.match(value) if isinstance(value, str) else None
    if not m:
        return value
    day = (today or datetime.date.today()) + datetime.timedelta(days=int(m.group(1)))
    return day.isoformat() + (m.group(2) or "")


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def sample_folders():
    return sorted(p for p in glob.glob(os.path.join(SAMPLES, "*")) if os.path.isdir(p))


def project_folders():
    """Foldery projektów: rejestr i zbieracz [(folder, źródło, decyzja)], a gdy oba puste, projekty przykładowe."""
    folders = projekt.all_folders()
    if folders:
        return "registry", folders
    return "sample", [(p, "sample", None) for p in sample_folders()]


def short_path(path):
    home = os.path.expanduser("~")
    if path.startswith(HERE + os.sep):
        return os.path.relpath(path, os.path.dirname(HERE))
    return "~" + path[len(home):] if path.startswith(home + os.sep) else path


def load_projects(resolve=True):
    """Czyta wszystkie projekty w standardzie. Zwraca (dane dla strony, {id projektu: folder}).
    Części projektu (pole karty „część projektu:”) zostają osobnymi projektami z partOf (projekt.link_parts)."""
    source, folders = project_folders()
    out = {"projects": [], "stages": [], "tasks": [], "campaigns": [], "projectsSource": source}
    index = {}
    for folder, origin, decision in folders:
        base = pid = projekt.slug(os.path.basename(folder))
        n = 2
        while pid in index:
            pid, n = "%s-%d" % (base, n), n + 1
        index[pid] = folder
        d = projekt.read_project(folder, pid, decision)
        d["project"]["origin"] = origin
        out["projects"].append(d["project"])
        for k in ("stages", "tasks", "campaigns"):
            out[k] += d[k]
    projekt.link_parts(out["projects"], index)
    if resolve:
        for item in out["stages"] + out["tasks"]:
            item["date"] = resolve_date(item["date"])
        for t in out["tasks"]:
            for u in t.get("unlocks") or []:
                if isinstance(u, dict):
                    u["date"] = resolve_date(u.get("date", ""))
        for c in out["campaigns"]:
            c["start"], c["end"] = resolve_date(c["start"]), resolve_date(c["end"])
        for p in out["projects"]:
            if p["lastDecision"]:
                p["lastDecision"]["date"] = resolve_date(p["lastDecision"]["date"])
            if p.get("nextStep"):
                p["nextStep"]["date"] = resolve_date(p["nextStep"]["date"])
            for q in p.get("questions") or []:
                q["date"] = resolve_date(q.get("date", ""))
    return out, index


_write_lock = threading.Lock()


def change_task(body):
    """{"id", "title", "state", "count"?}: zadanie odszukujemy po stronie serwera, nigdy po ścieżce od klienta.
    "count" (tylko ze stanem done): liczba dla pola licznik: zadania, dopisana do kampanii (count_task)."""
    if "count" in body and body.get("count") is not None:
        if body.get("state") != "done":
            return 400, "Nie zapisano: licznik tylko przy stanie zrobione."
        return count_task(body, state="done")
    parts = str(body.get("id", "")).split("|")
    if len(parts) != 3 or not parts[2].isdigit():
        return 400, "Nieznane zadanie."
    _, index = load_projects(resolve=False)
    folder = index.get(parts[0])
    if not folder:
        return 404, "Nie ma takiego projektu."
    try:
        with _write_lock:
            ok = projekt.set_state(folder, parts[1], int(parts[2]), str(body.get("title", "")), str(body.get("state", "")))
    except (ValueError, OSError):
        return 400, "Nie udało się zapisać zmiany."
    if ok and body.get("state") == "done":
        note_closed(parts[0], parts[1], str(body.get("title", "")))
    return (200, "") if ok else (409, "Plik zmienił się od ostatniego odczytu. Odświeżam listę.")


def cancel_task(body, cancel=True):
    """Wspólna operacja przycisku i rozmów. Start agenta jest wstrzymany do końca zapisu."""
    task_id, title = body.get("id", ""), body.get("title", "")
    reason = body.get("reason", "")
    if not isinstance(reason, str) or len(reason) > 500:
        return 400, "Powód może mieć do 500 znaków."
    reason = " ".join(reason.replace("|", "/").split())
    mgr = get_agents()
    try:
        with mgr.task_start_guard():
            task, _, folder = _find_task(task_id, title)
            if task is None:
                return folder
            if task["state"] == "done":
                return 409, "Zadanie jest już zrobione."
            if cancel and not mgr.stop_task(task):
                return 409, "Agent nadal się zatrzymuje. Spróbuj ponownie za chwilę."
            with _write_lock:
                ok = projekt.change_cancellation(folder, task["file"], task["line"], title, cancel, reason)
    except (ValueError, OSError):
        return 400, "Nie udało się zapisać zmiany."
    if ok:
        data_invalidate()
    return (200, "") if ok else CONFLICT


def skip_cancelled_dependency(body):
    """Usuń z po: tylko fragment, który nadal wskazuje na anulowanego poprzednika."""
    try:
        with _write_lock:
            task, _, folder = _find_task(body.get("id", ""), body.get("title", ""))
            if task is None:
                return folder
            fragment = body.get("fragment")
            if task["state"] in projekt.CLOSED_TASK_STATES or not any(
                    dep.get("cancelled") and dep.get("fragment") == fragment for dep in task["waitingFor"]):
                return CONFLICT
            after = [entry for entry in task["after"] if entry != fragment]
            ok = projekt.update_task(folder, task["file"], task["line"], task["title"], {"after": after},
                                     preserve_after=True)
    except (ValueError, OSError):
        return 400, "Nie udało się zapisać zmiany."
    return (200, "") if ok else CONFLICT


def finish_task(body):
    """POST /api/task/finish {id, title, values, steps?, count?}: „Zrobione” w formularzu zadania właściciela.
    values: odpowiedzi w kolejności pól `pyta:` (tak/nie jako true/false), sprawdzane według typu
    (projekt.answer_lines); steps: stan kroków [true, false, …]. Zapisuje `odpowiedź:` i kroki, potem stan [x]
    (zadania z `po:` na tym zadaniu przestają czekać); z count przez count_task, jak /api/task/state."""
    t, data, where = _find_task(body.get("id", ""), body.get("title", ""))
    if t is None:
        return where
    if t["state"] in projekt.CLOSED_TASK_STATES:
        return CONFLICT
    folder, file, line = where, t["file"], t["line"]
    try:
        lines = projekt.answer_lines(t["detail"].get("fields") or [], body.get("values"))
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    steps = body.get("steps") if isinstance(body.get("steps"), list) else []
    if any(not isinstance(x, bool) for x in steps):
        return 400, "Nie zapisano: kroki to true albo false."
    have = t["detail"].get("steps") or []
    try:
        with _write_lock:
            ok = True
            if lines:
                ok = projekt.set_detail(folder, file, line, t["title"], "odpowiedź", lines)
            for i, done in enumerate(steps[:len(have)]):
                if ok and done != have[i]["done"]:
                    ok = projekt.set_detail(folder, file, line, t["title"], projekt.STEP_KEY, {"index": i, "done": done})
            if ok and body.get("count") is None:
                ok = projekt.set_state(folder, file, line, t["title"], "done")
    except (ValueError, OSError):
        return 400, "Nie udało się zapisać zmiany."
    if not ok:
        return CONFLICT
    if body.get("count") is not None:
        return count_task(body, state="done")
    note_closed(t["project"], file, t["title"])
    return 200, ""


def task_fields(body):
    """POST /api/task/pola {id, title}: pola formularza dla zadania właściciela bez `pyta:` (pola.Fields.for_task)."""
    return get_fields().for_task(body.get("id", ""), body.get("title", ""))


COUNT_MAX = 1000000


def _find_task(task_id, title):
    """(zadanie, dane, folder) z bieżącego odczytu albo (None, None, (kod, komunikat)). Tytuł musi się zgadzać."""
    where, error = _locate(task_id)
    if error:
        return None, None, error
    data, _ = load_projects(resolve=False)
    t = next((x for x in data["tasks"] if x["id"] == str(task_id)), None)
    if not t or t["title"] != str(title or ""):
        return None, None, CONFLICT
    return t, data, where[0]


def task_counter(task):
    """Nazwa licznika zadania (pole licznik:) albo ""."""
    value = task.get("counter")
    if isinstance(value, dict):
        value = value.get("name")
    return str(value or "").strip()


def counter_campaign(task, campaigns):
    """Kampania, do której trafia wynik licznika: wskazana polem kampania: zadania, kampania, w której stoi
    publikacja, a bez tego pierwsza kampania projektu w toku. None, gdy żadna nie pasuje."""
    own = [c for c in campaigns if c["project"] == task["project"]]
    want = str(task.get("campaignFile") or "").strip().replace("\\", "/")
    if want:
        names = {want, want if want.startswith("kampanie/") else "kampanie/" + want}
        names |= {n + ".md" for n in list(names) if not n.endswith(".md")}
        return next((c for c in own if c["file"] in names or c["id"] == want), None)
    if task.get("file", "").startswith("kampanie/"):
        hit = next((c for c in own if c["file"] == task["file"]), None)
        if hit:
            return hit
    return next((c for c in own if c.get("state") == "active"), None)


def count_task(body, state=None):
    """POST /api/task/count {id, title, count} (i /api/task/state z count): wiersz
    „- RRRR-MM-DD · <licznik> <n> · <tytuł>” w sekcji „Wyniki i wnioski” kampanii projektu
    (projekt.append_campaign_count). state="done" najpierw zamyka zadanie; gdy dopisanie się nie uda, stan wraca."""
    n = body.get("count")
    if isinstance(n, bool) or not isinstance(n, int) or not 0 <= n <= COUNT_MAX:
        return 400, "Nie zapisano: licznik to liczba całkowita od 0 do %d." % COUNT_MAX
    title = str(body.get("title", ""))
    t, data, folder = _find_task(body.get("id", ""), title)
    if t is None:
        return folder
    if t["state"] == "cancelled":
        return CONFLICT
    name = task_counter(t)
    if not name:
        return 400, "Nie zapisano: zadanie nie ma pola licznik."
    camp = counter_campaign(t, data["campaigns"])
    if not camp:
        return 409, "Nie zapisano: projekt nie ma kampanii w toku (albo kampanii z pola kampania:)."
    day = datetime.date.today().isoformat()
    try:
        with _write_lock:
            if state and t["state"] != state:
                if not projekt.set_state(folder, t["file"], t["line"], title, state):
                    return CONFLICT
            try:
                ok = projekt.append_campaign_count(folder, camp["file"], name, n, title, day)
            except (ValueError, OSError):
                if state and t["state"] != state:
                    projekt.set_state(folder, t["file"], t["line"], title, t["state"])
                raise
            if ok is False and state and t["state"] != state:
                projekt.set_state(folder, t["file"], t["line"], title, t["state"])
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    if ok is False:
        return CONFLICT
    return 200, "", {"campaign": camp["id"], "counter": name, "count": n}


def _locate(task_id):
    """Identyfikator zadania -> (folder, plik, wiersz) albo (kod, komunikat)."""
    parts = str(task_id).split("|")
    if len(parts) != 3 or not parts[2].isdigit():
        return None, (400, "Nieznane zadanie.")
    _, index = load_projects(resolve=False)
    folder = index.get(parts[0])
    if not folder:
        return None, (404, "Nie ma takiego projektu.")
    return (folder, parts[1], int(parts[2])), None


CONFLICT = (409, "Plik zmienił się od ostatniego odczytu. Odświeżam listę.")


def update_task(body):
    """{"id", "title", "changes": {...}}: zmienia pola jednego wiersza."""
    where, error = _locate(body.get("id", ""))
    if error:
        return error
    try:
        with _write_lock:
            changes = body.get("changes")
            if isinstance(changes, dict) and ("date" in changes or "title" in changes):
                pin_post(str(body.get("id", "")), str(body.get("title", "")), where[0])
            ok = projekt.update_task(where[0], where[1], where[2], str(body.get("title", "")), body.get("changes"))
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    return (200, "") if ok else CONFLICT


POST_FILES = ("post.md", "scenariusz.md", "scenariusz.json", "film.mp4", "film.mov")


def pin_post(tid, title, folder):
    """Przed zmianą kiedy: albo tytułu publikacji: `materiał: posty/<folder posta>/…` pod nią (scenariusz.link), żeby
    edytor, nagranie i wgranie filmu znalazły ten sam post po zmianie. Wywołujący trzyma _write_lock. True: dopisano."""
    try:
        data, index = load_projects(resolve=False)
        pub = next((t for t in data["tasks"] if t["id"] == tid and t["title"] == title
                    and t.get("kind") == "publikacja" and t.get("row") != "reklama"), None)
        if not pub or not (scenariusz.is_film(pub) or scenariusz.post_row(pub)):
            return False
        post = find_post(pub["project"], "", tid, data, index)
        if not post:
            return False
        name = next((n for n in POST_FILES if os.path.isfile(os.path.join(post, n))), POST_FILES[0])
        return scenariusz.link(projekt, folder, pub["project"], pub, post, name)
    except (OSError, ValueError, KeyError):
        return False


DETAIL_KEYS = ("wykonawca", "cel", "gotowe gdy", "materiał", "wynik", "decyzja", "zostało", "poprawka", "następne", "krok",
               "wyświetlenia", "kliknięcia", "konta", "link", "gałąź", "pyta", "odpowiedź", "zmiany")
DETAIL_ALIASES = {"nastepne": "następne", "wyswietlenia": "wyświetlenia", "klikniecia": "kliknięcia",
                  "material": "materiał", "zostalo": "zostało", "galaz": "gałąź", "odpowiedz": "odpowiedź"}


def update_detail(body):
    """{"id", "title", "key", "value"}: jeden klucz szczegółów pod wierszem zadania (projekt.set_detail).
    "krok": value {"index": n, "done": bool}; "następne": „Tytuł | kto: … | kiedy: …”."""
    where, error = _locate(body.get("id", ""))
    if error:
        return error
    key = str(body.get("key", "")).strip().lower()
    key = DETAIL_ALIASES.get(key, key)
    if key not in DETAIL_KEYS:
        return 400, "Nie zapisano: klucz %s." % ", ".join(DETAIL_KEYS)
    try:
        with _write_lock:
            ok = projekt.set_detail(where[0], where[1], where[2], str(body.get("title", "")), key, body.get("value", ""))
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    return (200, "") if ok else CONFLICT


# ---------- draft posta albo reklamy w Meta (Facebook) z podglądu na osi publikacji ----------
def post_or_ad_folder(pid, day, code="", tid=""):
    """Folder posta albo reklamy dla podglądu na osi czasu: publikacja z id dostaje swój folder (post_folders, także gdy
    tego dnia jest kilka folderów posta), reklama i wywołanie bez id: ad_folder po dacie i kodzie."""
    folder = ad_folder(pid, day, code)
    pub = film_pub_folder(pid, tid)
    if pub is not None:
        folder = pub or None
    return folder


VARIANT_NO = re.compile(r"^wariant-(\d{1,3})\.", re.I)


def choose_variant_text(folder, name):
    """Wybrany wariant posta (grafika z wariant-N): podpis spod „### Wariant N” w post.md trafia do „## Post”, a
    wariant-N-story.png (jeśli jest) zastępuje grafika-story.png. Bez tych plików i sekcji nic się nie zmienia."""
    m = VARIANT_NO.match(name or "")
    if not m:
        return
    n = int(m.group(1))
    story = os.path.join(folder, "wariant-%d-story.png" % n)
    if os.path.isfile(story) and not os.path.islink(story):
        with open(story, "rb") as f:
            data = f.read()
        tmp = os.path.join(folder, ".grafika-story-nowa.png")
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, os.path.join(folder, "grafika-story.png"))
    path = os.path.join(folder, "post.md")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    v = re.search(r"^### Wariant %d\b[^\n]*\n([\s\S]*?)(?=^#{2,3} |\Z)" % n, text, re.M)
    body = re.search(r"^## Post[ \t]*\n([\s\S]*?)(?=^## |\Z)", text, re.M)
    if not v or not body or not v.group(1).strip():
        return
    new = text[:body.start(1)] + "\n" + v.group(1).strip() + "\n\n" + text[body.end(1):]
    if new != text:
        projekt.write_atomic(path, new)


def ad_draft(body):
    """{"project", "date", "kod"}: szkic posta na stronie Facebook projektu (Meta Business Suite → Szkice) z grafiką
    albo filmem i tekstem z folderu posta. Nic nie publikuje: właściciel przegląda i publikuje sam."""
    folder = post_or_ad_folder(str(body.get("project") or ""), str(body.get("date") or ""), str(body.get("kod") or ""),
                               str(body.get("id") or ""))
    if not folder:
        return 404, "Nie ma folderu posta na ten dzień."
    import podglad
    info = post_info(folder)
    raw = ""
    if os.path.isfile(os.path.join(folder, "post.md")):
        with open(os.path.join(folder, "post.md"), encoding="utf-8", errors="replace") as f:
            raw = f.read(20000)
    tx = podglad.parse(raw)
    text = (info.get("sections") or {}).get("Facebook") or tx["body"]
    if not text.strip():
        return 409, "Post nie ma jeszcze tekstu."
    try:
        out = get_publisher().draft(str(body.get("project") or ""), folder, text.strip())
    except publikacja.ApiError as e:
        return 400, "Nie utworzono szkicu: %s" % str(e)[:300]
    return 200, "", out


# ---------- kontrola serwera przy zadaniu (pole sprawdza:) ----------
def task_check(task, srv, folder):
    """"check" zadania: {"key", "ok", "at"} z projekt.check_task (stan serwera albo plik w folderze projektu
    lub karty) albo None, gdy zadanie nie ma pola sprawdza:."""
    if not task.get("check"):
        return None
    try:
        out = projekt.check_task(task, srv, folder or None)
    except (OSError, ValueError, TypeError) as e:
        agents.log("sprawdza: %s (%s)" % (task.get("title", ""), e))
        return None
    return dict(out, at=out.get("at") or "") if isinstance(out, dict) else None


def add_checks(tasks, index, srv):
    """"check" każdego zadania z polem sprawdza: (stan serwera z server_state, pliki w folderze projektu)."""
    for t in tasks:
        t["check"] = task_check(t, srv, index.get(t["project"], ""))


def check_stamp(at):
    """Czas kontroli „RRRR-MM-DD HH:MM” z ISO; bez czasu: teraz."""
    dt = _iso(at) if at else None
    return (dt or datetime.datetime.now()).strftime("%Y-%m-%d %H:%M")


def close_checked(body):
    """POST /api/task/close-checked {id, title}: otwarte zadanie, które kontrola serwera potwierdza (check.ok),
    dostaje stan zrobione i notatkę „zamknięte na podstawie kontroli serwera z RRRR-MM-DD HH:MM”."""
    title = str(body.get("title", ""))
    t, _, folder = _find_task(body.get("id", ""), title)
    if t is None:
        return folder
    if t["state"] == "done":
        return 409, "Zadanie jest już zrobione."
    if t["state"] == "cancelled":
        return 409, "Zadanie jest anulowane."
    check = task_check(t, server_state(), folder)
    if not check or check.get("ok") is not True:
        return 409, "Kontrola serwera nie potwierdza tego zadania."
    stamp = check_stamp(check.get("at"))
    try:
        with _write_lock:
            if not projekt.set_state(folder, t["file"], t["line"], title, "done"):
                return CONFLICT
            projekt._add_note(projekt._task_file(folder, t["file"]), t["line"], title,
                              "zamknięte na podstawie kontroli serwera z %s" % stamp)
    except (ValueError, OSError):
        return 400, "Nie udało się zapisać zmiany."
    note_closed(t["project"], t["file"], title)
    return 200, "", {"check": check, "at": stamp}


# ---------- odczyt materiałów zadania (GET /api/plik) ----------
FILE_MAX = 200 * 1024
FILE_TYPES = (".md", ".txt", ".csv")
FILE_CTYPES = {".md": "text/markdown; charset=utf-8", ".txt": "text/plain; charset=utf-8",
               ".csv": "text/csv; charset=utf-8"}
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def _inside(base, path):
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


# wynik pracy agenta do obejrzenia w zadaniu (GET /api/plik/surowy): obrazy i PDF, bez SVG i HTML (skrypty)
ASSET_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
               ".pdf": "application/pdf"}
ASSET_MAX = 15 * 1024 * 1024
# film z materiałów zadania (podgląd w szufladzie): tylko z dysku, wysyłany z obsługą Range
VIDEO_TYPES = {".mp4": "video/mp4", ".mov": "video/quicktime"}


def project_file(pid, rel, types=FILE_TYPES, max_size=FILE_MAX):
    """Ścieżka pliku materiału albo (None, komunikat). Tylko pliki o rozszerzeniach z types (domyślnie .md i .txt)
    wewnątrz folderu projektu albo folderu jego karty (KARTA.md może być dowiązaniem do szkice/); porównanie po realpath."""
    rel = str(rel or "").strip().replace("\\", "/")
    if not rel or "\x00" in rel or os.path.isabs(rel) or rel.startswith("~"):
        return None, "Nie ma takiego pliku."
    _, index = load_projects(resolve=False)
    folder = index.get(pid)
    if not folder:
        return None, "Nie ma takiego projektu."
    root = os.path.realpath(folder)
    bases = [root]
    card = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
    if card not in bases:
        bases.append(card)
    drive_root = os.path.join(card, "media", "drive")
    for base in bases:
        path = os.path.realpath(os.path.join(base, rel))
        if not any(_inside(b, path) for b in bases):
            continue
        if _inside(drive_root, path) and not get_drive().folder_allowed(pid):
            continue
        if os.path.isfile(path):
            if not path.lower().endswith(tuple(types)):
                return None, ("Panel pokazuje tylko pliki .md, .txt i .csv." if types == FILE_TYPES
                              else "Panel pokazuje tylko obrazy PNG, JPG, WEBP i pliki PDF.")
            if os.path.getsize(path) > max_size:
                return None, "Plik jest większy niż %d %s." % ((200, "KB") if max_size == FILE_MAX else (max_size >> 20, "MB"))
            return path, ""
    return None, "Nie ma takiego pliku."


def file_section(text, anchor):
    """(tytuł, tekst) sekcji: nagłówek ## z numerem („5.”) albo z tekstem; najpierw poziom ##, potem każdy inny.
    None, gdy takiej sekcji nie ma."""
    want = str(anchor).strip().lstrip("#").strip()
    num = re.match(r"^(\d+(?:\.\d+)*)\.?$", want)
    lines, fence, heads = text.split("\n"), False, []
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        m = None if fence else HEADING.match(line.rstrip("\r"))
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))

    def match(title):
        if num:
            return re.match(r"^%s(?:\.(?!\d)|\)|\s|$)" % re.escape(num.group(1)), title) is not None
        return title.lower() == want.lower() or projekt.slug(title) == projekt.slug(want)

    for level in (2, None):
        for n, (i, depth, title) in enumerate(heads):
            if (level is None or depth == level) and match(title):
                end = next((j for j, d, _ in heads[n + 1:] if d <= depth), len(lines))
                return title, "\n".join(lines[i:end]).strip()
    return None


def read_project_asset(query):
    """GET /api/plik/surowy: (kod, bajty | komunikat, typ). Obraz albo PDF z folderu projektu (karty), a gdy go tam
    nie ma i podano branch=agent/…, z nie scalonej gałęzi agenta."""
    q = parse_qs(query)
    pid, rel, branch = ((q.get(k) or [""])[0] for k in ("project", "path", "branch"))
    ctype = ASSET_TYPES.get(os.path.splitext(str(rel).lower())[1])
    if not ctype:
        return 404, "Panel pokazuje tylko obrazy PNG, JPG, WEBP i pliki PDF.", ""
    path, error = project_file(pid, rel, ASSET_TYPES, ASSET_MAX)
    if path:
        try:
            with open(path, "rb") as f:
                return 200, f.read(), ctype
        except OSError:
            return 404, "Nie udało się odczytać pliku.", ""
    if branch and error == "Nie ma takiego pliku.":
        data, error = get_agents().branch_blob(pid, branch, rel, tuple(ASSET_TYPES), ASSET_MAX)
        if data is not None:
            return 200, data, ctype
    return 404, error, ""


# ---------- podgląd plików (GET /api/pliki*, pliki.py; AGENCI.md „Podgląd plików”) ----------
def file_roots(pid):
    """[(id, etykieta, realpath)] folderów projektu do przeglądania: folder projektu i folder karty (gdy inny)."""
    _, index = load_projects(resolve=False)
    folder = index.get(str(pid or ""))
    if not folder or not os.path.isdir(folder):
        return []
    root = os.path.realpath(folder)
    out = [("projekt", "Folder projektu", root)]
    card = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
    if card != root and os.path.isdir(card):
        out.append(("karta", "Folder karty", card))
    return out


def _file_deny(pid, roots):
    """Odrzuca pliki Drive projektu bez wybranego folderu (jak project_file)."""
    drive_roots = [os.path.join(r[2], "media", "drive") for r in roots]

    def deny(path):
        return any(pliki.inside(d, path) for d in drive_roots) and not get_drive().folder_allowed(pid)
    return deny


def _file_pick(q):
    """(pid, korzenie, indeks wybranego, ścieżka) z parametrów project, root, path."""
    pid, root, rel = ((q.get(k) or [""])[0] for k in ("project", "root", "path"))
    roots = file_roots(pid)
    idx = next((i for i, r in enumerate(roots) if r[0] == root), 0 if not root else -1)
    return pid, roots, idx, rel


def files_list(query):
    """GET /api/pliki: (kod, odpowiedź)."""
    pid, roots, idx, rel = _file_pick(parse_qs(query))
    if not roots:
        return 404, {"ok": False, "error": "Nie ma takiego projektu."}
    if idx < 0:
        return 404, {"ok": False, "error": "Nie ma takiego folderu."}
    code, out = pliki.listing([r[2] for r in roots], idx, rel, _file_deny(pid, roots))
    if code == 200:
        out.update(project=pid, root=roots[idx][0], roots=[{"id": r[0], "label": r[1]} for r in roots])
    return code, out


def files_find(query):
    """(pełna ścieżka | None, względna, komunikat) pliku z /api/pliki/plik i /api/pliki/info. Bez root= szuka w folderze
    projektu, potem w folderze karty (jak materiał:)."""
    pid, roots, idx, rel = _file_pick(parse_qs(query))
    if not roots:
        return None, "", "Nie ma takiego projektu."
    if idx < 0:
        return None, "", "Nie ma takiego pliku."
    bases = [r[2] for r in roots]
    order = [bases[idx]] + [b for i, b in enumerate(bases) if i != idx]
    if (parse_qs(query).get("root") or [""])[0]:
        order = [bases[idx]]
    path = pliki.resolve(order, rel, deny=_file_deny(pid, roots), allowed=bases)
    if path:
        return path, pliki.clean_rel(rel), ""
    return None, "", "Nie ma takiego pliku."


# ---------- widok Informacje: stała lista plików opisowych repozytorium, tylko odczyt ----------
INFO_FILES = (
    ("standard", "standard/STANDARD.md", "Standard plików projektu", "Pliki projektu, zapis zadań, kampanie, pytania"),
    ("ksiega", "ksiega/KSIEGA.md", "Księga systemu", "Założenia i decyzje całego systemu"),
    ("pm", "standard/PM.md", "Rola PM", "Jak powstaje raport PM"),
    ("agenci", "dashboard/AGENCI.md", "Zasady agentów", "Uruchamianie agentów, zgody, kopie projektów"),
    ("panel", "dashboard/README.md", "Panel: opis", "Widoki, adresy i działania panelu"),
    ("wyglad", "dashboard/WYGLAD.md", "Wzór wyglądu panelu", "Odstępy, tekst, karty, wiersze listy"),
    ("rozwoj", "ROZWOJ.md", "Rozwój panelu na serwerze", "Kopia robocza, panel testowy, wdrażanie"),
    ("instalacja", "INSTALACJA.md", "Instalacja i logowanie narzędzi", "Serwer, Claude, Codex, kalendarz, Google Drive"),
)
INFO_MAX = 400_000


def info_files(query):
    """GET /api/informacje: (kod, odpowiedź). Bez parametru lista istniejących plików z INFO_FILES; ?plik=<id> treść."""
    root = os.path.dirname(HERE)
    fid = (parse_qs(query).get("plik") or [""])[0]
    if not fid:
        files = [{"id": i, "path": rel, "title": t, "desc": d} for i, rel, t, d in INFO_FILES
                 if os.path.isfile(os.path.join(root, rel))]
        return 200, {"ok": True, "files": files}
    hit = next((x for x in INFO_FILES if x[0] == fid), None)
    if not hit:
        return 404, {"ok": False, "error": "Nie ma takiego pliku."}
    try:
        with open(os.path.join(root, hit[1]), encoding="utf-8", errors="replace") as f:
            text = f.read(INFO_MAX + 1)
    except OSError:
        return 404, {"ok": False, "error": "Nie udało się odczytać pliku."}
    if len(text) > INFO_MAX:
        text = text[:INFO_MAX] + "\n\n(Dalsza część pliku jest pominięta.)"
    return 200, {"ok": True, "id": fid, "path": hit[1], "title": hit[2], "text": text}


# ---------- materiał jako adres pliku na GitHubie: materiał: https://github.com/<repo>/blob/<gałąź>/<ścieżka> ----------
GITHUB_FILE = re.compile(r"^https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/(?:blob|raw)/([^/?#\s]+)/([^?#\s]+)$",
                         re.I)
GITHUB_REF = re.compile(r"^[A-Za-z0-9_.-]+$")


def github_file_url(rel):
    """Adres pliku na GitHubie → (repozytorium, gałąź, ścieżka, link) albo None. Link składany od nowa ze składników."""
    m = GITHUB_FILE.match(str(rel or "").strip())
    if not m:
        return None
    repo, ref, path = m.group(1), unquote(m.group(2)), unquote(m.group(3)).strip("/")
    repo = repo[:-4] if repo.lower().endswith(".git") else repo
    if (not path or "\x00" in path or posixpath.normpath(path) != path or path.split("/")[0] == ".."
            or not GITHUB_REF.match(ref) or ".." in ref):
        return None
    return repo, ref, path, "https://github.com/%s/blob/%s/%s" % (repo, ref, quote(path, safe="/"))


def github_copy(pid, repo):
    """Katalog główny kopii repozytorium repo (origin) w folderze projektu albo ''."""
    _, index = load_projects(resolve=False)
    folder = index.get(pid)
    if not folder:
        return ""
    code, out, _ = agents.git_run(folder, ["rev-parse", "--show-toplevel"], timeout=15)
    top = os.path.realpath(out.strip()) if code == 0 and out.strip() else ""
    if not top or top == os.path.realpath(os.path.dirname(HERE)):
        return ""
    code, origin, _ = agents.git_run(top, ["remote", "get-url", "origin"], timeout=15)
    return top if code == 0 and kopie.origin_matches(origin.strip(), repo) else ""


def read_github_file(pid, rel):
    """Treść pliku z adresu GitHuba z kopii repozytorium w folderze projektu (gałąź z adresu: plik na dysku, gdy to
    wybrana gałąź, inaczej git show) → (tekst, None) albo (None, odpowiedź 404 z polem "github": link do pliku)."""
    repo, ref, path, link = github_file_url(rel)

    def fail(msg, **extra):
        return None, dict({"ok": False, "error": msg, "github": link}, **extra)

    if not path.lower().endswith(FILE_TYPES):
        return fail("Panel pokazuje tylko pliki .md, .txt i .csv. Ten plik otworzysz na GitHubie.")
    top = github_copy(pid, repo)
    if not top:
        return fail("Panel nie ma kopii repozytorium %s. Plik otworzysz na GitHubie." % repo)
    code, cur, _ = agents.git_run(top, ["symbolic-ref", "--short", "-q", "HEAD"], timeout=15)
    full = os.path.realpath(os.path.join(top, path))
    if code == 0 and cur.strip() == ref and _inside(os.path.realpath(top), full) and os.path.isfile(full):
        if os.path.getsize(full) > FILE_MAX:
            return fail("Plik jest większy niż 200 KB.")
        return projekt.read(full), None
    refs = ["refs/heads/" + ref, "refs/remotes/origin/" + ref, "refs/tags/" + ref]
    if re.match(r"^[0-9a-f]{7,40}$", ref):
        refs.append(ref)
    found = next((r for r in refs if agents.git_run(top, ["rev-parse", "--verify", "-q", r + "^{commit}"], timeout=15)[0] == 0), "")
    if not found:
        return fail("Kopia repozytorium %s w panelu nie ma gałęzi %s. Plik otworzysz na GitHubie." % (repo, ref))
    spec = found + ":" + path
    code, kind, _ = agents.git_run(top, ["cat-file", "-t", spec], timeout=15)
    if code != 0 or kind.strip() != "blob":
        return fail("Pliku %s nie ma w repozytorium %s na gałęzi %s." % (path, repo, ref), missing=True)
    code, size, _ = agents.git_run(top, ["cat-file", "-s", spec], timeout=15)
    if code != 0 or not size.strip().isdigit() or int(size.strip()) > FILE_MAX:
        return fail("Plik jest większy niż 200 KB.")
    code, text, _ = agents.git_run(top, ["show", "--no-textconv", spec], timeout=30)
    if code != 0:
        return fail("Nie udało się odczytać pliku z repozytorium %s." % repo)
    return text, None


def read_project_file(query):
    """GET /api/plik: (kod, odpowiedź)."""
    q = parse_qs(query)
    pid, rel, anchor, branch = ((q.get(k) or [""])[0] for k in ("project", "path", "anchor", "branch"))
    path, error = project_file(pid, rel)
    if not path and github_file_url(rel):
        # materiał podany adresem pliku na GitHubie; kotwica wiersza (#L10) nie jest sekcją
        text, fail = read_github_file(pid, rel)
        if text is None:
            return 404, fail
        path = github_file_url(rel)[2]
        anchor = "" if re.match(r"^L\d+(-L\d+)?$", anchor.strip()) else anchor
    elif path:
        text = projekt.read(path)
    elif branch and error == "Nie ma takiego pliku.":
        # plik dopisany na gałęzi agenta, jeszcze nie scalony: treść z gałęzi (git show)
        text, error = get_agents().branch_file(pid, branch, rel)
        if text is None:
            return 404, {"ok": False, "error": error}
    else:
        return 404, {"ok": False, "error": error}
    if text is None:
        return 404, {"ok": False, "error": "Nie udało się odczytać pliku."}
    h1 = next((m.group(2) for m in map(HEADING.match, text.split("\n")) if m and len(m.group(1)) == 1), "")
    title = h1 or os.path.basename(path or rel)
    if anchor.strip():
        found = file_section(text, anchor)
        if not found:
            return 404, {"ok": False, "error": "Nie ma takiej sekcji w pliku."}
        title, text = found
    return 200, {"ok": True, "path": rel.strip().replace("\\", "/"), "title": title, "text": text}


def add_task(body):
    """{"project", "title", "stage"?, "campaign"?}: nowe zadanie w etapie, w kampanii albo w „Do rozplanowania”."""
    data, index = load_projects(resolve=False)
    pid = str(body.get("project", ""))
    folder = index.get(pid)
    if not folder:
        return 404, "Nie ma takiego projektu."
    file_rel, line = "ZADANIA.md", None
    if body.get("campaign"):
        camp = next((c for c in data["campaigns"] if c["id"] == body["campaign"] and c["project"] == pid), None)
        if not camp:
            return 404, "Nie ma takiej kampanii."
        file_rel = camp["file"]
    elif body.get("stage"):
        stage = next((x for x in data["stages"] if x["id"] == body["stage"] and x["project"] == pid), None)
        if not stage:
            return 404, "Nie ma takiego etapu."
        line = stage["line"]
    try:
        with _write_lock:
            projekt.add_task(folder, body.get("title", ""), file_rel, line)
    except ValueError:
        return 400, "Podaj tytuł zadania."
    except OSError:
        return 400, "Projekt nie ma pliku ZADANIA.md. Załóż go: python3 standard/projekt.py nowy <folder>"
    return 200, ""


def update_stage(body):
    """{"id", "title", "date"}: nowy termin etapu."""
    data, index = load_projects(resolve=False)
    stage = next((x for x in data["stages"] if x["id"] == body.get("id")), None)
    if not stage:
        return 404, "Nie ma takiego etapu."
    try:
        with _write_lock:
            ok = projekt.set_stage_date(index[stage["project"]], stage["line"], str(body.get("title", "")),
                                        body.get("date", ""))
    except ValueError:
        return 400, "Podaj termin jako datę."
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    return (200, "") if ok else CONFLICT


def strategy_get(query):
    """GET /api/strategia?project=<id>: strategia marketingu projektu (strategia.read). (kod, odpowiedź)."""
    pid = (parse_qs(query).get("project") or [""])[0]
    data, index = load_projects()
    if pid not in index:
        return 404, {"ok": False, "error": "Nie ma tego projektu."}
    w = get_wyniki()
    _, raw_index = load_projects(resolve=False)

    def organic(t, day):
        try:
            return w.organic_record(t, day, raw_index).get("kanaly") or {}
        except Exception:  # noqa: BLE001  (odczyt wyników nie blokuje strategii)
            return {}
    try:
        ads = w.ads(pid)
    except Exception:  # noqa: BLE001
        ads = {}
    info = strategia.read(pid, index[pid], data, datetime.date.today(), ads, organic)
    return 200, dict(info, ok=True)


def strategy_save(body):
    """POST /api/strategia {project, part, file?, wersja, fields?|text?}: edycja części strategii w pliku projektu."""
    pid = str(body.get("project") or "")
    data, index = load_projects(resolve=False)
    if pid not in index:
        return 404, "Nie ma tego projektu."
    if data.get("projectsSource") != "registry":
        return 409, "Projekty przykładowe"
    try:
        with _write_lock:
            code, err, extra = strategia.save(index[pid], body, projekt.write_atomic)
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    return (code, err, extra) if code == 200 else (code, err)


def strategy_chat(body):
    """POST /api/strategia/rozmowa {project, message}: Rozmowa w projekcie z kontekstem strategii przed wiadomością."""
    pid = str(body.get("project") or "")
    code, info = strategy_get("project=" + quote(pid))
    if code != 200:
        return code, info.get("error", "Nie ma tego projektu.")
    data, _ = load_projects(resolve=False)
    name = next((p.get("name") for p in data["projects"] if p["id"] == pid), pid)
    return get_agents().project_chat_send(pid, body.get("message", ""), spoken=body.get("spoken") is True,
                                          context=strategia.chat_context(info, name))


def update_campaign(body):
    """{"id", "name", "changes": {"result", "state"}}."""
    data, index = load_projects(resolve=False)
    camp = next((c for c in data["campaigns"] if c["id"] == body.get("id")), None)
    if not camp:
        return 404, "Nie ma takiej kampanii."
    try:
        with _write_lock:
            ok = projekt.set_campaign(index[camp["project"]], camp["file"], str(body.get("name", "")),
                                      body.get("changes"))
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    return (200, "") if ok else CONFLICT


def add_project(body):
    """{"path", "name"?, "files": bool}: dopisuje istniejący folder do rejestru; files zakłada brakujące pliki standardu."""
    raw, name, files = body.get("path"), body.get("name"), body.get("files", False)
    if not isinstance(raw, str) or not raw.strip():
        return 400, "Podaj ścieżkę folderu."
    if not isinstance(files, bool):
        return 400, "Podaj files: true albo false."
    if name is not None and not isinstance(name, str):
        return 400, "Nazwa musi być tekstem."
    raw = raw.strip()
    if not (raw.startswith("~") or os.path.isabs(raw)):
        return 400, "Podaj pełną ścieżkę folderu albo ścieżkę od ~."
    folder = os.path.abspath(os.path.expanduser(raw))
    if not os.path.isdir(folder):
        return 404, "Nie ma takiego folderu."
    real = os.path.realpath(folder)
    samples = os.path.realpath(SAMPLES)
    if real == samples or real.startswith(samples + os.sep):
        return 400, "Projekty przykładowe służą tylko do podglądu."
    if real in (os.path.realpath(os.path.expanduser("~")), os.path.dirname(real)):
        return 400, "Wskaż folder projektu, nie folder domowy ani cały dysk."
    try:
        with _write_lock, contextlib.redirect_stdout(io.StringIO()):
            if folder in projekt.registry():
                return 409, "Ten folder jest już w panelu."
            if files:
                projekt.cmd_nowy(folder, (name or "").strip() or None, register=True)
            elif projekt.cmd_dodaj(folder) != 0:
                return 404, "Nie ma takiego folderu."
    except (OSError, ValueError):
        return 400, "Nie udało się dodać projektu."
    return 200, ""


def remove_project(body):
    """{"id"}: usuwa projekt z rejestru. Pliki projektu zostają."""
    data, index = load_projects(resolve=False)
    pid = body.get("id")
    if data["projectsSource"] != "registry" or not isinstance(pid, str) or pid not in index:
        return 404, "Nie ma takiego projektu."
    if os.path.abspath(index[pid]) not in projekt.registry():
        return 409, "Projekt pochodzi z decyzji zbieracza. Zmień jego stan w zbieraczu (kwalifikuj)."
    if get_agents().has_live(pid):
        return 409, "Projekt ma uruchomienie w toku. Najpierw je zatrzymaj."
    try:
        with _write_lock, contextlib.redirect_stdout(io.StringIO()):
            projekt.cmd_usun(index[pid])
    except OSError:
        return 400, "Nie udało się zapisać zmiany."
    return 200, ""


META_STATES = {"aktywny": "active", "wstrzymany": "paused", "wyłączony": "off", "wylaczony": "off"}


def update_meta(body):
    """{"id", "phase"?, "client"?, "threshold"?, "stan"?, "wznowienie"?}: pola pod tytułem KARTA.md projektu z rejestru
    albo ze zbieracza. stan: aktywny | wstrzymany | wyłączony; wznowienie: RRRR-MM-DD później niż dziś albo ""
    (bezterminowo); stan bez wznowienia i stan aktywny usuwają wiersz „- wznowienie:” (projekt.set_card_fields)."""
    data, index = load_projects(resolve=False)
    pid = body.get("id")
    if data["projectsSource"] != "registry" or not isinstance(pid, str) or pid not in index:
        return 404, "Nie ma takiego projektu."
    changes = {k: body[k] for k in ("phase", "client", "threshold") if k in body}
    if "stan" in body:
        state = body["stan"].strip().lower() if isinstance(body["stan"], str) else ""
        if state not in META_STATES:
            return 400, "Nie zapisano: stan: aktywny, wstrzymany albo wyłączony."
        changes["state"] = META_STATES[state]
    if "wznowienie" in body:
        if body["wznowienie"] is not None and not isinstance(body["wznowienie"], str):
            return 400, "Nie zapisano: wznowienie: data RRRR-MM-DD albo pusta (bezterminowo)."
        changes["resumeOn"] = body["wznowienie"] or ""
    if not changes:
        return 400, "Nie zapisano: brak zmian."
    try:
        with _write_lock:
            projekt.set_card_fields(index[pid], changes)
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Projekt nie ma pliku KARTA.md. Załóż go: python3 standard/projekt.py nowy <folder>"
    return 200, ""


def _words(text):
    return " ".join(str(text or "").split())


APPLY_TITLE = "Zastosuj odpowiedź na pytanie %d"
APPLY_REF = "KARTA.md#Pytania do właściciela"


def apply_answer_task(folder, pid, n, today):
    """Zadanie agenta „Zastosuj odpowiedź na pytanie N” w „Do rozplanowania” (kto: claude, kiedy: dziś,
    materiał: sekcja pytań karty); gdy otwarte zadanie o tym tytule już jest, nowego nie zakłada.
    Wywołujący trzyma _write_lock. Zwraca tytuł zadania."""
    title = APPLY_TITLE % n

    def rows():
        return [t for t in projekt.read_project(folder, pid)["tasks"]
                if t["file"] == "ZADANIA.md" and t["title"] == title]

    if any(t["state"] not in projekt.CLOSED_TASK_STATES for t in rows()):
        return title
    projekt.add_task(folder, title)
    t = rows()[-1]
    projekt.update_task(folder, t["file"], t["line"], title, {"executor": "claude", "date": today})
    projekt.set_detail(folder, t["file"], t["line"], title, "cel",
                       "zmiany w ZADANIA.md według odpowiedzi właściciela na pytanie %d w KARTA.md" % n)
    projekt.set_detail(folder, t["file"], t["line"], title, "materiał", APPLY_REF)
    return title


def answer_question(body):
    """{"id", "n", "answer"} albo {"id", "n", "accept": true}: odpowiedź na pytanie z sekcji „Pytania do właściciela”
    w KARTA.md. Przyjęcie propozycji (accept, albo pierwsza odpowiedź równa propozycji) zapisuje odpowiedź = propozycja
    i wykonuje skutki pytania (skutek:) na ZADANIA.md (projekt.apply_effects). Inna odpowiedź na pytanie ze skutkami
    zakłada zadanie agenta „Zastosuj odpowiedź na pytanie N”. Odpowiedź: "applied", "failed", "task"."""
    data, index = load_projects(resolve=False)
    pid = body.get("id")
    if data["projectsSource"] != "registry" or not isinstance(pid, str) or pid not in index:
        return 404, "Nie ma takiego projektu."
    folder = index[pid]
    project = next(p for p in data["projects"] if p["id"] == pid)
    n = body.get("n")
    qs = project.get("questions") or []
    q = qs[n - 1] if isinstance(n, int) and not isinstance(n, bool) and 1 <= n <= len(qs) else None
    accept = body.get("accept") is True
    if "accept" in body and not isinstance(body.get("accept"), bool):
        return 400, "Nie zapisano: accept to true albo false."
    if accept:
        if not q:
            return 400, "Nie zapisano: nie ma takiego pytania."
        if not _words(q.get("proposal")):
            return 400, "Nie zapisano: pytanie nie ma propozycji."
        if _words(q.get("answer")):
            return 409, "Pytanie ma już odpowiedź."
        answer = _words(q["proposal"])
    else:
        answer = body.get("answer", "")
    effects = [e for e in (q or {}).get("effects") or [] if str(e).strip()]
    words, before = _words(answer) if isinstance(answer, str) else "", _words((q or {}).get("answer"))
    applied, failed, task = [], [], ""
    today = datetime.date.today().isoformat()
    try:
        with _write_lock:
            projekt.set_answer(folder, n, answer)
            if q and effects and words and words != before:
                if accept or (not before and words == _words(q.get("proposal"))):
                    try:
                        applied, failed = projekt.apply_effects(folder, effects, n, today)
                    except (ValueError, OSError) as e:
                        failed = ["%s (%s)" % (e, "skutki pytania %d" % n)]
                else:
                    try:
                        task = apply_answer_task(folder, pid, n, today)
                    except (ValueError, OSError, StopIteration, IndexError) as e:
                        failed = ["nie powstało zadanie „%s” (%s)" % (APPLY_TITLE % n, e or "brak ZADANIA.md")]
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Projekt nie ma pliku KARTA.md."
    if not (accept or effects):
        return 200, ""
    return 200, "", {"applied": list(applied), "failed": list(failed), "task": task}


# ---------- agenci (agents.py) ----------
_agents = None
_agents_lock = threading.Lock()


_publisher = None
_recorder = None


def project_stopped(pid, data=None):
    """Projekt wstrzymany albo wyłączony (kontrakt stanu projektów): komunikat odmowy 409 („Projekt wstrzymany do
    15.01”, „Projekt wstrzymany”, „Projekt wyłączony”) albo ''. Przyciski, które zakładają zadanie agenta albo coś
    generują, sprawdzają to przed zapisem wiersza zadania."""
    if data is None:
        data, _ = load_projects(resolve=False)
    return stan_projektu.project_reason(data.get("projects"), str(pid or ""), projekt.QUIET_STATES)


def quiet_projects(data):
    """{id} projektów z projekt.QUIET_STATES i ich części: bez działań automatycznych (nagrania, kolejki)."""
    return stan_projektu.quiet_ids(data.get("projects"), projekt.QUIET_STATES)


def film_blocked(folder):
    """Hak Recorder.blocked: film z kolejki nagrywarki nie rusza, gdy jego projekt jest wstrzymany albo wyłączony."""
    data, index = load_projects(resolve=False)
    real = os.path.realpath(folder)
    for pid, card in index.items():
        base = os.path.join(os.path.dirname(os.path.realpath(os.path.join(card, "KARTA.md"))), "posty")
        if real.startswith(base + os.sep):
            return project_stopped(pid, data)
    return ""


def get_recorder():
    """Nagrywanie filmów (film.py); jedno na proces."""
    global _recorder
    with _agents_lock:
        if _recorder is None:
            _recorder = film.Recorder(notify=lambda text: get_agents()._send_ntfy(text, "#marketing"))
            _recorder.blocked = film_blocked
        return _recorder


def record_film(body):
    """POST /api/film/nagraj {project, date}: nagranie filmu posta w tle (widok Teraz widzi je od razu)."""
    stop = project_stopped(body.get("project"))
    if stop:
        return 409, stop, {}
    res = get_recorder().start(find_post(str(body.get("project") or ""), str(body.get("date") or ""),
                                         str(body.get("id") or "")), str(body.get("title") or ""))
    with _films_lock:
        _films_cache["at"] = 0.0
    return res


def film_account(body):
    """POST /api/film/konto {email, haslo}: konto demo do nagrań (plik 0600, hasło nie wraca do panelu)."""
    email, password = str(body.get("email") or "").strip(), str(body.get("haslo") or "")
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) or not 6 <= len(password) <= 200:
        return 400, "Podaj e-mail i hasło konta demo (co najmniej 6 znaków)."
    film.save_account(email, password)
    return 200, ""


def fix_post(body):
    """POST /api/post/popraw {project, date, uwaga}: zadanie dla agenta „Popraw post na …” z uwagą właściciela."""
    pid, day, note = str(body.get("project") or ""), str(body.get("date") or ""), str(body.get("uwaga") or "").strip()
    folder = find_post(pid, day, str(body.get("id") or ""))
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    if not 3 <= len(note) <= 1000:
        return 400, "Napisz, co poprawić (do 1000 znaków)."
    stop = project_stopped(pid)
    if stop:
        return 409, stop
    try:                                        # miejsce w filmie z edytora: sekunda i napis sceny
        at = float(body.get("czas")) if body.get("czas") not in (None, "") else None
    except (TypeError, ValueError):
        at = None
    scene = projekt._clean(str(body.get("napis") or ""), 120)
    if at is not None and 0 <= at < 3600:
        note = "[film %d:%02d%s] %s" % (int(at) // 60, int(at) % 60, (", scena „%s”" % scene) if scene else "", note)
    _, index = load_projects(resolve=False)
    proj = index.get(pid)
    rel = "posty/" + os.path.basename(folder)
    title = projekt._clean("Popraw post na %s: %s" % (day, note), 120)
    detail = {"cel": "post %s poprawiony według uwagi właściciela" % rel,
              "gotowe gdy": "w %s/post.md (i scenariusz.json przy filmie) uwzględniona uwaga z wiersza poprawka:" % rel,
              "poprawka": note, "materiał": [rel + "/post.md"] + film_refs(folder)}
    try:
        with _write_lock:
            get_agents()._add_task(proj, pid, title, {"executor": "claude", "machine": "cloud",
                                                      "date": datetime.date.today().isoformat()}, detail)
    except (ValueError, OSError, StopIteration) as e:
        return 409, "Nie dodano zadania: %s" % e
    started = False
    try:                                        # agent od razu, bez czekania na Automat (gdy nie może, zrobi to Automat)
        data, _ = load_projects()
        t = next((x for x in data["tasks"] if x["project"] == pid and x["title"] == title and x["state"] not in projekt.CLOSED_TASK_STATES), None)
        if t:
            started = get_agents().run_task(t["id"], t["title"])[0] == 200
    except Exception:  # noqa: BLE001
        pass
    return 200, "", {"title": title, "started": started}


# ---------- scenariusz nagrania (scenariusz.py; STANDARD.md „Scenariusz nagrania”) ----------
def _script_ctx(body):
    """(dane, folder projektu, projekt, publikacja, dzień) albo (kod, komunikat). Publikacja: id z body, inaczej
    pierwsza z filmem tego dnia, inaczej pierwsza tego dnia."""
    pid, day, tid = str(body.get("project") or ""), str(body.get("date") or ""), str(body.get("id") or "")
    if not POST_DAY.match(day):
        return 400, "Podaj dzień publikacji (RRRR-MM-DD)."
    data, index = load_projects()
    proj = next((p for p in data["projects"] if p["id"] == pid), None)
    if not proj or pid not in index:
        return 404, "Nie ma takiego projektu."
    own = [t for t in data["tasks"] if t["project"] == pid and t.get("kind") == "publikacja"]
    pubs = [t for t in own if str(t.get("date") or "")[:10] == day]
    # id wskazuje publikację także po zmianie kiedy: (okno otwarte przed przeplanowaniem): dzień z publikacji
    pub = next((t for t in own if tid and t["id"] == tid), None) or next((t for t in pubs if scenariusz.is_film(t)), None) \
        or (pubs[0] if pubs else None)
    if not pub:
        return 404, "Nie ma publikacji na ten dzień."
    if POST_DAY.match(str(pub.get("date") or "")[:10]):
        day = str(pub["date"])[:10]
    return data, index[pid], proj, pub, day


def _cards(index, pid):
    folder = index.get(pid)
    return os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md"))) if folder else None


def film_folders(data, index, pid):
    """{id publikacji z filmem: folder posta} projektu niezależnie od daty (scenariusz.assign: materiał:, tytuł
    w scenariusz.md, data bez wątpliwości)."""
    cards = _cards(index, pid)
    if not cards:
        return {}
    return scenariusz.assign(cards, [t for t in data["tasks"] if t["project"] == pid and t.get("kind") == "publikacja"])


def post_folders(data, index, pid):
    """{id publikacji: folder posta} projektu, z filmem i bez (scenariusz.assign_posts: materiał:, tytuł, data bez
    wątpliwości). Reklamy mają ad_folder."""
    cards = _cards(index, pid)
    if not cards:
        return {}
    return scenariusz.assign_posts(cards, [t for t in data["tasks"] if t["project"] == pid and t.get("kind") == "publikacja"])


def pub_folder(data, index, pub, films=None):
    """Folder posta publikacji z post_folders (nie folder innego posta z tą samą datą). films: wynik post_folders
    albo film_folders projektu (gdy już policzony). Reklama: po dacie i kodzie (ad_folder)."""
    if pub.get("row") == "reklama":
        return ad_folder(pub["project"], str(pub.get("date") or "")[:10], pub.get("adCode"), index)
    if films is None or (not scenariusz.is_film(pub) and pub["id"] not in films):
        films = post_folders(data, index, pub["project"])
    return films.get(pub["id"])


def find_post(pid, day, tid="", data=None, index=None):
    """Folder posta z tras edytora, nagrania i wgrania filmu. tid (id publikacji): jej folder także po zmianie daty;
    id zadania „Nagraj film …”: folder z film_link.
    Bez tid: jedyna publikacja tego dnia (albo kilka ze wspólnym postem); dzień bez publikacji: folder tego dnia,
    którego nie ma żadna publikacja. Przy kilku publikacjach z różnymi postami bez tid: None."""
    if index is None:
        data, index = load_projects(resolve=False)
    if pid not in index:
        return None
    if data is None:                            # tylko ten projekt (wyniki i publikacja podają index)
        try:
            data = {"tasks": projekt.read_project(index[pid], pid)["tasks"]}
        except (OSError, ValueError):
            return None
    pubs = [dict(t, date=resolve_date(t.get("date") or "")) for t in data["tasks"]
            if t["project"] == pid and t.get("kind") == "publikacja"]
    pub = next((t for t in pubs if tid and t["id"] == tid), None)
    task = next((t for t in data["tasks"] if tid and not pub and t["id"] == tid and t["project"] == pid), None)
    if task and FILM_TASK.match(task.get("title") or ""):     # „Nagraj film …”: post z materiał: albo po: publikacji
        return film_link(task, [t for t in data["tasks"] if t["project"] == pid], index)
    if pub and pub.get("row") == "reklama":
        return ad_folder(pid, str(pub.get("date") or "")[:10], pub.get("adCode"), index)
    folders = post_folders({"tasks": pubs}, index, pid)
    if pub:
        return folders.get(pub["id"])
    if not POST_DAY.match(day or ""):
        return None
    same = [t for t in pubs if str(t.get("date") or "")[:10] == day and t.get("row") != "reklama" and scenariusz.post_row(t)]
    if not same:
        return scenariusz.post_dir(_cards(index, pid), day, set(folders.values()))
    hits = {folders.get(t["id"]) for t in same}
    return hits.pop() if len(hits) == 1 else None


MATERIAL_ROWS = ("reklama", "publikacja")    # rodzaje wierszy kampanii z materiałem do przygotowania (projekt.row_kind)


def publication_material(pub, post, film_owner=False):
    """Brakujący materiał i miejsce zapisu zgodne z edytorem posta. Kroki właściciela i przeglądy nie mają materiału."""
    if pub.get("row") and pub["row"] not in MATERIAL_ROWS:
        return None
    day = str(pub.get("date") or "")[:10]
    if pub.get("row") == "reklama" and pub.get("adFormat") != "film":
        name = "%s-reklama-%s" % (day, projekt.slug(pub.get("adCode") or projekt.ad_title(pub))[:30])
        rel = "posty/" + (os.path.basename(post) if post else name)
        if post and any(os.path.isfile(os.path.join(post, n)) for n in ("grafika.png", "grafika.svg")):
            return None
        return "plik grafiki", rel + "/grafika.png"
    rel = "posty/" + (os.path.basename(post) if post else day + "-publikacja")
    if scenariusz.is_film(pub) or pub.get("adFormat") == "film":
        if post and (scenariusz.read(post) or os.path.isfile(os.path.join(post, film.SCENARIO))
                     or publikacja.Publisher.film(post)):
            return None
        filename = scenariusz.FILE if film_owner else film.SCENARIO
        return "scenariusz filmu", rel + "/" + filename
    if re.search(r"\b(?:grafik\w*|infografik\w*|ilustracj\w*|karuzel\w*)\b", pub["title"], re.I) \
            or agents.post_kind(pub["title"]) in ("mem", "przeróbka"):         # mem i przeróbka to grafika
        if post and any(os.path.isfile(os.path.join(post, name)) for name in ("grafika.png", "grafika.svg")):
            return None
        return "plik grafiki", rel + "/grafika.png"
    if post and any(v for k, v in post_text(post)[1].items() if k.casefold() != "alt"):
        return None
    return "tekst posta", rel + "/post.md"


def publication_job(pub, jobs):
    """Zadanie z przycisku lub istniejące otwarte zadanie przygotowania tego materiału."""
    pid, day = pub["project"], str(pub["date"])[:10]
    job = jobs.get((pid, agents.publication_task_title(pub, projekt)))
    if job:
        return job
    title = projekt._clean("%s%s: %s" % (agents.POST_TASK, day, pub["title"]), 160)
    if scenariusz.is_film(pub):
        title = projekt._clean("%s%s: %s" % (scenariusz.PREP_TASK, day, scenariusz.pub_title(pub)), 120)
    job = jobs.get((pid, title))
    return job if job and job["state"] not in projekt.CLOSED_TASK_STATES else None


def publication_jobs(data, index):
    owners = {p["id"] for p in data["projects"] if p.get("filmOwner")}
    films = {}
    jobs = {(t["project"], t["title"]): t for t in data["tasks"] if t["file"] == "ZADANIA.md"
            and t["title"].startswith(("Przygotuj publikację na ", agents.POST_TASK, scenariusz.PREP_TASK))}
    for pub in data["tasks"]:
        day = str(pub.get("date") or "")[:10]
        if pub.get("kind") != "publikacja" or pub["state"] in projekt.CLOSED_TASK_STATES or not POST_DAY.fullmatch(day):
            continue
        job = publication_job(pub, jobs)
        pid = pub["project"]
        if pub.get("row") and pub["row"] not in MATERIAL_ROWS:
            continue                    # krok właściciela albo przegląd: bez „Brak tekstu” i „Zleć”
        if pub.get("row") == "reklama":
            folder = ad_folder(pid, day, pub.get("adCode"), index)
        else:                           # film i post bez filmu: folder tej publikacji, nie pierwszy z dnia
            if pid not in films:
                films[pid] = post_folders(data, index, pid)
            folder = films[pid].get(pub["id"])
        material = publication_material(pub, folder, pid in owners)
        if material:
            pub["missingMaterial"] = material[0]
        if job:
            pub["materialTask"] = job["id"]


def assign_publication(body):
    tid, title = body.get("id"), body.get("title")
    manager = get_agents()
    with _write_lock:
        data, index = load_projects()
        pub = next((t for t in data["tasks"] if t["id"] == tid and t["title"] == title
                    and t.get("kind") == "publikacja" and t["state"] not in projekt.CLOSED_TASK_STATES), None)
        if not pub:
            return 409, "Publikacja się zmieniła. Odśwież Marketing.", {}
        if pub.get("row") and pub["row"] not in MATERIAL_ROWS:
            return 409, "To krok po Twojej stronie, nie publikacja: agent go nie przygotowuje.", {}
        pid, day = pub["project"], str(pub.get("date") or "")[:10]
        if not POST_DAY.fullmatch(day):
            return 400, "Publikacja musi mieć termin.", {}
        if data["projectsSource"] != "registry":
            return 409, "Wybierz projekt z rejestru.", {}
        stop = project_stopped(pid, data)
        if stop:
            return 409, stop, {}
        name = agents.publication_task_title(pub, projekt)
        folder = index[pid]

        job = publication_job(pub, {(pid, t["title"]): t for t in data["tasks"]
                                    if t["project"] == pid and t["file"] == "ZADANIA.md"})
        if job:
            return 200, "", {"task": job["id"]}
        owner = next((p.get("filmOwner") for p in data["projects"] if p["id"] == pid), False)
        post = ad_folder(pid, day, pub.get("adCode"), index) if pub.get("row") == "reklama" else pub_folder(data, index, pub)
        material = publication_material(pub, post, owner)
        if not material:
            return 409, "Materiał do tej publikacji jest już gotowy.", {}
        kind, destination = material
        goal = "Przygotuj %s do publikacji „%s” (%s), termin %s. Pozostaw publikację właścicielowi." % (
            kind, pub["title"], pub.get("channel") or "kanał z kampanii", day)
        done_when = "%s jest w %s, zgodny z wpisem w %s i gotowy do odbioru przed publikacją %s." % (
            kind.capitalize(), destination, pub["file"], day)
        today = datetime.date.today().isoformat()
        rows = ["- [ ] %s | kto: agent | kiedy: %s" % (name, today)]
        rows.extend(projekt.DETAIL_INDENT + "%s: %s" % (field, projekt._clean(value, 1000))
                    for field, value in (("cel", goal), ("gotowe gdy", done_when), ("materiał", pub["file"])))
        try:
            projekt._insert_inbox(projekt._task_file(folder, "ZADANIA.md"), rows)
        except (ValueError, OSError):
            return 409, "Nie udało się zapisać zadania publikacji.", {}
        job = next((t for t in projekt.read_project(folder, pid)["tasks"]
                    if t["file"] == "ZADANIA.md" and t["title"] == name), None)
    if not job:
        return 409, "Nie udało się odczytać zapisanego zadania.", {}
    code, error, run = manager.run_task(job["id"], job["title"])
    record = manager.get(run.get("id", "")) if code == 200 else None
    state = (record or {}).get("state", "running" if code == 200 else "")
    return 200, "", {"task": job["id"], "state": state, "reason": error}


def _script_tasks(data, pid, day, prefix):
    return [t for t in data["tasks"] if t["project"] == pid and t["title"].startswith(prefix + day)]


def script_info(pid, day, tid=""):
    """GET /api/scenariusz?project=&date=&id=: tekst i odczyt scenariusz.md filmu (id: publikacja; folder
    niezależny od daty, film_folders), kto nagrywa, dzień nagrania."""
    ctx = _script_ctx({"project": pid, "date": day, "id": tid})
    if len(ctx) == 2:
        return ctx[0], ctx[1], {}
    data, root, proj, pub, day = ctx
    folder = _script_post(data, root, pub)
    text = scenariusz.read(folder) if folder else None
    return 200, "", {"exists": text is not None, "text": text or "", "version": scenariusz.version(text) if text else "",
                     "script": scenariusz.parse(text) if text is not None else None,
                     "post": os.path.basename(folder) if folder else "",
                     "postReady": bool(folder) and os.path.isfile(os.path.join(folder, "post.md")),
                     "filmOwner": bool(proj.get("filmOwner")), "title": scenariusz.pub_title(pub),
                     "way": film_way(proj, day, scenariusz.parse(text) if text is not None else None),
                     "task": pub["id"], "date": day, "recDay": scenariusz.rec_day(day)}


def film_pub_folder(pid, tid):
    """Folder posta publikacji o tym id, z filmem albo bez ("" gdy go nie ma), albo None, gdy id nie wskazuje
    publikacji z postem (reklama: ad_folder)."""
    if not tid:
        return None
    data, index = load_projects()
    pub = next((t for t in data["tasks"] if t["id"] == tid and t["project"] == pid and t.get("kind") == "publikacja"), None)
    if not pub or pub.get("row") == "reklama" or not (scenariusz.is_film(pub) or scenariusz.post_row(pub)):
        return None
    return post_folders(data, index, pid).get(tid) or ""


def _script_post(data, folder, pub):
    """Folder posta ze scenariuszem tej publikacji (post_folders, niezależnie od daty). folder: projektu."""
    return pub_folder(data, {pub["project"]: folder}, pub)


def _prep_open(data, pid, pub, day):
    """Otwarte zadanie „Przygotuj scenariusz nagrania na …” tej publikacji (ten sam tytuł, także ze starą datą)."""
    return any(t["state"] not in projekt.CLOSED_TASK_STATES and scenariusz.prep_of(t["title"], pub)
               for t in data["tasks"] if t["project"] == pid)


def film_way(proj, day, script=None):
    """Kto robi film: ty (nagrywasz), ai (robisz w AI), panel (studio). Z pliku scenariusza, z podziału karty
    zapisanego przez Automat (stan.json filmWays) albo z karty."""
    if script and script.get("way"):
        return script["way"]
    try:
        way = (get_agents()._state.get("filmWays") or {}).get("%s|%s" % (proj["id"], day))
    except Exception:
        way = None
    if way in scenariusz.WAYS:
        return way
    mix = proj.get("filmMix") or {}
    return "ty" if proj.get("filmOwner") and (len(mix) <= 1 or "ty" in mix) and not mix.get("ai") else \
        (max(mix, key=mix.get) if mix else "panel")


def _script_run(title, pid):
    """Uruchamia agenta dla zadania o tym tytule od razu (gdy nie może, zrobi to Automat). True, gdy ruszył."""
    try:
        data, _ = load_projects()
        t = next((x for x in data["tasks"] if x["project"] == pid and x["title"] == title and x["state"] not in projekt.CLOSED_TASK_STATES), None)
        return bool(t) and get_agents().run_task(t["id"], t["title"])[0] == 200
    except Exception:  # noqa: BLE001
        return False


def script_prepare(body):
    """POST /api/scenariusz/przygotuj {project, date, id?, od_nowa?}: zadanie agenta „Przygotuj scenariusz nagrania
    na <dzień>: <tytuł>” i od razu uruchomienie. Bez folderu posta agent zakłada posty/<dzień>-<nazwa>/ (ścieżka
    w zadaniu). Istniejący scenariusz tylko
    z od_nowa (wtedy zadanie otwiera się ponownie z poprawką „napisz od nowa”)."""
    ctx = _script_ctx(body)
    if len(ctx) == 2:
        return ctx
    data, folder, proj, pub, day = ctx
    stop = project_stopped(proj["id"], data)
    if stop:
        return 409, stop
    again = body.get("od_nowa") is True
    if _prep_open(data, proj["id"], pub, day):
        return 409, "Agent już przygotowuje ten scenariusz."
    post = _script_post(data, folder, pub)
    if post and os.path.isfile(os.path.join(post, scenariusz.FILE)) and not again:
        return 409, "Scenariusz już jest. Nowy przygotujesz w menu ⋯ (Przygotuj od nowa)."
    cards = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
    title = projekt._clean("%s%s: %s" % (scenariusz.PREP_TASK, day, scenariusz.pub_title(pub)), 120)
    try:
        with _write_lock:
            name = agents.publication_task_title(pub, projekt)
            if any(t["title"] == name and t["state"] not in projekt.CLOSED_TASK_STATES
                   for t in projekt.read_project(folder, proj["id"])["tasks"]):
                return 409, "Agent już przygotowuje ten scenariusz."
            post = post or scenariusz.new_post_dir(cards, day, scenariusz.pub_title(pub))
            scenariusz.link(projekt, folder, proj["id"], pub, post)   # materiał: pod publikacją, przed _add_task
            detail = get_agents().script_detail(folder, pub, "posty/" + os.path.basename(post),
                                                scenariusz.rec_day(day))
            old = next((t for t in _script_tasks(data, proj["id"], day, scenariusz.PREP_TASK) if t["title"] == title),
                       None)
            if old:                     # od nowa: to samo zadanie jeszcze raz, z poprawką
                if not projekt.set_state(folder, old["file"], old["line"], title, "todo"):
                    raise ValueError("wiersz zadania zmienił się w tym czasie")
                projekt.set_detail(folder, old["file"], old["line"], title, "wynik", "")
                projekt.set_detail(folder, old["file"], old["line"], title, "poprawka",
                                   "napisz scenariusz od nowa (poprzednia wersja do zastąpienia)" if again else "")
            else:
                get_agents()._add_task(folder, proj["id"], title, {"executor": "claude", "machine": "cloud",
                                                                   "date": datetime.date.today().isoformat()}, detail)
    except (ValueError, OSError, StopIteration) as e:
        return 409, "Nie dodano zadania: %s" % e
    return 200, "", {"title": title, "started": _script_run(title, proj["id"])}


def script_fix(body):
    """POST /api/scenariusz/popraw {project, date, uwaga}: zadanie agenta „Popraw scenariusz nagrania na <dzień>:
    <uwaga>” (rozmowa o scenariuszu w panelu) i od razu uruchomienie."""
    ctx = _script_ctx(body)
    if len(ctx) == 2:
        return ctx
    data, folder, proj, pub, day = ctx
    note = str(body.get("uwaga") or "").strip()
    if not 3 <= len(note) <= 1000:
        return 400, "Napisz, co zmienić (do 1000 znaków)."
    stop = project_stopped(proj["id"], data)
    if stop:
        return 409, stop
    post = _script_post(data, folder, pub)
    if not post or not os.path.isfile(os.path.join(post, scenariusz.FILE)):
        return 404, "Scenariusza jeszcze nie ma. Najpierw go przygotuj."
    title = projekt._clean("%s%s: %s" % (scenariusz.FIX_TASK, day, note), 120)
    if any(t["title"] == title and t["state"] not in projekt.CLOSED_TASK_STATES for t in data["tasks"] if t["project"] == proj["id"]):
        return 409, "Ta uwaga już czeka na agenta."
    rel = "posty/%s/%s" % (os.path.basename(post), scenariusz.FILE)
    detail = {"cel": "scenariusz nagrania %s poprawiony według uwagi właściciela" % rel,
              "gotowe gdy": "w %s uwzględniona uwaga z wiersza poprawka:; układ sekcji i wiersz - stan: bez zmian; "
                            "post.md bez zmian" % rel,
              "poprawka": note, "materiał": [rel] + ([pub["file"]] if pub.get("file") else [])}
    try:
        with _write_lock:
            get_agents()._add_task(folder, proj["id"], title, {"executor": "claude", "machine": "cloud",
                                                               "date": datetime.date.today().isoformat()}, detail)
    except (ValueError, OSError, StopIteration) as e:
        return 409, "Nie dodano zadania: %s" % e
    return 200, "", {"title": title, "started": _script_run(title, proj["id"])}


def _script_file(body):
    """(kontekst, ścieżka scenariusz.md, tekst) albo (kod, komunikat)."""
    ctx = _script_ctx(body)
    if len(ctx) == 2:
        return ctx
    post = _script_post(ctx[0], ctx[1], ctx[3])
    text = scenariusz.read(post) if post else None
    if text is None:
        return 404, "Scenariusza jeszcze nie ma. Najpierw go przygotuj."
    if str(body.get("old") or "") != scenariusz.version(text):
        return 409, "Scenariusz zmienił się w tym czasie (np. poprawił go agent). Odśwież i zmień jeszcze raz."
    return ctx, os.path.join(post, scenariusz.FILE), text


def script_text(body):
    """POST /api/scenariusz/tekst {project, date, id?, text, old, potwierdz?}: tekst scenariusza wprost z panelu. Stan
    zostaje ten sam (zmieniają go przyciski); old: wersja (scenariusz.version) z odczytu, inna wersja na dysku to 409.
    Tekst dużo krótszy albo bez wypełnionych sekcji (scenariusz.shrink): 409 z confirm, zapis dopiero z potwierdz,
    poprzednia wersja w .scenariusz-poprzedni.md."""
    got = _script_file(body)
    if len(got) == 2:
        return got
    (_, folder, proj, pub, _), path, text = got
    new = str(body.get("text") or "").replace("\r\n", "\n").strip()
    if not 20 <= len(new) <= scenariusz.MAX_TEXT:
        return 400, "Scenariusz: od 20 do %d znaków." % scenariusz.MAX_TEXT
    lost = scenariusz.shrink(text, new)
    if lost and body.get("potwierdz") is not True:
        return 409, "Nowy tekst %s. Zapisz jeszcze raz, żeby potwierdzić." % lost, {"confirm": True}
    state = scenariusz.parse(text)["state"]
    new = scenariusz.set_state(new, state if state in scenariusz.STATES else "propozycja") + "\n"
    with _write_lock:
        if lost:                        # poprzednia wersja zostaje obok (plik ukryty, poza listą mediów)
            projekt.write_atomic(os.path.join(os.path.dirname(path), scenariusz.BACKUP), text)
        projekt.write_atomic(path, new)
        scenariusz.link(projekt, folder, proj["id"], pub, os.path.dirname(path))   # nowy tytuł nie zrywa powiązania
    return 200, "", {"version": scenariusz.version(new), "errors": scenariusz.parse(new)["errors"]}


def script_state(body):
    """POST /api/scenariusz/stan {project, date, stan, old}: propozycja → do realizacji (zadanie nagrania dla
    właściciela na dzień nagrania z materiałem scenariusza; film bez nagrania właściciela: zadanie agenta),
    do realizacji → nagrane (zamyka zadanie nagrania), do realizacji|nagrane → propozycja (cofnięcie)."""
    got = _script_file(body)
    if len(got) == 2:
        return got
    (data, folder, proj, pub, day), path, text = got
    want, now = str(body.get("stan") or ""), scenariusz.parse(text)["state"]
    now = now if now in scenariusz.STATES else "propozycja"
    if want not in scenariusz.STATES:
        return 400, "Stan: %s." % ", ".join(scenariusz.STATES)
    if (now, want) not in SCRIPT_MOVES:
        return 409, ("Scenariusz już ma stan „%s”." % want if now == want else
                     "Najpierw wyślij scenariusz do realizacji." if want == "nagrane" else
                     "Ze stanu „%s” nie można przejść do „%s”." % (now, want))
    rel = "posty/%s/%s" % (os.path.basename(os.path.dirname(path)), scenariusz.FILE)
    rec, title, owner = scenariusz.rec_day(day), scenariusz.pub_title(pub), bool(proj.get("filmOwner"))
    task_title = ""
    try:
        with _write_lock:
            if want == "do realizacji" and owner:
                task_title = projekt._clean("%s%s: %s" % (scenariusz.REC_TASK, day, title), 120)
                old = next((t for t in _script_tasks(data, proj["id"], day, scenariusz.REC_TASK)
                            if t["title"] == task_title), None)
                if old:                 # już jest: nowy dzień nagrania i znowu otwarte
                    projekt.update_task(folder, old["file"], old["line"], task_title, {"date": rec, "state": "todo"})
                else:
                    get_agents()._add_task(folder, proj["id"], task_title,
                                           {"executor": "ty", "date": rec, "minutes": scenariusz.REC_MINUTES},
                                           {"cel": "nagranie filmu do publikacji „%s” z %s według scenariusza"
                                                   % (title, day),
                                            "gotowe gdy": "ujęcia z sekcji Co nagrać nagrane; w panelu scenariusz "
                                                          "ma stan nagrane",
                                            "materiał": [rel]})
            elif want == "do realizacji":
                task_title = projekt._clean("%s%s: %s" % (scenariusz.AGENT_TASK, day, title), 120)
                if not any(t["title"] == task_title and t["state"] not in projekt.CLOSED_TASK_STATES for t in data["tasks"]
                           if t["project"] == proj["id"]):
                    get_agents()._add_task(folder, proj["id"], task_title,
                                           {"executor": "claude", "machine": "cloud",
                                            "date": datetime.date.today().isoformat()},
                                           {"cel": "film do publikacji „%s” z %s według scenariusza nagrania %s"
                                                   % (title, day, rel),
                                            "gotowe gdy": "w folderze posta jest scenariusz.json filmu zgodny ze "
                                                          "scenariuszem nagrania (film nagra panel)",
                                            "materiał": [rel]})
            elif want == "nagrane":
                for t in _script_tasks(data, proj["id"], day, scenariusz.REC_TASK):
                    if t["state"] not in projekt.CLOSED_TASK_STATES:
                        projekt.set_state(folder, t["file"], t["line"], t["title"], "done")
            projekt.write_atomic(path, scenariusz.set_state(text, want))
            scenariusz.link(projekt, folder, proj["id"], pub, os.path.dirname(path))
    except (ValueError, OSError, StopIteration) as e:
        return 409, "Nie zapisano: %s" % e
    started = _script_run(task_title, proj["id"]) if want == "do realizacji" and not owner else False
    return 200, "", {"state": want, "task": task_title, "started": started}


SCRIPT_MOVES = {("propozycja", "do realizacji"), ("do realizacji", "nagrane"), ("do realizacji", "propozycja"),
                ("nagrane", "propozycja")}


def script_links(tasks, projects, index):
    """Publikacje z filmem w projektach z `nagrywa: ty` (i każda publikacja z plikiem scenariusz.md):
    t["script"] = {"state": "" | propozycja | do realizacji | nagrane, "shots", "seconds", "errors", "owner"}."""
    owners = {p["id"] for p in projects if p.get("filmOwner")}
    film_days = {(t["project"], str(t.get("date") or "")[:10]) for t in tasks
                 if t.get("kind") == "publikacja" and scenariusz.is_film(t)}
    films = {}
    for t in tasks:
        day = str(t.get("date") or "")[:10]
        if t.get("kind") != "publikacja" or not POST_DAY.match(day) or t["project"] not in index:
            continue
        pid = t["project"]
        if pid not in films:
            films[pid] = post_folders({"tasks": tasks}, index, pid)
        if scenariusz.is_film(t) and t.get("row") != "reklama":
            post = films[pid].get(t["id"])      # folder filmu niezależnie od daty (materiał:, tytuł, data)
        elif (pid, day) in film_days or t.get("row") == "reklama":
            continue                    # bez filmu, a tego dnia jest film: scenariusz należy do filmu
        else:
            post = films[pid].get(t["id"])
        info = scenariusz.summary(post) if post else None
        if info is None and not (pid in owners and scenariusz.is_film(t)):
            continue
        t["script"] = dict(info or {"state": "", "shots": 0, "seconds": 0, "errors": 0}, owner=pid in owners)


def film_change(body):
    """POST /api/film/zmien {project, date, params: {nazwa: wartość}} albo {…, slides: [{n, tekst, podpis}]}: zmiana
    treści filmu wprost w panelu (bez agenta). Zapis w scenariusz.json po tych samych kontrolach co nagranie
    (film.apply_changes), potem nagranie od nowa: od razu, gdy nagrywarka jest wolna; gdy nagrywa (ten albo inny
    film), w kolejce nagrywarki zaraz po bieżącym nagraniu (Recorder.start). Panel bez nagrywarki: nagra Automat
    nagrań na serwerze (wersja scenariusza jest nowsza niż film)."""
    pid, day = str(body.get("project") or ""), str(body.get("date") or "")
    folder = find_post(pid, day, str(body.get("id") or ""))
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    params, slides, music = body.get("params"), body.get("slides"), body.get("music", film.UNSET)
    if not params and not slides and music is film.UNSET:
        return 400, "Podaj, co zmienić."
    if music is not film.UNSET and not (music is False or (isinstance(music, str) and len(music) <= 100)):
        return 400, "Podkład: nazwa pliku z listy marki, false (bez muzyki) albo pusty (na zmianę)."
    if params is not None and not (isinstance(params, dict) and len(params) <= 40
                                   and all(isinstance(k, str) and len(str(v)) <= 300 for k, v in params.items())):
        return 400, "Zmiany: najwyżej 40 pól po 300 znaków."
    if slides is not None and not (isinstance(slides, list) and len(slides) <= film.MAX_CARDS):
        return 400, "Zmiany plansz: lista najwyżej %d plansz." % film.MAX_CARDS
    try:
        with _write_lock:
            info = film.apply_changes(folder, params=params or None, slides=slides or None, music=music)
    except film.ScenarioChanged:
        return 409, "Scenariusz filmu zmienił się w tym czasie (np. zapisał go agent). Odśwież i zmień jeszcze raz."
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError as e:
        return 409, "Nie zapisano scenariusza (%s)." % e
    if info.get("missing"):              # zapisane, ale brakuje jeszcze pliku w innym polu obrazu: bez nagrania
        with _films_lock:
            _films_cache["at"] = 0.0
        return 200, "", {"recording": False, "queued": False, "seconds": 0,
                         "note": "Brakuje jeszcze pliku w polu „%s”; film nagra się po jego wgraniu." % info["missing"]}
    stop = project_stopped(pid)
    if stop:                             # zmiana zapisana; nagranie po wznowieniu projektu (Automat nagrań)
        with _films_lock:
            _films_cache["at"] = 0.0
        return 200, "", {"recording": False, "queued": False, "seconds": info.get("seconds", 0),
                         "note": "%s: film nagra się po wznowieniu projektu." % stop}
    code, msg, data = get_recorder().start(folder, str(body.get("title") or ""))
    with _films_lock:
        _films_cache["at"] = 0.0
    recording = code == 202 and data.get("state") == "running"
    note = "" if recording else data.get("note") or (msg if code >= 400 else "")
    return 200, "", {"recording": recording, "queued": data.get("state") == "queued", "note": note,
                     "seconds": info.get("seconds", 0)}


STUDIO_KINDS = {"marka": "plansze i wygląd marki", "szablon": "nowy szablon filmu"}


def studio_request(body):
    """POST /api/studio/popros {project, rodzaj: marka|szablon, uwaga}: zadanie dla agenta „Zmień studio filmów …”
    (zmiana dla wszystkich filmów projektu: marka.json albo nowy szablon)."""
    pid, kind, note = (str(body.get("project") or ""), str(body.get("rodzaj") or ""),
                       str(body.get("uwaga") or "").strip())
    data, index = load_projects(resolve=False)
    folder = index.get(pid)
    if not folder:
        return 404, "Nie ma takiego projektu."
    if kind not in STUDIO_KINDS:
        return 400, "Rodzaj: marka albo szablon."
    stop = project_stopped(pid, data)
    if stop:
        return 409, stop
    if not 3 <= len(note) <= 1000:
        return 400, "Napisz, co zmienić (do 1000 znaków)."
    title = projekt._clean("%s%s: %s" % (agents.STUDIO_TASK, STUDIO_KINDS[kind], note), 120)
    _templates, refs = agents.Manager.studio_refs(folder)
    detail = {"cel": "studio filmów projektu zmienione według uwagi właściciela (%s), dla wszystkich filmów"
                     % STUDIO_KINDS[kind],
              "gotowe gdy": ("studio/marka.json zmienione według uwagi; python3 film.py sprawdz przechodzi dla postów "
                             "z dniem od dziś" if kind == "marka" else
                             "nowy plik studio/szablony/<nazwa>.json z polami tytul, opis, dla_wlasciciela, wymagane; "
                             "python3 film.py sprawdz przechodzi dla posta z tym szablonem i dla wszystkich postów od "
                             "dziś, które używają zmienionego szablonu; nazw parametrów szablonu używanego w postach "
                             "nie zmieniasz i takiego szablonu nie usuwasz"),
              "poprawka": note, "materiał": refs or ["studio/"]}
    try:
        with _write_lock:
            get_agents()._add_task(folder, pid, title, {"executor": "claude", "machine": "cloud",
                                                        "date": datetime.date.today().isoformat()}, detail)
    except (ValueError, OSError, StopIteration) as e:
        return 409, "Nie dodano zadania: %s" % e
    return 200, "", {"title": title, "started": _script_run(title, pid)}    # od razu, jak inne przyciski (run_task)


STUDIO_TYPES = {"muzyka": {"audio/mpeg": "mp3", "audio/mp3": "mp3", "audio/mp4": "m4a", "audio/x-m4a": "m4a",
                           "audio/aac": "aac", "audio/wav": "wav", "audio/x-wav": "wav", "audio/wave": "wav",
                           "audio/ogg": "ogg"},
                "logo": {"image/png": "png", "image/jpeg": "jpg"}}


def _studio_of(pid):
    """(folder studio/ karty projektu, błąd). Studio nie może być dowiązaniem poza kartę projektu."""
    _data, index = load_projects(resolve=False)
    card = index.get(pid)
    if not card:
        return None, "Nie ma takiego projektu."
    card = os.path.dirname(os.path.realpath(os.path.join(card, "KARTA.md")))
    studio = os.path.join(card, film.STUDIO)
    if os.path.lexists(studio) and not film._inside(studio, studio):
        return None, "Folder studio/ wskazuje poza kartę projektu."
    return studio, ""


def _brand_edit(studio, change):
    """Zmiana marka.json z panelu: odczyt, change(raw) (zwraca błąd albo ""), kontrola validate_brand i zapis
    atomowy; pod _write_lock i z kontrolą czasu modyfikacji (zmiana agenta w międzyczasie nie zostanie nadpisana).
    Brak pliku: marka zaczyna się od kolorów domyślnych (DEFAULT_BRAND), żeby wgrany podkład nie psuł filmów
    projektu. (kod, błąd)."""
    bpath = os.path.join(studio, film.BRAND)
    with _write_lock:
        try:
            stamp = os.stat(bpath).st_mtime_ns if os.path.isfile(bpath) else None
            raw = film._load_json(bpath) if stamp is not None else {
                "nazwa": "", "kolory": dict(film.DEFAULT_BRAND["kolory"])}
        except (OSError, ValueError) as e:
            return 409, "marka.json jest uszkodzona (%s); popraw ją najpierw." % str(e)[:80]
        if not isinstance(raw, dict):
            return 409, "marka.json jest uszkodzona; popraw ją najpierw."
        err = change(raw)
        if err:
            return 409, err
        errors = film.validate_brand(raw)
        if errors:
            return 409, "Nie zapisano marki: %s." % errors[0]
        now = os.stat(bpath).st_mtime_ns if os.path.isfile(bpath) else None
        if now != stamp:
            return 409, "marka.json zmieniła się w tym czasie (np. zapisał ją agent). Odśwież i spróbuj jeszcze raz."
        tmp = bpath + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=1)
            f.write("\n")
        os.replace(tmp, bpath)
    with _films_lock:
        _films_cache["at"] = 0.0
    return 200, ""


def studio_add_file(pid, kind, ctype, data, licence, corner=None):
    """Podkład albo logo wgrane w panelu: plik w studio/ projektu (kontrola treści jak przy nagraniu: media_error)
    i wpis w marka.json: podkład dopisany do listy "muzyka" (filmy dostają podkłady na zmianę), logo w "logo"
    (corner: True/False ustawia "logo_w_rogu", czyli logo w rogu przez cały film); licencja (skąd plik i na jakich
    warunkach) dopisana do "zrodlo". Zmiana marki nagra od nowa filmy postów od dziś. (kod, błąd, dane)."""
    if kind not in STUDIO_TYPES:
        return 400, "Rodzaj: muzyka albo logo.", {}
    studio, err = _studio_of(pid)
    if not studio:
        return (404 if err.startswith("Nie ma") else 409), err, {}
    ext = STUDIO_TYPES[kind].get(ctype)
    if not ext:
        return 400, ("Podkład: plik mp3, m4a, wav albo ogg." if kind == "muzyka" else "Logo: plik png albo jpg."), {}
    licence = re.sub(r"\s+", " ", str(licence or "")).strip()
    if not 3 <= len(licence) <= 200:
        return 400, "Napisz, skąd jest plik i na jakiej licencji (3–200 znaków).", {}
    if kind == "muzyka":                 # limit podkładów przed zapisem pliku (bez osieroconych plików w studio/)
        try:
            cur = film._load_json(os.path.join(studio, film.BRAND)) if os.path.isfile(
                os.path.join(studio, film.BRAND)) else {}
        except (OSError, ValueError):
            cur = {}
        if isinstance(cur, dict) and len(film.music_list(cur.get("muzyka"))) >= film.MUSIC_MAX:
            return 409, ("Marka ma już %d podkładów. Usuń któryś z listy podkładów w Studiu filmów "
                         "(przycisk „Usuń z listy”)." % film.MUSIC_MAX), {}
    os.makedirs(studio, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    base = "muzyka-%s" % stamp if kind == "muzyka" else "logo-%s" % stamp
    name = "%s.%s" % (base, ext)
    n = 2
    while os.path.lexists(os.path.join(studio, name)):      # dwa wgrania w tej samej sekundzie: osobne pliki
        name, n = "%s-%d.%s" % (base, n, ext), n + 1
    path = os.path.join(studio, name)
    tmp = os.path.join(studio, ".%s.tmp" % name)
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    bad = film.media_error(path, "audio" if kind == "muzyka" else "image")
    if bad:
        os.remove(path)
        return 400, "Plik odrzucony: %s." % bad, {}

    def change(raw):
        if kind == "muzyka":
            songs = film.music_list(raw.get("muzyka"))
            if len(songs) >= film.MUSIC_MAX:
                return "Marka ma już %d podkładów; usuń któryś z listy." % film.MUSIC_MAX
            raw["muzyka"] = songs + [name] if songs else name
        else:
            raw["logo"] = name
            if corner is not None:
                raw["logo_w_rogu"] = bool(corner)
        raw["zrodlo"] = ("%s; %s %s: %s" % (str(raw.get("zrodlo") or "").rstrip("; "), kind, name,
                                           licence)).lstrip("; ")
        return ""
    code, err = _brand_edit(studio, change)
    if code != 200:
        os.remove(path)
        return code, err, {}
    return 200, "", {"name": name}


def studio_settings(body):
    """POST /api/studio/ustaw {project, logo_w_rogu: true|false}: logo marki w rogu przez cały film (bez prośby do
    agenta). Nagra od nowa filmy nadchodzących postów projektu."""
    studio, err = _studio_of(str(body.get("project") or ""))
    if not studio:
        return 404, err
    corner = body.get("logo_w_rogu")
    if not isinstance(corner, bool):
        return 400, "logo_w_rogu: true albo false."

    def change(raw):
        if corner and not raw.get("logo"):
            return "Najpierw dodaj logo."
        raw["logo_w_rogu"] = corner
        return ""
    return _brand_edit(studio, change)


def studio_remove_music(body):
    """POST /api/studio/usun {project, plik}: podkład znika z listy marki (plik zostaje w studio/, a w "zrodlo"
    licencja). Nie usuwa podkładu, który wybrał scenariusz nadchodzącego posta."""
    pid, name = str(body.get("project") or ""), str(body.get("plik") or "")
    studio, err = _studio_of(pid)
    if not studio:
        return 404, err
    if not film.AUDIO_RE.match(name):
        return 400, "Podaj plik podkładu."
    card = os.path.dirname(studio)
    today = datetime.date.today().isoformat()
    try:
        posts = sorted(os.listdir(os.path.join(card, "posty")))
    except OSError:
        posts = []
    for n in posts:
        if n[:10] < today:
            continue
        try:
            raw = film._load_json(os.path.join(card, "posty", n, film.SCENARIO))
        except (OSError, ValueError):
            continue
        if isinstance(raw, dict) and raw.get("muzyka") == name:
            return 409, "Ten podkład wybrał film posta z %s. Zmień tam podkład, potem usuń go z listy." % n[:10]

    def change(raw):
        songs = film.music_list(raw.get("muzyka"))
        if name not in songs:
            return "Tego podkładu nie ma na liście marki."
        rest = [x for x in songs if x != name]
        raw["muzyka"] = rest if len(rest) > 1 else (rest[0] if rest else "")
        return ""
    return _brand_edit(studio, change)


def studio_music_file(pid, name):
    """Plik podkładu z listy marki do odsłuchu w panelu: ścieżka albo None."""
    studio, _err = _studio_of(pid)
    if not studio or not film.AUDIO_RE.match(name or ""):
        return None
    brand, errors, _exists = film.load_brand(studio)
    if errors or name not in film.music_list(brand.get("muzyka")):
        return None
    path = os.path.join(studio, name)
    return path if os.path.isfile(path) and film._inside(path, studio) else None


AUDIO_TYPES = {"mp3": "audio/mpeg", "m4a": "audio/mp4", "aac": "audio/aac", "wav": "audio/wav", "ogg": "audio/ogg"}


def post_add_image(pid, day, param, ctype, data, tid=""):
    """Zrzut ekranu albo zdjęcie do filmu posta (POST /api/post/obraz): plik w folderze posta i od razu w parametrze
    szablonu, który jest obrazem planszy (np. „Zrzut 1”), potem nagranie od nowa. (kod, błąd, dane)."""
    folder = find_post(pid, day, tid)
    if not folder:
        return 404, "Nie ma posta na ten dzień.", {}
    ext = STUDIO_TYPES["logo"].get(ctype)
    if not ext:
        return 400, "Zrzut: plik png albo jpg.", {}
    info = film.describe(folder)
    images = ((info.get("fields") or {}).get("images") or []) if isinstance(info.get("fields"), dict) else []
    if param not in images:
        return 400, "Ten film nie ma takiego pola z obrazem.", {}
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    name = "%s-%s.%s" % (param.replace("_", "-"), stamp, ext)
    n = 2
    while os.path.lexists(os.path.join(folder, name)):
        name, n = "%s-%s-%d.%s" % (param.replace("_", "-"), stamp, n, ext), n + 1
    path = os.path.join(folder, name)
    tmp = os.path.join(folder, ".%s.tmp" % name)
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    bad = film.media_error(path, "image")
    if bad:
        os.remove(path)
        return 400, "Plik odrzucony: %s." % bad, {}
    old = next((str(p.get("value") or "") for p in info.get("params") or [] if p.get("name") == param), "")
    code, err, extra = _film_change3({"project": pid, "date": day, "params": {param: name}})
    if code != 200:
        os.remove(path)
        return code, err, {}
    _drop_old_image(folder, param, old, name)
    return 200, "", dict(extra, name=name)


POST_SECTIONS = ("Instagram", "Facebook", "LinkedIn", "TikTok", "Reels", "Alt")
POST_TEXT_MAX = 5000


def _section_span(lines, name):
    """(początek, koniec) treści sekcji „## name” w wierszach post.md albo None, gdy jej nie ma."""
    head = next((i for i, x in enumerate(lines) if x.startswith("## ") and x[3:].strip() == name), None)
    if head is None:
        return None
    end = next((j for j in range(head + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
    return head + 1, end


def post_set_text(body):
    """POST /api/post/tekst {project, date, section, text, old}: opis jednej platformy w post.md (sekcja „## Nazwa”,
    ten sam podział, który czytają post_info, publikacja.py i udostepnij.caption). Brakującą sekcję dopisuje na końcu.
    old: tekst sekcji, od którego właściciel zaczął edycję; gdy plik zmienił się w międzyczasie (np. poprawił go
    agent), nic nie zapisuje i zwraca 409. (kod, błąd)."""
    folder = find_post(str(body.get("project") or ""), str(body.get("date") or ""), str(body.get("id") or ""))
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    name = str(body.get("section") or "")
    text = str(body.get("text") or "").replace("\r\n", "\n").strip()
    if name not in POST_SECTIONS:
        return 400, "Nieznana sekcja posta."
    if len(text) > POST_TEXT_MAX:
        return 400, "Opis: najwyżej %d znaków." % POST_TEXT_MAX
    if re.search(r"^## ", text, re.M):          # wiersz „## …” rozbiłby post.md na nowe sekcje
        return 400, "Wiersz opisu nie może zaczynać się od „## ”."
    path = os.path.join(folder, "post.md")
    with _write_lock:
        try:
            with open(path, encoding="utf-8") as f:
                lines = f.read().replace("\r\n", "\n").split("\n")
        except FileNotFoundError:
            lines = []
        except OSError:
            return 400, "Nie udało się odczytać post.md."
        span = _section_span(lines, name)
        cur = "\n".join(lines[span[0]:span[1]]).strip() if span else ""
        if "old" in body and cur != str(body.get("old") or "").replace("\r\n", "\n").strip():
            return 409, "Opis zmienił się w międzyczasie. Wczytuję nową wersję."
        new = text.split("\n") if text else []
        if span:
            lines[span[0]:span[1]] = new + [""]
        else:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ([""] if lines else []) + ["## " + name] + new + [""]
        try:
            projekt.write_atomic(path, "\n".join(lines))
        except OSError:
            return 400, "Nie udało się zapisać post.md."
    return 200, ""


def post_set_image(pid, day, ctype, data, tid=""):
    """POST /api/post/grafika?project=&date=: nowa grafika posta (PNG albo JPG) jako grafika.png. Poprzednia zostaje
    w ukrytym .grafika-poprzednia.png. grafika.svg zostaje, ale jest starsza, więc post_image jej nie nadpisze.
    JPG zamienia na PNG ffmpeg (jest na serwerze z nagrywarką). (kod, błąd)."""
    folder = find_post(pid, day, tid)
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    ext = STUDIO_TYPES["logo"].get(ctype)
    if not ext:
        return 400, "Grafika: plik PNG albo JPG."
    tmp = os.path.join(folder, ".grafika-wysylka." + ext)
    with open(tmp, "wb") as f:
        f.write(data)
    bad = film.media_error(tmp, "image")
    if bad:
        os.remove(tmp)
        return 400, "Plik odrzucony: %s." % bad
    out = tmp
    if ext != "png":
        out = os.path.join(folder, ".grafika-wysylka-png.png")
        ff = shutil.which("ffmpeg")
        try:
            if not ff:
                raise OSError("brak ffmpeg")
            subprocess.run([ff, "-y", "-loglevel", "error", "-i", tmp, "-frames:v", "1", out], check=True, timeout=60,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            with contextlib.suppress(OSError):
                os.remove(out)
            return 400, "Nie udało się zamienić JPG na PNG. Wgraj grafikę PNG."
        finally:
            with contextlib.suppress(OSError):
                os.remove(tmp)
    png = os.path.join(folder, "grafika.png")
    with _write_lock:
        if os.path.isfile(png) and not os.path.islink(png):
            os.replace(png, os.path.join(folder, ".grafika-poprzednia.png"))
        os.replace(out, png)
    return 200, ""


def _drop_old_image(folder, param, old, new):
    """Poprzedni zrzut tego pola wgrany w panelu (<pole>-RRRRMMDD-HHMMSS[-n].png|jpg w folderze posta) znika po
    wgraniu nowego, jeśli scenariusz już go nie używa w innym polu (folder posta nie rośnie przy każdej poprawce)."""
    if not old or old == new or not re.match(r"^%s-\d{8}-\d{6}(?:-\d+)?\.(?:png|jpe?g)$"
                                              % re.escape(param.replace("_", "-")), old):
        return
    try:
        raw = film._load_json(os.path.join(folder, film.SCENARIO))
    except (OSError, ValueError):
        return
    used = (raw.get("parametry") or {}).values() if isinstance(raw, dict) and isinstance(raw.get("parametry"), dict) \
        else ()
    if old in [str(v) for v in used]:
        return
    path = os.path.join(folder, old)
    if os.path.isfile(path) and not os.path.islink(path):
        try:
            os.remove(path)
        except OSError:
            pass


def _film_change3(body):
    """film_change zawsze jako (kod, błąd, dane)."""
    res = film_change(body)
    return res[0], res[1], (res[2] if len(res) > 2 else {})


FILM_TASK = re.compile(r"^(?:nagra[jć]|obejrzyj)\s+film", re.I)    # „Obejrzyj film A”: film nagrywa panel


def film_link(task, tasks, index):
    """Folder posta, którego film robi zadanie „Nagraj film …” (jedno źródło dla panelu: sprawy dla Ciebie, Blokady, szuflada):
    materiał: w posty/<post>/ albo publikacja z kanałem, która czeka na to zadanie (po:), z postem na swój dzień.
    None: zadanie nie jest powiązane z postem."""
    if not FILM_TASK.match(task.get("title") or "") or task.get("channel"):
        return None
    card = index.get(task.get("project"))
    if not card:
        return None
    base = os.path.join(os.path.dirname(os.path.realpath(os.path.join(card, "KARTA.md"))), "posty")
    for r in (task.get("detail") or {}).get("refs") or []:
        m = re.match(r"^posty/([^/#]+)", str((r or {}).get("path") or "") if isinstance(r, dict) else str(r))
        if m and os.path.isdir(os.path.join(base, m.group(1))):
            return os.path.join(base, m.group(1))
    title = (task.get("title") or "").lower()
    for y in tasks:
        if y is task or y.get("project") != task.get("project") or y.get("kind") != "publikacja" \
                or not y.get("channel"):
            continue
        if any(str(a).strip() and title.startswith(str(a).strip().lower()) for a in y.get("after") or []):
            folder = find_post(task["project"], str(resolve_date(y.get("date") or "") or "")[:10], y["id"],
                               {"tasks": tasks}, index)
            if folder:
                return folder
    return None


def film_links(tasks, index):
    """Zadania „Nagraj film …” powiązane z postem: t["filmPost"] = {"day", "post", "scenario", "film", "state"}.
    film: film nagrany i nie starszy niż scenariusz posta (właściciel tylko go ogląda); do tego czasu film robi panel."""
    for t in tasks:
        folder = film_link(t, tasks, index)
        if not folder:
            continue
        fpath = publikacja.Publisher.film(folder)
        sv = film.scenario_version(folder) if fpath else None
        t["filmPost"] = {"day": post_day(folder), "post": os.path.basename(folder),
                         "scenario": os.path.isfile(os.path.join(folder, film.SCENARIO)),
                         "film": bool(fpath) and not (sv is not None and sv > os.path.getmtime(fpath)),
                         "state": film.read_state(folder).get("state", "")}


def film_refs(folder):
    """Materiał filmu posta dla agenta: scenariusz, użyty szablon studia i marka (ścieżki względem karty)."""
    if not os.path.isfile(os.path.join(folder, film.SCENARIO)):
        return []
    out = ["posty/%s/%s" % (os.path.basename(folder), film.SCENARIO)]
    studio = film.studio_dir(folder)
    name = film.describe(folder).get("template")
    if name and film.NAME_RE.match(name) and os.path.isfile(os.path.join(studio, film.TEMPLATES, name + ".json")):
        out.append("%s/%s/%s.json" % (film.STUDIO, film.TEMPLATES, name))
    if os.path.isfile(os.path.join(studio, film.BRAND)):
        out.append("%s/%s" % (film.STUDIO, film.BRAND))
    return out


def studio_summary(index):
    """Studio filmów projektów (folder studio/ obok KARTA.md): {projekt: {"templates": [{"name", "kind", "kindLabel",
    "desc", "params", "labels", "error", "uses"}], "brand": {"name", "errors", "colors", "intro", "outro", "sites"}
    albo None}}. "uses": dni postów (posty/<dzień>-…/scenariusz.json) z tym szablonem. Projekty bez studia pominięte."""
    out = {}
    for pid, folder in sorted(index.items()):
        card = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
        studio = os.path.join(card, film.STUDIO)
        if not os.path.isdir(studio):
            continue
        brand, errors, exists = film.load_brand(studio)
        uses = {}
        try:
            posts = sorted(os.listdir(os.path.join(card, "posty")))
        except OSError:
            posts = []
        for n in posts:
            try:
                with open(os.path.join(card, "posty", n, film.SCENARIO), encoding="utf-8") as f:
                    raw = json.load(f)
            except (OSError, ValueError):
                continue
            name = raw.get("szablon") if isinstance(raw, dict) else None
            if isinstance(name, str) and POST_DAY.match(n[:10]):
                uses.setdefault(name, []).append(n[:10])
        templates = film.list_templates(studio)
        today = datetime.date.today().isoformat()
        names = {t["name"] for t in templates}
        for name, days in uses.items():          # posty ze scenariuszem wskazującym szablon, którego już nie ma
            if name not in names and any(d >= today for d in days):
                templates.append({"name": name, "title": name, "kind": "pokaz", "kindLabel": film.KINDS["pokaz"],
                                  "desc": "", "forOwner": "", "params": [], "labels": {}, "required": [],
                                  "error": "brak pliku studio/szablony/%s.json" % name})
        for t in templates:
            t["uses"] = uses.get(t["name"], [])
            # nadchodzące posty z tym szablonem, których scenariusz się nie nagra (np. po zmianie szablonu)
            t["broken"] = [n[:10] for n in posts if n[:10] in t["uses"] and n[:10] >= today
                           and film.describe(os.path.join(card, "posty", n))["error"]]
            t["sample"] = ""                    # ostatni post z nagranym filmem z tego szablonu (przykład w studiu)
            for n in reversed(posts):
                if n[:10] in t["uses"] and publikacja.Publisher.film(os.path.join(card, "posty", n)):
                    t["sample"] = n[:10]
                    break

        def card_of(key):
            c = brand.get(key) or None
            return {"title": c.get("tytul", ""), "subtitle": c.get("podtytul", ""), "address": c.get("adres", ""),
                    "seconds": film.brand_time(c, key)[0], "bg": c.get("tlo") or brand["kolory"]["tekst"],
                    "fg": c.get("kolor") or brand["kolory"]["tlo"]} if c else None
        out[pid] = {"templates": templates,
                    "brand": {"name": brand.get("nazwa") or "", "errors": errors[:3],
                              "colors": dict(brand["kolory"]) if not errors else {},
                              "intro": card_of("plansza_startowa") if not errors else None,
                              "outro": card_of("plansza_koncowa") if not errors else None,
                              "sites": list(brand.get("strony") or []),
                              "music": bool(brand.get("muzyka")) and not errors,
                              "musicCount": len(film.music_list(brand.get("muzyka"))) if not errors else 0,
                              "songs": [{"name": m, "source": _song_source(brand.get("zrodlo"), m)}
                                        for m in film.music_list(brand.get("muzyka"))] if not errors else [],
                              "logo": bool(brand.get("logo")) and not errors,
                              "logoCorner": bool(brand.get("logo_w_rogu")) and bool(brand.get("logo")) and not errors,
                              "caption": {"color": (brand.get("napisy") or {}).get("kolor", ""),
                                          "bg": (brand.get("napisy") or {}).get("tlo", "")} if not errors else None,
                              # kroje z marki (nazwy, bez grubości po „:”): podgląd plansz w panelu tymi krojami
                              "fonts": {k: str(v).partition(":")[0] for k, v in (brand.get("czcionki") or {}).items()
                                        if v} if not errors else {},
                              "gaps": [str(x) for x in brand.get("braki") or []] if not errors else [],
                              "pending": [{"card": film.CARD_NAMES.get(k, k), "what": str(v)}
                                          for k, v in (brand.get("do_potwierdzenia") or {}).items()]
                              if not errors else [],
                              "hidden": len(brand.get("ukryj") or []) if not errors else 0,
                              "warnings": _brand_warnings(studio)}
                    if exists else None}
    return out


def _brand_warnings(studio):
    """Ostrzeżenia marka.json (nieznane klucze: pomijane, filmy się nagrywają)."""
    try:
        return film.brand_warnings(film._load_json(os.path.join(studio, film.BRAND)))[:3]
    except (OSError, ValueError):
        return []


def _song_source(zrodlo, name):
    """Licencja podkładu z „zrodlo” marki (wpis panelu: „muzyka <plik>: <skąd i licencja>”) albo ""."""
    m = re.search(r"muzyka %s: ([^;]{1,200})" % re.escape(name), str(zrodlo or ""))
    return m.group(1).strip() if m else ""


def auto_record():
    """Co minutę: post ze scenariuszem bez filmu albo ze scenariuszem nowszym niż film → nagranie (raz na wersję).
    Jedno nagranie naraz: gdy coś się nagrywa, reszta czeka w kolejce (od najstarszego scenariusza)."""
    rec = get_recorder()
    pokaz = rec.available()
    if not (pokaz or rec.available("objasnienie")):      # objaśnienia nagrywa się z samym ffmpeg
        return
    with rec.lock:
        if rec.busy:
            return
    data, index = load_projects(resolve=False)
    published = published_days(data["tasks"], index)
    with rec.lock:
        busy = set(os.path.realpath(b) for b in rec.busy)
    now = datetime.datetime.now()
    for _pid, _n, pf in _post_dirs(index):
        st = film.read_state(pf)
        if os.path.realpath(pf) in busy:
            continue
        # za długo albo osierocone na tym hoście (proces nie żyje, po FILM_GRACE s): od razu błąd, żeby kolejka
        # nie stała do film.TIMEOUT + 60 s, a stan w panelu („przerwane”) zgadzał się z kolejką
        err = FILM_STALE if film_stale(st, now) else FILM_ORPHAN if film_orphan(st, now) else ""
        if err:
            keep = {"scenario": st["scenario"]} if "scenario" in st else {}
            try:
                film.write_state(pf, state="error", error=err, **keep)
            except OSError:
                pass
    for _pid, n, pf, mt in film_queue(index, published=published, skip=quiet_projects(data)):
        try:
            if not pokaz and film.describe(pf)["kind"] == "pokaz":     # pokaz czeka na maszynę z Playwright
                continue
            film.write_state(pf, state="queued", scenario=mt)
            res = rec.start(pf, n)
        except Exception as e:  # noqa: BLE001
            res = (500, "%s: %s" % (type(e).__name__, e))
        # start nie ruszył (np. wyścig z dostępnością nagrywarki): stan „queued” ze scenario tej wersji zniknąłby
        # z panelu bez śladu; zapisujemy błąd (scenario zostaje: tej wersji Automat nie powtarza w kółko,
        # „Nagraj ponownie” w panelu tak)
        if res and res[0] >= 400:
            st = film.read_state(pf)
            if st.get("state") == "queued":
                try:
                    film.write_state(pf, state="error", error="nagranie nie ruszyło: %s" % str(res[1])[:200],
                                     scenario=mt)
                except OSError:
                    pass
        with _films_lock:
            _films_cache["at"] = 0.0
        return


def film_orphan(st, now=None):
    """„running” tego hosta, którego nie nagrywa żywy proces (nie inny żywy PID; wołający sprawdza, że ten proces
    go nie nagrywa), starsze niż FILM_GRACE s: nagranie przerwane."""
    if st.get("state") != "running" or not st.get("host") or film_elsewhere(st):
        return False          # bez host (stan sprzed tej wersji) nie wiadomo, czyj to proces: zostaje film_stale
    at = _iso(st.get("at"))
    now = now or datetime.datetime.now()
    return at is not None and now - at > datetime.timedelta(seconds=FILM_GRACE)


_auto_rec = {"error": "", "logged": None}


def auto_record_loop():
    """Automat nagrań co minutę. Błąd jest logowany (raz na zmianę treści) i widoczny w Teraz (activity.error),
    a nie połykany po cichu."""
    while True:
        time.sleep(60)
        try:
            auto_record()
            _auto_rec["error"] = ""
        except Exception as e:  # noqa: BLE001
            msg = "%s: %s" % (type(e).__name__, e)
            _auto_rec["error"] = msg[:200]
            if msg != _auto_rec["logged"]:
                _auto_rec["logged"] = msg
                import traceback
                print("auto_record:", file=sys.stderr)
                traceback.print_exception(type(e), e, e.__traceback__)


def story_problem(folder):
    """Powód, dla którego Story nie wyjdzie przez API (kontrola.story_problem), albo "" (okno „Wyślij”)."""
    if not folder:
        return "Story: brak posta"
    try:
        import kontrola
        return kontrola.story_problem(folder)
    except ImportError:
        return "Story: brak modułu kontroli"


def get_publisher():
    """Publikacja postów (publikacja.py); jedna na proces."""
    global _publisher
    with _agents_lock:
        if _publisher is None:
            _publisher = publikacja.Publisher(load_projects, _write_lock, projekt, task_post, post_info, post_image,
                                              notify=lambda text, link="#marketing": get_agents()._send_ntfy(text, link))
            _publisher.after = _read_results_now
        return _publisher


_wyniki = {"obj": None}
_meta_analiza = {"obj": None}


def get_meta_analiza():
    """Analiza Meta (meta_analiza.py): magazyn ~/dane/meta-analiza i skrzynka wysyłek z Maca; jeden na proces."""
    with _agents_lock:
        if _meta_analiza["obj"] is None:
            _meta_analiza["obj"] = meta_analiza.MetaAnaliza(load_projects)
        return _meta_analiza["obj"]




def get_wyniki():
    """Wyniki marketingu (wyniki.py): dziennik klientów, odczyt postów i reklam; jeden na proces."""
    with _agents_lock:
        if _wyniki["obj"] is None:
            _wyniki["obj"] = wyniki.Wyniki(load_projects, _write_lock, projekt, task_post,
                                           notify=lambda text, link="#marketing": get_agents()._send_ntfy(text, link),
                                           publisher=get_publisher)
            base = (os.environ.get("PANEL_PUBLIC_URL", "").strip() or publikacja.PUBLIC_URL or
                    drive.REDIRECT_URI.rsplit("/api/", 1)[0]).rstrip("/")
            _wyniki["obj"].konta = konta.Konta(get_publisher, google_client=lambda: get_drive().own_client(), base_url=base)
        return _wyniki["obj"]


# kanał zadania (pole kanał) → platforma pakietu udostępnienia; skróty jak CHAL w panel.html
SHARE_CHANNELS = {"instagram": r"instagram|insta|\big\b", "facebook": r"facebook|\bfb\b|reels|rolki",
                  "linkedin": r"linkedin|\bli\b", "tiktok": r"tiktok|\btt\b"}


def post_share(body):
    """POST /api/udostepnij {id, title, platforma}: pakiet posta dla rozszerzenia Chrome (udostepnij.py).
    (kod, błąd, {path, token, url, platform, handle, files, warning}). Publikuje właściciel na stronie platformy."""
    platform = str(body.get("platforma") or "instagram").lower()
    if platform not in udostepnij.PLATFORMS:
        return 400, "Nieznana platforma: %s." % platform[:30]
    name = udostepnij.PLATFORMS[platform]["name"]
    t, data, folder = _find_task(body.get("id", ""), body.get("title", ""))
    if t is None:
        return folder
    channel = str(t.get("channel") or "").lower()
    if t.get("kind") != "publikacja" or not re.search(SHARE_CHANNELS[platform], channel):
        return 400, "To nie jest publikacja z kanałem %s." % name
    pf = find_post(t["project"], str(t.get("date") or "")[:10], t["id"])
    if not pf:
        return 404, "Nie ma przygotowanego posta na dzień publikacji."
    info = post_info(pf)
    film = publikacja.Publisher.film(pf)
    if platform == "tiktok":                # osobny film na TikToka, gdy jest (licencja muzyki z Meta nie obejmuje TikToka)
        film = publikacja.Publisher.tiktok_film(pf) or film
    files = udostepnij.media(pf, film, post_image(pf) if info.get("image") else None, platform)
    if not files and udostepnij.PLATFORMS[platform]["media"]:
        return 409, ("Post nie ma filmu. TikTok wymaga filmu." if platform == "tiktok" else
                     "Post nie ma grafiki, zdjęć ani filmu. %s wymaga zdjęcia albo filmu." % name)
    proj = next((p for p in data.get("projects") or [] if p.get("id") == t["project"]), {})
    handle = str(proj.get(platform) or "")
    text = udostepnij.caption(info, platform)
    token = SHARES.create(t["title"], text, files, handle, platform)
    warning = "" if handle else ("Karta projektu nie ma pola %s: (profil albo strona), więc rozszerzenie nie "
                                 "sprawdzi, czy wybrane jest właściwe konto." % platform)
    url = udostepnij.compose_url(platform, bool(film), bool(re.search(r"reels|rolki", channel)), text)
    return 200, "", {"path": "/udostepnij/" + token, "token": token, "url": url, "platform": platform,
                     "handle": handle, "files": len(files), "warning": warning}


def instagram_share(body):
    """POST /api/instagram/udostepnij {id, title}: dawna trasa, to samo co /api/udostepnij z platformą instagram."""
    return post_share(dict(body, platforma="instagram"))


def _post_project_name(pid):
    data, _ = load_projects(resolve=False)
    p = next((x for x in data["projects"] if x["id"] == pid), {})
    return p.get("alias") or p.get("name") or pid


def graphic_state(pid, day, tid="", code=""):
    """GET /api/post/warianty: warianty, obrazy do wyboru, zlecenia Codex i stan Codexa dla edytora posta.
    kod (reklama Meta na osi czasu): folder reklamy jak /api/reklama/grafika (post_or_ad_folder)."""
    folder = post_or_ad_folder(pid, day, code, tid) if code else find_post(pid, day, tid)
    if not folder:
        return 404, "Nie ma posta na ten dzień.", {}
    names = grafiki.variants(folder)
    out = {"folder": os.path.basename(folder), "variants": [{"name": n, "at": int(os.path.getmtime(os.path.join(folder, n)))}
                                                             for n in names],
           "inputs": [{"name": n, "at": int(os.path.getmtime(os.path.join(folder, n)))} for n in grafiki.inputs(folder)],
           "image": os.path.isfile(os.path.join(folder, "grafika.png")),
           "photos": udostepnij.photos(folder), "max": grafiki.INPUTS_MAX}
    m = get_agents()
    m.refresh_tools()
    try:
        grafiki.chat_settle(folder, m.graphic_live)
    except OSError as e:
        print("rozmowa o grafice: %s" % e, file=sys.stderr)
    out.update(tool=m.graphic_tool(), runs=m.graphic_runs(pid, day), chat=grafiki.chat_public(folder))
    return 200, "", out


def graphic_order(body):
    """POST /api/post/grafika-codex {project, date, polecenie, tryb: zachowaj | nowa, zrodlo: grafika.png | zdjęcie}:
    polecenie w rozmowie o grafice. Przy oczekującej wersji Codex poprawia ją (zrodlo bez znaczenia)."""
    pid, day = str(body.get("project") or ""), str(body.get("date") or "")
    folder = find_post(pid, day, str(body.get("id") or ""))
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    post_image(folder)                       # grafika.svg → grafika.png, żeby było co poprawiać
    return get_agents().run_graphic(pid, day, folder, body.get("polecenie", ""), str(body.get("tryb") or "zachowaj"),
                                    str(body.get("zrodlo") or ""), _post_project_name(pid))


def graphic_variant(body):
    """POST /api/post/wariant {project, date, name, akcja}: oczekująca wersja z rozmowy: akceptuj | odrzuc | karuzela;
    dowolny wariant: grafika | usun. kod: wariant grafiki reklamy (folder jak /api/reklama/grafika)."""
    pid, day, tid, code = (str(body.get(k) or "") for k in ("project", "date", "id", "kod"))
    folder = post_or_ad_folder(pid, day, code, tid) if code else find_post(pid, day, tid)
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    do = {"akceptuj": grafiki.accept, "odrzuc": grafiki.reject, "karuzela": grafiki.to_carousel,
          "grafika": grafiki.use_as_graphic, "usun": grafiki.remove}.get(str(body.get("akcja") or ""))
    if do is grafiki.use_as_graphic and body.get("zostaw"):       # okno publikacji: przełączanie wariantów
        do = lambda folder, name: grafiki.use_as_graphic(folder, name, keep=True)
    if not do:
        return 400, "Nieznana akcja."
    with _write_lock:
        try:
            out = do(folder, str(body.get("name") or ""))
            if str(body.get("akcja") or "") == "grafika" and out and out[0] == 200:
                choose_variant_text(folder, str(body.get("name") or ""))
            return out
        except OSError as e:
            return 500, "Nie zapisano zmiany: %s." % (e.strerror or e)


def get_agents():
    """Jeden zarządca uruchomień na proces; powstaje przy pierwszym użyciu (eksport podglądu go nie potrzebuje)."""
    global _agents
    with _agents_lock:
        if _agents is None:
            _agents = agents.Manager(load_projects, _write_lock, projekt)
            _agents.site.secret = _derive("panel-podglad").encode("ascii")   # adresy podglądu trwają po restarcie
            _agents.cancel_hook = cancel_task
            # Drive części projektu: własny folder, inaczej Drive projektu głównego (np. cały dysk)
            _agents.drive_mount = lambda pid, folder: get_drive().mount_path(pid) or get_drive().mount_path(drive_parent(pid))
            _agents.counts_hook = cached_counts
            _agents.answer_hook = answer_question    # „Odpowiedź na pytanie:” z rozmów: ta sama droga co przycisk
            _agents.post_context = post_chat_context  # „Porozmawiaj o poście”: post.md, grafiki, recenzje
        return _agents


_fields = None
_fields_lock = threading.Lock()


def get_fields():
    """Propozycje pól formularza zadań właściciela (pola.py); model przez zarządcę agentów."""
    global _fields
    with _fields_lock:
        if _fields is None:
            m = get_agents()
            _fields = pola.Fields(m.runs_dir, lambda: load_projects(resolve=False),
                                  lambda pid: load_projects(resolve=False)[1].get(pid), m.ask_fields, _write_lock)
        return _fields


_versions = None
_versions_lock = threading.Lock()


def get_versions():
    """Wersje panelu (wersje.py): z historii git produkcji, listy zmian w wersje.json obok stanu uruchomień."""
    global _versions
    with _versions_lock:
        if _versions is None:
            repo = os.environ.get("PANEL_WERSJE_REPO", "").strip() or PROD_REPO   # inne repozytorium: podgląd, testy
            _versions = wersje.Versions(repo, os.path.join(get_agents().runs_dir, "wersje.json"))
        return _versions


def cached_counts():
    """Liczby spraw z ostatniej odpowiedzi /api/data (te same, które widzi panel) albo None, gdy jeszcze jej nie ma."""
    with _data_lock:
        body = _data_cache["body"]
    try:
        d = json.loads(body) if body else None
    except ValueError:
        d = None
    return {k: d[k] for k in projekt.OWNER_COUNT_KEYS if k in d} if isinstance(d, dict) else None


# ---------- okno publikacji: recenzja właściciela, kontrola jakości, rozmowa o poście (kontrola.py) ----------
def _pub_task(pid, tid):
    """(zadanie publikacji albo reklamy z osi, dane, index) po id; (None, …) gdy nie ma."""
    data, index = load_projects(resolve=False)
    t = next((x for x in data["tasks"] if x["id"] == str(tid or "") and x["project"] == str(pid or "")), None)
    if t:
        t = dict(t, date=resolve_date(t.get("date") or ""))
    return t, data, index


def post_sent(pid, tid, folder, t=None):
    """Wysłana wersja posta (wyslane.py): zapis z wyslane.json, a gdy pola zadania mówią „wysłane”, a folder ma jeszcze
    warianty albo nie ma zapisu, najpierw porządek (warianty do stare/). None: publikacja nie jest wysłana."""
    if t is None:
        t = _pub_task(pid, tid)[0]
    if not t or not folder or t.get("kind") != "publikacja":
        return None
    with _write_lock:
        try:
            return wyslane.ensure(folder, t, post_info(folder), publikacja.caption)
        except OSError:
            return wyslane.read(folder)


def migrate_sent():
    """Przy starcie panelu: wysłane i zaplanowane posty bez wyslane.json albo z wariantami porządkuje wyslane.migrate
    (pliki tylko się przenoszą do stare/). [(id publikacji, folder, archiwum)]."""
    try:
        data, index = load_projects(resolve=False)
    except (OSError, ValueError):
        return []
    tasks = [dict(t, date=resolve_date(t.get("date") or "")) for t in data["tasks"] if t.get("kind") == "publikacja"]
    with _write_lock:
        return wyslane.migrate(tasks, lambda t: find_post(t["project"], str(t.get("date") or "")[:10], t["id"], data, index),
                               post_info, publikacja.caption)


def post_state(pid, day, tid):
    """GET /api/post/stan: twarda kontrola grafiki po miejscach publikacji, wynik kontroli modelem (kontrola.md),
    recenzje tej publikacji. (kod, błąd, dane)."""
    t, data, index = _pub_task(pid, tid)
    if not t:
        return 404, "Nie ma tej publikacji.", {}
    day = str(t.get("date") or day or "")[:10]
    folder = find_post(pid, day, tid, data, index)
    cards = _cards(index, pid)
    out = {"grafika": [], "kontrola": None, "recenzje": kontrola.reviews_of(cards, day, t["title"])[-3:] if cards else []}
    if folder:
        try:
            out["grafika"] = kontrola.check_post(folder, t.get("channel") or "")
        except (OSError, ValueError) as e:
            out["grafika"] = [{"miejsce": "", "ok": False, "opis": "Nie udało się sprawdzić grafiki: %s" % e}]
        out["kontrola"] = kontrola.read_review(folder)
        out["folder"] = "posty/" + os.path.basename(folder)
    return 200, "", out


def post_remove(body):
    """POST /api/post/usun {project, id}: „Usuń treść” w oknie publikacji. Folder posta przechodzi do stare/ w karcie
    projektu (stare/posty/<nazwa>, przy zajętej nazwie z -2, -3…), wiersz publikacji: [-] … | anulowano: <dziś> |
    powód: usunięte przez właściciela. Nic nie kasuje; plan publikacji (zaplanowane:) znika z wiersza."""
    pid, tid = str(body.get("project") or ""), str(body.get("id") or "")
    t, data, index = _pub_task(pid, tid)
    if not t or t.get("kind") != "publikacja" or t.get("row") == "reklama":
        return 404, "Nie ma tej publikacji."
    if t.get("state") == "done":
        return 409, "Ten post jest już opublikowany. Usuń go w aplikacji Facebook albo Instagram."
    if t.get("state") == "cancelled":
        return 409, "Ta publikacja jest już anulowana."
    folder = find_post(pid, str(t.get("date") or "")[:10], tid, data, index)
    cards = _cards(index, pid)
    if folder and cards:
        pubs = [dict(x, date=resolve_date(x.get("date") or "")) for x in data["tasks"] if x["project"] == pid
                and x.get("kind") == "publikacja" and x["id"] != tid and x.get("state") not in ("done", "cancelled")]
        others = [x["title"] for x in pubs if post_folders({"tasks": [x]}, index, pid).get(x["id"]) == folder]
        if others:
            return 409, "Ten folder posta ma też publikacja „%s”. Nic nie przeniosłem." % others[0][:80]
    root = index.get(pid)
    with _write_lock:
        if (t.get("detail") or {}).get("scheduled"):
            projekt.set_detail(root, t["file"], t["line"], t["title"], "zaplanowane", "")
        ok = projekt.change_cancellation(root, t["file"], t["line"], t["title"], True, "usunięte przez właściciela")
        if not ok:
            return CONFLICT
        moved = ""
        if folder and cards and os.path.isdir(folder):
            dest_dir = os.path.join(cards, "stare", "posty")
            os.makedirs(dest_dir, exist_ok=True)
            name, dest, n = os.path.basename(folder), os.path.join(dest_dir, os.path.basename(folder)), 1
            while os.path.exists(dest):
                n += 1
                dest = os.path.join(dest_dir, "%s-%d" % (name, n))
            os.rename(folder, dest)
            moved = os.path.relpath(dest, cards)
    data_invalidate()
    return 200, "", {"moved": moved}


def _read_results_now(t):
    """Po udanej publikacji z panelu: odczyt wyników tej publikacji z API od razu (wyniki.organic_tick only=id),
    w tle; link do posta jest już w stan.json publikatora, więc „Połącz z postem” nie jest potrzebne."""
    def run():
        try:
            data, index = load_projects(resolve=False)
            get_wyniki().organic_tick(data, index, only=t.get("id", ""))
        except Exception:  # noqa: BLE001  (wątek w tle)
            pass
    threading.Thread(target=run, daemon=True).start()


REVIEW_NOTE_MIN = 15     # znaków uwagi przy „Tak”, od których agent ją wprowadza


def post_review(body):
    """POST /api/post/recenzja {project, id, ocena: tak|popraw|odrzuc, dlaczego}: wiersz w marketing/recenzje.md,
    przy „odrzuc” wpis w DECYZJE.md, przy „popraw” zadanie agenta „Popraw post na …” (fix_post)."""
    pid, tid = str(body.get("project") or ""), str(body.get("id") or "")
    ocena, why = str(body.get("ocena") or ""), re.sub(r"\s+", " ", str(body.get("dlaczego") or "")).strip()
    if ocena not in kontrola.OCENY:
        return 400, "Wybierz ocenę."
    if ocena != "tak" and len(why) < 3:
        return 400, "Napisz jednym zdaniem, dlaczego."
    if len(why) > 300:
        return 400, "Dlaczego: najwyżej 300 znaków."
    t, data, index = _pub_task(pid, tid)
    if not t:
        return 404, "Nie ma tej publikacji."
    cards = _cards(index, pid)
    day = str(t.get("date") or "")[:10]
    today = datetime.date.today().isoformat()
    extra = {}
    # „Tak, w tę stronę” z uwagami (właściciel 10.12: uwaga przy „Tak” nie trafiła do agenta): też zadanie poprawki
    note = why if ocena == "popraw" else ("Kierunek dobry, zachowaj styl. Uwagi właściciela: " + why
                                           if ocena == "tak" and len(why) >= REVIEW_NOTE_MIN else "")
    if note:
        res = fix_post({"project": pid, "date": day, "id": tid, "uwaga": note})
        if res[0] != 200:
            return res[0], res[1]
        extra = res[2] if len(res) > 2 else {}
    try:
        with _write_lock:
            line = kontrola.add_review(cards, day, t["title"], ocena, why, today, projekt.write_atomic)
            if ocena == "odrzuc":
                kontrola.add_decision(cards, day, t["title"], why, today, projekt.write_atomic)
    except OSError as e:
        return 500, "Nie zapisano recenzji: %s" % e
    return 200, "", dict(extra, line=line)


def post_check(body):
    """POST /api/post/sprawdz {project, date, id}: zadanie agenta (claude) „Sprawdź post na …”: ocena tekstu i grafiki
    według STYL.md, KARTA.md i marketing/recenzje.md, wynik w kontrola.md w folderze posta. Uruchamia od razu."""
    pid, tid = str(body.get("project") or ""), str(body.get("id") or "")
    t, data, index = _pub_task(pid, tid)
    if not t:
        return 404, "Nie ma tej publikacji."
    day = str(t.get("date") or body.get("date") or "")[:10]
    folder = find_post(pid, day, tid, data, index)
    if not folder:
        return 404, "Nie ma posta na ten dzień."
    stop = project_stopped(pid, data)
    if stop:
        return 409, stop
    title = projekt._clean("Sprawdź post na %s: %s" % (day, t["title"]), 120)
    if any(x["project"] == pid and x["title"] == title and x["state"] not in projekt.CLOSED_TASK_STATES for x in data["tasks"]):
        return 409, "Kontrola tego posta już czeka albo trwa."
    detail = post_check_detail(folder, t.get("channel") or "", index[pid])
    try:
        with _write_lock:
            get_agents()._add_task(index[pid], pid, title, {"executor": "claude", "machine": "cloud",
                                                            "date": datetime.date.today().isoformat()}, detail)
    except (ValueError, OSError, StopIteration) as e:
        return 409, "Nie dodano zadania: %s" % e
    started = False
    try:
        data, _ = load_projects()
        x = next((x for x in data["tasks"] if x["project"] == pid and x["title"] == title and x["state"] not in projekt.CLOSED_TASK_STATES), None)
        if x:
            started = get_agents().run_task(x["id"], x["title"])[0] == 200
    except Exception:  # noqa: BLE001
        pass
    return 200, "", {"title": title, "started": started}


def post_check_detail(folder, channel, proj):
    """Szczegóły zadania „Sprawdź post na …” (agents.post_detail kończy się tą samą kontrolą)."""
    rel = "posty/" + os.path.basename(folder)
    cards = os.path.dirname(os.path.realpath(os.path.join(proj, "KARTA.md")))
    refs = [rel + "/post.md"] + [rel + "/" + n for n in ("grafika.png", "grafika-story.png") if os.path.isfile(os.path.join(folder, n))]
    refs += [n for n in ("KARTA.md", "STYL.md", "marketing/STYL.md", kontrola.REVIEW_FILE) if os.path.isfile(os.path.join(cards, n))]
    return {"cel": "kontrola posta %s przed wysłaniem: %s" % (rel, agents.POST_CHECK_GOAL),
            "gotowe gdy": "w %s/kontrola.md %s; post.md i grafik nie zmieniasz" % (rel, agents.POST_CHECK_FILE)
                          + "; twarda kontrola grafiki: python3 %s %s \"%s\"" % (os.path.join(HERE, "kontrola.py"), folder, channel),
            "materiał": refs}


def post_chat_context(task, data, index):
    """Kontekst publikacji dla Rozmowy w projekcie („Porozmawiaj o poście”): folder, kanały, post.md, grafiki,
    ostatnie recenzje i co wolno zmienić. Wiersze tekstu albo []."""
    pid = task["project"]
    day = resolve_date(task.get("date") or "")[:10]
    try:
        folder = find_post(pid, day, task["id"], data, index)
    except (OSError, ValueError):
        folder = None
    if not folder:
        return []
    lines = ["Post tej publikacji: %s (dzień %s, kanały: %s)." % (folder, day, task.get("channel") or "brak")]
    files = [n for n in sorted(os.listdir(folder)) if re.search(r"\.(png|jpe?g|mp4|mov|svg)$", n, re.I)]
    if files:
        lines.append("Pliki grafiki i filmu: " + ", ".join(files[:20]) + ".")
    try:
        with open(os.path.join(folder, "post.md"), encoding="utf-8", errors="replace") as f:
            lines += ["Tekst z post.md:", f.read(4000).strip()]
    except OSError:
        lines.append("post.md jeszcze nie ma.")
    cards = _cards(index, pid)
    rev = kontrola.reviews_of(cards, day, task["title"])[-3:] if cards else []
    rev = rev or (kontrola.read_reviews(cards)[-3:] if cards else [])          # inne posty: ogólny kierunek
    if rev:
        lines.append("Ostatnie recenzje właściciela (%s):" % kontrola.REVIEW_FILE)
        lines += ["- %s %s: %s%s" % (r["data"], r["tytul"], r["ocena"], (" (" + r["dlaczego"] + ")") if r["dlaczego"] else "") for r in rev]
    lines.append("Na prośbę właściciela zmieniasz post.md i grafiki tylko w tym folderze; grafikę po zmianie sprawdź: "
                 "python3 %s %s. Nic nie publikujesz." % (os.path.join(HERE, "kontrola.py"), folder))
    return lines


# Wiadomość w rozmowie: 2000 znaków w JSON z \uXXXX (np. polskie litery, emoji) przekracza 4 KB.
CHAT_BODY = 32 * 1024
STRATEGY_BODY = 192 * 1024     # edycja pliku strategii (wygląd grafik, recenzje) w jednym zapisie
WRITES = {"/api/task/cancel": cancel_task, "/api/task/restore": lambda b: cancel_task(b, cancel=False),
          "/api/task/skip-cancelled-dependency": skip_cancelled_dependency,
          "/api/task/state": lambda b: change_task(b), "/api/task/update": lambda b: update_task(b),
          "/api/task/count": lambda b: count_task(b),
          "/api/task/close-checked": lambda b: close_checked(b),
          "/api/task/detail": lambda b: update_detail(b), "/api/reklama/draft": lambda b: ad_draft(b),
          "/api/task/finish": lambda b: finish_task(b), "/api/task/pola": lambda b: task_fields(b),
          "/api/task/add": lambda b: add_task(b), "/api/stage/update": lambda b: update_stage(b),
          "/api/campaign/update": lambda b: update_campaign(b),
          "/api/strategia": strategy_save, "/api/strategia/rozmowa": strategy_chat,
          "/api/campaign/new": lambda b: create_campaign(b),
          "/api/project/add": lambda b: add_project(b), "/api/project/remove": lambda b: remove_project(b),
          "/api/project/meta": lambda b: update_meta(b),
          "/api/github/stan": lambda b: github_state(b), "/api/github/wyslij": lambda b: github_push(b),
          "/api/github/usun-kopie": lambda b: github_remove(b),
          "/api/repo/zatwierdz": lambda b: repo_change(b, "commit"),
          "/api/repo/odloz": lambda b: repo_change(b, "stash"),
          "/api/repo/przywroc": lambda b: repo_change(b, "restore"),
          "/api/agent/rownolegle": lambda b: get_agents().set_parallel(b.get("value")),
          "/api/agent/run": lambda b: get_agents().run_task(b.get("id", ""), b.get("title", "")),
          "/api/strona/zbuduj": lambda b: get_agents().site.build_api(b.get("project", "")),
          "/api/strona/uwaga": lambda b: get_agents().site.add_note(b),
          "/api/strona/koncepcja": lambda b: get_agents().site.concept(b),
          "/api/odbior/popraw": lambda b: get_agents().review_fix(b.get("id", ""), b.get("title", ""), b.get("text", ""),
                                                                  b.get("pins")),
          "/api/odbior/akceptuj": lambda b: get_agents().review_accept(b.get("id", ""), b.get("title", ""),
                                                                       b.get("variants")),
          "/api/drive/start": lambda b: get_drive().start(b.get("project", ""), b.get("link", "")),
          "/api/drive/finish": lambda b: get_drive().finish(b.get("project", ""), b.get("url", "")),
          "/api/drive/montuj": lambda b: get_drive().mount(b.get("project", "")),
          "/api/drive/anuluj": lambda b: get_drive().cancel(b.get("project", "")),
          "/api/drive/odlacz": lambda b: get_drive().disconnect(b.get("project", "")),
          "/api/post/zlec": lambda b: assign_publication(b),
          "/api/drive/klient": lambda b: get_drive().save_client(b),
          "/api/drive/konto/start": lambda b: get_drive().start_account(b.get("label", ""),
                                                                         b.get("account", ""), b.get("returnTo", ""),
                                                                         b.get("project", "")),
          "/api/drive/konto/finish": lambda b: get_drive().finish_account(b.get("url", ""), b.get("project", "")),
          "/api/drive/konto/anuluj": lambda b: get_drive().cancel_account(b.get("project", "")),
          "/api/drive/konto/przypisz": lambda b: get_drive().assign_account(b.get("project", ""),
                str(b.get("account") or ""), b.get("confirmed")),
          "/api/drive/konto/odlacz": lambda b: get_drive().unassign_account(b.get("project", ""),
                str(b.get("account") or "")),
          "/api/drive/konto/migracja": lambda b: get_drive().retry_migration(),
          "/api/drive/konto/usun": lambda b: get_drive().remove_account(b.get("account", "")),
          "/api/drive/wybierz": lambda b: get_drive().choose(b.get("project", ""), b.get("account", ""),
                                                             b.get("folder", ""), b.get("path", "")),
          "/api/project/chat": lambda b: get_agents().project_chat_send(
              b.get("project", ""), b.get("message", ""), str(b.get("task") or ""), b.get("execute") is True,
              b.get("attach") if isinstance(b.get("attach"), dict) else None, b.get("spoken") is True),
          "/api/asystent": lambda b: get_agents().assistant_send(b.get("message", ""), b.get("view", ""),
                                                                 b.get("open", "")),
          "/api/asystent/nowa": lambda b: get_agents().assistant_reset(),
          "/api/asystent/karty": lambda b: get_agents().assistant_cards_post(b),
          "/api/asystent/glos/start": lambda b: get_agents().voice_warm(),
          "/api/agent/pm": lambda b: get_agents().run_pm(),
          "/api/wdroz": lambda b: start_deploy(b),
          "/api/agent/limity": lambda b: get_agents().run_limits(),
          "/api/agent/check": lambda b: get_agents().run_check(b.get("tool", "claude")),
          "/api/agent/stop": lambda b: get_agents().stop(b.get("id", "")),
          "/api/agent/restart": lambda b: get_agents().restart_run(b.get("id", "")),
          "/api/film/nagraj": record_film,
          "/api/film/konto": film_account,
          "/api/post/popraw": fix_post,
          "/api/post/recenzja": post_review,
          "/api/post/usun": post_remove,
          "/api/post/sprawdz": post_check,
          "/api/scenariusz/przygotuj": script_prepare,
          "/api/scenariusz/popraw": script_fix,
          "/api/scenariusz/tekst": script_text,
          "/api/scenariusz/stan": script_state,
          "/api/post/tekst": post_set_text,
          "/api/film/zmien": film_change,
          "/api/studio/popros": studio_request,
          "/api/studio/ustaw": studio_settings,
          "/api/studio/usun": studio_remove_music,
          "/api/publikacja/facebook": lambda b: get_publisher().connect_facebook(b),
          "/api/publikacja/linkedin": lambda b: get_publisher().connect_linkedin(b),
          "/api/publikacja/strona": lambda b: get_publisher().map_page(b),
          "/api/publikacja/odlacz": lambda b: get_publisher().disconnect(b),
          "/api/publikacja/plan": lambda b: get_publisher().plan(b),
          "/api/publikacja/anuluj": lambda b: get_publisher().cancel(b),
          "/api/instagram/udostepnij": instagram_share,
          "/api/udostepnij": post_share,
          "/api/post/grafika-codex": graphic_order,
          "/api/post/wariant": graphic_variant,
          "/api/agent/merge": lambda b: get_agents().merge(b.get("id", ""), b.get("project", ""), b.get("branch", "")),
          "/api/agent/automat": lambda b: get_agents().set_automat(b.get("enabled")),
          "/api/agent/login": lambda b: get_agents().open_login(b.get("tool", "claude")),
          "/api/agent/recheck": lambda b: get_agents().recheck_login(),
          "/api/agent/login-code": lambda b: get_agents().submit_login_code(b.get("code", "")),
          "/api/question/answer": lambda b: answer_question(b),
          "/api/session/logout-all": lambda b: logout_all(b),
          "/api/plan/ask": lambda b: get_agents().run_plan(b.get("text", "")),
          "/api/plan/accept": lambda b: get_agents().accept_plan(b.get("id", ""), b.get("ids"))}
WRITES.update({k: (lambda key: lambda b: get_wyniki().post(key, b))(k) for k in wyniki.WRITE_PATHS})
# Marketing: silnik (marketing/api.py): zapisy POST /api/marketing/* (ciało do 192 KB), GET w do_GET, światło w /api/data
marketing_api.polacz(load_projects, _write_lock, projekt.write_atomic, project_file, lambda name: globals().get(name))
WRITES.update(marketing_api.writes())


def meta_odczyt_teraz(body):
    """POST /api/meta-analiza/odczyt {project}: odczyt Meta z serwera od razu (wariant B), w tle."""
    pid = str((body or {}).get("project") or "")
    _, known = get_meta_analiza()._source()
    if pid not in known:
        return 404, "Nie ma takiego projektu."
    return meta_odczyt.odczytaj_teraz(pid)


WRITES["/api/meta-analiza/odczyt"] = meta_odczyt_teraz


def pm_note(sample):
    """Najnowsza notatka PM z ../raporty/RRRR-MM-DD.md; przy danych przykładowych notatka przykładowa."""
    if not sample:
        files = sorted(f for f in glob.glob(os.path.join(NOTES, "*.md"))
                       if re.match(r"^\d{4}-\d\d-\d\d\.md$", os.path.basename(f)))
        if files:
            text = projekt.read(files[-1])
            if text and text.strip():
                try:
                    at = datetime.datetime.fromtimestamp(os.path.getmtime(files[-1])).isoformat(timespec="seconds")
                except OSError:
                    at = None
                return {"date": os.path.basename(files[-1])[:10], "text": text.strip()[:4000], "at": at}
    else:
        text = projekt.read(SAMPLE_NOTE)
        if text and text.strip():
            return {"date": "+0", "text": text.strip()[:4000]}
    return None


def sample_calendar():
    d = load_json(SAMPLE_CAL, {"calendars": [], "events": []})
    cals = {c["id"]: c for c in d.get("calendars", [])}
    events = []
    for i, e in enumerate(d.get("events", [])):
        c = cals.get(e.get("calendarId"), {})
        events.append({**e, "id": "przyklad-%d" % i, "allDay": bool(e.get("allDay")),
                       "start": resolve_date(e["start"]), "end": resolve_date(e["end"]),
                       "calendar": c.get("title", ""), "color": c.get("color", "#888888")})
    return {"calendars": d.get("calendars", []), "events": events}


# ---------- kalendarz macOS (EventKit przez pomocnik w build/PanelKalendarz.app) ----------
_cal_lock = threading.Lock()
_cal = {"at": 0.0, "data": {"status": "not_checked"}, "connecting": False}


def _run_helper(prompt):
    """Uruchamia pomocnik przez 'open', bo tylko tak macOS przypisuje zgodę do tej aplikacji."""
    if sys.platform != "darwin":
        return {"status": "unsupported", "error": "Odczyt przez EventKit działa tylko na macOS."}
    if not os.path.isdir(APP):
        return {"status": "no_helper", "error": "Brak pomocnika. Uruchom ./zbuduj-kalendarz.sh"}
    try:
        os.remove(CACHE)
    except OSError:
        pass
    args = ["open", "-W", "-n", "-g", APP, "--args", "--out", CACHE,
            "--back", str(DAYS_BACK), "--ahead", str(DAYS_AHEAD)]
    if not prompt:
        args.append("--no-prompt")
    try:
        subprocess.run(args, timeout=150 if prompt else 25, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"status": "timeout", "error": "Pomocnik kalendarza nie odpowiedział."}
    data = load_json(CACHE, None)
    if data is None:
        return {"status": "error", "error": "Pomocnik nie zwrócił danych."}
    data["readAt"] = datetime.datetime.now().isoformat(timespec="seconds")
    return data


def read_calendar():
    """Zwraca ostatni odczyt, odświeżany najwyżej raz na CAL_TTL sekund. Nigdy nie pyta o zgodę."""
    if _cal["connecting"] or time.time() - _cal["at"] < CAL_TTL:
        return _cal["data"]
    if _cal_lock.acquire(blocking=False):
        try:
            _cal["data"] = _run_helper(prompt=False)
            _cal["at"] = time.time()
        finally:
            _cal_lock.release()
    return _cal["data"]


def connect_calendar():
    """Prosi macOS o zgodę. Okno systemowe czeka na użytkownika do 2 minut."""
    def work():
        with _cal_lock:
            try:
                _cal["data"] = _run_helper(prompt=True)
                _cal["at"] = time.time()
            finally:
                _cal["connecting"] = False
    if not _cal["connecting"]:
        _cal["connecting"] = True
        threading.Thread(target=work, daemon=True).start()


# ---------- „Teraz” w Agentach: filmy, rozmowy o zadaniach, zamknięte zadania, zakończone uruchomienia ----------
ACTIVITY_TTL = 5                      # s: foldery postów czytane najwyżej co tyle (panel pyta co 3 s, gdy coś trwa)
RECENT_HOURS = 24                     # „Ostatnio zrobione”
CLOSED_KEEP = 100
# w podkatalogu katalogu uruchomień: Manager._load bierze *.json z katalogu głównego za rekordy uruchomień
CLOSED_FILE = os.path.join("teraz", "zamkniete.json")
CLOSED_OLD = "zamkniete.json"         # dawne miejsce pliku; przenoszony przy pierwszym odczycie
FILM_INTERRUPTED = "nagrywanie przerwane przy restarcie panelu"
FILM_STALE = "nagrywanie nie skończyło się w limicie czasu (proces przerwany)"
FILM_ORPHAN = "nagrywanie przerwane: proces nagrywarki nie działa"
FILM_GRACE = 60                       # s: świeże „running” bez procesu to zwykle chwila przed wpisaniem do busy
_films_cache = {"at": 0.0, "key": None, "value": [], "error": None}
_films_lock = threading.Lock()
_closed_lock = threading.Lock()
_closed_mem = {}                      # ścieżka pliku -> stan track_closed (readAt: ostatni odczyt, bez zapisu na dysk)


def _recent(at, now, hours=RECENT_HOURS):
    return at is not None and datetime.timedelta(0) <= now - at <= datetime.timedelta(hours=hours)


def _post_dirs(index, need=(film.STATE,)):
    """(projekt, nazwa folderu, ścieżka) folderów posty/<nazwa>/ z co najmniej jednym z plików `need`."""
    for pid, folder in sorted(index.items()):
        base = os.path.join(os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md"))), "posty")
        try:
            names = sorted(os.listdir(base))
        except OSError:
            continue
        for n in names:
            pf = os.path.join(base, n)
            if any(os.path.isfile(os.path.join(pf, x)) for x in need):
                yield pid, n, pf


def _pid_alive(pid):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (PermissionError, OSError):
        return True
    return True


def film_elsewhere(st):
    """Nagranie „running” prowadzone przez inny proces: inny host albo inny żywy proces na tym hoście.
    Stan bez host/pid (sprzed tej wersji) traktujemy jak własny."""
    host, pid = st.get("host"), st.get("pid")
    if not host:
        return False
    if host != film.HOST:
        return True
    return pid != os.getpid() and _pid_alive(pid)


def film_stale(st, now=None):
    """„running” starszy niż film.TIMEOUT + 60 s: nagranie na pewno się skończyło (proces padł, PID przejął
    inny proces albo host nie odpowiada). Traktujemy jak przerwane, żeby nie wstrzymywało kolejki na zawsze."""
    if st.get("state") != "running":
        return False
    at = _iso(st.get("at"))
    now = now or datetime.datetime.now()
    return at is None or now - at > datetime.timedelta(seconds=film.TIMEOUT + 60)


def film_pending(pf, st=None, today=None, published=False):
    """Wersja filmu (film.version: najnowszy mtime scenariusza, szablonu, marki, muzyki, obrazów), gdy post czeka na
    automatyczne nagranie; None, gdy nie czeka. Te same warunki co w auto_record: film starszy niż ta wersja albo
    brak filmu, ta wersja jeszcze nie nagrywana. „running” starszy niż limit nagrania (film_stale) nie wstrzymuje
    kolejki.
    Zmiana samego studia (szablon, marka, muzyka, logo; scenariusz posta starszy niż film) nagrywa od nowa tylko
    posty z dniem od dziś, nieopublikowane i bez filmu wgranego ręcznie: archiwum ma zostać takie, jakie poszło do
    ludzi (studio_stale pokazuje w poście, że film jest starszy niż studio)."""
    mt = film.version(pf)
    if mt is None:
        return None
    fm = publikacja.Publisher.film(pf)
    st = film.read_state(pf) if st is None else st
    if (fm and os.path.getmtime(fm) >= mt) or (st.get("state") == "running" and not film_stale(st)) \
            or st.get("scenario") == mt:
        return None
    if fm and studio_stale(pf, fm) and (published or post_day(pf) < (today or datetime.date.today().isoformat())
                                        or os.path.exists(os.path.join(pf, film.MANUAL))):
        return None
    return mt


def post_day(pf):
    """Dzień posta z nazwy folderu posty/<RRRR-MM-DD>-…; "" gdy nazwa go nie ma."""
    n = os.path.basename(os.path.normpath(pf))[:10]
    return n if POST_DAY.match(n) else ""


def studio_stale(pf, fm=None):
    """Film starszy tylko przez studio: scenariusz i obrazy posta są starsze niż film, a szablon, marka, muzyka albo
    logo nowsze."""
    fm = fm or publikacja.Publisher.film(pf)
    if not fm:
        return False
    sv, v = film.scenario_version(pf), film.version(pf)
    t = os.path.getmtime(fm)
    return sv is not None and v is not None and sv <= t < v


def published_days(tasks, index=None):
    """{(projekt, dzień)} postów opublikowanych: publikacja z kampanii w stanie zrobione. Z index także
    (projekt, nazwa folderu posta) z post_folders: post przeniesiony na inny dzień też jest opublikowany."""
    out, pids = set(), set()
    for t in tasks or []:
        if t.get("kind") == "publikacja" and t.get("state") == "done":
            day = str(resolve_date(t.get("date") or "") or "")[:10]
            if POST_DAY.match(day):
                out.add((t.get("project"), day))
            pids.add(t.get("project"))
    for pid in sorted(p for p in pids if index and p in index):
        try:
            folders = post_folders({"tasks": tasks}, index, pid)
        except (OSError, ValueError):
            continue
        out |= {(pid, os.path.basename(f)) for k, f in folders.items()
                if f and any(t["id"] == k and t.get("state") == "done" for t in tasks)}
    return out


def film_queue(index, today=None, published=None, skip=()):
    """Posty czekające na automatyczne nagranie, najstarszy scenariusz najpierw: [(projekt, folder, ścieżka, mtime)].
    published: {(projekt, dzień)} opublikowanych postów (zmiana studia ich nie nagrywa); skip: projekty pominięte
    (quiet_projects: wstrzymane, wyłączone, backlog)."""
    out = []
    published = published or set()
    for pid, n, pf in _post_dirs(index, (film.SCENARIO,)):
        if pid in skip:
            continue
        try:
            mt = film_pending(pf, today=today, published=(pid, n[:10]) in published or (pid, n) in published)
        except Exception as e:  # noqa: BLE001  (jeden uszkodzony post nie zatrzymuje kolejki pozostałych)
            _film_skip(pf, e)
            continue
        if mt is not None:
            out.append((pid, n, pf, mt))
    out.sort(key=lambda x: (x[3], x[2]))
    return out


_film_bad = {}


def _film_skip(pf, e):
    """Błąd jednego folderu posta: zapamiętany (film_activity pokazuje go jako pozycję „film: błąd”), w logu raz."""
    msg = "%s: %s" % (type(e).__name__, e)
    if _film_bad.get(pf) != msg:
        print("film (%s): %s" % (pf, msg), file=sys.stderr)
    _film_bad[pf] = msg


def _post_title(pf, n):
    text = projekt.read(os.path.join(pf, "post.md")) or ""
    for line in text.split("\n"):
        if line.startswith("# "):
            return projekt._clean(line[2:].strip() or n, 160)
    return projekt._clean(n, 160)


def film_activity(index, now=None, busy=(), queue=False, published=None, skip=()):
    """Filmy z .film-stan.json folderów posty/: nagrywane teraz, czekające w kolejce Automatu nagrań oraz nagrane
    albo z błędem w ostatnich 24 h.

    „running” jest pokazywane, gdy nagrywa ten proces (busy) albo inny proces według host/pid w stanie
    (film_elsewhere, najwyżej film.TIMEOUT od startu). Osierocone „running” tego hosta (proces nie żyje, starsze niż
    FILM_GRACE s, z 24 h) pokazujemy jako błąd FILM_ORPHAN, żeby nie znikało bez śladu (stanu nie zmieniamy:
    zrobi to auto_record albo mark_interrupted_films).
    queue=True (nagrywarka dostępna): posty ze scenariuszem do nagrania jako „queued”, z pozycją w kolejce
    (auto_record nagrywa je po jednym, od najstarszego scenariusza).
    [{"project", "post", "day", "title", "state", "at", "error", "pos"}], najnowsze najpierw."""
    now = now or datetime.datetime.now()
    busy = set(os.path.realpath(b) for b in busy or ())
    out, seen = [], set()

    def bad(pid, n, pf, e):
        """Jeden folder z błędem odczytu: pozycja „film: błąd” zamiast pustej listy dla wszystkich projektów."""
        out.append({"project": pid, "post": n, "day": n[:10] if POST_DAY.match(n[:10]) else "", "title": n,
                    "state": "error", "at": now.isoformat(timespec="seconds"),
                    "error": ("nie odczytano stanu filmu (%s: %s)" % (type(e).__name__, e))[:200], "pos": 0})

    for pid, n, pf in _post_dirs(index):
        try:
            st = film.read_state(pf)
            state, at = st.get("state"), _iso(st.get("at"))
            err = str(st.get("error") or "")
            if state == "running":
                if os.path.realpath(pf) not in busy and not (
                        film_elsewhere(st) and at is not None
                        and now - at <= datetime.timedelta(seconds=film.TIMEOUT + 60)):
                    if film_elsewhere(st) or at is None or not _recent(at, now) or \
                            now - at <= datetime.timedelta(seconds=FILM_GRACE):
                        continue
                    state, err = "error", FILM_ORPHAN
            elif state not in ("done", "error") or not _recent(at, now):
                continue
            item = {"project": pid, "post": n, "day": n[:10] if POST_DAY.match(n[:10]) else "",
                    "title": _post_title(pf, n), "state": state,
                    "at": at.isoformat(timespec="seconds") if at else "",
                    "error": err[:200], "pos": 0}
        except Exception as e:  # noqa: BLE001
            bad(pid, n, pf, e)
            continue
        seen.add(pf)
        out.append(item)
    if queue:
        for i, (pid, n, pf, mt) in enumerate(film_queue(index, published=published, skip=skip)):
            try:
                at = datetime.datetime.fromtimestamp(mt).replace(microsecond=0).isoformat()
                out.append({"project": pid, "post": n, "day": n[:10] if POST_DAY.match(n[:10]) else "",
                            "title": _post_title(pf, n), "state": "queued", "at": at, "error": "", "pos": i + 1})
            except Exception as e:  # noqa: BLE001
                bad(pid, n, pf, e)
        # posty ze scenariuszem, których kolejka nie odczytała (film_pending rzucił wyjątek)
        names = {pf: (pid, n) for pid, n, pf in _post_dirs(index, (film.SCENARIO,))}
        for pf, msg in list(_film_bad.items()):
            if pf in names and pf not in seen:
                pid, n = names[pf]
                out.append({"project": pid, "post": n, "day": n[:10] if POST_DAY.match(n[:10]) else "", "title": n,
                            "state": "error", "at": now.isoformat(timespec="seconds"),
                            "error": ("nie odczytano scenariusza (%s)" % msg)[:200], "pos": 0})
    out.sort(key=lambda f: f["at"], reverse=True)
    return out


def mark_interrupted_films(index):
    """Przy starcie panelu: „running” i „queued” z poprzedniego procesu na tym hoście to przerwane nagrania
    (stan błędu, raz). Nagrań innego hosta albo żywego procesu (drugi panel, ręczne film.py) nie rusza.
    Pole scenario zostaje, więc auto_record nie nagrywa tej wersji scenariusza sam drugi raz."""
    n = 0
    for _pid, _n, pf in _post_dirs(index):
        st = film.read_state(pf)
        if st.get("state") in ("running", "queued") and not film_elsewhere(st):
            keep = {"scenario": st["scenario"]} if "scenario" in st else {}
            try:
                film.write_state(pf, state="error", error=FILM_INTERRUPTED, **keep)
                n += 1
            except OSError:
                pass
    return n


def films_cached(index, busy=(), queue=False, published=None, skip=()):
    """film_activity najwyżej co ACTIVITY_TTL s; zmiana rejestru albo nagrywanych folderów odświeża od razu."""
    key = (tuple(sorted(index.items())), tuple(sorted(busy)), bool(queue), tuple(sorted(published or ())),
           tuple(sorted(skip)))
    with _films_lock:
        if _films_cache["key"] != key or time.time() - _films_cache["at"] >= ACTIVITY_TTL:
            _film_bad.clear()
            try:
                value, err = film_activity(index, busy=busy, queue=queue, published=published, skip=skip), None
            except Exception as e:  # noqa: BLE001  (np. rejestr projektów zmienił się w trakcie skanu)
                value, err = [], "%s: %s" % (type(e).__name__, e)
            _films_cache.update(value=value, key=key, at=time.time(), error=err)
        if _films_cache.get("error") is not None:
            # nowy wyjątek z zapamiętanego tekstu (ponowne podnoszenie tego samego obiektu wydłuża jego ślad)
            raise RuntimeError(_films_cache["error"])
        return _films_cache["value"]


def track_closed(tasks, prev, now=None, when=None):
    """Zadania zamknięte między odczytami: otwarte w poprzednim odczycie, teraz [x].

    prev: {"open": [klucz projekt|plik|tytuł], "closed": [{"project", "file", "title", "at", "how"}], "readAt"}
    z poprzedniego odczytu (pierwsze wywołanie bez "open" niczego nie uznaje za zamknięte).
    Zadania o tym samym kluczu (ten sam tytuł w jednym pliku) liczą się osobno: zamknięcie jednego z dwóch
    jest wykryte, gdy otwartych z tym kluczem jest mniej niż poprzednio.
    Czas zamknięcia: when(zadanie) -> [(czas, źródło)] kandydatów (koniec uruchomienia agenta "run", zmiana
    pliku zadań "file"); pierwszy, który mieści się między poprzednim odczytem (readAt) a teraz. Bez takiego
    czasu: chwila wykrycia, "how": "seen" (panel pisze wtedy „zauważone”, nie „zamknięte o”).
    Zadanie otwarte ponownie (jest otwarte i żadne o tym kluczu nie jest [x]) znika z "closed".
    Zamknięcie razem ze zmianą tytułu w jednym zapisie nie jest wykrywane (inny klucz).
    Zwraca nowy stan; "closed" z 48 h, najwyżej CLOSED_KEEP, jedno na zadanie (ostatnie zamknięcie)."""
    now = now or datetime.datetime.now()
    prev = prev if isinstance(prev, dict) else {}
    closed = [c for c in prev.get("closed") or [] if isinstance(c, dict) and all(isinstance(c.get(k), str)
              for k in ("project", "file", "title", "at")) and _recent(_iso(c["at"]), now, 48)]
    open_now = collections.Counter(projekt.task_key(t) for t in tasks if t.get("state") not in projekt.CLOSED_TASK_STATES)
    done_now = set(projekt.task_key(t) for t in tasks if t.get("state") == "done")
    closed = [c for c in closed if not (open_now[projekt.task_key(c)] and projekt.task_key(c) not in done_now)]
    if isinstance(prev.get("open"), list):
        was = collections.Counter(k for k in prev["open"] if isinstance(k, str))
        low = _iso(prev.get("readAt")) if isinstance(prev.get("readAt"), str) else None
        seen = set()
        for t in tasks:
            k = projekt.task_key(t)
            if t.get("state") != "done" or k in seen or open_now[k] >= was[k]:
                continue
            seen.add(k)
            at, how = now, "seen"
            for cand, src in (when(t) if when else []):
                if cand is not None and cand <= now and (low is None or cand >= low):
                    at, how = cand, src
                    break
            closed = [c for c in closed if projekt.task_key(c) != k]
            closed.append({"project": t["project"], "file": t["file"], "title": t["title"],
                           "at": at.isoformat(timespec="seconds"), "how": how})
        closed.sort(key=lambda c: c["at"])
    return {"open": sorted(open_now.elements()), "closed": closed[-CLOSED_KEEP:],
            "readAt": now.isoformat(timespec="seconds")}


def closed_recent(tasks, runs_dir, now=None, when=None):
    """track_closed ze stanem w pamięci procesu i w <katalog uruchomień>/teraz/zamkniete.json; zwraca zamknięte
    w ostatnich 24 h. readAt (dolna granica czasu zamknięcia) to ostatni odczyt w tym procesie; plik zapisuje się
    tylko wtedy, gdy zmienił się zbiór otwartych albo zamkniętych (po restarcie readAt to ostatni zapis pliku).
    Zapis z wnętrza GET /api/data jest bezpieczny w jednym procesie (budowę szereguje _data_build_lock, najwyżej raz
    na DATA_TTL). Dwa panele na jednym katalogu uruchomień (np. Mac i serwer ze wspólnym szkice/) nie mają blokady
    między procesami: ostatni zapis wygrywa, więc każdy host powinien mieć własny PANEL_RUNS_DIR. Lista nie jest
    pełnym dziennikiem: zamknięcie ze zmianą tytułu w jednym zapisie nie jest wykrywane."""
    now = now or datetime.datetime.now()
    path = os.path.join(runs_dir, CLOSED_FILE)
    with _closed_lock:
        prev = _closed_mem.get(path)
        if prev is None:
            old = os.path.join(runs_dir, CLOSED_OLD)
            if not os.path.exists(path) and os.path.isfile(old):
                try:
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    os.replace(old, path)
                except OSError:
                    pass
            prev = load_json(path, {})
        new = track_closed(tasks, prev, now, when)
        _closed_mem[path] = new
        if {k: v for k, v in new.items() if k != "readAt"} != {k: v for k, v in prev.items() if k != "readAt"}:
            try:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path + ".tmp", "w", encoding="utf-8") as f:
                    json.dump(new, f, ensure_ascii=False)
                os.replace(path + ".tmp", path)
            except OSError:
                pass
    return [c for c in reversed(new["closed"]) if _recent(_iso(c["at"]), now)]


def close_times(index, runs):
    """Kandydaci na czas zamknięcia zadania dla track_closed: koniec ostatniego uruchomienia agenta dla tego
    zadania, potem czas zmiany pliku zadań."""
    ended = {}
    for r in runs:
        if r.get("kind") == "task" and r.get("endedAt") and r.get("state") == "done":
            k = "%s|%s|%s" % (r.get("project", ""), r.get("file", ""), r.get("title", ""))
            ended[k] = max(ended.get(k, ""), str(r["endedAt"]))

    def when(t):
        out = []
        e = _iso(ended.get(projekt.task_key(t)))
        if e is not None:
            out.append((e, "run"))
        folder = index.get(t.get("project"))
        if folder:
            try:
                out.append((datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(folder, t["file"])))
                            .replace(microsecond=0), "file"))
            except (OSError, KeyError, ValueError):
                pass
        return out
    return when


def note_closed(project, file, title, runs_dir=None, now=None):
    """Zamknięcie zapisane w chwili zmiany stanu przez panel (zmiana stanu, zamknięcie po kontroli): dokładny czas,
    "how": "set". Klucz znika z "open", więc następny odczyt (track_closed) nie doda go drugi raz z gorszym czasem.
    Edycje ręczne w pliku nadal wykrywa track_closed z różnicy odczytów."""
    now = now or datetime.datetime.now()
    try:
        runs_dir = runs_dir or get_agents().runs_dir
    except Exception:  # noqa: BLE001
        return
    path = os.path.join(runs_dir, CLOSED_FILE)
    key = "%s|%s|%s" % (project, file, title)
    with _closed_lock:
        prev = _closed_mem.get(path)
        if prev is None:
            prev = load_json(path, {})
        prev = dict(prev) if isinstance(prev, dict) else {}
        closed = [c for c in prev.get("closed") or [] if isinstance(c, dict) and projekt.task_key(c) != key]
        closed.append({"project": project, "file": file, "title": title,
                       "at": now.isoformat(timespec="seconds"), "how": "set"})
        prev["closed"] = sorted(closed, key=lambda c: str(c.get("at", "")))[-CLOSED_KEEP:]
        if isinstance(prev.get("open"), list) and key in prev["open"]:
            o = list(prev["open"])
            o.remove(key)
            prev["open"] = o
        _closed_mem[path] = prev
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path + ".tmp", "w", encoding="utf-8") as f:
                json.dump(prev, f, ensure_ascii=False)
            os.replace(path + ".tmp", path)
        except OSError:
            pass


_activity_log = {"last": None}


def activity(out, index, manager):
    """Blok "activity" w /api/data: to, czego panel nie ma w innych polach (uruchomienia w toku, publikacje
    i Automat są). "runs": zakończone uruchomienia z 24 h, których nie ma w agents.runs (tam tylko ostatnie 40).
    Kolejka nagrań jest liczona zawsze (szkice/ mogą być wspólne z serwerem); "recorder": czy ten host ma nagrywarkę
    (bez niej panel pisze „nagra serwer”). Każde źródło osobno: błąd w jednym (np. skan filmów) zostawia pozostałe,
    "error" nazywa źródła z błędem. Ślad błędu w logu raz na zmianę treści (panel pyta co 3 s)."""
    empty = {"films": [], "chats": [], "chatsDone": [], "closed": [], "runs": [], "recorder": False}
    if out["projectsSource"] != "registry":
        return empty
    res, errs = dict(empty), []

    def part(label, fn, default=None):
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            errs.append((label, e))
            return default

    recent = part("uruchomienia", lambda: manager.recent_runs(RECENT_HOURS), [])
    rec = part("nagrywarka", get_recorder)
    busy = set()
    if rec is not None:
        with rec.lock:
            busy = set(rec.busy)
        res["recorder"] = bool(part("nagrywarka", rec.available, False))
    res["films"] = part("filmy", lambda: films_cached(index, busy, queue=True,
                                                      published=published_days(out["tasks"], index),
                                                      skip=quiet_projects(out)), [])
    res["chats"] = part("rozmowy", manager.chat_pending, [])
    done = getattr(manager, "chat_recent", None)
    res["chatsDone"] = part("rozmowy", lambda: done(RECENT_HOURS), []) if done else []
    res["closed"] = part("zamknięte zadania", lambda: closed_recent(out["tasks"], manager.runs_dir,
                                                                    when=close_times(index, recent)), [])
    shown = set(r.get("id") for r in ((out.get("agents") or {}).get("runs") or []) if isinstance(r, dict))
    res["runs"] = [r for r in recent if isinstance(r, dict) and r.get("id") not in shown]
    sig = "; ".join("%s: %s %s" % (lab, type(e).__name__, e) for lab, e in errs) or None
    if sig != _activity_log["last"]:
        _activity_log["last"] = sig
        if errs:
            import traceback
            for lab, e in errs:
                print("activity (%s):" % lab, file=sys.stderr)
                traceback.print_exception(type(e), e, e.__traceback__)
    if errs:
        res["error"] = "Nie odczytano: %s (%s)." % (", ".join(lab for lab, _ in errs),
                                                    ", ".join(sorted(set(type(e).__name__ for _, e in errs))))
    if _auto_rec["error"]:
        res["error"] = ((res.get("error") or "") + " Automat nagrań: błąd (%s)." % _auto_rec["error"]).strip()
    return res


DATA_TTL = 1.5                        # s: /api/data z pamięci (panel pyta co 3 s z kilku urządzeń, gdy coś trwa)
_data_lock = threading.Lock()
_data_cache = {"at": 0.0, "body": None, "gen": 0}
_data_build_lock = threading.Lock()


def data_cached(ttl=None):
    """/api/data jako tekst JSON; ta sama odpowiedź najwyżej przez DATA_TTL s. Każdy zapis (POST) unieważnia ją
    (data_invalidate), więc po zmianie panel dostaje świeże dane od razu."""
    ttl = DATA_TTL if ttl is None else ttl
    with _data_lock:
        if _data_cache["body"] is not None and time.time() - _data_cache["at"] < ttl:
            return _data_cache["body"]
    # kilka urządzeń naraz po wygaśnięciu: buduje jedno żądanie, reszta czeka i bierze jego wynik
    with _data_build_lock:
        with _data_lock:
            if _data_cache["body"] is not None and time.time() - _data_cache["at"] < ttl:
                return _data_cache["body"]
            gen = _data_cache.get("gen", 0)
        try:
            body = json.dumps(build_data(), ensure_ascii=False)
        except Exception as e:  # noqa: BLE001
            # błąd budowy: ostatnia dobra odpowiedź (przez ttl, żeby czekające żądania nie budowały od nowa po kolei)
            # ze znacznikiem "stale" (panel ostrzega, że dane są sprzed błędu); bez niej błąd idzie dalej (500)
            log_once("data", "build_data", e)
            with _data_lock:
                last = _data_cache.get("last")
                if last is None:
                    raise
                body = stale_body(last, e)
                _data_cache.update(at=time.time(), body=body)
            return body
        with _data_lock:
            if _data_cache.get("gen", 0) == gen:          # zapis w trakcie budowy: nie zapamiętuj starszego stanu
                _data_cache.update(at=time.time(), body=body)
            _data_cache["last"] = body
    return body


def stale_body(last, e):
    """Ostatnia dobra odpowiedź ze znacznikiem "stale" {"since": generatedAt tej odpowiedzi, "error": rodzaj błędu}
    i zdaniem w activity.error (Teraz)."""
    try:
        d = json.loads(last)
    except ValueError:
        return last
    since = d.get("generatedAt") or ""
    d["stale"] = {"since": since, "error": type(e).__name__}
    a = d.get("activity") if isinstance(d.get("activity"), dict) else {}
    hm = since[11:16] if len(since) >= 16 else ""
    a["error"] = "Dane sprzed %s: błąd odczytu na serwerze (%s)." % (hm or "błędu", type(e).__name__)
    d["activity"] = a
    return json.dumps(d, ensure_ascii=False)


_log_last = {}


def log_once(key, label, e):
    """Ślad wyjątku w logu raz na zmianę treści (panel pyta co 3 s z kilku urządzeń: stały błąd nie zalewa stderr)."""
    sig = (label, type(e).__name__, str(e))
    if _log_last.get(key) == sig:
        return False
    _log_last[key] = sig
    import traceback
    print("%s:" % label, file=sys.stderr)
    traceback.print_exception(type(e), e, e.__traceback__)
    return True


def data_invalidate():
    with _data_lock:
        _data_cache.update(at=0.0, body=None, gen=_data_cache.get("gen", 0) + 1)


def git_link(raw):
    """Adres zdalnego repozytorium → (rodzaj, link, host). Rodzaj: "github", "inny" albo "" (brak adresu).
    Link https bez danych logowania (user:token@) i bez .git; dla ssh poza GitHubem tylko host, bez linku."""
    raw = (raw or "").strip()
    if not raw:
        return "", "", ""
    if "://" in raw:
        u = urlparse(raw)
        host, path, scheme = (u.hostname or "").lower(), u.path, u.scheme.lower()
        port = ":%d" % u.port if u.port and scheme in ("http", "https") else ""
    elif re.match(r"^(?:[^@/\s]+@)?[^:/\s]+:", raw) and not re.match(r"^[A-Za-z]:[\\/]", raw):
        host, _, path = raw.partition(":")
        host, scheme, port = host.rpartition("@")[2].lower(), "ssh", ""
    else:                                              # ścieżka lokalna
        return "inny", "", ""
    path = "/" + path.strip("/")
    if path.endswith(".git"):
        path = path[:-4]
    if host in ("github.com", "www.github.com", "ssh.github.com"):
        parts = [x for x in path.split("/") if x][:2]
        return "github", ("https://github.com/" + "/".join(parts)) if len(parts) == 2 else "", "github.com"
    if not host:
        return "inny", "", ""
    if scheme in ("http", "https"):
        return "inny", "https://%s%s%s" % (host, port, path if path != "/" else ""), host
    return "inny", "", host


def _git_dirs(folder):
    """(katalog .git kopii, wspólny katalog .git) bez wołania gita; worktree i submoduł mają plik .git z „gitdir:”."""
    gitdir = os.path.join(folder, ".git")
    if os.path.isfile(gitdir):
        line = (projekt.read(gitdir) or "").strip()
        if not line.startswith("gitdir:"):
            return "", ""
        gitdir = os.path.normpath(os.path.join(folder, line[7:].strip()))
        common = (projekt.read(os.path.join(gitdir, "commondir")) or "").strip()
        return gitdir, os.path.normpath(os.path.join(gitdir, common)) if common else gitdir
    return gitdir, gitdir


def _head_branch(folder):
    """Bieżąca gałąź z .git/HEAD (bez wołania gita); "" przy odłączonym HEAD albo bez repozytorium."""
    head = (projekt.read(os.path.join(_git_dirs(folder)[0], "HEAD")) or "").strip() if _git_dirs(folder)[0] else ""
    return head[16:] if head.startswith("ref: refs/heads/") else ""


def _origin_url(folder):
    """remote.origin.url z .git/config bez wołania gita (działa też przy innym właścicielu folderu)."""
    gitdir = _git_dirs(folder)[1]
    if not gitdir:
        return ""
    section = False
    for line in (projekt.read(os.path.join(gitdir, "config")) or "").splitlines():
        s = line.strip()
        if s.startswith("["):
            section = re.match(r'^\[\s*remote\s+"origin"\s*\]$', s) is not None
        elif section:
            k, sep, v = s.partition("=")
            if sep and k.strip().lower() == "url":
                return v.strip().strip('"')
    return ""


def project_git(folder):
    """{repo, remote, url, host, unpushed}: folder projektu jako repozytorium git (własne .git, nie folder
    nadrzędny). unpushed: commity gałęzi lokalnych, których nie ma w żadnej gałęzi zdalnej (bez git fetch)."""
    if not os.path.exists(os.path.join(folder, ".git")):
        return {"repo": False, "remote": "", "url": "", "host": "", "unpushed": 0, "branch": ""}
    remote, url, host = git_link(_origin_url(folder))
    unpushed = 0
    if remote:
        code, n = _git_out(folder, "rev-list", "--count", "--branches", "--not", "--remotes", timeout=3)
        unpushed = int(n) if code == 0 and n.isdigit() else 0
    return {"repo": True, "remote": remote, "url": url, "host": host, "unpushed": unpushed,
            "branch": _head_branch(folder)}


GIT_TTL = 120                         # s: stan git projektów odświeżany w tle, /api/data bierze ostatni wynik
_git_state = {"value": {}, "at": {}, "busy": False, "lock": threading.Lock()}


def git_states(folders):
    """{folder: project_git} z pamięci. Nowy folder liczony od razu (kilka ms), przeterminowane w tle;
    po odświeżeniu ze zmianą /api/data jest unieważniane."""
    st, now = _git_state, time.time()
    with st["lock"]:
        missing = [f for f in folders if f not in st["value"]]
        stale = [f for f in folders if f in st["value"] and now - st["at"].get(f, 0) >= GIT_TTL]
    for f in missing:
        v = project_git(f)
        with st["lock"]:
            st["value"][f], st["at"][f] = v, time.time()
    if stale:
        with st["lock"]:
            start, st["busy"] = not st["busy"], True
        if start:
            def work():
                changed = False
                try:
                    for f in stale:
                        v = project_git(f)
                        with st["lock"]:
                            changed = changed or st["value"].get(f) != v
                            st["value"][f], st["at"][f] = v, time.time()
                finally:
                    with st["lock"]:
                        st["busy"] = False
                if changed:
                    data_invalidate()
            threading.Thread(target=work, daemon=True).start()
    with st["lock"]:
        return {f: dict(st["value"][f]) for f in folders if f in st["value"]}


# ---------- kopia projektu a GitHub (kopie.py; AGENCI.md „Kopia projektu i GitHub”) ----------
def _gh_project(body):
    """(projekt, folder, None) albo (None, None, (kod, błąd)) dla {"project": id}."""
    pid = str(body.get("project") or "")
    data, index = load_projects(resolve=False)
    p = next((x for x in data["projects"] if x["id"] == pid), None)
    if not p or pid not in index:
        return None, None, (404, "Nie ma takiego projektu.")
    if data["projectsSource"] != "registry":
        return None, None, (409, "Projekty przykładowe: bez kopii na serwerze.")
    return p, index[pid], None


def _gh_view(p, folder):
    """Stan kopii z blokadami usunięcia (z pracą agenta i budowaniem podglądu) i polem removable."""
    st = kopie.state(folder, p.get("github") or "", p.get("githubBranch") or "", projekt.CARDS)
    m = get_agents()
    live = m.has_live(p["id"])
    with m.site._lock:
        building = p["id"] in m.site._busy
    if st["repo"]:
        if building:
            st["blocks"].insert(0, "Trwa budowanie podglądu strony")
        if live:
            st["blocks"].insert(0, "Agent pracuje w projekcie")
        if p.get("origin") != "registry":
            st["blocks"].append("Projekt ze zbieracza: kopię usuwasz na komputerze, z którego pochodzi")
    st.update(agentLive=live, removable=st["repo"] and not st["blocks"], folder=short_path(folder),
              project=p["id"])
    if m.auto_merge:
        st["merge"] = m.merger.status(p["id"])
        st["autoMerge"] = True
    if st["repo"]:
        st["stashes"] = kopie.stash_list(folder)
        st["sources"] = m.dirty_sources(folder, [d["path"] for d in st["dirty"]]) if st["dirtyCount"] else []
    if st["removed"].get("trash"):
        st["removed"]["trash"] = short_path(st["removed"]["trash"])
    return st


def _gh_forget(folder):
    with _git_state["lock"]:
        _git_state["value"].pop(folder, None)


def github_state(body):
    """POST /api/github/stan {"project", "fetch"?: bool}: stan kopii; fetch tylko na żądanie („Sprawdź”)."""
    p, folder, err = _gh_project(body)
    if err:
        return err
    msg = ""
    if body.get("fetch") is True:
        if not kopie.has_repo(folder):
            msg = "Kopii nie ma na serwerze: nie ma czego sprawdzać."
        else:
            with kopie.folder_lock(folder):
                ok, why = kopie.fetch(folder, p.get("github") or "")
            msg = "Sprawdzono na GitHubie." if ok else why
            if not ok:
                return 502, msg, {"state": _gh_view(p, folder)}
    _gh_forget(folder)
    return 200, "", {"state": _gh_view(p, folder), "message": msg}


PUSH_ORDER = ("access", "missing", "timeout", "rejected", "error", "sent", "nothing")


def github_push(body):
    """POST /api/github/wyslij {"project", "branches"?: [nazwy]}: push gałęzi bazowej (wybranej w kopii) i wybranych
    innych, bez --force; potem stan od nowa. 200 wysłano / nic do wysłania, 409 odrzucone, 502 brak dostępu."""
    p, folder, err = _gh_project(body)
    if err:
        return err
    st = kopie.state(folder, p.get("github") or "", p.get("githubBranch") or "")
    if not st["repo"]:
        return 409, "Kopii nie ma na serwerze: nie ma czego wysłać."
    if not st["origin"]:
        return 409, "Repozytorium projektu nie ma origin."
    if st["github"] and not st["originOk"]:
        return 409, "origin wskazuje inne repozytorium niż pole github: w karcie (%s)." % st["github"]
    known = {b["name"] for b in st["branches"]}
    extra = body.get("branches") if isinstance(body.get("branches"), list) else []
    names = ([st["branch"]] if st["branch"] else []) + [str(b) for b in extra if isinstance(b, str)]
    names = list(dict.fromkeys(n for n in names if n))
    if not names:
        return 409, "W kopii nie jest wybrana żadna gałąź (odłączony HEAD). Wybierz gałęzie do wysłania."
    bad = [n for n in names if n not in known]
    if bad:
        return 400, "Nie ma gałęzi: %s." % ", ".join(bad[:3])
    with kopie.folder_lock(folder):
        results = kopie.push(folder, names, p.get("github") or "")
    _gh_forget(folder)
    kinds = {r["result"] for r in results}
    worst = next(k for k in PUSH_ORDER if k in kinds)
    msg = " ".join(r["message"] for r in results)
    extra = {"state": _gh_view(p, folder), "results": results, "result": worst, "message": msg}
    if worst in ("sent", "nothing"):
        return 200, "", extra
    return (409 if worst in ("rejected", "error") else 502), msg, extra


def github_remove(body):
    """POST /api/github/usun-kopie {"project", "confirm": true}: przeniesienie kopii do kosza, gdy nic lokalnego nie
    zginie (najpierw git fetch; blokady jak w _gh_view). Folder zostaje z dowiązaniami karty."""
    if body.get("confirm") is not True:
        return 400, "Potwierdź usunięcie kopii."
    p, folder, err = _gh_project(body)
    if err:
        return err
    m = get_agents()
    with m._start_lock, kopie.folder_lock(folder):
        if not kopie.has_repo(folder):
            return 409, "Kopii nie ma na serwerze."
        st = _gh_view(p, folder)
        if st["blocks"]:
            return 409, "Nie usunięto: %s." % "; ".join(st["blocks"]), {"state": st}
        ok, why = kopie.fetch(folder, p.get("github") or "")
        if not ok:
            return 502, "Nie sprawdzono GitHuba, kopia zostaje. %s" % why, {"state": _gh_view(p, folder)}
        st = _gh_view(p, folder)
        if st["blocks"]:
            return 409, "Nie usunięto: %s." % "; ".join(st["blocks"]), {"state": st}
        ok, dest = kopie.move_to_trash(folder, p.get("github") or "")
    _gh_forget(folder)
    if not ok:
        return 500, dest, {"state": _gh_view(p, folder)}
    return 200, "", {"trash": short_path(dest), "state": _gh_view(p, folder),
                     "message": "Kopia w koszu: %s. Projekt zostaje; kopia sklonuje się z GitHuba przy następnym zadaniu."
                     % short_path(dest)}


def repo_change(body, action):
    """POST /api/repo/zatwierdz | odloz | przywroc {"project", "ref"?}: zmiany niezatwierdzone w kopii projektu
    (zatwierdzenie jako zmiany agenta, odłożenie do schowka, przywrócenie); potem stan kopii od nowa."""
    p, folder, err = _gh_project(body)
    if err:
        return err
    code, msg, extra = get_agents().repo_action(p["id"], action, str(body.get("ref") or ""))
    _gh_forget(folder)
    data_invalidate()
    extra = dict(extra or {}, state=_gh_view(p, folder))
    return (code, msg, extra) if code != 200 else (200, "", extra)


def resume_cards(projects, index, source, today=None):
    """Projekty z wznowieniem najpóźniej dziś (resumeDue) mają już stan "active"; tu panel raz przepisuje ich karty
    (projekt.resume_due: „- stan: aktywny”, bez wiersza „- wznowienie:”). Bez zapisu na danych przykładowych.
    Blokada zapisu bez czekania: zajęta, to następny odczyt danych przepisze kartę. Zwraca listę id przepisanych."""
    done = []
    due = [p["id"] for p in projects if p.get("resumeDue") and p["id"] in index]
    if source != "registry" or not due or not _write_lock.acquire(timeout=2):
        return done
    try:
        for pid in due:
            try:
                if projekt.resume_due(index[pid], today):
                    done.append(pid)
            except OSError as e:
                log_once("wznowienie", pid, e)
    finally:
        _write_lock.release()
    return done


def build_data():
    out, index = load_projects()
    resume_cards(out["projects"], index, out["projectsSource"])
    for p in out["projects"]:
        p["folder"] = short_path(index[p["id"]])
    gits = git_states(sorted(set(index.values())))
    for p in out["projects"]:
        p["git"] = gits.get(index[p["id"]])
    out["standard"] = projekt.describe()
    out["pmNote"] = pm_note(False) or (pm_note(True) if out["projectsSource"] == "sample" else None)
    if out["pmNote"]:
        out["pmNote"]["date"] = resolve_date(out["pmNote"]["date"])
    cal = read_calendar()
    status = cal.get("status", "error")
    if status == "ok":
        calendar = {"status": "ok", "source": "macos", "readAt": cal.get("readAt"),
                    "calendars": cal.get("calendars", []), "events": cal.get("events", [])}
    elif out["projectsSource"] == "sample":
        calendar = {"status": status, "source": "sample", "error": cal.get("error", ""), **sample_calendar()}
    else:       # prawdziwe projekty: bez wydarzeń przykładowych
        calendar = {"status": status, "source": "none", "error": cal.get("error", ""), "calendars": [], "events": []}
    calendar["connecting"] = _cal["connecting"]
    out["calendar"] = calendar
    out["today"] = datetime.date.today().isoformat()
    out["generatedAt"] = datetime.datetime.now().isoformat(timespec="seconds")
    out["mode"] = "live"
    out["icsPath"] = "/terminy.ics" + ("?k=" + ics_key() if TOKEN else "")
    out["dayMinutes"] = day_minutes()
    today = datetime.date.fromisoformat(out["today"])
    manager = get_agents()
    manager.annotate(out["tasks"], out["projectsSource"], today, out["projects"])   # runBlock: projekt wstrzymany
    publication_jobs(out, index)
    out["publishToday"] = agents.today_publications(out, today, projekt.QUIET_STATES)   # „Dziś do publikacji”
    campaign_ads(out, index)
    for t in out["tasks"]:
        t["ownerNeeds"] = projekt.owner_needs(t)
        t["marketing"] = projekt.is_marketing(t)     # marketing bez odbioru: bez spraw właściciela i „po terminie”
    out.update(projekt.owner_counts(out["projects"], out["stages"], out["tasks"], today))
    out["agents"] = manager.snapshot(out, index)
    if manager.auto_merge:      # scalanie automatyczne: jeden wiersz stanu w karcie GitHub (scalanie.py)
        for p in out["projects"]:
            if p.get("git") and p["git"].get("repo"):
                p["merge"] = manager.merger.status(p["id"]) or {"state": "ok", "text": "Wszystko scalone"}
    out["agents"]["canRunTasks"] = out["projectsSource"] == "registry"
    out["history"] = project_history(out)
    out["server"] = server_state()
    out["costs"] = COSTS.state()
    out["panelVersion"] = panel_version()
    # części poza rdzeniem (zadania, projekty): błąd w jednej nie daje 500 na całym /api/data; nazwa części trafia
    # do activity.error (Teraz: „Nie odczytano: …”), ślad do logu
    errs = []

    def part(label, fn, default):
        try:
            return fn()
        except Exception as e:  # noqa: BLE001
            errs.append(label)
            log_once("build_data:" + label, "build_data (%s)" % label, e)
            return default

    out["publish"] = part("publikacje", lambda: get_publisher().status(), None)
    part("wyniki", lambda: get_wyniki().annotate(out), None)
    out["metaAnaliza"] = part("analiza Meta", lambda: get_meta_analiza().projekty_z_danymi(
        [p["id"] for p in out["projects"]], out["projectsSource"]), [])      # tylko identyfikatory projektów, treść w /api/meta-analiza
    out["resources"] = part("zasoby", resources_state, None)
    out["deploy"] = part("wdrożenie", deploy_state, None)
    out["version"] = part("wersja", lambda: get_versions().current(), None)
    out["fieldsMigration"] = part("pola zadań", lambda: get_fields().summary(), {})
    out["film"] = part("nagrywarka", lambda: {"available": get_recorder().available(), "account": film.account_email(),
                                              "explainer": get_recorder().available("objasnienie")},
                       {"available": False, "account": "", "explainer": False})
    out["studio"] = part("studio", lambda: studio_summary(index), {}) if out["projectsSource"] == "registry" else {}
    # kontrola marketingu: publikacje na 7 dni bez gotowego posta z grafiką (Asystent: „Marketing: brakuje grafik …”)
    # Marketing: silnik: tylko światło i następny krok na projekt z profilem (bez wpisów rejestru), cache 60 s
    out["marketing"] = part("silnik marketingu", lambda: marketing_api.do_danych(out["projects"], index), {})
    out["marketingGaps"] = part("braki marketingu", lambda: agents.marketing_gaps(out, index, today, projekt.QUIET_STATES),
                                []) if out["projectsSource"] == "registry" else []
    if out["projectsSource"] == "registry":
        part("filmy zadań", lambda: film_links(out["tasks"], index) or True, False)
        part("scenariusze nagrań", lambda: script_links(out["tasks"], out["projects"], index) or True, False)
    out["activity"] = part("aktywność", lambda: activity(out, index, manager),
                           {"films": [], "chats": [], "chatsDone": [], "closed": [], "runs": [], "recorder": False})
    if part("kontrole zadań", lambda: add_checks(out["tasks"], index, out["server"]) or True, False) is False:
        for t in out["tasks"]:
            t.setdefault("check", None)
    if errs:
        a = out["activity"]
        a["error"] = ("Nie odczytano: %s. " % ", ".join(errs) + (a.get("error") or "")).strip()
    return out


_VERSION = {"key": None, "value": ""}


def panel_version():
    """Skrót panel.html: otwarta aplikacja porównuje go ze swoim i po wdrożeniu przeładowuje się sama."""
    try:
        st = os.stat(PAGE)
    except OSError:
        return ""
    key = (st.st_mtime_ns, st.st_size)
    if _VERSION["key"] != key:
        with open(PAGE, "rb") as f:
            _VERSION.update(key=key, value=hashlib.sha256(f.read()).hexdigest()[:12])
    return _VERSION["value"]


def day_minutes():
    """PANEL_DZIEN_MIN: dzienna pojemność właściciela w minutach (domyślnie 120)."""
    try:
        value = int(os.environ.get("PANEL_DZIEN_MIN", "").strip())
    except ValueError:
        return DAY_MINUTES_DEFAULT
    return value if value > 0 else DAY_MINUTES_DEFAULT


# ---------- stan serwera: kontrola zdrowia i kopie (uruchom/serwer/zdrowie.sh, kopia.sh) ----------
HEALTH_FILE = "/home/panel/.zdrowie-stan"
BACKUP_FILE = "/home/panel/kopie/ostatnia.json"
BACKUP_OFF_HOURS = 26
HEALTH_VALUES = ("ok", "zle", "brak")


def _iso(value):
    """Tekst ISO (data albo data z czasem) -> datetime bez strefy, w czasie lokalnym; None, gdy to nie data."""
    if not isinstance(value, str) or not re.match(r"^\d{4}-\d\d-\d\d", value):
        return None
    try:
        dt = datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt.astimezone().replace(tzinfo=None) if dt.tzinfo else dt


# ---------- rozwój panelu na serwerze (ROZWOJ.md): gałąź rozwoj kopii roboczej agenta, przycisk „Wdróż” ----------
DEV_REPO = os.environ.get("PANEL_ROZWOJ_REPO", "").strip() or "/home/agent/rozwoj/IntegrateSystems"
DEV_BRANCH = "rozwoj"
DEPLOY_DIR = os.environ.get("PANEL_WDROZENIE_DIR", "").strip() or os.path.expanduser("~/dane/wdrozenie")
TEST_ENV = os.environ.get("PANEL_TEST_ENV", "").strip() or "/etc/integrate/panel-testowy.env"
TEST_URL = os.environ.get("PANEL_TEST_URL", "").strip() or "https://test.2-29-181-133.sslip.io"
DEPLOY_CMD = ["sudo", "-n", "/usr/bin/systemctl", "start", "--no-block", "wdroz-panel.service"]
DEPLOY_TTL = 30
AUTO_UNIT = "/etc/systemd/system/multi-user.target.wants/wdroz-panel-auto.path"
PROD_REPO = os.path.dirname(HERE)
_deploy = {"at": 0.0, "value": None, "lock": threading.Lock()}


def _git_out(repo, *args, timeout=20):
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return r.returncode, r.stdout.strip()


def _deploy_branch():
    """Commity gałęzi rozwoj, których nie ma na produkcji (pobrane do refs/rozwoj/kandydat), co DEPLOY_TTL s."""
    # --no-write-fetch-head: FETCH_HEAD należy do git pull zapisu kart (zapis-kart.sh); wspólny plik dawał
    # „Cannot rebase onto multiple branches”, gdy oba pobierania zbiegły się w czasie
    with _deploy["lock"]:
        if _deploy["value"] is not None and time.time() - _deploy["at"] < DEPLOY_TTL:
            return _deploy["value"]
        repo = PROD_REPO
        code, _ = _git_out(repo, "fetch", "-q", "--no-tags", "--no-write-fetch-head", DEV_REPO, "+%s:refs/rozwoj/kandydat" % DEV_BRANCH)
        if code:
            value = {"error": "Nie odczytano gałęzi %s z kopii roboczej." % DEV_BRANCH}
        else:
            _, log = _git_out(repo, "log", "--format=%h%x09%cI%x09%s", "-n", "30", "HEAD..refs/rozwoj/kandydat")
            _, ahead = _git_out(repo, "rev-list", "--count", "HEAD..refs/rozwoj/kandydat")
            _, behind = _git_out(repo, "rev-list", "--count", "refs/rozwoj/kandydat..HEAD", "--", ".",
                                 ":(exclude)szkice", ":(exclude)raporty")
            _, stat = _git_out(repo, "diff", "--shortstat", "HEAD...refs/rozwoj/kandydat")
            commits = []
            for line in log.splitlines():
                sha, _, rest = line.partition("\t")
                at, _, subject = rest.partition("\t")
                commits.append({"sha": sha, "at": at, "subject": subject})
            value = {"ahead": int(ahead or 0), "behind": int(behind or 0), "stat": stat, "commits": commits}
        _deploy.update(at=time.time(), value=value)
        return value


def _test_password():
    try:
        with open(TEST_ENV, encoding="utf-8") as f:
            for line in f:
                name, sep, value = line.strip().partition("=")
                if sep and name == "PANEL_TOKEN":
                    return value.strip().strip("\"'")
    except OSError:
        pass
    return ""


DEPLOY_STALE_MIN = 40      # stan „trwa” starszy niż tyle minut: wdrożenie przerwane (jak deploy_hold w agents.py)
DEPLOY_WAIT_STALE_MIN = 5  # stan „waiting” bez odświeżenia przez tyle minut: wdrożenie przerwane
DEPLOY_FAILED_MAX = 5      # tyle testów z błędem (nazwa i pierwsze linie) w bloku progress
# sekrety w dzienniku: wartości po nazwach kluczy, nagłówki autoryzacji, znane przedrostki tokenów, długie ciągi
_SECRET_RES = (
    re.compile(r"(?i)\b(?![a-z_]*(?:error|exception)\b)((?:[a-z_]*(?:token|klucz|key|secret|sekret|password|passwd|"
               r"haslo|hasło|cookie|auth)[a-z_]*)[\"']?\s*[:=]\s*[\"']?)[^\s\"',;]+"),
    re.compile(r"(?i)\b(bearer|basic)\s+[A-Za-z0-9._~+/=-]{8,}"),
    re.compile(r"\b(?:sk-|ghp_|gho_|github_pat_|xox[abp]-|AKIA|ya29\.|EAA)[A-Za-z0-9._-]{8,}"),
    re.compile(r"\b(?=[A-Za-z0-9+_-]*\d)(?=[A-Za-z0-9+_-]*[A-Za-z])[A-Za-z0-9+_-]{40,}={0,2}"),
)
_TEST_HEAD = re.compile(r"^(FAIL|ERROR|UNEXPECTED SUCCESS): (\S+) \(([^)]*)\)(.*)$")
_LOG_TIME = re.compile(r"^(\d\d):(\d\d):(\d\d) (.*)$")
# etapy z tekstu stanu, który zapisuje uruchom/serwer/wdroz-panel.sh (stan running "…")
_DEPLOY_STEPS = (("Sprawdzam", "check"), ("Testy", "tests"), ("Scalam", "merge"), ("Restart", "restart"),
                 ("Kontrola", "verify"))
# etapy w kolejności (pole stage w stan.json); agents (czekanie na agentów) nie wchodzi do szacunku czasu
DEPLOY_ORDER = ("check", "tests", "agents", "merge", "restart", "verify")
DEPLOY_HISTORY_MAX = 10
DEPLOY_RATE_MIN = 20       # od tylu zrobionych testów szacunek testów z tempa, wcześniej z historii


def _redact(line):
    """Linia dziennika bez sekretów (wartości kluczy, tokeny, długie ciągi znaków)."""
    s = _SECRET_RES[1].sub(lambda m: m.group(1) + " ***", str(line))
    s = _SECRET_RES[0].sub(lambda m: m.group(1) + "***", s)
    for r in _SECRET_RES[2:]:
        s = r.sub("***", s)
    return s


def _log_at(hms, start):
    """Czas z linii dziennika (GG:MM:SS) jako ISO, z dniem i strefą z początku wdrożenia (po północy: dzień później)."""
    base = None
    try:
        base = datetime.datetime.fromisoformat(str(start or ""))
    except ValueError:
        base = None
    if base is None:
        return ""
    h, m, s = hms
    dt = base.replace(hour=h, minute=m, second=s, microsecond=0)
    if dt < base - datetime.timedelta(minutes=1):
        dt += datetime.timedelta(days=1)
    return dt.isoformat()


def deploy_tests(lines):
    """Wynik testów z dziennika wdrożenia (ostatnie linie unittest -q): liczba testów, liczba błędów, testy z błędem
    z pierwszymi liniami błędu (komunikat wyjątku). None, gdy w dzienniku nie ma wyniku testów."""
    ran = failed = None
    ok = None
    for line in lines:
        m = re.match(r"^Ran (\d+) tests? in ", line)
        if m:
            ran = int(m.group(1))
        m = re.match(r"^(OK|FAILED)\b(?: \((.*)\))?", line)
        if m and ran is not None:
            ok = m.group(1) == "OK"
            counts = dict((k.strip(), int(v)) for k, _, v in (p.partition("=") for p in (m.group(2) or "").split(","))
                          if v.strip().isdigit())
            failed = counts.get("failures", 0) + counts.get("errors", 0) + counts.get("unexpected successes", 0)
    items, cur = [], None
    for line in lines:
        m = _TEST_HEAD.match(line)
        if m:
            where = m.group(3)
            test = where if where.endswith("." + m.group(2)) else (where + "." + m.group(2) if where else m.group(2))
            cur = {"kind": m.group(1), "name": m.group(2), "test": test + m.group(4).rstrip(), "body": []}
            items.append(cur)
        elif cur is not None:
            if re.match(r"^-{20,}$", line) and cur["body"] and any(x.strip() for x in cur["body"]):
                cur = None                       # koniec bloku (separator przed „Ran N tests”)
            elif not re.match(r"^[=-]{20,}$", line):
                cur["body"].append(line)
    out = []
    for it in items[:DEPLOY_FAILED_MAX]:
        body = [x for x in it["body"] if x.strip()]
        tb = next((i for i, x in enumerate(body) if x.startswith("Traceback")), -1)
        msg = [x for x in body[tb + 1:] if not x.startswith((" ", "\t"))] if tb >= 0 else []
        msg = [x for x in msg if not x.startswith(("During handling", "The above exception"))]
        lines_out = [(_redact(x)[:200]) for x in (msg or body)[:3]]
        out.append({"kind": it["kind"], "name": it["name"], "test": it["test"], "lines": lines_out})
    if ran is None and not out:
        return None
    if failed is None and ok is None:
        failed = len(items)
    return {"ran": ran, "ok": ok, "failed": failed or 0, "named": len(items), "items": out}


def _int(value, top=10 ** 7):
    return value if isinstance(value, int) and not isinstance(value, bool) and 0 <= value < top else 0


def deploy_run(last):
    """Postęp testów ze stan.json (pole tests, zapisuje wdroz-panel.sh z testy_postep.py): {done, total, failed,
    file, failedNames} albo None (stary stan bez pola)."""
    t = last.get("tests") if isinstance(last, dict) else None
    if not isinstance(t, dict) or not _int(t.get("total")):
        return None
    names = t.get("failedNames") if isinstance(t.get("failedNames"), list) else []
    ok = re.compile(r"^[A-Za-z0-9_.]{1,200}$")
    return {"done": min(_int(t.get("done")), _int(t.get("total"))), "total": _int(t.get("total")),
            "failed": _int(t.get("failed")), "file": t["file"] if isinstance(t.get("file"), str) and ok.match(t["file"]) else "",
            "failedNames": [x for x in names if isinstance(x, str) and ok.match(x)][:50]}


def deploy_stages(last):
    """Zakończone etapy ze stan.json: [{key, s}] (s: sekundy), tylko znane klucze."""
    L = last.get("stages") if isinstance(last, dict) else None
    return [{"key": x["key"], "s": _int(x.get("s"))} for x in (L if isinstance(L, list) else [])
            if isinstance(x, dict) and x.get("key") in DEPLOY_ORDER][:20]


def deploy_history(raw):
    """historia.json (wdroz-panel.sh): udane wdrożenia z czasami etapów, najnowsze na końcu, najwyżej 10."""
    out = []
    for h in raw if isinstance(raw, list) else []:
        if not isinstance(h, dict) or h.get("state") != "ok" or not _int(h.get("total")):
            continue
        st = h.get("stages") if isinstance(h.get("stages"), dict) else {}
        out.append({"total": _int(h["total"]), "tests": _int(h.get("tests")),
                    "stages": {k: _int(v) for k, v in st.items() if k in DEPLOY_ORDER}})
    return out[-DEPLOY_HISTORY_MAX:]


def _median(values):
    v = sorted(values)
    if not v:
        return None
    return v[len(v) // 2] if len(v) % 2 else (v[len(v) // 2 - 1] + v[len(v) // 2]) / 2


def deploy_estimate(stage, last, run, history, now=None):
    """Szacunek „zostało ok. N min” (sekundy) albo None. Etap z polem stage: reszta bieżącego etapu (testy: z tempa,
    gdy zrobiono co najmniej DEPLOY_RATE_MIN testów, inaczej mediana etapu z historii) plus mediany dalszych etapów.
    Stary stan bez pól etapu: mediana całości z historii minus czas od startu. Czekanie na agentów nie wchodzi."""
    now = now or datetime.datetime.now()
    hist = deploy_history(history)
    if stage not in DEPLOY_ORDER or not hist:
        return None
    med = {k: _median([h["stages"][k] for h in hist if k in h["stages"]]) for k in DEPLOY_ORDER}
    since = _iso(last.get("stageAt")) if last.get("stage") == stage else None
    if since is None:
        start = _iso(last.get("startedAt"))
        total = _median([h["total"] - h["stages"].get("agents", 0) for h in hist])
        if start is None or total is None:
            return None
        return max(0, int(total - (now - start).total_seconds()))
    spent = max(0, (now - since).total_seconds())
    if stage == "tests" and run and run["done"] >= DEPLOY_RATE_MIN:
        left = spent * (run["total"] - run["done"]) / run["done"]
    elif stage == "agents":
        left = 0
    else:
        left = max(0, (med.get(stage) or 0) - spent)
    rest = DEPLOY_ORDER[DEPLOY_ORDER.index(stage) + 1:]
    left += sum(med[k] or 0 for k in rest if k != "agents")
    return int(left)


def deploy_progress(last, ahead, head, log_text, now=None, history=None):
    """Etap wdrożenia dla paska na górze panelu: stage (pending, queued, check, tests, agents, merge, restart, verify,
    ok, error, rolledback, stalled, running), since (ISO), agents (ile w toku), agentsMax (min), tests (deploy_tests),
    run (postęp testów: deploy_run), stages (czasy zakończonych etapów), left (szacunek sekund do końca albo None)."""
    now = now or datetime.datetime.now()
    last = last if isinstance(last, dict) else {}
    state, text = str(last.get("state") or ""), str(last.get("text") or "")
    lines = [x.rstrip("\r") for x in (log_text or "").splitlines()]
    out = {"stage": "", "since": str(last.get("at") or ""), "agents": 0, "agentsMax": 0, "tests": None,
           "head": head or "", "sha": str(last.get("sha") or "")[:12], "run": deploy_run(last),
           "stages": deploy_stages(last), "left": None}
    if state == "waiting":
        out["stage"] = "agents"
        m = re.search(r"\((\d+)\)", text)
        out["agents"] = int(m.group(1)) if m else 0
        for line in lines:
            t = _LOG_TIME.match(line)
            w = t and re.match(r"Agenci pracują \((\d+)\): czekam najwyżej (\d+) min", t.group(4))
            if w:
                out["since"] = _log_at(tuple(int(t.group(i)) for i in (1, 2, 3)), last.get("startedAt")) or out["since"]
                out["agentsMax"] = int(w.group(2))
                break
    elif state == "running":
        out["stage"] = next((k for p, k in _DEPLOY_STEPS if text.startswith(p)), "running")
        if last.get("stage") in DEPLOY_ORDER and last.get("stage") != "agents":
            out["stage"] = last["stage"]                # nowy skrypt: etap wprost, z czasem startu etapu
            out["since"] = str(last.get("stageAt") or out["since"])
    elif state in ("queued", "ok", "error", "rolledback"):
        out["stage"] = state
    if out["stage"] not in ("ok", "error", "rolledback", "") and state:
        # „waiting” skrypt zapisuje co 20 s: dłuższa cisza znaczy, że wdrożenie przerwano (np. limit czasu usługi)
        at = _iso(last.get("at"))
        limit = DEPLOY_WAIT_STALE_MIN if state == "waiting" else DEPLOY_STALE_MIN
        if at and now - at > datetime.timedelta(minutes=limit):
            out.update(stage="stalled", since=str(last.get("at") or ""))
    if out["stage"] in ("agents", "merge", "restart", "verify", "ok", "error", "rolledback", "stalled"):
        out["tests"] = deploy_tests(lines)
    if out["stage"] in DEPLOY_ORDER:
        out["left"] = deploy_estimate(out["stage"], last, out["run"], history, now)
    # nic nie trwa, a na gałęzi są nowe zmiany: czekają na start (automat) albo na przycisk „Wdróż”
    failed_head = out["stage"] in ("error", "rolledback") and head and out["sha"].startswith(head)
    if ahead and out["stage"] in ("", "ok", "error", "rolledback", "stalled") and not failed_head:
        out["previous"] = out["stage"]
        out["stage"] = "pending"
    return out


def deploy_state():
    """Blok "deploy" w /api/data albo None, gdy na tej maszynie nie ma kopii roboczej rozwoju."""
    if not os.path.isdir(os.path.join(DEV_REPO, ".git")):
        return None
    out = dict(_deploy_branch())
    last = load_json(os.path.join(DEPLOY_DIR, "stan.json"), None)
    out["last"] = last if isinstance(last, dict) else None
    hist = load_json(os.path.join(DEPLOY_DIR, "historia.json"), []) if out["last"] else []
    text = (projekt.read(os.path.join(DEPLOY_DIR, "ostatnie.log")) or "") if out["last"] else ""
    if out["last"] and out["last"].get("state") in ("error", "rolledback"):
        out["log"] = "\n".join(_redact(x) for x in text.splitlines()[-40:])
    cm = out.get("commits") or []
    out["progress"] = deploy_progress(out["last"], out.get("ahead") or 0, cm[0]["sha"] if cm else "", text, history=hist)
    out.update(branch=DEV_BRANCH, repo=DEV_REPO, testUrl=TEST_URL, testPassword=_test_password(),
               auto=os.path.exists(AUTO_UNIT))
    return out


def start_deploy(body):
    """POST /api/wdroz: uruchamia wdroz-panel.service (testy, scalenie, restart, kontrola, powrót przy błędzie)."""
    st = deploy_state()
    if st is None:
        return 400, "Rozwój na serwerze nie jest zainstalowany (uruchom/serwer/zainstaluj-rozwoj.sh)."
    last = st.get("last") or {}
    if last.get("state") in ("queued", "running", "waiting"):     # waiting: wdrożenie czeka na koniec pracy agentów
        started = _iso(last.get("at"))
        if started and datetime.datetime.now() - started < datetime.timedelta(minutes=30):
            return 409, "Wdrożenie już trwa."
    if not st.get("ahead"):
        return 400, "Na gałęzi %s nie ma nowych zmian." % DEV_BRANCH
    try:
        r = subprocess.run(DEPLOY_CMD, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as e:
        return 500, "Nie uruchomiono wdrożenia: %s" % e
    if r.returncode:
        return 500, "Nie uruchomiono wdrożenia: %s" % ((r.stderr or r.stdout).strip()[:200] or "błąd sudo")
    os.makedirs(DEPLOY_DIR, exist_ok=True)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    projekt.write_atomic(os.path.join(DEPLOY_DIR, "stan.json"),
                         json.dumps({"state": "queued", "text": "W kolejce", "at": now, "startedAt": now}, ensure_ascii=False))
    _deploy["at"] = 0.0
    return 200, ""


DRIVE_BACK_PAGE = ('<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" '
                   'content="width=device-width,initial-scale=1"><title>Google Drive</title></head><body '
                   'style="font:16px system-ui,sans-serif;padding:24px"><p>%s</p><p><a href="/#koszty?k=drive">Panel</a></p>'
                   '</body></html>')
DRIVE_BACK_REDIRECT = ('<!doctype html><html lang="pl"><meta charset="utf-8"><title>Google Drive</title>'
                       '<meta http-equiv="refresh" content="0;url=%s">'
                       '<p>Google Drive połączony. <a href="%s">Wróć do panelu</a>.</p></html>')
KONTA_BACK_REDIRECT = ('<!doctype html><html lang="pl"><meta charset="utf-8"><title>Zalogowano</title>'
                       '<meta http-equiv="refresh" content="0;url=%s">'
                       '<p>Zalogowano. <a href="%s">Wróć do panelu</a>.</p></html>')
KONTA_BACK_PAGE = ('<!doctype html><html lang="pl"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                   '<title>Logowanie</title><p>%s</p><p><a href="/">Wróć do panelu</a></p></html>')
_drive = {"obj": None}


def drive_parts(pid):
    data, _ = load_projects(resolve=False)
    return [p["id"] for p in data["projects"] if p.get("partOf") == pid]


def drive_parent(pid):
    data, _ = load_projects(resolve=False)
    return next((p.get("partOf") or "" for p in data["projects"] if p["id"] == pid), "")


def get_drive():
    """Połączenia Google Drive projektów (drive.py); jedno na proces."""
    if _drive["obj"] is None:
        env = os.environ.get       # PANEL_RCLONE*, PANEL_DRIVE_*: atrapa i osobne pliki (testy, zrzuty)
        helper = env("PANEL_DRIVE_HELPER")
        _drive["obj"] = drive.Drive(card_dir, rclone=env("PANEL_RCLONE"), conf=env("PANEL_RCLONE_CONF"),
                                    data_dir=env("PANEL_DRIVE_DIR"), helper=helper.split() if helper else None,
                                    parts=drive_parts)
    return _drive["obj"]


_resources = {"obj": None}


def _resource_projects():
    """{id: (nazwa, [repozytorium, folder karty])} z rejestru dla rozmiarów projektów."""
    data, index = load_projects(resolve=False)
    names = {p["id"]: p["name"] for p in data["projects"]}
    return {pid: (names.get(pid, pid), [folder, card_dir(pid) or ""]) for pid, folder in index.items()}


def resources_state():
    """Blok "resources" w /api/data: tylko na serwerze z Linuksem (na Macu None)."""
    if not sys.platform.startswith("linux") and not os.environ.get("PANEL_ZASOBY"):
        return None
    if _resources["obj"] is None:
        home = os.path.expanduser("~")
        folders = [("Repozytoria projektów", os.path.join(home, "projekty")),
                   ("Karty, posty i media", os.path.join(os.path.dirname(HERE), "szkice")),
                   ("Kopie zapasowe", os.path.join(home, "kopie")),
                   ("Dane panelu", os.path.join(home, "dane")),
                   ("Narzędzia (nagrywanie)", os.path.join(home, "narzedzia"))]
        _resources["obj"] = zasoby.Resources(folders, _resource_projects)
    return _resources["obj"].state()


def server_state(now=None):
    """Blok "server" w /api/data albo None, gdy nie ma ani pliku zdrowia, ani pliku kopii.

    Zdrowie: wiersze nazwa=ok|zle|brak (PANEL_ZDROWIE_STAN, domyślnie /home/panel/.zdrowie-stan).
    Kopia: JSON (PANEL_KOPIA_STAN, domyślnie /home/panel/kopie/ostatnia.json) z polami "at" (czas kopii)
    i "offsiteAt" (czas wysyłki poza serwer, null bez wysyłki); "at" to czas odczytu zdrowia."""
    now = now or datetime.datetime.now()
    health = os.environ.get("PANEL_ZDROWIE_STAN", "").strip() or HEALTH_FILE
    backup = os.environ.get("PANEL_KOPIA_STAN", "").strip() or BACKUP_FILE
    text = projekt.read(health)
    info = load_json(backup, None) if os.path.isfile(backup) else None
    if text is None and info is None:
        return None
    checks = {}
    for line in (text or "").splitlines():
        name, sep, value = line.strip().partition("=")
        if sep and re.match(r"^[\w.-]{1,40}$", name) and value.strip() in HEALTH_VALUES:
            checks[name] = value.strip()
    info = info if isinstance(info, dict) else {}
    at = _iso(info.get("at"))
    off = _iso(info.get("offsiteAt"))
    if off is None and info.get("offsite") is True:
        off = at
    stamp = health if text is not None else backup
    try:
        read_at = datetime.datetime.fromtimestamp(os.path.getmtime(stamp))
    except OSError:
        read_at = now
    return {"checks": checks, "backupAt": at.isoformat(timespec="seconds") if at else None,
            "backupOff": bool(off and datetime.timedelta(0) <= now - off <= datetime.timedelta(hours=BACKUP_OFF_HOURS)),
            "at": read_at.isoformat(timespec="seconds")}


def project_history(out):
    """Projekty z rejestru: zapis dzisiejszego stanu i 63 dni wstecz; przykładowe: historia przykładowa."""
    today = datetime.date.fromisoformat(out["today"])
    if out["projectsSource"] != "registry":
        return historia.sample(SAMPLE_HISTORY, today)
    try:
        historia.save(historia.snapshot(out["tasks"], [p["id"] for p in out["projects"]], today))
    except OSError as e:
        agents.log("historia: nie zapisano stanu (%s)" % e)
    return historia.load(today)


# ---------- dostęp spoza tego komputera (PANEL_TOKEN) ----------
SESSION_COOKIE = "panel_sesja"
LOGIN_TRIES, LOGIN_WINDOW, LOGIN_DELAY = 10, 60, 1.0
_fails = collections.deque()
_fails_lock = threading.Lock()


def _derive(label):
    return hmac.new(TOKEN.encode("utf-8"), label.encode("utf-8"), hashlib.sha256).hexdigest()


SESSION_DAYS = 30


def _session_sig(stamp):
    """Podpis sesji: HMAC z hasła, losowego klucza sesji (stan panelu) i chwili logowania."""
    return _derive("panel-sesja|%s|%d" % (get_agents().session_key(), stamp))


def session_value(now=None):
    """Wartość ciasteczka „chwila.podpis”: bez hasła; ważna SESSION_DAYS dni albo do „Wyloguj wszędzie”."""
    stamp = int(now if now is not None else time.time())
    return "%d.%s" % (stamp, _session_sig(stamp))


def session_ok(value, now=None):
    stamp, _, sig = str(value or "").partition(".")
    if not stamp.isdigit() or len(stamp) > 12 or not sig:
        return False
    age = (now if now is not None else time.time()) - int(stamp)
    if age > SESSION_DAYS * 86400 or age < -300:
        return False
    return hmac.compare_digest(sig.encode("utf-8"), _session_sig(int(stamp)).encode("ascii"))


def logout_all(body):
    """POST /api/session/logout-all: nowy klucz sesji, wszystkie ciasteczka tracą ważność."""
    return get_agents().reset_sessions()


_key_warned = []


def local_guard():
    """Czy zapis z tego komputera wymaga sesji albo klucza: przy pliku klucza, przy agentach jako osobny użytkownik
    i na serwerze (PANEL_MACHINE=cloud). Na Macu i PC bez tych ustawień jak dotąd (agent i tak działa jako właściciel)."""
    if LOCAL_KEY_FILE or os.environ.get("PANEL_AGENT_USER", "").strip():
        return True
    try:
        return get_agents().machine == "cloud"
    except Exception:
        return True


def key_file_exposed(st, agent_user=""):
    """Czy plik klucza mógłby przeczytać ktoś poza właścicielem pliku, grupą panelu i root: prawa dla innych
    albo prawa dla grupy, do której należy użytkownik agenta (PANEL_AGENT_USER)."""
    if st.st_mode & 0o007:
        return True
    if not st.st_mode & 0o070:
        return False
    if not agent_user:
        return False
    try:
        import grp
        import pwd
        user = pwd.getpwnam(agent_user)
        group = grp.getgrgid(st.st_gid)
    except (ImportError, KeyError):
        return True                     # nie da się sprawdzić grupy: bezpieczniej odrzucić
    return user.pw_gid == st.st_gid or agent_user in group.gr_mem or user.pw_uid == st.st_uid


def local_key_ok(given):
    """Nagłówek X-Panel-Klucz równy zawartości PANEL_LOKALNY_KLUCZ_PLIK. Plik, który mógłby przeczytać agent
    (prawa dla innych albo dla grupy agenta, key_file_exposed), jest odrzucany; klucz krótszy niż 16 znaków też."""
    given = str(given or "").strip()
    if not LOCAL_KEY_FILE or not given:
        return False
    try:
        if os.name != "nt" and key_file_exposed(os.stat(LOCAL_KEY_FILE),
                                                os.environ.get("PANEL_AGENT_USER", "").strip()):
            if not _key_warned:
                _key_warned.append(1)
                agents.log("Plik klucza lokalnego może przeczytać agent albo inni użytkownicy: chmod 640, "
                           "grupa bez użytkownika agenta (%s)" % LOCAL_KEY_FILE)
            return False
        with open(LOCAL_KEY_FILE, encoding="utf-8") as f:
            key = f.read().strip()
    except (OSError, UnicodeDecodeError):
        return False
    return len(key) >= 16 and hmac.compare_digest(given.encode("utf-8"), key.encode("utf-8"))


def ics_key():
    """Klucz subskrypcji kalendarza: inna pochodna hasła niż ciasteczko."""
    return _derive("panel-ics")[:32]


def login_blocked(add=False):
    """Czy wyczerpano limit błędnych prób w ostatniej minucie; add dopisuje błędną próbę."""
    now = time.time()
    with _fails_lock:
        while _fails and now - _fails[0] > LOGIN_WINDOW:
            _fails.popleft()
        if add:
            _fails.append(now)
            return False
        return len(_fails) >= LOGIN_TRIES


LOGIN_PAGE = """<!doctype html><html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Projekty · logowanie</title>
@@APP@@
<style>
:root{--bg:#f6f7f9;--surface:#fff;--line:#dde1e7;--ink:#1d2433;--ink-3:#5a6577;--accent:#2563c9;--accent-ink:#fff;--ctl-line:#7d8696;--bad:#a8281a;
  --font:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue","Noto Sans",Arial,sans-serif;color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{--bg:#15171c;--surface:#1d2027;--line:#30353f;--ink:#e7e9ee;--ink-3:#8d95a3;--accent:#6b9ef0;--accent-ink:#0f1420;--ctl-line:#6b7382;--bad:#ffaaa0}}
html,body{height:100%%;margin:0}
body{background:var(--bg);color:var(--ink);font:15px/1.5 var(--font);display:flex;align-items:center;justify-content:center}
@media (max-width:620px){body{align-items:flex-start;padding-top:12vh;box-sizing:border-box}}
form{width:min(340px,calc(100vw - 32px));box-sizing:border-box;padding:24px;border:1px solid var(--line);border-radius:8px;background:var(--surface);display:grid;grid-template-columns:minmax(0,1fr);gap:12px}
.brand{display:flex;align-items:center;gap:10px}
.mark{width:32px;height:32px;border-radius:6px;background:var(--accent);color:var(--accent-ink);display:grid;place-items:center;font-weight:700;font-size:13px}
h1{margin:0;font-size:18px;line-height:1.2}
.brand small{display:block;font-size:13px;color:var(--ink-3)}
label{font-weight:600;font-size:14px}
.pw{display:flex;gap:8px}
input,button{box-sizing:border-box;font:inherit;border-radius:6px;min-height:44px}
input{flex:1 1 0;width:0;min-width:0;padding:8px 12px;background:var(--surface);color:var(--ink);border:1px solid var(--ctl-line)}
button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
input:focus-visible{outline:none;border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
button{padding:8px 14px;font-weight:600;cursor:pointer}
.pokaz{background:var(--surface);color:var(--ink);border:1px solid var(--ctl-line)}
.wejdz{width:100%%;background:var(--accent);color:var(--accent-ink);border:0}
p.blad{margin:0;color:var(--bad)}
</style></head><body><form method="post" action="/wejscie">
<div class="brand"><div class="mark" aria-hidden="true">IS</div><div><h1>Projekty</h1><small>IntegrateSystems</small></div></div>
<label for="haslo">Hasło</label>
<div class="pw"><input type="password" id="haslo" name="haslo" autocomplete="current-password" autofocus required>
<button type="button" class="pokaz" aria-pressed="false" aria-controls="haslo" onclick="var i=document.getElementById('haslo'),on=i.type==='password';i.type=on?'text':'password';this.setAttribute('aria-pressed',on);this.textContent=on?'Ukryj':'Pokaż'">Pokaż</button></div>
<button type="submit" class="wejdz">Zaloguj</button>%s</form></body></html>"""


def login_page(error=""):
    return (LOGIN_PAGE % ('<p class="blad" role="alert">%s</p>' % error if error else "")).replace("@@APP@@", APP_HEAD, 1)


# ---------- eksport terminów do kalendarza (ICS) ----------
def ics_escape(text):
    return str(text).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def ics_fold(line):
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts, cur = [], b""
    for ch in line:
        b = ch.encode("utf-8")
        if len(cur) + len(b) > (75 if not parts else 74):
            parts.append(cur.decode("utf-8"))
            cur = b
        else:
            cur += b
    parts.append(cur.decode("utf-8"))
    return "\r\n ".join(parts)


def ics_event(uid, day, summary, desc, alarm, stamp):
    nxt = day + datetime.timedelta(days=1)
    return ["BEGIN:VEVENT", "UID:%s@panel-agentow" % re.sub(r"[^A-Za-z0-9.-]+", "-", uid), "DTSTAMP:" + stamp,
            "DTSTART;VALUE=DATE:" + day.strftime("%Y%m%d"), "DTEND;VALUE=DATE:" + nxt.strftime("%Y%m%d"),
            "SUMMARY:" + ics_escape(summary), "DESCRIPTION:" + ics_escape(desc), "TRANSP:TRANSPARENT",
            "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:" + ics_escape(alarm),
            "TRIGGER:-PT15H", "END:VALARM", "END:VEVENT"]


def as_day(value):
    try:
        return datetime.date.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def build_ics():
    d, _ = load_projects()
    names = {p["id"]: p["name"] for p in d["projects"]}
    camps = {c["id"]: c["name"] for c in d["campaigns"]}
    quiet = quiet_projects(d)           # wstrzymane, wyłączone, backlog: bez terminów i przypomnień o publikacji
    stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Panel agentow//Terminy POC//PL",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:Terminy projektów",
             "REFRESH-INTERVAL;VALUE=DURATION:PT1H", "X-PUBLISHED-TTL:PT1H"]
    for st in d["stages"]:
        tasks = [t for t in d["tasks"] if t["stage"] == st["id"]]
        done = sum(1 for t in tasks if t["state"] == "done")
        day = as_day(st["date"])
        if not day or st["project"] in quiet or projekt.stage_done(st, tasks):
            continue
        name = names.get(st["project"], st["project"])
        lines += ics_event(st["id"], day, "Termin: %s (%s)" % (st["title"], name),
                           "Projekt: %s. Zadania: %d z %d." % (name, done, sum(t["state"] != "cancelled" for t in tasks)),
                           "Jutro termin: " + st["title"], stamp)
    for t in d["tasks"]:
        day = as_day(t["date"])
        if t["kind"] != "publikacja" or t["state"] in projekt.CLOSED_TASK_STATES or not day or t["project"] in quiet:
            continue
        where = " (%s)" % t["channel"] if t["channel"] else ""
        lines += ics_event("pub-" + t["id"], day, "Publikacja: %s%s" % (t["title"], where),
                           "Kampania: %s. Projekt: %s." % (camps.get(t["campaign"], ""), names.get(t["project"], "")),
                           "Jutro publikacja: " + t["title"], stamp)
    lines.append("END:VCALENDAR")
    return "\r\n".join(ics_fold(l) for l in lines) + "\r\n"


# ---------- posty (stały rytm marketingu) ----------
POST_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


MEDIA_TYPES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
               ".gif": "image/gif", ".mp4": "video/mp4", ".mov": "video/quicktime"}
MEDIA_MAX = 300 * 1024 * 1024
MEDIA_DIRS = ("posty", "media", "studio")      # w folderze karty: posty, Twoje wgrane pliki, studio filmów


def card_dir(pid):
    """Folder karty projektu (tam, gdzie leży KARTA.md) albo None."""
    _, index = load_projects(resolve=False)
    folder = index.get(str(pid or ""))
    return os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md"))) if folder else None


DRIVE_FIRST = 60           # pliki z Google Drive projektu w pierwszej odpowiedzi /api/media (reszta stronami)
DRIVE_PAGE_MAX = 300       # najwięcej plików Drive na stronę (/api/media/drive)
DRIVE_SCAN_FILES = 20000   # najwięcej plików przejrzanych w zamontowanym Drive projektu
DRIVE_SCAN_SECONDS = 20    # najdłuższe przeglądanie Drive (pierwszy odczyt idzie przez Google)
DRIVE_SCAN_TTL = 300       # s pamięci listy plików Drive projektu
_drive_scan = {}           # pid -> (czas, punkt montowania, wynik)
_drive_scan_lock = threading.Lock()


def drive_media(pid):
    """Zdjęcia i filmy z zamontowanego Google Drive projektu (media/drive, także cały dysk): {"items", "truncated"},
    najnowsze najpierw; podfolder Drive w polu folder. Z limitem plików i czasu, wynik pamiętany DRIVE_SCAN_TTL s."""
    mnt = get_drive().mount_path(pid)
    if not mnt:
        return {"items": [], "truncated": False}
    key = (mnt, get_drive().choice(pid))
    with _drive_scan_lock:
        hit = _drive_scan.get(pid)
        if hit and hit[1] == key and time.time() - hit[0] < DRIVE_SCAN_TTL:
            return hit[2]
    cards = os.path.dirname(os.path.dirname(mnt))
    items, seen, end, cut = [], 0, time.time() + DRIVE_SCAN_SECONDS, False
    for root, dirs, files in os.walk(mnt, onerror=lambda e: None):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for f in files:
            seen += 1
            ext = os.path.splitext(f)[1].lower()
            if f.startswith(".") or ext not in MEDIA_TYPES:
                continue
            path = os.path.join(root, f)
            try:
                st = os.stat(path)
            except OSError:
                continue
            sub = os.path.relpath(root, mnt).replace(os.sep, "/")
            items.append({"project": pid, "path": os.path.relpath(path, cards).replace(os.sep, "/"), "name": f,
                          "kind": "video" if ext in (".mp4", ".mov") else "image", "size": st.st_size,
                          "at": int(st.st_mtime), "source": "drive", "folder": "" if sub == "." else sub})
        if seen >= DRIVE_SCAN_FILES or time.time() > end:
            cut = True
            break
    items.sort(key=lambda x: -x["at"])
    res = {"items": items, "truncated": cut}
    with _drive_scan_lock:
        _drive_scan[pid] = (time.time(), key, res)
    return res


def drive_media_page(pid, offset=0, limit=DRIVE_PAGE_MAX):
    """GET /api/media/drive: strona plików Drive projektu (offset, limit ≤ DRIVE_PAGE_MAX)."""
    if not card_dir(pid):
        return 404, "Nie ma tego projektu.", {}
    try:
        offset, limit = max(0, int(offset or 0)), min(DRIVE_PAGE_MAX, max(1, int(limit or DRIVE_PAGE_MAX)))
    except (TypeError, ValueError):
        return 400, "Zły numer strony.", {}
    res = drive_media(pid)
    return 200, "", {"items": res["items"][offset:offset + limit], "total": len(res["items"]),
                     "truncated": res["truncated"]}


def media_list(with_drive=None):
    """Zdjęcia i filmy ze wszystkich projektów: posty/, media/ (wgrane), studio/. Najnowsze najpierw.
    Google Drive (media/drive) osobno: pierwsze DRIVE_FIRST plików na projekt, liczby w with_drive (dict)."""
    _, index = load_projects(resolve=False)
    out, drive_out = [], []
    for pid, folder in index.items():
        cards = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
        if get_drive().mount_path(pid):
            res = drive_media(pid)
            drive_out += res["items"][:DRIVE_FIRST]
            if with_drive is not None and res["items"]:
                with_drive[pid] = {"total": len(res["items"]), "truncated": res["truncated"]}
        for sub in MEDIA_DIRS:
            for root, dirs, files in os.walk(os.path.join(cards, sub)):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                if sub == "media" and root == os.path.join(cards, sub) and "drive" in dirs:
                    dirs.remove("drive")       # Google Drive: drive_media (limit, strony)
                for f in files:
                    ext = os.path.splitext(f)[1].lower()
                    if f.startswith(".") or ext not in MEDIA_TYPES:
                        continue
                    path = os.path.join(root, f)
                    try:
                        st = os.stat(path)
                    except OSError:
                        continue
                    rel = os.path.relpath(path, cards).replace(os.sep, "/")
                    item = {"project": pid, "path": rel, "name": f, "kind": "video" if ext in (".mp4", ".mov") else "image",
                            "size": st.st_size, "at": int(st.st_mtime), "source": sub}
                    m = re.match(r"^posty/(\d{4}-\d\d-\d\d)", rel)
                    if m:
                        item["day"] = m.group(1)
                    out.append(item)
    out.sort(key=lambda x: -x["at"])
    return out[:3000] + drive_out


def media_file(pid, rel):
    """Ścieżka pliku z media_list (tylko w posty/, media/, studio/ karty, tylko znane rozszerzenia) albo None."""
    cards = card_dir(pid)
    rel = str(rel or "")
    parts = rel.split("/")
    if not cards or not rel or rel.startswith("/") or parts[0] not in MEDIA_DIRS or any(x.startswith(".") or not x for x in parts):
        return None
    path = os.path.realpath(os.path.join(cards, rel))
    if _inside(os.path.join(cards, "media", "drive"), path) and not get_drive().folder_allowed(pid):
        return None
    if os.path.commonpath([cards, path]) != cards or os.path.splitext(path)[1].lower() not in MEDIA_TYPES \
            or not os.path.isfile(path) or os.path.basename(path).startswith("."):
        return None
    return path


def task_post(pid, day, index=None, tid=""):
    """Folder posta publikacji tid dla publikacja.py i wyniki.py (find_post; bez tid: po dniu bez wątpliwości)."""
    return find_post(pid, day, tid, None, index)


def post_folder(pid, day, index=None):
    """Folder posta: <karta projektu>/posty/<dzień>-<nazwa>/. None, gdy go nie ma albo dane są niepoprawne."""
    if not POST_DAY.match(day or ""):
        return None
    if index is None:
        _, index = load_projects(resolve=False)
    folder = index.get(pid)
    if not folder:
        return None
    cards = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
    base = os.path.join(cards, "posty")
    try:
        names = sorted(n for n in os.listdir(base) if n.startswith(day + "-") or n == day)
    except OSError:
        return None
    for n in names:
        path = os.path.realpath(os.path.join(base, n))
        if os.path.commonpath([os.path.realpath(base), path]) == os.path.realpath(base) and os.path.isdir(path):
            return path
    return None


def ad_folder(pid, day, code, index=None):
    """Folder grafiki reklamy: posty/<dzień>-…<kod>… (np. 2026-11-26-reklama-s1); bez kodu w nazwie jedyny folder
    tego dnia. Kilka reklam tego samego dnia rozróżnia kod. None, gdy brak."""
    if not POST_DAY.match(day or ""):
        return None
    if index is None:
        _, index = load_projects(resolve=False)
    folder = index.get(pid)
    if not folder:
        return None
    base = os.path.join(os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md"))), "posty")
    try:
        names = sorted(n for n in os.listdir(base) if (n.startswith(day + "-") or n == day)
                       and os.path.isdir(os.path.join(base, n)) and not os.path.islink(os.path.join(base, n)))
    except OSError:
        return None
    key = projekt.slug(code or "")
    hit = [n for n in names if key and key in n[len(day):].split("-")] if code else []
    if not hit and len(names) == 1:
        hit = names
    return os.path.join(base, hit[0]) if hit else None


def campaign_ads(out, index):
    """Reklamy kampanii (projekt.ad_states) z grafiką z folderu posta: „grafika gotowa”, miniatura w panelu."""
    by_camp = {}
    for t in out["tasks"]:
        if t.get("row") == "reklama":
            by_camp.setdefault(t.get("campaign"), []).append(t)
    for c in out["campaigns"]:
        rows = [t for t in out["tasks"] if t.get("campaign") == c["id"]]
        images = {}
        for t in by_camp.get(c["id"], []):
            folder = ad_folder(t["project"], str(t.get("date") or "")[:10], t.get("adCode"), index)
            if folder and any(os.path.isfile(os.path.join(folder, n)) for n in ("grafika.png", "grafika.svg")):
                images[t["id"]] = True
        c["ads"] = projekt.ad_states(rows, images)


def create_campaign(body):
    """POST /api/campaign/new {project, name, channels, format, budget, start, end, target?, metric?, goal?}:
    szkic kampanii (stan: plan) i zadanie agenta „Przygotuj plan kampanii …”. Panel niczego nie publikuje."""
    pid = body.get("project")
    data, index = load_projects(resolve=False)
    if data["projectsSource"] != "registry":
        return 409, "Wybierz projekt z rejestru."
    folder = index.get(pid) if isinstance(pid, str) else None
    if not folder:
        return 404, "Nie ma takiego projektu."
    card = projekt.read(os.path.join(folder, "KARTA.md")) or ""
    try:
        with _write_lock:
            rel, title = projekt.new_campaign(folder, body, photos_only=agents.photos_only(card))
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e
    except OSError:
        return 400, "Projekt nie ma pliku ZADANIA.md."
    return 200, "", {"file": rel, "task": title}


def post_text(folder):
    """Tytuł i teksty kanałów z post.md."""
    out = {"title": "", "sections": {}}
    try:
        with open(os.path.join(folder, "post.md"), encoding="utf-8") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError):
        text = ""
    name = None
    for line in text.split("\n"):
        if line.startswith("# ") and not out["title"]:
            out["title"] = line[2:].strip()
        elif line.startswith("## "):
            name = line[3:].strip()
            out["sections"][name] = ""
        elif name is not None:
            out["sections"][name] += line + "\n"
    out["sections"] = {k: v.strip() for k, v in out["sections"].items()}
    return out["title"], out["sections"]


def post_info(folder):
    """Treści i pliki, które można otworzyć w edytorze posta."""
    title, sections = post_text(folder)
    out = {"title": title, "sections": sections, "folder": os.path.basename(folder),
           "image": any(os.path.exists(os.path.join(folder, name)) for name in ("grafika.png", "grafika.svg"))}
    # imageAt: wersja grafiki (najnowszy z grafika.png i grafika.svg) do odświeżenia podglądu po zmianie
    out["imageAt"] = max([int(os.path.getmtime(os.path.join(folder, n))) for n in ("grafika.png", "grafika.svg")
                          if os.path.exists(os.path.join(folder, n))] or [0])
    fpath = publikacja.Publisher.film(folder)
    # at: zmiana pliku (ctime) do odświeżenia odtwarzacza; czas modyfikacji filmu to wersja scenariusza (Recorder)
    out["film"] = {"name": os.path.basename(fpath), "size": os.path.getsize(fpath),
                   "at": int(os.stat(fpath).st_ctime)} if fpath else None
    tpath = publikacja.Publisher.tiktok_film(folder)          # osobny film na TikToka
    out["filmTiktok"] = {"name": os.path.basename(tpath), "size": os.path.getsize(tpath),
                         "at": int(os.stat(tpath).st_ctime)} if tpath else None
    out["scenario"] = os.path.isfile(os.path.join(folder, film.SCENARIO))
    out["filmInfo"] = film.describe(folder) if out["scenario"] else None     # rodzaj filmu, szablon, błąd scenariusza
    st = film.read_state(folder)
    out["rec"] = {"state": st.get("state", ""), "error": st.get("error", ""), "at": st.get("at", ""),
                  "hint": film.record_hint(st.get("error", "")) if st.get("state") == "error" else "",
                  "shot": st.get("state") == "error" and os.path.isfile(os.path.join(folder, film.ERROR_SHOT))}
    out["filmManual"] = bool(fpath) and os.path.exists(os.path.join(folder, film.MANUAL))
    out["filmStale"] = bool(out["scenario"] and fpath) and studio_stale(folder, fpath)   # starszy niż szablon/marka
    # film starszy niż treść posta (scenariusz albo obrazy posta zmienione po nagraniu): nagra się od nowa
    sv = film.scenario_version(folder) if out["scenario"] and fpath else None
    out["filmOld"] = bool(sv is not None and sv > os.path.getmtime(fpath) and not out["filmManual"])
    out["srt"] = bool(fpath) and os.path.isfile(os.path.join(folder, film.SRT))
    out["photos"] = udostepnij.photos(folder)        # dodatkowe zdjęcia (karuzela na Instagramie)
    out["film4x5"] = bool(fpath) and os.path.isfile(os.path.join(folder, film.FEED))
    prev = os.path.join(folder, film.PREVIOUS)      # poprzednia wersja filmu (porównanie w panelu)
    out["filmPrev"] = {"at": int(os.stat(prev).st_ctime)} if fpath and os.path.isfile(prev) else None
    return out


def post_image(folder):
    """grafika.png posta; gdy brak albo starsza od grafika.svg, tworzy ją rsvg-convert. None, gdy nie da się."""
    png, svg = os.path.join(folder, "grafika.png"), os.path.join(folder, "grafika.svg")
    fresh = os.path.exists(png) and (not os.path.exists(svg) or os.path.getmtime(png) >= os.path.getmtime(svg))
    if not fresh and os.path.exists(svg) and shutil.which("rsvg-convert"):
        try:
            subprocess.run(["rsvg-convert", "-w", "1080", svg, "-o", png + ".tmp"], check=True, timeout=30,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.replace(png + ".tmp", png)
        except (OSError, subprocess.SubprocessError):
            pass
    return png if os.path.exists(png) else None


# ---------- strona ----------
APP_HEAD = ('<link rel="manifest" href="/app/manifest.webmanifest"><meta name="theme-color" content="#0b1020">'
            '<link rel="icon" href="/app/ikona.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/app/ikona-180.png">'
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
            '<meta name="apple-mobile-web-app-title" content="Projekty"><meta name="apple-mobile-web-app-status-bar-style" content="black">')
# Pliki aplikacji (ikona, manifest): bez danych, dostępne bez logowania, żeby system mógł dodać panel jako aplikację.
APP_DIR = os.path.join(HERE, "app")
APP_FILES = {"manifest.webmanifest": "application/manifest+json", "ikona.svg": "image/svg+xml",
             "ikona-180.png": "image/png", "ikona-192.png": "image/png", "ikona-512.png": "image/png"}


SHELL = ('<!doctype html><html lang="pl"><head><meta charset="utf-8">'
         '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Panel projektów</title>' + APP_HEAD +
         '</head><body>%s</body></html>')


def page_html(preview=None):
    with open(PAGE, encoding="utf-8") as f:
        html = f.read()
    if preview is not None:
        html = html.replace("/*PREVIEW*/null", json.dumps(preview, ensure_ascii=False, separators=(",", ":")), 1)
    return html


def preview_data():
    """Same dane przykładowe, z datami względnymi (strona przelicza je przy otwarciu) i bez ścieżek."""
    out = {"projects": [], "stages": [], "tasks": [], "campaigns": []}
    for folder in sample_folders():
        d = projekt.read_project(folder)
        d["project"]["origin"] = "sample"
        out["projects"].append(d["project"])
        for k in ("stages", "tasks", "campaigns"):
            out[k] += d[k]
    cal = load_json(SAMPLE_CAL, {"calendars": [], "events": []})
    out["projectsSource"] = "sample"
    out["standard"] = projekt.describe()
    out["dayMinutes"] = day_minutes()
    out["pmNote"] = pm_note(True)
    out["history"] = historia.sample(SAMPLE_HISTORY)      # daty względne, jak w zadaniach i etapach
    out["calendar"] = {"calendars": cal.get("calendars", []), "events": cal.get("events", [])}
    block = load_json(SAMPLE_AGENTS, None)
    block = block if isinstance(block, dict) else {}
    # podgląd bez serwera: tylko kontrola plików
    add_checks(out["tasks"], {projekt.slug(os.path.basename(f)): f for f in sample_folders()}, None)
    agents.annotate_sample(out["tasks"], block)    # w podglądzie zadania przykładowe wyglądają jak prawdziwe
    if block:
        block["stats"] = sample_stats(block.get("runs") or [])
        out["agents"] = block
    return out


def sample_stats(runs):
    """Sekcja Użycie w podglądzie: czasy względne („-185m”) z agenci-przyklad.json na ISO, potem usage_stats."""
    now = time.time()

    def iso(value):
        match = re.fullmatch(r"([+-]\d+)m", value) if isinstance(value, str) else None
        return datetime.datetime.fromtimestamp(now + int(match[1]) * 60).isoformat() if match else value
    rows = [dict(r, startedAt=iso(r.get("startedAt")), queuedAt=iso(r.get("queuedAt"))) for r in runs if isinstance(r, dict)]
    return agents.agent_progress.usage_stats(rows, now)


def export_preview(path):
    """Zapisuje stronę z wbudowanymi danymi przykładowymi, bez żadnych danych z kalendarza."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(page_html(preview_data()))
    print("Zapisano", path, os.path.getsize(path), "bajtów")


class Handler(BaseHTTPRequestHandler):
    server_version = "PanelProjektow/1.0"

    def log_request(self, code="-", size="-"):
        if urlparse(getattr(self, "path", "")).path == "/api/drive/powrot":
            return
        super().log_request(code, size)

    def log_message(self, fmt, *args):
        agents.log(fmt % args)

    def _host_ok(self):
        # Kalendarz to dane prywatne: odrzucamy żądania z obcą nazwą hosta (ochrona przed DNS rebinding).
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        return host in {"localhost", "127.0.0.1", "::1", HOST.lower(), *[h.lower() for h in EXTRA_HOSTS]}

    def _client_local(self):
        """Połączenie z tego komputera: adres loopback, lokalna nazwa hosta i brak nagłówków pośrednika.

        Pośrednik (np. `tailscale serve`) łączy się z adresu loopback, ale w imieniu innego urządzenia,
        więc takie żądanie traktujemy jak zdalne i wymagamy hasła.
        """
        ip = self.client_address[0]
        ip = ip[7:] if ip.startswith("::ffff:") else ip
        if not (ip == "::1" or ip.startswith("127.")):
            return False
        if any(self.headers.get(h) for h in ("X-Forwarded-For", "Forwarded", "X-Real-IP", "Tailscale-User-Login")):
            return False
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        return host in ("localhost", "127.0.0.1", "::1")

    def _has_session(self):
        if not TOKEN:
            return False
        try:
            morsel = SimpleCookie(self.headers.get("Cookie") or "").get(SESSION_COOKIE)
        except CookieError:
            return False
        return morsel is not None and session_ok(morsel.value)

    def _allowed(self, path, query=""):
        """Dostęp według AGENCI.md. Gdy żądanie nie przechodzi, wysyła odmowę i zwraca False."""
        if self._client_local():
            if self.command != "POST" or path == "/wejscie" or not local_guard() or self._has_session() \
                    or local_key_ok(self.headers.get(LOCAL_KEY_HEADER)):
                return True
            self._send(401, json.dumps({"ok": False, "error": "Zapis z tego komputera wymaga zalogowania albo klucza "
                                        "lokalnego."}, ensure_ascii=False), "application/json; charset=utf-8")
            return False
        if not TOKEN:
            self._send(403, "Dostęp z innego urządzenia wymaga hasła: ustaw PANEL_TOKEN na serwerze.",
                       "text/plain; charset=utf-8")
            return False
        if path == "/wejscie" or self._has_session() or self._app_file(path):
            return True
        if self.command == "GET" and path.startswith("/media/"):     # plik dla Instagrama: jednorazowy token w ścieżce
            return True
        if path.startswith("/podglad/"):        # podgląd strony w ramce bez ciasteczka: klucz projektu w ścieżce
            if self.command == "GET" and get_agents().site.key_ok(path):
                return True
            self._send(401, "Wymagane hasło.", "text/plain; charset=utf-8")
            return False
        if self.command == "GET" and path == "/api/drive/powrot":    # powrót z Google: jednorazowy state logowania
            return True
        if self.command == "GET" and path == "/api/konta/powrot":    # powrót z Facebooka, Google, LinkedIn, TikToka (konta.py)
            return True
        if self.command in ("GET", "OPTIONS") and path.startswith("/udostepnij/"):   # pakiet: token w ścieżce
            return True
        if path == "/terminy.ics":
            key = (parse_qs(query).get("k") or [""])[0]
            if self.command == "GET" and hmac.compare_digest(key.encode("utf-8"), ics_key().encode("ascii")):
                return True
            self._send(401, "Wymagany klucz.", "text/plain; charset=utf-8")
        elif path.startswith("/api/"):
            self._send(401, json.dumps({"ok": False, "error": "Wymagane hasło."}, ensure_ascii=False),
                       "application/json; charset=utf-8")
        else:
            self._redirect("/wejscie")
        return False

    @staticmethod
    def _app_file(path):
        return path.startswith("/app/") and path[5:] in APP_FILES

    def _send(self, code, body, ctype, headers=()):
        raw = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        if not any(name.lower() == "cache-control" for name, _ in headers):
            self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(raw)

    def _send_range(self, body, ctype, disposition="inline", extra=()):
        """Bajty pliku z obsługą nagłówka Range (film w Safari wymaga odpowiedzi 206)."""
        size = len(body)
        head = [("Cache-Control", "no-store"), ("Content-Disposition", disposition), ("Accept-Ranges", "bytes"), *extra]
        m = re.match(r"^bytes=(\d*)-(\d*)$", (self.headers.get("Range") or "").strip())
        if not m or not (m.group(1) or m.group(2)):
            return self._send(200, body, ctype, head)
        if m.group(1):
            start = int(m.group(1))
            end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
        else:
            start, end = max(0, size - int(m.group(2))), size - 1
        if start >= size or start > end:
            return self._send(416, b"", ctype, head + [("Content-Range", "bytes */%d" % size)])
        return self._send(206, body[start:end + 1], ctype, head + [("Content-Range", "bytes %d-%d/%d" % (start, end, size))])

    def _redirect(self, where, headers=()):
        self._send(303, "", "text/plain; charset=utf-8", [("Location", where)] + list(headers))

    def _https(self):
        """Żądanie przyszło przez HTTPS: pośrednik (Caddy) ustawia X-Forwarded-Proto: https."""
        proto = (self.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower()
        return proto == "https"

    def _login(self):
        """POST /wejscie: formularz z polem haslo. Błędna próba: odpowiedź po 1 s, najwyżej 10 na minutę."""
        if self._client_local() and not (local_guard() and TOKEN):
            return self._redirect("/")
        if login_blocked():
            return self._send(429, login_page("Za dużo prób. Spróbuj za minutę."), "text/html; charset=utf-8")
        given = ""
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if 0 < size <= 1024:
                given = (parse_qs(self.rfile.read(size).decode("utf-8")).get("haslo") or [""])[0].strip()
        except (ValueError, UnicodeDecodeError):
            given = ""
        if given and hmac.compare_digest(given.encode("utf-8"), TOKEN.encode("utf-8")):
            cookie = "%s=%s; HttpOnly; SameSite=Strict; Path=/; Max-Age=%d" % (SESSION_COOKIE, session_value(),
                                                                               SESSION_DAYS * 86400)
            if self._https():
                cookie += "; Secure"
            return self._redirect("/", [("Set-Cookie", cookie)])
        login_blocked(add=True)
        time.sleep(LOGIN_DELAY)
        return self._send(401, login_page("Błędne hasło."), "text/html; charset=utf-8")

    def do_GET(self):
        if not self._host_ok():
            return self._send(403, "Niedozwolony host", "text/plain; charset=utf-8")
        url = urlparse(self.path)
        path = url.path
        if not self._allowed(path, url.query):
            return
        if path.startswith("/media/"):
            parts = path.split("/")
            f = get_publisher().media_file(parts[2]) if len(parts) == 4 and re.match(r"^[0-9a-f]{32}$", parts[2]) else None
            if not f or os.path.basename(f) != parts[3]:
                return self._send(404, "Nie znaleziono", "text/plain; charset=utf-8")
            ctype = {".jpg": "image/jpeg", ".mp4": "video/mp4", ".mov": "video/quicktime"}.get(os.path.splitext(f)[1], "application/octet-stream")
            with open(f, "rb") as fh:
                return self._send(200, fh.read(), ctype, [("Cache-Control", "no-store")])
        if path.startswith("/udostepnij/"):
            return self._share_get(path, parse_qs(url.query))
        if path.startswith("/podglad/"):
            code, body, ctype, headers = get_agents().site.serve(path)
            return self._send(code, body, ctype, headers)
        hit = get_wyniki().api_get(path, parse_qs(url.query)) if path.startswith("/api/") else None
        if not hit and path.startswith("/api/meta-analiza"):
            hit = get_meta_analiza().api_get(path, parse_qs(url.query))
            if hit and path == "/api/meta-analiza" and hit[0] == 200 and isinstance(hit[1], dict):
                try:                            # stan odczytu Meta z serwera (wariant B), bez tokenu
                    hit[1]["odczyt"] = meta_odczyt.stan_odczytu(hit[1].get("project") or "")
                except Exception:  # noqa: BLE001  (stan odczytu nie może zablokować widoku)
                    pass
        if hit:
            return self._send(hit[0], json.dumps(hit[1], ensure_ascii=False), "application/json; charset=utf-8")
        if path == "/api/strona":
            code, err, extra = get_agents().site.info((parse_qs(url.query).get("project") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path in ("/api/udostepnij", "/api/instagram/udostepnij"):       # czy rozszerzenie pobrało pakiet
            st = SHARES.status((parse_qs(url.query).get("t") or [""])[0])
            return self._send(200 if st else 404, json.dumps(dict(st or {}, ok=bool(st)), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/wejscie":
            if self._has_session() or (self._client_local() and not (local_guard() and TOKEN)):
                return self._redirect("/")
            return self._send(200, login_page(), "text/html; charset=utf-8")
        if path in ("/", "/index.html"):
            return self._send(200, SHELL % page_html(), "text/html; charset=utf-8")
        if path == "/podglad":
            return self._send(200, SHELL % page_html(preview_data()), "text/html; charset=utf-8")
        if path == "/api/data":
            return self._send(200, data_cached(), "application/json; charset=utf-8")
        if path == "/api/wersje":                  # wersje panelu z listą zmian (wersje.py), najnowsza pierwsza
            return self._send(200, json.dumps({"items": get_versions().list()}, ensure_ascii=False),
                              "application/json; charset=utf-8", [("Cache-Control", "no-store")])
        if path == "/terminy.ics":
            return self._send(200, build_ics(), "text/calendar; charset=utf-8")
        if path == "/api/agent/zlecenie-wynik":
            name = (parse_qs(url.query).get("id") or [""])[0]
            body = get_agents().orders.result(name)
            return self._send(200 if body is not None else 404, body if body is not None else "Nie znaleziono wyniku.",
                              "text/plain; charset=utf-8", [("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff")])
        if path == "/api/agent/przebieg":          # przebieg uruchomienia na żywo (wiersze po numerze od=)
            qs = parse_qs(url.query)
            code, err, extra = get_agents().run_log((qs.get("id") or [""])[0], (qs.get("od") or ["0"])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8", [("Cache-Control", "no-store")])
        if path == "/api/agent/zrzut":             # zrzut PNG z .zrzuty/ katalogu roboczego uruchomienia strony
            qs = parse_qs(url.query)
            code, body = get_agents().shot_file((qs.get("id") or [""])[0], (qs.get("plik") or [""])[0])
            if code != 200:
                return self._send(404, "Nie znaleziono", "text/plain; charset=utf-8")
            return self._send(200, body, "image/png", [("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                                                       ("Content-Disposition", "inline")])
        if path == "/api/agent/diff":
            qs = parse_qs(url.query)
            code, text = get_agents().diff((qs.get("id") or [""])[0], (qs.get("project") or [""])[0],
                                           (qs.get("branch") or [""])[0])
            if code == 200:
                return self._send(200, text, "text/plain; charset=utf-8")
            return self._send(code, json.dumps({"ok": False, "error": text}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/drive":
            code, err, extra = get_drive().status((parse_qs(url.query).get("project") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path in ("/api/drive/konta", "/api/drive/foldery"):
            q = parse_qs(url.query)
            pid = (q.get("project") or [""])[0]
            code, err, extra = get_drive().accounts(pid) if path == "/api/drive/konta" else \
                get_drive().folders((q.get("account") or [""])[0], (q.get("odswiez") or [""])[0] == "1", pid)
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/konta/powrot":         # logowanie Meta, Google Ads, LinkedIn; bez sesji: chroni jednorazowy state
            code, text = get_wyniki().konta.back(url.query)
            if code == 303:
                target = html.escape(text, quote=True)
                return self._send(200, KONTA_BACK_REDIRECT % (target, target), "text/html; charset=utf-8",
                                  [("Referrer-Policy", "no-referrer")])
            return self._send(code, KONTA_BACK_PAGE % (html.escape(text)), "text/html; charset=utf-8",
                              [("Referrer-Policy", "no-referrer")])
        if path == "/api/drive/powrot":         # powrót z Google (własny klient OAuth); bez sesji: chroni state
            code, text = get_drive().oauth_back(url.query, redirect=True)
            if code == 303:
                # Nowy dokument panelu kończy przekierowanie z obcej domeny. Kolejne żądanie
                # do własnej witryny dostanie ciasteczko sesji SameSite=Strict.
                target = html.escape(text, quote=True)
                return self._send(200, DRIVE_BACK_REDIRECT % (target, target), "text/html; charset=utf-8",
                                  [("Referrer-Policy", "no-referrer")])
            return self._send(code, DRIVE_BACK_PAGE % (html.escape(text)), "text/html; charset=utf-8",
                              [("Referrer-Policy", "no-referrer")])
        if path == "/api/asystent/karty":
            code, err, extra = get_agents().assistant_cards_get()
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/asystent":
            code, err, extra = get_agents().assistant_get()
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/project/chat":
            code, err, extra = get_agents().project_chat_get((parse_qs(url.query).get("project") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/task/chat":
            code, err, extra = get_agents().chat_get((parse_qs(url.query).get("id") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/odbior":                 # strona „Odbiór pracy”: zadanie, wersje wyniku, uruchomienie
            code, err, extra = get_agents().review((parse_qs(url.query).get("id") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path in ("/api/odbior/plik", "/api/odbior/zip"):
            qs = parse_qs(url.query)
            task_id, version, rel = ((qs.get(k) or [""])[0] for k in ("id", "v", "path"))
            full = path.endswith("/zip")
            if full:
                code, body, ctype = get_agents().review_zip(task_id, version)
            else:
                code, body, ctype = get_agents().review_file(task_id, version, rel)
            if code != 200:
                return self._send(code, body, "text/plain; charset=utf-8")
            if qs.get("miniatura") == ["1"]:
                if ctype != "application/pdf":
                    return self._send(404, "Brak miniatury.", "text/plain; charset=utf-8")
                preview = agents.review_pdf_thumbnail(body)
                if not preview:
                    return self._send(404, "Brak miniatury PDF.", "text/plain; charset=utf-8")
                return self._send(200, preview, "image/png", [("Cache-Control", "private, max-age=60")])
            name = "pliki-wyniku.zip" if full else rel.rsplit("/", 1)[-1]
            extra = []
            if not full:                         # typ i piaskownica jak w podglądzie plików (pliki.py): HTML bez sieci
                ctype, extra = pliki.mime_of(name)
            download = full or qs.get("pobierz") == ["1"] or ctype == "application/octet-stream"
            disposition = "attachment; filename*=UTF-8''" + quote(name, safe="") if download else "inline"
            return self._send_range(body, ctype, disposition, extra)
        if path in ("/api/pliki", "/api/pliki/info", "/api/pliki/plik", "/api/pliki/zip"):
            return self._files_get(path, url.query)
        if path == "/api/plik/surowy" and os.path.splitext(str((parse_qs(url.query).get("path") or [""])[0]).lower())[1] in VIDEO_TYPES:
            q = parse_qs(url.query)
            fpath, err = project_file((q.get("project") or [""])[0], (q.get("path") or [""])[0], tuple(VIDEO_TYPES), MEDIA_MAX)
            if not fpath:
                return self._send(404, err, "text/plain; charset=utf-8")
            return self._send_file(fpath, VIDEO_TYPES[os.path.splitext(fpath)[1].lower()], False,
                                   [("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff")])
        if path == "/api/plik/surowy":            # obraz albo PDF z wyniku zadania (podgląd w szufladzie)
            code, body, ctype = read_project_asset(url.query)
            if code != 200:
                return self._send(code, body, "text/plain; charset=utf-8")
            return self._send(200, body, ctype, [("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                                                 ("Content-Disposition", "inline")])
        if path == "/api/informacje":
            code, answer = info_files(url.query)
            return self._send(code, json.dumps(answer, ensure_ascii=False), "application/json; charset=utf-8")
        if path == "/api/plik" and (parse_qs(url.query).get("pobierz") or [""])[0]:   # pobranie .md/.txt/.csv
            q = parse_qs(url.query)
            fpath, err = project_file((q.get("project") or [""])[0], (q.get("path") or [""])[0])
            if not fpath:
                return self._send(404, err, "text/plain; charset=utf-8")
            with open(fpath, "rb") as f:
                data = f.read()
            return self._send_range(data, FILE_CTYPES[os.path.splitext(fpath)[1].lower()],
                                    "attachment; filename*=UTF-8''" + quote(os.path.basename(fpath), safe=""),
                                    [("X-Content-Type-Options", "nosniff")])
        if path.startswith("/api/marketing"):      # Marketing: silnik (marketing/api.py)
            hit = marketing_api.api_get(path, parse_qs(url.query))
            if hit:
                return self._send(hit[0], json.dumps(hit[1], ensure_ascii=False), "application/json; charset=utf-8",
                                  [("Cache-Control", "no-store")])
        if path == "/api/strategia":
            code, answer = strategy_get(url.query)
            return self._send(code, json.dumps(answer, ensure_ascii=False), "application/json; charset=utf-8")
        if path == "/api/plik":
            code, answer = read_project_file(url.query)
            return self._send(code, json.dumps(answer, ensure_ascii=False), "application/json; charset=utf-8")
        if path == "/api/studio/podklad":            # odsłuch podkładu z listy marki
            qs = parse_qs(url.query)
            fpath = studio_music_file((qs.get("project") or [""])[0], (qs.get("plik") or [""])[0])
            if not fpath:
                return self._send(404, "Brak podkładu", "text/plain; charset=utf-8")
            with open(fpath, "rb") as f:
                return self._send(200, f.read(), AUDIO_TYPES.get(os.path.splitext(fpath)[1][1:].lower(),
                                                                 "application/octet-stream"),
                                  [("Cache-Control", "no-store")])
        if path == "/api/media":
            counts = {}
            items = media_list(counts)
            return self._send(200, json.dumps({"ok": True, "items": items, "drive": counts}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/media/drive":
            q = parse_qs(url.query)
            code, err, extra = drive_media_page((q.get("project") or [""])[0], (q.get("offset") or ["0"])[0],
                                                (q.get("limit") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8")
        if path == "/api/media/plik":
            q = parse_qs(url.query)
            fpath = media_file((q.get("project") or [""])[0], (q.get("path") or [""])[0])
            if not fpath:
                return self._send(404, "Nie znaleziono", "text/plain; charset=utf-8")
            if not (q.get("pobierz") or [""])[0] and self._send_small(fpath, q):
                return
            return self._send_file(fpath, MEDIA_TYPES[os.path.splitext(fpath)[1].lower()], bool((q.get("pobierz") or [""])[0]))
        if path == "/api/scenariusz":
            q = parse_qs(url.query)
            code, err, extra = script_info((q.get("project") or [""])[0], (q.get("date") or [""])[0],
                                           (q.get("id") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8", [("Cache-Control", "no-store")])
        if path == "/api/post/stan":               # okno publikacji: kontrola grafiki, kontrola.md, recenzje
            q = parse_qs(url.query)
            code, err, extra = post_state((q.get("project") or [""])[0], (q.get("date") or [""])[0], (q.get("id") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8", [("Cache-Control", "no-store")])
        if path == "/api/post/warianty":
            q = parse_qs(url.query)
            code, err, extra = graphic_state((q.get("project") or [""])[0], (q.get("date") or [""])[0],
                                             (q.get("id") or [""])[0], (q.get("kod") or [""])[0])
            return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                              "application/json; charset=utf-8", [("Cache-Control", "no-store")])
        if path == "/api/reklama/podglad":         # jeden PNG: Facebook, Instagram i Story obok siebie („Kopiuj obraz”)
            q = parse_qs(url.query)
            one = lambda k: (q.get(k) or [""])[0]
            folder = post_or_ad_folder(one("project"), one("date"), one("kod"), one("id"))
            try:
                import podglad
                png = podglad.render(folder, one("nazwa")[:80] or "Strona", one("tytul")[:120], one("ad") == "1",
                                     one("kiedy")[:40])
            except (OSError, RuntimeError, ValueError) as e:
                return self._send(500, "Nie udało się zrobić obrazu: %s" % e, "text/plain; charset=utf-8")
            return self._send(200, png, "image/png", [("Cache-Control", "no-store")])
        if path == "/api/reklama/tekst":           # treść post.md reklamy albo posta (podgląd jak w aplikacji Meta)
            q = parse_qs(url.query)
            folder = post_or_ad_folder((q.get("project") or [""])[0], (q.get("date") or [""])[0],
                                       (q.get("kod") or [""])[0], (q.get("id") or [""])[0])   # post z id: jego folder
            text, scen = "", ""
            tid = (q.get("id") or [""])[0]
            sent = post_sent((q.get("project") or [""])[0], tid, folder) if folder and tid else None   # może zmienić post.md
            if folder and os.path.isfile(os.path.join(folder, "post.md")):
                with open(os.path.join(folder, "post.md"), encoding="utf-8", errors="replace") as f:
                    text = f.read(20000)
            if folder and os.path.isfile(os.path.join(folder, "scenariusz.md")):   # film bez nagrania: story ze scenariusza
                with open(os.path.join(folder, "scenariusz.md"), encoding="utf-8", errors="replace") as f:
                    scen = f.read(20000)
            ver = {}
            if folder:
                g = os.path.join(folder, "grafika.png")
                ver = {"grafika": miniatury.tag(g) or miniatury.tag(os.path.join(folder, "grafika.svg")),
                       "story": miniatury.tag(os.path.join(folder, "grafika-story.png"))}
            return self._send(200 if folder else 404, json.dumps({"ok": bool(folder), "text": text, "scenario": scen,
                              "ver": ver, "sent": sent,
                              "film": bool(folder and any(os.path.isfile(os.path.join(folder, n)) for n in ("film.mp4", "film.mov"))),
                              "filmTiktok": post_info(folder)["filmTiktok"] if folder else None,
                              "story": bool(folder and os.path.isfile(os.path.join(folder, "grafika-story.png"))),
                              "storyProblem": story_problem(folder)},
                              ensure_ascii=False), "application/json; charset=utf-8", [("Cache-Control", "no-store")])
        if path == "/api/reklama/grafika":         # miniatura reklamy w przeglądzie kampanii; wersja=story: 9:16
            q = parse_qs(url.query)
            folder = post_or_ad_folder((q.get("project") or [""])[0], (q.get("date") or [""])[0],
                                       (q.get("kod") or [""])[0], (q.get("id") or [""])[0])   # nie inny post z tą datą
            png = post_image(folder) if folder else None
            if folder and (q.get("wersja") or [""])[0] == "story" and os.path.isfile(os.path.join(folder, "grafika-story.png")):
                png = os.path.join(folder, "grafika-story.png")
            if not png:
                return self._send(404, "Brak grafiki", "text/plain; charset=utf-8")
            if self._send_small(png, q):
                return
            with open(png, "rb") as f:
                return self._send(200, f.read(), "image/png", [("Cache-Control", "no-store")])
        if path in ("/api/post", "/api/post/grafika", "/api/post/film", "/api/post/bladfilmu", "/api/post/napisy"):
            q = parse_qs(url.query)
            folder = find_post((q.get("project") or [""])[0], (q.get("date") or [""])[0], (q.get("id") or [""])[0])
            if folder and not agents.has_post(folder):     # sam scenariusz nagrania: posta jeszcze nie ma
                folder = None
            if not folder:
                return self._send(404, json.dumps({"ok": False, "error": "Nie ma posta na ten dzień."}, ensure_ascii=False),
                                  "application/json; charset=utf-8")
            if path == "/api/post":
                return self._send(200, json.dumps(dict(post_info(folder), ok=True), ensure_ascii=False),
                                  "application/json; charset=utf-8")
            if path in ("/api/post/bladfilmu", "/api/post/napisy"):   # zrzut z błędu nagrania, napisy .srt filmu
                name = film.ERROR_SHOT if path == "/api/post/bladfilmu" else film.SRT
                fpath = os.path.join(folder, name)
                if not os.path.isfile(fpath):
                    return self._send(404, "Brak pliku", "text/plain; charset=utf-8")
                with open(fpath, "rb") as f:
                    return self._send(200, f.read(), "image/png" if name.endswith(".png") else
                                      "application/x-subrip; charset=utf-8",
                                      [("Content-Disposition", ('inline; filename="blad-filmu.png"'
                                                                if name.endswith(".png") else
                                                                'attachment; filename="%s.srt"'
                                                                % os.path.basename(folder))),
                                       ("Cache-Control", "no-store")])
            if path == "/api/post/film":                 # plik filmu do udostępnienia z telefonu
                fpath = publikacja.Publisher.film(folder)
                if (q.get("kanal") or [""])[0] == "tiktok":   # osobny film na TikToka (film-tiktok.mp4)
                    fpath = publikacja.Publisher.tiktok_film(folder)
                elif (q.get("wariant") or [""])[0] == "4x5":   # wersja 4:5 do feedu (film.py: FEED)
                    fpath = os.path.join(folder, film.FEED) if os.path.isfile(os.path.join(folder, film.FEED)) else None
                elif (q.get("wariant") or [""])[0] == "poprzedni":   # poprzednia wersja (film.py: PREVIOUS)
                    prev = os.path.join(folder, film.PREVIOUS)
                    fpath = prev if os.path.isfile(prev) and not os.path.islink(prev) else None
                if not fpath:
                    return self._send(404, "Brak filmu", "text/plain; charset=utf-8")
                return self._send_file(fpath, "video/quicktime" if fpath.endswith(".mov") else "video/mp4")
            png = post_image(folder)
            if not png:
                return self._send(404, "Brak grafiki", "text/plain; charset=utf-8")
            with open(png, "rb") as f:
                return self._send(200, f.read(), "image/png", [("Content-Disposition", 'inline; filename="%s.png"'
                                                                 % os.path.basename(folder))])
        if self._app_file(path):
            with open(os.path.join(APP_DIR, path[5:]), "rb") as f:
                return self._send(200, f.read(), APP_FILES[path[5:]], [("Cache-Control", "max-age=86400")])
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")       # bez ikony; przeglądarka nie zgłasza błędu 404
        return self._send(404, "Nie znaleziono", "text/plain; charset=utf-8")

    def do_POST(self):
        if not self._host_ok():
            return self._send(403, "Niedozwolony host", "text/plain; charset=utf-8")
        origin = self.headers.get("Origin")
        if origin and urlparse(origin).netloc != self.headers.get("Host"):
            return self._send(403, "Niedozwolone źródło", "text/plain; charset=utf-8")
        path = urlparse(self.path).path
        if path == wyniki.google.INGEST_PATH:     # skrypt Google Ads: bez sesji, tylko z kluczem projektu (wyniki_google.py)
            return self._google_ads_ingest()
        if not self._allowed(path):
            return
        data_invalidate()
        if path == "/wejscie":
            return self._login()
        if path == "/api/calendar/connect":
            connect_calendar()
            return self._send(202, json.dumps({"connecting": True}), "application/json; charset=utf-8")
        if path == "/api/post/film":
            return self._film_upload(urlparse(self.path).query)
        if path == "/api/media/wgraj":
            return self._media_upload(urlparse(self.path).query)
        if path == "/api/studio/plik":
            return self._studio_upload(urlparse(self.path).query)
        if path == "/api/post/obraz":
            return self._post_image_upload(urlparse(self.path).query)
        if path == "/api/post/grafika":
            return self._post_graphic_upload(urlparse(self.path).query)
        if path == "/api/asystent/glos":
            return self._voice_upload(urlparse(self.path).query)
        if path in WRITES:
            body = self._json_body(marketing_api.BODY_LIMIT) if path.startswith("/api/marketing/") else self._json_body(wyniki.Wyniki.BODY_LIMITS[path]) if path in wyniki.Wyniki.BODY_LIMITS else self._json_body(STRATEGY_BODY) if path == "/api/strategia" else self._json_body(CHAT_BODY if path in ("/api/strategia/rozmowa", "/api/odbior/popraw", "/api/odbior/akceptuj", "/api/project/chat", "/api/asystent", "/api/asystent/karty",
                                                         "/api/film/zmien", "/api/post/tekst", "/api/strona/uwaga", "/api/strona/koncepcja",
                                                         "/api/scenariusz/tekst", "/api/drive/klient", "/api/task/finish") else 4096)
            if body is None:
                return self._send(400, json.dumps({"ok": False, "error": "Nieprawidłowe żądanie."}),
                                  "application/json; charset=utf-8")
            try:
                result = WRITES[path](body)
            except Exception as e:  # noqa: BLE001  (błąd w obsłudze: odpowiedź z opisem zamiast zerwanego połączenia)
                import traceback
                traceback.print_exc()
                result = (500, "Błąd serwera panelu (%s). Szczegóły w dzienniku usługi." % type(e).__name__)
            data_invalidate()
            code, answer = result[0], {"ok": 200 <= result[0] < 300, "error": result[1]}
            if len(result) > 2:
                answer.update(result[2])            # np. id nowego uruchomienia
            return self._send(code, json.dumps(answer, ensure_ascii=False), "application/json; charset=utf-8")
        return self._send(404, "Nie znaleziono", "text/plain; charset=utf-8")

    def _google_ads_ingest(self):
        """POST /api/wyniki/google-ads: wiersze z wczoraj od skryptu Google Ads (JSON do 512 KB). Zły klucz: 403."""
        key = self.headers.get(wyniki.google.KEY_HEADER) or ""
        if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
            self.close_connection = True
            return self._send(400, "Złe dane.", "text/plain; charset=utf-8")
        raw, err = self._raw_body(wyniki.google.MAX_BODY)
        if raw is None:
            return self._send(413 if "MB" in err else 400, "Za duże albo przerwane dane.", "text/plain; charset=utf-8")
        code, text = get_wyniki().google_ingest(key, raw)
        if code == 200:
            data_invalidate()
        return self._send(code, text, "text/plain; charset=utf-8")

    def _raw_body(self, limit):
        """(bajty, błąd): surowe ciało żądania do limit bajtów (wgranie pliku)."""
        size = 0
        with contextlib.suppress(ValueError):
            size = int(self.headers.get("Content-Length") or 0)
        if not 0 < size <= limit:
            self.close_connection = True
            return None, "Plik do %d MB." % (limit // (1 << 20))
        data, left = [], size
        while left > 0:
            chunk = self.rfile.read(min(left, 1 << 20))
            if not chunk:
                break
            data.append(chunk)
            left -= len(chunk)
        if left:
            return None, "Wysyłka przerwana."
        return b"".join(data), ""

    def _voice_upload(self, query):
        """POST /api/asystent/glos?view=&open=: nagranie z mikrofonu (audio/webm z Chrome, audio/mp4 z Safari, do
        4 MB) -> rozpoznany tekst. draft=1 zwraca sam tekst, w pozostałych przypadkach wysyła go do asystenta."""
        q = parse_qs(query)
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if not (ctype.startswith("audio/") or ctype in ("video/webm", "video/mp4")):
            self.close_connection = True
            return self._send(400, json.dumps({"ok": False, "error": "Nieobsługiwany format nagrania."},
                                              ensure_ascii=False), "application/json; charset=utf-8")
        data, err = self._raw_body(glos.AUDIO_MAX)
        if data is None:
            return self._send(400, json.dumps({"ok": False, "error": err.replace("Plik", "Nagranie")},
                                              ensure_ascii=False), "application/json; charset=utf-8")
        code, err, extra = get_agents().assistant_voice(ctype, data, (q.get("view") or [""])[0],
                                                        (q.get("open") or [""])[0], q.get("draft") == ["1"])
        return self._send(code, json.dumps(dict(extra, ok=200 <= code < 300, error=err), ensure_ascii=False),
                          "application/json; charset=utf-8")

    def _studio_upload(self, query):
        """POST /api/studio/plik?project=&rodzaj=muzyka|logo&licencja=[&rog=1|0]: surowy plik podkładu (mp3, m4a,
        wav, ogg) albo logo (png, jpg) do studio/ projektu i wpis w marka.json (studio_add_file; rog: logo w rogu
        przez cały film)."""
        q = parse_qs(query)
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        limit = film.AUDIO_MAX if (q.get("rodzaj") or [""])[0] == "muzyka" else film.IMAGE_MAX
        data, err = self._raw_body(limit)
        if data is None:
            return self._send(400, json.dumps({"ok": False, "error": err}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        rog = (q.get("rog") or [""])[0]
        code, err, extra = studio_add_file((q.get("project") or [""])[0], (q.get("rodzaj") or [""])[0], ctype,
                                           data, (q.get("licencja") or [""])[0],
                                           corner={"1": True, "0": False}.get(rog))
        data_invalidate()
        return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                          "application/json; charset=utf-8")

    def _post_image_upload(self, query):
        """POST /api/post/obraz?project=&date=&param=: zrzut ekranu (png, jpg) do folderu posta, wpisany w pole
        obrazu szablonu filmu (post_add_image)."""
        q = parse_qs(query)
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        data, err = self._raw_body(film.IMAGE_MAX)
        if data is None:
            return self._send(400, json.dumps({"ok": False, "error": err}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        code, err, extra = post_add_image((q.get("project") or [""])[0], (q.get("date") or [""])[0],
                                          (q.get("param") or [""])[0], ctype, data, (q.get("id") or [""])[0])
        data_invalidate()
        return self._send(code, json.dumps(dict(extra, ok=code == 200, error=err), ensure_ascii=False),
                          "application/json; charset=utf-8")

    def _post_graphic_upload(self, query):
        """POST /api/post/grafika?project=&date=: nowa grafika posta (post_set_image)."""
        q = parse_qs(query)
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        data, err = self._raw_body(film.IMAGE_MAX)
        if data is None:
            return self._send(400, json.dumps({"ok": False, "error": err}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        code, err = post_set_image((q.get("project") or [""])[0], (q.get("date") or [""])[0], ctype, data,
                                   (q.get("id") or [""])[0])
        return self._send(code, json.dumps({"ok": code == 200, "error": err}, ensure_ascii=False),
                          "application/json; charset=utf-8")

    def _cors(self, path=""):
        """Nagłówki CORS pakietu udostępnienia: tylko dokładny adres strony platformy pakietu (rozszerzenie działa
        na niej); pakiet nieznany albo wygasły: dowolnej obsługiwanej platformy (komunikat o wygaśnięciu)."""
        origin = self.headers.get("Origin") or ""
        parts = path.split("/")
        platform = SHARES.platform(parts[2]) if len(parts) > 2 else None
        if not udostepnij.origin_ok(origin, platform):
            return [("Vary", "Origin")]
        return [("Access-Control-Allow-Origin", origin), ("Vary", "Origin")]

    def do_OPTIONS(self):
        """Zapytanie wstępne przeglądarki (sieć lokalna: Access-Control-Request-Private-Network) do pakietu."""
        path = urlparse(self.path).path
        if not self._host_ok() or not path.startswith("/udostepnij/") or not self._allowed(path):
            return self._send(404, "Nie znaleziono", "text/plain; charset=utf-8")
        hdr = self._cors(path)
        if len(hdr) > 1:
            hdr += [("Access-Control-Allow-Methods", "GET"), ("Access-Control-Max-Age", "600")]
            if self.headers.get("Access-Control-Request-Private-Network"):
                hdr.append(("Access-Control-Allow-Private-Network", "true"))
        return self._send(204, b"", "text/plain; charset=utf-8", hdr)

    def _share_get(self, path, q):
        """GET /udostepnij/<token>: pakiet (JSON); /udostepnij/<token>/<n>[?pobierz=1]: plik n pakietu."""
        parts = path.split("/")
        cors = self._cors(path)
        if len(parts) == 3:
            pkg = SHARES.package(parts[2])
            if pkg:
                return self._send(200, json.dumps(pkg, ensure_ascii=False), "application/json; charset=utf-8", cors)
        elif len(parts) == 4:
            hit = SHARES.file(parts[2], parts[3])
            if hit:
                return self._send_file(hit[0], hit[1], bool((q.get("pobierz") or [""])[0]), cors)
        return self._send(404, json.dumps({"ok": False, "error": "Pakiet wygasł albo nie istnieje. Udostępnij post "
                                           "z panelu jeszcze raz."}, ensure_ascii=False),
                          "application/json; charset=utf-8", cors)

    def _send_small(self, fpath, q):
        """rozmiar=240|540|720: zmniejszony JPEG (miniatury.py) z ETag; z v= (wersja pliku w adresie) przeglądarka trzyma
        go rok bez pytania, bez v= pyta za każdym razem (304). False: bez rozmiar= albo nie da się zmniejszyć (oryginał)."""
        w = miniatury.width((q.get("rozmiar") or [""])[0])
        small = miniatury.small(fpath, w) if w else None
        if not small:
            return False
        etag = '"%s"' % os.path.basename(small)[:-4]
        cache = "private, max-age=31536000, immutable" if (q.get("v") or [""])[0] else "private, no-cache"
        if (self.headers.get("If-None-Match") or "").strip() == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache)
            self.end_headers()
            return True
        with open(small, "rb") as f:
            self._send(200, f.read(), "image/jpeg", [("Cache-Control", cache), ("ETag", etag)])
        return True

    def _files_get(self, path, query):
        """GET /api/pliki, /api/pliki/info, /api/pliki/plik, /api/pliki/zip (podgląd plików, pliki.py)."""
        q = parse_qs(query)
        js = "application/json; charset=utf-8"
        if path == "/api/pliki":
            code, out = files_list(query)
            return self._send(code, json.dumps(out, ensure_ascii=False), js)
        if path == "/api/pliki/zip":
            pid, roots, idx, rel = _file_pick(q)
            if not roots or idx < 0:
                return self._send(404, "Nie ma takiego folderu.", "text/plain; charset=utf-8")
            code, body = pliki.folder_zip([r[2] for r in roots], idx, rel, _file_deny(pid, roots))
            if code != 200:
                return self._send(code, body, "text/plain; charset=utf-8")
            name = (posixpath.basename(pliki.clean_rel(rel) or "") or roots[idx][0]) + ".zip"
            return self._send(200, body, "application/zip",
                              [("Content-Disposition", "attachment; filename*=UTF-8''" + quote(name, safe=""))])
        fpath, rel, err = files_find(query)
        if path == "/api/pliki/info":
            if not fpath:
                return self._send(404, json.dumps({"ok": False, "error": err}, ensure_ascii=False), js)
            return self._send(200, json.dumps(dict(pliki.info(fpath, rel), ok=True), ensure_ascii=False), js)
        raw_rel = (q.get("path") or [""])[0]
        name = posixpath.basename(pliki.clean_rel(raw_rel) or "") or "plik"
        ctype, extra = pliki.mime_of(name)
        download = (q.get("pobierz") or [""])[0] == "1" or ctype == "application/octet-stream"
        disposition = ("attachment" if download else "inline") + "; filename*=UTF-8''" + quote(name, safe="")
        if not fpath:
            branch = (q.get("branch") or [""])[0]
            if branch and pliki.clean_rel(raw_rel) and err == "Nie ma takiego pliku.":
                data, berr = get_agents().branch_blob((q.get("project") or [""])[0], branch, pliki.clean_rel(raw_rel),
                                                      tuple(pliki.KINDS), ASSET_MAX)
                if data is not None:
                    return self._send_range(data, ctype, disposition, extra)
                err = berr or err
            return self._send(404, err, "text/plain; charset=utf-8")
        return self._send_path(fpath, ctype, disposition, extra)

    def _send_path(self, fpath, ctype, disposition, extra=()):
        """Plik z dysku strumieniem, z Range; najwyżej pliki.RESPONSE_MAX bajtów w jednej odpowiedzi."""
        try:
            f = open(fpath, "rb")
        except OSError:
            return self._send(404, "Nie udało się odczytać pliku.", "text/plain; charset=utf-8")
        with f:
            size = os.fstat(f.fileno()).st_size
            rng = pliki.parse_range(self.headers.get("Range"), size)
            head = [("Content-Disposition", disposition), ("Accept-Ranges", "bytes"), ("Cache-Control", "no-store")] + list(extra)
            if rng == (-1, -1):
                return self._send(416, b"", ctype, head + [("Content-Range", "bytes */%d" % size)])
            if rng is None and size > pliki.RESPONSE_MAX:
                return self._send(413, "Plik jest za duży na jedną odpowiedź. Pobierz go w częściach (Range).",
                                  "text/plain; charset=utf-8")
            start, end = rng if rng else (0, size - 1)
            length = max(0, end - start + 1)
            self.send_response(206 if rng else 200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(length))
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in head:
                self.send_header(k, v)
            if rng:
                self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
            self.end_headers()
            f.seek(start)
            left = length
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def _send_file(self, fpath, ctype, download=False, extra=()):
        """Plik z obsługą Range (Safari na iPhonie odtwarza wideo tylko z odpowiedzi 206)."""
        size = os.path.getsize(fpath)
        hdr = [("Content-Disposition", '%s; filename="%s"' % ("attachment" if download else "inline",
                                                             os.path.basename(fpath).replace('"', ""))),
               ("Accept-Ranges", "bytes")] + list(extra)
        m = re.match(r"^bytes=(\d*)-(\d*)$", (self.headers.get("Range") or "").strip())
        with open(fpath, "rb") as f:
            if m and (m.group(1) or m.group(2)):
                a, b = m.group(1), m.group(2)
                start = int(a) if a else max(0, size - int(b))
                end = min(size - 1, int(b)) if a and b else size - 1
                if start > end or start >= size:
                    return self._send(416, b"", ctype, [("Content-Range", "bytes */%d" % size)])
                f.seek(start)
                return self._send(206, f.read(end - start + 1), ctype,
                                  hdr + [("Content-Range", "bytes %d-%d/%d" % (start, end, size))])
            return self._send(200, f.read(), ctype, hdr)

    def _media_upload(self, query):
        """POST /api/media/wgraj?project=&name=: zdjęcie albo film (najwyżej 300 MB) do <karta>/media/."""
        q = parse_qs(query)
        pid, name = (q.get("project") or [""])[0], (q.get("name") or [""])[0]
        cards = card_dir(pid)
        ext = os.path.splitext(name)[1].lower()
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = 0
        err = ("Wybierz projekt." if not cards else "Plik: zdjęcie (JPG, PNG, WEBP, GIF) albo film (MP4, MOV)."
               if ext not in MEDIA_TYPES else "Plik: najwyżej 300 MB." if not 0 < size <= MEDIA_MAX else "")
        if err:
            self.close_connection = True
            return self._send(400, json.dumps({"ok": False, "error": err}, ensure_ascii=False), "application/json; charset=utf-8")
        base = re.sub(r"[^\w.-]+", "-", os.path.splitext(os.path.basename(name))[0]).strip("-.")[:60] or "plik"
        folder = os.path.join(cards, "media")
        os.makedirs(folder, exist_ok=True)
        stem = "%s-%s" % (datetime.date.today().isoformat(), base)
        target, n = os.path.join(folder, stem + ext), 2
        while os.path.exists(target):
            target, n = os.path.join(folder, "%s-%d%s" % (stem, n, ext)), n + 1
        tmp, left = os.path.join(folder, ".wysylka-" + os.path.basename(target)), size
        with open(tmp, "wb") as f:
            while left > 0:
                chunk = self.rfile.read(min(left, 1 << 20))
                if not chunk:
                    break
                f.write(chunk)
                left -= len(chunk)
        if left:
            os.remove(tmp)
            return self._send(400, json.dumps({"ok": False, "error": "Wysyłka przerwana."}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        os.replace(tmp, target)
        return self._send(200, json.dumps({"ok": True, "error": "", "path": os.path.relpath(target, cards)}, ensure_ascii=False),
                          "application/json; charset=utf-8")

    def _film_upload(self, query):
        """POST /api/post/film?project=&date=: surowy plik MP4 albo MOV (najwyżej 300 MB) jako film.mp4|mov posta.
        &kanal=tiktok: osobny film na TikToka (film-tiktok.mp4|mov; film.mp4 może mieć muzykę tylko z licencją Meta)."""
        q = parse_qs(query)
        tt = (q.get("kanal") or [""])[0] == "tiktok"
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        ext = {"video/mp4": ".mp4", "video/quicktime": ".mov"}.get(ctype)
        folder = find_post((q.get("project") or [""])[0], (q.get("date") or [""])[0], (q.get("id") or [""])[0])
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = 0
        err = ("Nie ma posta na ten dzień." if not folder else "Film: MP4 albo MOV." if not ext
               else "Film: najwyżej 300 MB." if not 0 < size <= publikacja.FILM_MAX else "")
        if err:
            self.close_connection = True
            return self._send(400, json.dumps({"ok": False, "error": err}, ensure_ascii=False), "application/json; charset=utf-8")
        tmp = os.path.join(folder, ".film-wysylka")
        left = size
        with open(tmp, "wb") as f:
            while left > 0:
                chunk = self.rfile.read(min(left, 1 << 20))
                if not chunk:
                    break
                f.write(chunk)
                left -= len(chunk)
        if left:
            os.remove(tmp)
            return self._send(400, json.dumps({"ok": False, "error": "Wysyłka przerwana."}, ensure_ascii=False),
                              "application/json; charset=utf-8")
        if tt:
            for name in publikacja.TIKTOK_FILMS:
                with contextlib.suppress(OSError):
                    os.remove(os.path.join(folder, name))
            os.replace(tmp, os.path.join(folder, "film-tiktok" + ext))
            return self._send(200, json.dumps({"ok": True, "error": "", "size": size}), "application/json; charset=utf-8")
        for name in publikacja.FILM_NAMES + (film.FEED, film.SRT):   # wersja 4:5 i napisy były z poprzedniego filmu
            with contextlib.suppress(OSError):
                os.remove(os.path.join(folder, name))
        os.replace(tmp, os.path.join(folder, "film" + ext))
        with contextlib.suppress(OSError):          # film wgrany ręcznie: zmiana studia nie nagra go sama od nowa
            with open(os.path.join(folder, film.MANUAL), "w", encoding="utf-8") as f:
                f.write(datetime.datetime.now().isoformat(timespec="seconds") + "\n")
        return self._send(200, json.dumps({"ok": True, "error": "", "size": size}), "application/json; charset=utf-8")

    def _json_body(self, limit=4096):
        """Mały obiekt JSON (najwyżej limit bajtów). Wymagany typ application/json, więc obca strona nie wyśle go
        bez zgody CORS."""
        if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
            return None
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size <= limit:
                return None
            body = json.loads(self.rfile.read(size).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return None
        return body if isinstance(body, dict) else None


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--export":
        export_preview(sys.argv[2])
        sys.exit(0)
    address = "http://%s:%d/" % ("localhost" if HOST == "127.0.0.1" else HOST, PORT)
    try:
        httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as err:
        if err.errno != errno.EADDRINUSE:
            raise
        print("Port %d jest zajęty: panel prawdopodobnie już działa. Otwórz %s" % (PORT, address))
        print("Inny port: PANEL_PORT=4802 python3 dashboard/server.py")
        sys.exit(1)
    print("Panel: " + address)
    if HOST not in ("127.0.0.1", "localhost", "::1") and not TOKEN:
        print("Brak PANEL_TOKEN: połączenia z innych urządzeń będą odrzucane.")

    def _stop(signum, frame):
        get_agents()._closing = True            # uruchomienia za pośrednikiem pracują dalej (AGENCI.md)
        raise KeyboardInterrupt

    for name in ("SIGTERM", "SIGBREAK"):       # zatrzymanie usługi ma zakończyć także procesy agentów
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), _stop)
    get_drive().migrate_accounts(background=True)
    threading.Thread(target=get_drive().watch, daemon=True).start()   # nieczytelny Drive: montowanie od nowa
    get_agents().start()                        # dopiero po zajęciu portu: drugi egzemplarz nie rusza rekordów
    get_publisher().start()
    threading.Thread(target=migrate_sent, daemon=True).start()   # wysłane posty: warianty do stare/ (wyslane.py)
    get_wyniki().start()
    get_meta_analiza().start()                  # skrzynka wysyłek analizy Meta, co minutę
    _ml = os.environ.get("PANEL_META_ODCZYT", "").strip()
    if _ml == "1" or (_ml != "0" and os.environ.get("PANEL_MACHINE", "").strip().lower() == "cloud"):
        meta_odczyt.start(get_agents, magazyn=get_meta_analiza)   # tylko serwer; PANEL_META_ODCZYT=0 wyłącza
    marketing_api.start_harmonogram()           # Marketing: silnik: kontrola o stałych porach, powiadomienia (PANEL_MARKETING_HARMONOGRAM=0 wyłącza)
    get_versions().start()                      # numer wersji i zmiany z historii git, w tle
    kopie_robocze.start(DEV_REPO)               # kopie wt-* po scaleniu i co 15 min; tylko proces z prawem zapisu w repozytorium
    try:
        mark_interrupted_films(load_projects(resolve=False)[1])
    except Exception:  # noqa: BLE001  (stan filmów nie może zatrzymać startu panelu)
        pass
    threading.Thread(target=auto_record_loop, daemon=True).start()
    threading.Thread(target=get_fields().migration_loop, args=(get_agents().claude_free, time.sleep), daemon=True).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        get_agents().shutdown(keep=True)
