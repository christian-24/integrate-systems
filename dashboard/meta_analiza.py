#!/usr/bin/env python3
"""Analiza Meta i leadów w panelu (projekt Shield & Silent, marketing).

Wariant A: zadanie zaplanowane na Macu zapisuje raporty w ~/MarketingShield/meta-analiza, a ten plik uruchomiony
na Macu wysyła je na serwer:

    python3 -I ~/IntegrateSystems/dashboard/meta_analiza.py wyslij [--sprawdz] [--czekaj S] [--zrodlo DIR]
                                                                   [--projekt ID] [--host USER@HOST]

Pakiet (NAJNOWSZY.md, wskazniki.csv, leady.md, raporty/RRRR-MM-DD-pora.md) idzie przez `tar | ssh` do skrzynki
/home/agent/dane/meta-wysylka/<projekt>/<znacznik>/ (grupa projekty, 2770). Panel co minutę przenosi pakiet do
magazynu poza repozytorium (PANEL_META_ANALIZA_DIR, domyślnie ~/dane/meta-analiza/<projekt>/, katalogi 0700,
pliki 0600) i usuwa go ze skrzynki. Numery telefonów (poza numerem studia) i adresy e-mail są maskowane przed
wysyłką i ponownie w panelu. Treść nie trafia do /api/data; widok czyta GET /api/meta-analiza (sesja panelu).

Wariant B (meta_odczyt.py) zapisuje do tego samego magazynu ze źródłem „serwer”.
Plik działa samodzielnie (biblioteka standardowa, bez importów z panelu), bo na Macu uruchamia się z -I.
"""
import csv
import datetime as dt
import glob
import io
import json
import os
import random
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import time

PORY = ("rano", "poludnie", "wieczor")
PORA_NAZWA = {"rano": "rano", "poludnie": "południe", "wieczor": "wieczór"}
RAPORT_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(rano|poludnie|wieczor)\.md$")
PAKIET_RE = re.compile(r"^(\d{8}-\d{6})-(mac|serwer)$")
PID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
NAGLOWEK = ["data", "pora", "kanal", "nazwa", "wydane_zl", "wyswietlenia", "zasieg", "klikniecia", "rozmowy",
            "zgloszenia_formularz", "koszt_kontaktu_zl", "uwagi"]
STALE = ("NAJNOWSZY.md", "leady.md", "wskazniki.csv")
MAX_MD, MAX_CSV, MAX_RAPORTOW, MAX_RAZEM = 300_000, 3_000_000, 400, 15_000_000
STUDIO_TEL = {"793189230"}
TEL_RE = re.compile(r"(?<![\d.,])(?:\+?48[ -]?)?(\d{3})[ -]?(\d{3})[ -]?(\d{3})(?![\d])")
MAIL_RE = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
MAIL_OK = ("shieldnsilent.pl",)
DNI_WIDOK = 60

HOST = "agent@2.29.181.133"
SKRZYNKA = "/home/agent/dane/meta-wysylka"
ZRODLO = "~/MarketingShield/meta-analiza"
PROJEKT = "shield-silent"


class BladPakietu(ValueError):
    """Pakiet albo folder źródłowy nie spełnia formatu; komunikat po polsku, bez treści plików."""


# ---------------------------------------------------------------- wspólne: maskowanie, odczyt i sprawdzenie plików

def maskuj(text):
    """(tekst, liczba zamaskowanych): telefony poza numerem studia -> [tel], e-maile poza domeną studia -> [mail]."""
    n = 0

    def tel(m):
        nonlocal n
        if "".join(m.groups()) in STUDIO_TEL:
            return m.group(0)
        n += 1
        return "[tel]"

    def mail(m):
        nonlocal n
        if m.group(1).lower() in MAIL_OK:
            return m.group(0)
        n += 1
        return "[mail]"

    return MAIL_RE.sub(mail, TEL_RE.sub(tel, text)), n


def _czytaj(path, limit):
    """Tekst UTF-8 zwykłego pliku (bez dowiązań), najwyżej `limit` bajtów; inaczej BladPakietu."""
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        return None
    except OSError:
        raise BladPakietu("nie można odczytać %s" % os.path.basename(path))
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise BladPakietu("%s nie jest zwykłym plikiem" % os.path.basename(path))
        raw = f.read(limit + 1)
    if len(raw) > limit:
        raise BladPakietu("%s jest za duży (limit %d kB)" % (os.path.basename(path), limit // 1000))
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise BladPakietu("%s nie jest w UTF-8" % os.path.basename(path))


def sprawdz_csv(text):
    """Liczba wierszy danych w wskazniki.csv; BladPakietu przy złym nagłówku."""
    rows = list(csv.reader(io.StringIO(text), delimiter=";"))
    if not rows or [c.strip() for c in rows[0]] != NAGLOWEK:
        raise BladPakietu("wskazniki.csv: nagłówek inny niż " + ";".join(NAGLOWEK))
    return sum(1 for r in rows[1:] if any(c.strip() for c in r))


def czytaj_folder(root, wymagane=True):
    """{nazwa w pakiecie: tekst zamaskowany}, liczba zamaskowanych. Czyta tylko znane pliki z root i root/raporty."""
    pliki, masek = {}, 0
    for name in STALE:
        text = _czytaj(os.path.join(root, name), MAX_CSV if name.endswith(".csv") else MAX_MD)
        if text is None:
            if wymagane:
                raise BladPakietu("brak pliku %s w %s" % (name, root))
            continue
        pliki[name] = text
    rap = os.path.join(root, "raporty")
    names = sorted(n for n in (os.listdir(rap) if os.path.isdir(rap) and not os.path.islink(rap) else [])
                   if RAPORT_RE.match(n))
    if len(names) > MAX_RAPORTOW:
        names = names[-MAX_RAPORTOW:]
    for n in names:
        text = _czytaj(os.path.join(rap, n), MAX_MD)
        if text is not None:
            pliki["raporty/" + n] = text
    if "wskazniki.csv" in pliki:
        sprawdz_csv(pliki["wskazniki.csv"])
    if not any(k.startswith("raporty/") for k in pliki) and "NAJNOWSZY.md" not in pliki:
        raise BladPakietu("brak raportów")
    if sum(len(t.encode("utf-8")) for t in pliki.values()) > MAX_RAZEM:
        raise BladPakietu("pakiet jest za duży")
    for k in list(pliki):
        pliki[k], n = maskuj(pliki[k])
        masek += n
    return pliki, masek


def podsumowanie(pliki):
    """Krótki opis pakietu do komunikatu: najnowszy raport, liczba raportów, leadów i wierszy wskaźników."""
    raporty = sorted((k[8:] for k in pliki if k.startswith("raporty/")), key=_klucz_raportu)
    leady = parsuj_leady(pliki.get("leady.md") or "")
    csv_n = sprawdz_csv(pliki["wskazniki.csv"]) if "wskazniki.csv" in pliki else 0
    return {"najnowszy": raporty[-1] if raporty else "", "raporty": len(raporty),
            "leady": len(leady["wiersze"]) if leady else 0, "wskazniki": csv_n}


# ---------------------------------------------------------------- wariant A: wysyłka z Maca

def _tar(pliki):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name in sorted(pliki):
            raw = pliki[name].encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), 0o640, int(time.time())
            tar.addfile(info, io.BytesIO(raw))
    return buf.getvalue()


def _ssh(host, script, data=None, timeout=120):
    return subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", host, script], input=data,
                          capture_output=True, timeout=timeout)


def wyslij(zrodlo=ZRODLO, projekt=PROJEKT, host=HOST, skrzynka=SKRZYNKA, tylko_sprawdz=False, czekaj=90, out=print):
    """Wysyła pakiet. Kod wyjścia: 0 wysłane (albo sprawdzone), 1 błąd danych, 2 błąd połączenia."""
    if not PID_RE.match(projekt):
        out("BŁĄD: zły identyfikator projektu")
        return 1
    try:
        pliki, masek = czytaj_folder(os.path.expanduser(zrodlo))
    except (BladPakietu, OSError) as e:
        out("BŁĄD: %s" % e)
        return 1
    s = podsumowanie(pliki)
    opis = "raport %s, raportów %d, leadów %d, wierszy wskaźników %d, zamaskowano %d" % (
        s["najnowszy"] or "brak", s["raporty"], s["leady"], s["wskazniki"], masek)
    if tylko_sprawdz:
        out("SPRAWDZONE (bez wysyłki): " + opis)
        return 0
    znacznik = time.strftime("%Y%m%d-%H%M%S") + "-mac"
    d = "%s/%s" % (skrzynka, projekt)
    script = (
        "set -e; umask 007; s=%(s)s; d=%(d)s; mkdir -p \"$s\" \"$d\"; chgrp projekty \"$s\" \"$d\"; "
        "chmod 2770 \"$s\" \"$d\"; find \"$d\" -maxdepth 1 -name '.tmp-*' -mmin +60 -exec rm -rf {} +; "
        "t=\"$d/.tmp-%(z)s\"; mkdir \"$t\"; tar -xzf - -C \"$t\" --no-same-owner --no-same-permissions; "
        "chmod -R g+rwX,o-rwx \"$t\"; mv \"$t\" \"$d/%(z)s\"; echo OK" % {"s": skrzynka, "d": d, "z": znacznik})
    try:
        r = _ssh(host, script, _tar(pliki))
    except (OSError, subprocess.TimeoutExpired) as e:
        out("BŁĄD: połączenie z serwerem: %s" % e.__class__.__name__)
        return 2
    if r.returncode != 0 or b"OK" not in r.stdout:
        err = (r.stderr or b"").decode("utf-8", "replace").strip().splitlines()
        out("BŁĄD: wysyłka nie udała się (kod %d%s)" % (r.returncode, ": " + err[-1][:200] if err else ""))
        return 2
    stan = "pakiet czeka w skrzynce, panel wczyta go w ciągu minuty"
    koniec = time.time() + max(0, czekaj)
    while time.time() < koniec:
        time.sleep(5)
        try:
            c = _ssh(host, "test -e %s/%s && echo CZEKA || echo WCZYTANY" % (d, znacznik), timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            break
        if b"WCZYTANY" in c.stdout:
            stan = "panel wczytał pakiet"
            break
    out("WYSŁANO %s: %s; %s" % (znacznik, opis, stan))
    return 0


# ---------------------------------------------------------------- panel: magazyn, skrzynka, widok

def _liczba(v):
    v = (v or "").strip().replace(" ", "").replace(" ", "").replace("zł", "").replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def _klucz_raportu(name):
    m = RAPORT_RE.match(name)
    return (m.group(1), PORY.index(m.group(2))) if m else ("", -1)


def dni(csv_text, limit=DNI_WIDOK):
    """Wydatek i kontakty dziennie z wskazniki.csv, rosnąco po dacie.

    Dzień D: wiersze `*_wczoraj` z raportu dnia D+1 (pełny dzień), inaczej `*_dzis` z ostatniego raportu dnia D.
    W wybranym raporcie wiersze `reklama_*` (jeden na reklamę), a gdy ich brak, `kampania_*`."""
    grupy = {}
    for r in list(csv.reader(io.StringIO(csv_text or ""), delimiter=";"))[1:]:
        if len(r) < 10:
            continue
        typ, _, okres = r[2].strip().partition("_")
        if typ not in ("reklama", "kampania") or okres not in ("dzis", "wczoraj"):
            continue
        try:
            dzien = dt.date.fromisoformat(r[0].strip())
        except ValueError:
            continue
        pora = PORY.index(r[1].strip()) if r[1].strip() in PORY else -1
        cel = dzien - dt.timedelta(days=1) if okres == "wczoraj" else dzien
        klucz = (okres == "wczoraj", r[0].strip(), pora)
        grupy.setdefault(cel.isoformat(), {}).setdefault(klucz, {}).setdefault(typ, []).append(r)
    out = []
    for dzien in sorted(grupy)[-limit:]:
        klucz = max(grupy[dzien])
        g = grupy[dzien][klucz]
        rows = g.get("reklama") or g.get("kampania")
        suma = lambda i: sum(_liczba(x[i]) or 0 for x in rows)
        rozmowy, zgl = suma(8), suma(9)
        out.append({"data": dzien, "wydane": round(suma(4), 2), "rozmowy": int(rozmowy), "zgloszenia": int(zgl),
                    "kontakty": int(rozmowy + zgl),
                    "z": "wczoraj" if klucz[0] else (PORY[klucz[2]] if klucz[2] >= 0 else "")})
    return out


def parsuj_leady(text):
    """Pierwsza tabela Markdown z leady.md: {przed, kolumny, wiersze, reszta} albo None."""
    lines = (text or "").splitlines()
    start = next((i for i, l in enumerate(lines) if l.lstrip().startswith("|")), None)
    if start is None:
        return None
    end = start
    while end < len(lines) and lines[end].lstrip().startswith("|"):
        end += 1

    def cells(l):
        s = l.strip().replace("\\|", "\u0001")
        s = s[1:] if s.startswith("|") else s
        s = s[:-1] if s.endswith("|") else s
        return [c.strip().replace("\u0001", "|") for c in s.split("|")]

    tab = [cells(l) for l in lines[start:end]]
    sep = len(tab) > 1 and all(re.match(r"^:?-{2,}:?$", c) for c in tab[1] if c)
    head = tab[0] if sep else []
    body = [r for r in (tab[2:] if sep else tab) if any(r)]
    n = max([len(head)] + [len(r) for r in body])
    fill = lambda r: r + [""] * (n - len(r))
    return {"przed": "\n".join(lines[:start]).strip(), "kolumny": fill(head) if head else [],
            "wiersze": [fill(r) for r in body], "reszta": "\n".join(lines[end:]).strip()}


def _zapisz(path, text):
    """Zapis atomowy, plik 0600."""
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


class MetaAnaliza:
    """Magazyn analiz Meta jednego procesu panelu. load_projects() -> (dane, {pid: folder}) jak w server.py."""

    def __init__(self, load_projects, data_dir=None, inbox=None, today=None):
        self.load_projects = load_projects
        env = os.environ.get("PANEL_META_ANALIZA_DIR", "").strip()
        self._dir = data_dir or (os.path.expanduser(env) if env else None)
        envi = os.environ.get("PANEL_META_WYSYLKA_DIR")
        self.inbox = inbox if inbox is not None else (envi.strip() if envi is not None else SKRZYNKA)
        self.today = today or dt.date.today
        self._lock = threading.Lock()
        self._sample = None

    # -- katalogi
    def _source(self):
        try:
            data, index = self.load_projects(resolve=False)
        except TypeError:
            data, index = self.load_projects()
        return data.get("projectsSource") or "", set(index)

    def root(self, source=None):
        if self._dir:
            return self._dir
        if (source or self._source()[0]) == "sample":
            with self._lock:
                if not self._sample:
                    for old in glob.glob(os.path.join(tempfile.gettempdir(), "panel-meta-przyklad-*")):
                        try:                    # zestawy z poprzednich uruchomień panelu testowego, starsze niż doba
                            if time.time() - os.stat(old).st_mtime > 86400 and os.stat(old).st_uid == os.getuid():
                                shutil.rmtree(old, ignore_errors=True)
                        except OSError:
                            pass
                    self._sample = tempfile.mkdtemp(prefix="panel-meta-przyklad-")
                    zbuduj_przyklad(os.path.join(self._sample, "landing"), self.today())
            return self._sample
        return os.path.expanduser("~/dane/meta-analiza")

    def folder(self, pid, source=None):
        return os.path.join(self.root(source), pid) if PID_RE.match(pid or "") else None

    # -- skrzynka
    def wczytaj_skrzynke(self, pids=None):
        """Przenosi gotowe pakiety ze skrzynki do magazynu (tylko projekty z rejestru). Liczba wczytanych."""
        if not self.inbox:
            return 0
        source, known = self._source()
        if source != "registry":
            return 0
        n = 0
        for pid in sorted(pids if pids is not None else known):
            d = os.path.join(self.inbox, pid)
            if not PID_RE.match(pid) or not os.path.isdir(d) or os.path.islink(d):
                continue
            try:
                names = sorted(x for x in os.listdir(d) if PAKIET_RE.match(x))
            except OSError:
                continue
            for name in names:
                n += self._wczytaj_pakiet(pid, os.path.join(d, name), name, source)
        return n

    def _wczytaj_pakiet(self, pid, path, name, source):
        folder = self.folder(pid, source)
        with self._lock:
            stan = self.stan(pid, source)
            if name in stan.get("przetworzone", []):
                shutil.rmtree(path, ignore_errors=True)
                return 0
            if os.path.islink(path) or not os.path.isdir(path):
                return 0
            try:
                pliki, _ = czytaj_folder(path, wymagane=False)
                ok = True
            except (BladPakietu, OSError) as e:
                stan["blad"] = "Pakiet %s odrzucony: %s." % (name, e)
                ok = False
            if ok:
                for k, text in pliki.items():
                    _zapisz(os.path.join(folder, k), text)
                stan.pop("blad", None)
                stan.update(wyslano=dt.datetime.now().isoformat(timespec="seconds"),
                            zrodlo=PAKIET_RE.match(name).group(2), pakiet=name)
            stan["przetworzone"] = (stan.get("przetworzone", []) + [name])[-50:]
            _zapisz(os.path.join(folder, "stan.json"), json.dumps(stan, ensure_ascii=False))
        shutil.rmtree(path, ignore_errors=True)
        return 1 if ok else 0

    def zapisz_pliki(self, pid, pliki, zrodlo="serwer"):
        """Zapis wyniku analizy z serwera (wariant B): {nazwa: tekst} jak w pakiecie; maskuje jak skrzynka."""
        source = self._source()[0]
        folder = self.folder(pid, source)
        if not folder:
            raise BladPakietu("zły identyfikator projektu")
        with self._lock:
            for k, text in pliki.items():
                if k not in STALE and not (k.startswith("raporty/") and RAPORT_RE.match(k[8:])):
                    raise BladPakietu("nieznany plik %s" % k)
                if k == "wskazniki.csv":
                    sprawdz_csv(text)
                _zapisz(os.path.join(folder, k), maskuj(text)[0])
            stan = self.stan(pid, source)
            stan.update(wyslano=dt.datetime.now().isoformat(timespec="seconds"), zrodlo=zrodlo, pakiet="")
            stan.pop("blad", None)
            _zapisz(os.path.join(folder, "stan.json"), json.dumps(stan, ensure_ascii=False))

    def stan(self, pid, source=None):
        try:
            with open(os.path.join(self.folder(pid, source), "stan.json"), encoding="utf-8") as f:
                s = json.load(f)
            return s if isinstance(s, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    # -- odczyt
    def _tekst(self, folder, name):
        try:
            return _czytaj(os.path.join(folder, name), MAX_CSV)
        except BladPakietu:
            return None

    def raporty(self, folder):
        rap = os.path.join(folder, "raporty")
        try:
            names = [n for n in os.listdir(rap) if RAPORT_RE.match(n)]
        except OSError:
            names = []
        names.sort(key=_klucz_raportu, reverse=True)
        return [{"plik": n, "data": RAPORT_RE.match(n).group(1), "pora": RAPORT_RE.match(n).group(2)} for n in names]

    def projekty_z_danymi(self, pids, source=None):
        """Projekty z raportami (do /api/data: same identyfikatory, bez treści)."""
        source = source or self._source()[0]
        out = []
        for pid in pids:
            f = self.folder(pid, source)
            if f and (os.path.isfile(os.path.join(f, "NAJNOWSZY.md")) or os.path.isdir(os.path.join(f, "raporty"))):
                out.append(pid)
        return out

    def widok(self, pid):
        source = self._source()[0]
        folder = self.folder(pid, source)
        if not folder or not os.path.isdir(folder):
            return {"jest": False, "raporty": [], "dni": [], "najnowszy": None, "leady": None}
        stan = self.stan(pid, source)
        raporty = self.raporty(folder)
        tekst = self._tekst(folder, "NAJNOWSZY.md")
        top = raporty[0] if raporty else None
        if tekst is None and top:
            tekst = self._tekst(os.path.join(folder, "raporty"), top["plik"])
        najnowszy = dict(top or {"plik": "", "data": "", "pora": ""}, tekst=tekst) if tekst is not None else None
        wiek = None
        if stan.get("wyslano"):
            try:
                wiek = round((dt.datetime.now() - dt.datetime.fromisoformat(stan["wyslano"])).total_seconds() / 3600, 1)
            except ValueError:
                pass
        return {"jest": bool(najnowszy or raporty), "wyslano": stan.get("wyslano", ""), "zrodlo": stan.get("zrodlo", ""),
                "wiek_h": wiek, "blad": stan.get("blad", ""), "najnowszy": najnowszy, "raporty": raporty,
                "leady": parsuj_leady(self._tekst(folder, "leady.md") or ""),
                "dni": dni(self._tekst(folder, "wskazniki.csv") or "")}

    def raport(self, pid, plik):
        source = self._source()[0]
        folder = self.folder(pid, source)
        m = RAPORT_RE.match(plik or "")
        if not folder or not m:
            return None
        tekst = self._tekst(os.path.join(folder, "raporty"), plik)
        return None if tekst is None else {"plik": plik, "data": m.group(1), "pora": m.group(2), "tekst": tekst}

    def api_get(self, path, query):
        """GET: (kod, obiekt) albo None, gdy ścieżka nie należy do analizy Meta."""
        if path not in ("/api/meta-analiza", "/api/meta-analiza/raport"):
            return None
        one = lambda k: (query.get(k) or [""])[0]
        pid = one("project")
        source, known = self._source()
        if pid not in known or not PID_RE.match(pid):
            return 404, {"ok": False, "error": "Nie ma takiego projektu."}
        if path == "/api/meta-analiza/raport":
            r = self.raport(pid, one("plik"))
            return (200, dict(r, ok=True)) if r else (404, {"ok": False, "error": "Nie ma takiego raportu."})
        try:
            self.wczytaj_skrzynke([pid])
        except Exception:  # noqa: BLE001  (skrzynka nie może zablokować widoku)
            pass
        return 200, dict(self.widok(pid), ok=True, project=pid)

    def start(self, interval=60):
        def loop():
            while True:
                try:
                    self.wczytaj_skrzynke()
                except Exception:  # noqa: BLE001  (pętla w tle nie może zatrzymać panelu)
                    pass
                time.sleep(interval)
        threading.Thread(target=loop, daemon=True).start()


# ---------------------------------------------------------------- dane przykładowe w skali produkcji

IMIONA = ["Adam", "Bartek", "Celina", "Damian", "Ewa", "Filip", "Grażyna", "Henryk", "Igor", "Joanna", "Kamil", "Lena",
          "Marek", "Natalia", "Olek", "Paweł", "Roman", "Sylwia", "Tomek", "Urszula", "Wiktor", "Zenon"]
AUTA = ["Skoda Octavia III kombi 2017", "Toyota Corolla E21 hybryda", "BMW X5 G05", "Audi A4 B8 Avant",
        "Volkswagen Passat B8 (wersja z długim opisem wyposażenia i pakietem R-Line)", "Kia Sportage", "Ford Mondeo Mk5",
        "Mercedes-Benz Vito (bus, 8 miejsc)", "Hyundai Tucson", "Dacia Duster", "Volvo XC60", "Mazda 6", "Opel Insignia"]
REKLAMY = [("S1 Drzwi od 1590", "Wiadomości"), ("S4 Lepsze audio", "Wiadomości"), ("S5 Cennik", "Wiadomości"),
           ("F1 Drzwi od 1590 formularz", "Formularz"), ("F4 Lepsze audio formularz", "Formularz"),
           ("B1 Bon film", "Ruch - bon"), ("Post Nowość: powłoka elastomerowa (bardzo długa nazwa promowanego posta)", "Post")]


def _zl(v):
    return ("%.2f" % v).replace(".", ",")


def zbuduj_przyklad(folder, dzis=None, dni_n=45, seed=7):
    """Syntetyczny zestaw: dni_n dni po 3 raporty, wskazniki.csv, ok. 40 leadów, stan.json. Imiona zmyślone."""
    dzis = dzis or dt.date.today()
    rnd = random.Random(seed)
    csv_rows, raporty = [";".join(NAGLOWEK)], {}
    teraz = dt.datetime.now()
    for k in range(dni_n, -1, -1):
        d = dzis - dt.timedelta(days=k)
        for pi, pora in enumerate(PORY):
            if k == 0 and pi > min(2, max(0, (teraz.hour - 8) // 6)):
                break
            frac = (0.25, 0.6, 0.92)[pi]
            wiersze = []
            for nazwa, kamp in REKLAMY:
                spend = max(0.0, rnd.gauss(9, 4)) * frac
                rozm = rnd.random() < 0.25 * frac if kamp == "Wiadomości" else False
                zgl = rnd.random() < 0.12 * frac if kamp == "Formularz" else False
                imp = int(spend * rnd.uniform(70, 110))
                wiersze.append((nazwa, kamp, spend, imp, int(rozm), int(zgl)))
                csv_rows.append(";".join([d.isoformat(), pora, "reklama_dzis", nazwa, _zl(spend), str(imp), str(int(imp * .8)),
                                          str(int(imp * .012)), str(int(rozm)) if kamp == "Wiadomości" else "",
                                          str(int(zgl)) if kamp == "Formularz" else "", "", ""]))
            if pora == "rano":
                for nazwa, kamp in REKLAMY:
                    spend = max(0.0, rnd.gauss(9, 4))
                    csv_rows.append(";".join([d.isoformat(), pora, "reklama_wczoraj", nazwa, _zl(spend),
                                              str(int(spend * 90)), "", "", str(int(rnd.random() < .3)), "", "", ""]))
            suma = sum(w[2] for w in wiersze)
            kont = sum(w[4] + w[5] for w in wiersze)
            trend = "🟢 postęp" if kont >= 2 else ("🟡 bez zmian" if kont else "🔴 gorzej")
            tab = "\n".join("| %s | %s | %s zł | %d | %d | %s |" % (w[0], w[1], _zl(w[2]), w[3], w[4] + w[5],
                            _zl(w[2] / (w[4] + w[5])) + " zł" if w[4] + w[5] else "-") for w in wiersze)
            raporty["%s-%s.md" % (d.isoformat(), pora)] = (
                "# Meta: raport %d.%d.%d, %s\n%s\n\n## Stan konta\n| Kampania | Cel | Budżet dzienny | Wydane dziś |\n"
                "|---|---|---|---|\n| Wiadomości - Cisza (S1, S4, S5) | rozmowy | 12 zł | %s zł |\n"
                "| Formularz - Cisza (F1, F4) | zgłoszenia | 15 zł | %s zł |\n| Ruch - bon (B1) | kliknięcia | 9 zł | %s zł |\n"
                "| **Suma** | | **66 zł/dzień** | %s zł |\n\n⚠ Suma 66 zł/dzień, powyżej 50 zł.\n\n## Najważniejsze teraz\n"
                "1. Odpisz Adamowi (Skoda Octavia): czeka **3 h** na termin oględzin, szkic A w `leady.md`.\n"
                "2. Zadzwoń dziś do zgłoszenia z formularza (numer w Centrum leadów), w ciągu godziny.\n"
                "3. Formularz: 0 zgłoszeń za 64 zł od 3 dni, rozważ wymianę grafiki F1.\n\n## Trend: %s\n"
                "%d nowych kontaktów od ostatniego raportu, wydane dziś %s zł, koszt kontaktu %s.\n\n"
                "## Reklamy (dziś)\n| Reklama | Kampania | Wydane | Wyświetlenia | Kontakty | Koszt kontaktu |\n"
                "|---|---|---|---|---|---|\n%s\n\n## Posty\nNajlepszy: rolka „Drzwi przed i po” (1 240 wyświetleń). "
                "Najsłabszy: grafika z cennikiem (85). Ostatni post 2 dni temu. Obserwujący: FB 8, IG 41.\n\n"
                "## Rekomendacje\n- Wyłącz S5: 0 rozmów za 64 zł w 7 dniach.\n- Zostaw F4: koszt zgłoszenia 22 zł "
                "(cel do 25 zł).\n- Dodaj nowy film z dźwiękiem drzwi: ostatni z 9.12.\n" % (
                    d.day, d.month, d.year, PORA_NAZWA[pora], "Dane przykładowe (syntetyczne).",
                    _zl(sum(w[2] for w in wiersze if w[1] == "Wiadomości")),
                    _zl(sum(w[2] for w in wiersze if w[1] == "Formularz")),
                    _zl(sum(w[2] for w in wiersze if w[1] == "Ruch - bon")), _zl(suma), trend, kont, _zl(suma),
                    _zl(suma / kont) + " zł" if kont else "-", tab))
    oceny = ["🔥 gorący", "🌡 ciepły", "❄ zimny"]
    etapy = ["nowy", "wycena podana", "termin zaproponowany", "umówiony", "był", "klient", "stracony: cena za wysoka"]
    zrodla = ["S1, Messenger", "S4, Instagram", "F1 formularz (Centrum leadów)", "F4 formularz", "komentarz pod postem",
              "B1 bon, strona"]
    leady = ["# Leady (przykład)", "", "Aktualizacja: dane przykładowe. Bez nazwisk i numerów.", "",
             "| # | Pierwszy kontakt | Źródło | Osoba + auto | Czego chce | Ostatnia wiadomość | Ocena | Etap | Wartość | Następny krok |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for i in range(1, 41):
        d = dzis - dt.timedelta(days=rnd.randint(0, 30))
        leady.append("| %d | %d.%d %02d:%02d | %s | %s %s., %s | %s | %s %d.%d | %s | %s | %s zł | %s |" % (
            i, d.day, d.month, rnd.randint(8, 21), rnd.randint(0, 59), rnd.choice(zrodla), rnd.choice(IMIONA),
            chr(65 + rnd.randint(0, 25)), rnd.choice(AUTA),
            rnd.choice(["drzwi przód", "drzwi + nadkola przód", "pakiet rozszerzony, pyta o termin w styczniu",
                        "ile kosztuje", "bon na prezent"]),
            rnd.choice(["klient", "studio"]), d.day, d.month, rnd.choice(oceny), rnd.choice(etapy),
            rnd.choice(["1 590", "2 790", "5 290", "300"]),
            rnd.choice(["odpisać dziś z dwoma terminami oględzin (czwartek 17:00 lub sobota 10:00)",
                        "zadzwonić jutro", "przypomnienie z filmem blach po 24 h", "-"])))
    leady += ["", "## Czeka na odpowiedź studia", "- #3 Adam, Skoda Octavia: 3 h (pyta o sobotę).",
              "- #12 Ewa, Kia Sportage: 26 h.", "", "## Szkice dla właściciela (NIE wysłane)", "",
              "**A. Adam, Skoda Octavia:**", "„Dzień dobry! Do Octavii drzwi przód 1 590 zł. Co najbardziej przeszkadza: "
              "opony czy wiatr? Pasuje czwartek 17:00 czy sobota 10:00?”"]
    for name, text in raporty.items():
        _zapisz(os.path.join(folder, "raporty", name), text)
    najnowszy = max(raporty, key=_klucz_raportu)
    _zapisz(os.path.join(folder, "NAJNOWSZY.md"), raporty[najnowszy])
    _zapisz(os.path.join(folder, "wskazniki.csv"), "\n".join(csv_rows) + "\n")
    _zapisz(os.path.join(folder, "leady.md"), "\n".join(leady) + "\n")
    _zapisz(os.path.join(folder, "stan.json"), json.dumps({"wyslano": dt.datetime.now().isoformat(timespec="seconds"),
                                                           "zrodlo": "mac", "pakiet": ""}))
    return folder


# ---------------------------------------------------------------- wiersz poleceń (Mac)

def main(argv):
    if not argv or argv[0] != "wyslij":
        print(__doc__)
        return 1
    opts = {"zrodlo": ZRODLO, "projekt": PROJEKT, "host": HOST, "czekaj": "90"}
    sprawdz, i = False, 1
    while i < len(argv):
        a = argv[i]
        if a == "--sprawdz":
            sprawdz = True
        elif a.startswith("--") and a[2:] in opts and i + 1 < len(argv):
            opts[a[2:]] = argv[i + 1]
            i += 1
        else:
            print("BŁĄD: nieznana opcja %s" % a)
            return 1
        i += 1
    try:
        czekaj = int(opts["czekaj"])
    except ValueError:
        print("BŁĄD: --czekaj przyjmuje liczbę sekund")
        return 1
    return wyslij(opts["zrodlo"], opts["projekt"], opts["host"], tylko_sprawdz=sprawdz, czekaj=czekaj)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
