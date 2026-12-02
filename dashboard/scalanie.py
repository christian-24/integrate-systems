"""Scalanie automatyczne pracy agentów (AGENCI.md, „Scalanie automatyczne”).

Po zakończeniu uruchomienia agenta z commitami i co SWEEP sekund panel przechodzi po repozytoriach projektów z rejestru,
po kolei (jeden wątek, nigdy dwa repozytoria naraz):

1. niezatwierdzone pliki w kopii zatwierdza osobnym commitem „Zmiany ręczne <data>” (bez plików standardu, sekretów
   i plików większych niż MANUAL_MAX; te zostają na dysku bez zmian);
2. każdą gałąź `agent/…` scala (`git merge --no-ff`) do jej gałęzi bazowej: z rekordu uruchomienia albo najbliższej
   gałęzi spoza `agent/` (najmniej commitów tylko na gałęzi agenta); gałąź już zawarta w bazie tylko usuwa;
3. konflikt: scalenie przerwane, repozytorium bez zmian, zadanie agenta „Rozwiąż konflikt scalania <gałąź>” na tej
   gałęzi (pole `gałąź:`), z zasadą zachowania obu stron; po jego zakończeniu scalenie idzie samo;
4. wysyła gałąź bazową na GitHub (kopie.push, bez --force; przed tym fetch i scalenie nowszych commitów z GitHuba)
   i usuwa scalone gałęzie agentów lokalnie i na GitHubie. Repozytorium, którego workflow GitHuba wdraża po pushu
   (deploy_on_push), nie jest wysyłane automatycznie.

Gałęzi spoza `agent/` panel nie scala i nie usuwa. Gałąź, na której pracuje agent (katalog roboczy), czeka.
Stan dla panelu: Manager._state["scalanie"][<projekt>] = {"state", "text", "at", "pending", "task"}.
Sama biblioteka standardowa i moduły panelu bez serwera.
"""
import datetime
import os
import re
import threading

import kopie

AGENT_PREFIX = "agent/"
CONFLICT_TASK = "Rozwiąż konflikt scalania "
MANUAL_MSG = "Zmiany ręczne %s"
CONFLICT_TRIES = 3                   # tyle razy zadanie konfliktu wraca do agenta; potem stan error (bez pętli)
TARGET_RE = re.compile(r"nie scala się automatycznie z (\S+) \(")
MANUAL_MAX = 20 * 1024 * 1024        # większych plików panel nie zatwierdza sam (filmy, archiwa)
SWEEP = 600                          # co tyle sekund przegląd wszystkich repozytoriów
FIRST = 60                           # pierwszy przegląd po starcie panelu (sprzątanie)
FETCH_EVERY = 6 * 3600               # gałęzie agentów na GitHubie: fetch najwyżej tak często bez innej potrzeby
STANDARD = ("KARTA.md", "ZADANIA.md", "DECYZJE.md")
DEPLOY_WORDS = re.compile(r"deploy|rsync|\bscp\b|\bssh\b|vercel|netlify|firebase|gh-pages|wrangler|\bftp\b|"
                          r"pages-artifact|appleboy|surge\b|heroku|fly(ctl)? deploy|aws s3 (sync|cp)", re.I)


def _git(top, args, timeout=60):
    return kopie._git(top, args, timeout=timeout)


def _git_net(top, args):
    return kopie._git(top, args, timeout=kopie._timeout(), net=True)


def _ident(top):
    code, out, _ = _git(top, ["config", "user.email"], timeout=15)
    base = [] if code == 0 and out.strip() else ["-c", "user.name=Panel projektów", "-c", "user.email=panel@localhost"]
    return base + ["-c", "commit.gpgsign=false"]


def _secret(path):
    name = os.path.basename(str(path).rstrip("/")).lower()
    return name.startswith(".env") or name.endswith((".key", ".pem"))


def _works(n):
    return "pracę agenta" if n == 1 else "%d %s agentów" % (n, "prace" if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14
                                                             else "prac")


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


# ---------- odczyt repozytorium ----------
def current(top):
    code, out, _ = _git(top, ["symbolic-ref", "--short", "-q", "HEAD"], timeout=15)
    return out.strip() if code == 0 else ""


def local_branches(top):
    code, out, _ = _git(top, ["for-each-ref", "--format=%(refname:short)", "refs/heads/"], timeout=15)
    return [x.strip() for x in out.splitlines() if x.strip()] if code == 0 else []


def agent_branches(top):
    return [b for b in local_branches(top) if b.startswith(AGENT_PREFIX)]


def remote_agent_branches(top):
    code, out, _ = _git(top, ["for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/" + AGENT_PREFIX],
                        timeout=15)
    return [x.strip()[len("origin/"):] for x in out.splitlines() if x.strip()] if code == 0 else []


def checked_out(top):
    """Gałęzie wybrane w katalogach roboczych (agent pracuje albo katalog scalania)."""
    code, out, _ = _git(top, ["worktree", "list", "--porcelain"], timeout=15)
    return {line[len("branch refs/heads/"):] for line in out.splitlines()
            if line.startswith("branch refs/heads/")} if code == 0 else set()


def exists(top, ref):
    return _git(top, ["rev-parse", "--verify", "-q", ref + "^{commit}"], timeout=15)[0] == 0


def contained(top, branch, target):
    """Czy wszystkie commity gałęzi są już w target."""
    return _git(top, ["merge-base", "--is-ancestor", branch, target], timeout=15)[0] == 0


def _count(top, spec):
    code, out, _ = _git(top, ["rev-list", "--count", spec], timeout=15)
    return int(out.strip()) if code == 0 and out.strip().isdigit() else 10 ** 9


def pick_target(top, branch, hint="", cur=""):
    """Gałąź bazowa dla gałęzi agenta: hint (baza z rekordu uruchomienia), gdy istnieje i nie jest gałęzią agenta;
    inaczej gałąź spoza agent/ z najmniejszą liczbą commitów tylko na gałęzi agenta (remis: main/master, potem
    bieżąca). "" bez kandydatów."""
    bases = [b for b in local_branches(top) if not b.startswith(AGENT_PREFIX)]
    if hint and hint in bases:
        return hint
    if not bases:
        return ""
    rank = {b: (_count(top, "%s..%s" % (b, branch)), b not in ("main", "master"), b != cur, b) for b in bases}
    return min(bases, key=lambda b: rank[b])


def _revs(top, spec):
    code, out, _ = _git(top, ["rev-list", "--max-count=5000", spec], timeout=30)
    return set(out.split()) if code == 0 else set()


def foreign(top, branch, target):
    """Gałąź właściciela spoza agent/ (poza main/master), której commity gałąź agenta wniosłaby do target; "" gdy
    żadna. Chroni np. nowa-koncepcja przed wejściem do main razem z pracą agenta."""
    mine = None
    for x in local_branches(top):
        if x.startswith(AGENT_PREFIX) or x == target or x in ("main", "master"):
            continue
        theirs = _revs(top, "%s..%s" % (target, x))
        if not theirs:
            continue
        if mine is None:
            mine = _revs(top, "%s..%s" % (target, branch))
        if mine & theirs:
            return x
    return ""


def _workflow_on_block(text):
    """Tekst bloku `on:` workflow (bez komentarzy)."""
    lines = [re.sub(r"\s+#.*$", "", x) for x in text.splitlines() if not x.lstrip().startswith("#")]
    out, inside = [], False
    for line in lines:
        if re.match(r"^(on|\"on\"|'on'|true)\s*:", line):
            inside = True
            out.append(line.split(":", 1)[1])
            continue
        if inside and line and not line[0].isspace():
            break
        if inside:
            out.append(line)
    return "\n".join(out)


def deploy_on_push(top, branch):
    """Czy workflow GitHuba na tej gałęzi wdraża po pushu (wyzwalacz push i kroki wdrożenia). Zachowawczo: filtr
    gałęzi wyzwalacza nie jest brany pod uwagę."""
    code, out, _ = _git(top, ["ls-tree", "--name-only", "%s:.github/workflows" % branch], timeout=15)
    if code != 0:
        return False
    for name in out.splitlines():
        if not name.endswith((".yml", ".yaml")):
            continue
        code, text, _ = _git(top, ["show", "%s:.github/workflows/%s" % (branch, name)], timeout=15)
        if code != 0:
            continue
        on = _workflow_on_block(text)
        if not re.search(r"(^|[\s\[,])push\b", on):
            continue
        body = "\n".join(x for x in text.splitlines() if not x.lstrip().startswith("#"))
        if DEPLOY_WORDS.search(body):
            return True
    return False


# ---------- zmiany ręczne ----------
def manual_paths(top, include_standard=False):
    """Pliki niezatwierdzone, które panel zatwierdza sam: bez katalogów roboczych (kopie._dirty), bez sekretów,
    dużych plików i (domyślnie) plików standardu, które panel zmienia sam."""
    dirty = kopie._dirty(top)
    if dirty is None:
        return None
    out = []
    for _, p in dirty:
        path = p.rstrip("/")
        if _secret(path):
            continue
        if not include_standard and os.path.basename(path) in STANDARD:
            continue
        full = os.path.join(top, path)
        try:
            if os.path.isfile(full) and not os.path.islink(full) and os.path.getsize(full) > MANUAL_MAX:
                continue
            if os.path.isdir(full) and not os.path.islink(full):
                big = False
                for root, _, files in os.walk(full):
                    if any(os.path.getsize(os.path.join(root, f)) > MANUAL_MAX for f in files
                           if os.path.isfile(os.path.join(root, f))):
                        big = True
                        break
                if big:
                    continue
        except OSError:
            continue
        out.append(path)
    return sorted(set(out))


def commit_manual(top, include_standard=False, when=None):
    """Commit „Zmiany ręczne <data>” na bieżącej gałęzi. (True, skrót) / (False, "") gdy nic / (False, błąd)."""
    paths = manual_paths(top, include_standard)
    if paths is None:
        return False, "Nie odczytano stanu repozytorium."
    if not paths:
        return False, ""
    code, _, err = _git(top, ["add", "-A", "--"] + paths, timeout=120)
    if code != 0:
        return False, "git add: %s" % ((err.strip().splitlines() or ["błąd"])[-1][:200])
    msg = MANUAL_MSG % (when or datetime.datetime.now()).strftime("%Y-%m-%d %H:%M")
    code, _, err = _git(top, _ident(top) + ["commit", "-q", "--no-verify", "-m", msg, "--"] + paths, timeout=120)
    if code != 0:
        return False, "git commit: %s" % ((err.strip().splitlines() or ["błąd"])[-1][:200])
    return True, _git(top, ["rev-parse", "--short", "HEAD"], timeout=15)[1].strip()


# ---------- scalenie jednej gałęzi ----------
def conflict_markers(top, target, branch):
    """Pliki gałęzi ze znacznikami konfliktu (agent zatwierdził nierozwiązany konflikt)."""
    code, out, _ = _git(top, ["diff", "--no-color", "--no-ext-diff", "-U0", "%s...%s" % (target, branch)], timeout=60)
    if code != 0:
        return []
    files, cur = [], ""
    for line in out.splitlines():
        if line.startswith("+++ b/"):
            cur = line[6:]
        elif re.match(r"^\+(<<<<<<< |>>>>>>> )", line) and cur and cur not in files:
            files.append(cur)
    return files


def secret_files(top, target, branch):
    code, names, _ = _git(top, ["diff", "--name-only", "--no-renames", "--diff-filter=d", "-z",
                                "%s...%s" % (target, branch)])
    return [p for p in names.split("\0") if p and _secret(p)] if code == 0 else []


def _merge_here(where, branch, msg):
    """git merge --no-ff w katalogu `where`. ("merged", sha) | ("conflict", [pliki]) | ("dirty", [pliki]) |
    ("error", tekst). Przy niepowodzeniu scalenie przerwane."""
    code, out, err = _git(where, _ident(where) + ["merge", "--no-ff", "--no-edit", "-m", msg, branch], timeout=300)
    if code == 0:
        return "merged", _git(where, ["rev-parse", "HEAD"], timeout=15)[1].strip()
    text = out + "\n" + err
    files = re.findall(r"CONFLICT \([^)]*\): .*? in (.+)$", text, re.M) or \
        re.findall(r"CONFLICT \([^)]*\): (?:Merge conflict in )?(\S+)", text, re.M)
    if _git(where, ["rev-parse", "-q", "--verify", "MERGE_HEAD"], timeout=15)[0] == 0:
        _git(where, ["merge", "--abort"], timeout=60)
    if files:
        return "conflict", files
    if "would be overwritten" in err:
        return "dirty", re.findall(r"^\s+(\S.*)$", err, re.M)
    return "error", (err.strip() or out.strip()).splitlines()[-1][:200] if (err.strip() or out.strip()) else "błąd"


def merge_branch(top, target, branch, msg, scratch):
    """Scala gałąź do target: w katalogu głównym, gdy target jest w nim wybrany; inaczej w tymczasowym katalogu
    roboczym `scratch` (usuwany po scaleniu). Wynik jak _merge_here."""
    if current(top) == target:
        return _merge_here(top, branch, msg)
    if target in checked_out(top):
        return "error", "gałąź %s jest wybrana w innym katalogu roboczym" % target
    _git(top, ["worktree", "prune"], timeout=30)
    code, _, err = _git(top, ["worktree", "add", "-q", scratch, target], timeout=300)
    if code != 0:
        return "error", "katalog scalania: %s" % ((err.strip().splitlines() or ["błąd"])[-1][:160])
    try:
        return _merge_here(scratch, branch, msg)
    finally:
        if _git(top, ["worktree", "remove", "--force", scratch], timeout=120)[0] != 0:
            import shutil
            shutil.rmtree(scratch, ignore_errors=True)
            _git(top, ["worktree", "prune"], timeout=30)


def delete_local(top, branch, target):
    """Usuwa gałąź agenta zawartą w target (nigdy gałęzi spoza agent/)."""
    if not branch.startswith(AGENT_PREFIX) or not contained(top, branch, target):
        return False
    return _git(top, ["branch", "-D", branch], timeout=30)[0] == 0


def prepare_conflict(wt, detail_cel):
    """Przed startem zadania konfliktu (konto panelu, bo agent nie ma zapisu w .git): w katalogu roboczym gałęzi
    `git merge --no-commit` z bazą z pola cel:; znaczniki konfliktu zostają w plikach, commit scalenia robi panel
    po zakończeniu (Manager._worktree_close). Zwraca bazę albo ""."""
    m = TARGET_RE.search(str(detail_cel or ""))
    if not m:
        return ""
    target = m.group(1)
    if not exists(wt, "refs/heads/" + target) or contained(wt, target, "HEAD"):
        return ""
    _git(wt, _ident(wt) + ["merge", "--no-ff", "--no-commit", target], timeout=300)
    return target


# ---------- przegląd repozytorium ----------
class Scalacz:
    """Kolejka repozytoriów do scalenia i wątek, który przetwarza je po kolei. m: agents.Manager."""

    def __init__(self, m, enabled=True, sweep=SWEEP, first=FIRST, log=print):
        self.m = m
        self.log = log
        self.enabled = enabled
        self.sweep = sweep
        self.first = first
        self._cv = threading.Condition()
        self._want = []                   # id projektów do przejrzenia (kolejność zgłoszeń)
        self._all = False                 # przegląd wszystkich
        self._thread = None
        self._stop = False
        self._fetched = {}                # repozytorium -> czas ostatniego fetch
        self._idle = threading.Event()
        self._idle.set()

    # ----- wątek -----
    def start(self):
        if not self.enabled or self._thread is not None:
            return
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        with self._cv:
            self._stop = True
            self._cv.notify_all()

    def request(self, pid=None):
        """Zgłoszenie: projekt (po uruchomieniu agenta) albo wszystkie (None)."""
        if not self.enabled:
            return
        with self._cv:
            if pid is None:
                self._all = True
            elif pid not in self._want:
                self._want.append(pid)
            self._idle.clear()
            self._cv.notify_all()

    def wait_idle(self, timeout=30):
        """Testy: czeka, aż kolejka będzie pusta."""
        return self._idle.wait(timeout)

    def _loop(self):
        delay = self.first
        while True:
            with self._cv:
                if not self._want and not self._all:
                    self._idle.set()
                    self._cv.wait(delay)
                if self._stop:
                    return
                if not self._want and not self._all:
                    self._all = True          # czas na przegląd okresowy
                want, every = list(self._want), self._all
                self._want, self._all = [], False
                self._idle.clear()
            delay = self.sweep
            try:
                self.run(None if every else want)
            except Exception as e:  # noqa: BLE001  (wątek ma przeżyć błąd)
                self.log("Scalanie: %s" % e)

    # ----- przegląd -----
    def run(self, pids=None):
        """Przegląda repozytoria projektów (pids albo wszystkie z rejestru), po kolei. Zwraca {pid: stan}."""
        data, index = self.m.load_projects(resolve=False)
        if data.get("projectsSource") not in (None, "registry"):
            return {}
        root = os.path.realpath(self.m.root)
        tops = {}
        for x, f in index.items():
            tops[x] = self.m._git_top(f) if f and os.path.isdir(f) else ""
        done, out = set(), {}
        for p in data["projects"]:
            pid = p["id"]
            if pids is not None and pid not in pids:
                continue
            top = tops.get(pid) or ""
            if not top or top == root or top in done:
                continue
            done.add(top)
            owners = [x for x, t in tops.items() if t == top]
            try:
                item = self.repo(pid, top, p, owners)
            except Exception as e:  # noqa: BLE001
                self.log("Scalanie %s: %s" % (pid, e))
                item = self._set(pid, "error", "Nie scalono: błąd panelu")
            for x in owners:
                out[x] = item
                if x != pid:
                    with self.m._lock:
                        self.m._state.setdefault("scalanie", {})[x] = dict(item)
        return out

    def _set(self, pid, state, text, **extra):
        with self.m._lock:
            all_ = self.m._state.setdefault("scalanie", {})
            prev = all_.get(pid) or {}
            item = {"state": state, "text": text, "at": extra.get("at") or prev.get("at") or "",
                    "pending": extra.get("pending", 0), "task": extra.get("task", ""), "checkedAt": _now()}
            all_[pid] = item
            self.m._save_state()
        return item

    def status(self, pid):
        with self.m._lock:
            return dict((self.m._state.get("scalanie") or {}).get(pid) or {})

    def _live_in_folder(self, pids):
        """Uruchomienie w toku bez własnej gałęzi (agent pisze w folderze projektu)."""
        with self.m._lock:
            return any(r.get("kind") == "task" and r.get("state") == "running" and r.get("project") in pids and
                       not r.get("branch") for r in self.m._runs.values())

    def _site_busy(self, pids):
        site = getattr(self.m, "site", None)
        if site is None:
            return False
        with site._lock:
            return any(pid in site._busy or pid in site._finishing_p for pid in pids)

    def _record(self, pid, branch):
        """Rekord uruchomienia, które założyło gałąź (baza, tytuł); wznowienia (np. zadanie konfliktu) mają za bazę
        gałąź wybraną przy wznowieniu, więc liczy się pierwsze uruchomienie, a bez niego najnowsze."""
        with self.m._lock:
            runs = [r for r in self.m._runs.values() if r.get("kind") == "task" and r.get("branch") == branch
                    and r.get("project") == pid]
            first = next((r for r in runs if not r.get("resumed")), None)
            if first is not None or runs:
                return first if first is not None else dict(runs[-1], base="")
            for r in reversed(list(self.m._runs.values())):
                for x in r.get("parts") or []:
                    if x.get("branch") == branch and x.get("project") == pid:
                        return dict(r, project=pid, branch=branch, base=x.get("base"), changes=x.get("changes") or [],
                                    _part=True)
        return None

    def repo(self, pid, top, p, owners=None):
        owners = owners or [pid]
        if self._live_in_folder(owners) or self._site_busy(owners):
            return self._set(pid, "wait", "Scalę po zakończeniu pracy agenta", pending=len(agent_branches(top)))
        with self.m._git_lock, kopie.folder_lock(top):
            if _git(top, ["rev-parse", "-q", "--verify", "MERGE_HEAD"], timeout=15)[0] == 0:
                return self._set(pid, "error", "W repozytorium trwa scalanie spoza panelu")
            cur = current(top)
            if not cur:
                return self._set(pid, "error", "Repozytorium bez wybranej gałęzi; nie scalam")
            ok, why = commit_manual(top)
            if not ok and why:
                self.log("Scalanie %s: zmiany ręczne: %s" % (pid, why))
            busy = checked_out(top) - {cur}
            todo = [b for b in agent_branches(top) if b not in busy]
            merged_any, conflict, errors, targets = False, None, [], set()
            if todo:
                self._set(pid, "busy", "Scalam %s…" % _works(len(todo)), pending=len(todo))
            for n, b in enumerate(todo):
                rec = self._record(pid, b)
                target = pick_target(top, b, (rec or {}).get("base") or "", cur)
                if not target:
                    continue
                if contained(top, b, target):
                    delete_local(top, b, target)
                    targets.add(target)
                    continue
                other = foreign(top, b, target)
                if other:
                    errors.append("%s: zawiera zmiany z gałęzi %s, nie scalam do %s" % (b, other, target))
                    continue
                bad = secret_files(top, target, b)
                if bad:
                    errors.append("%s: pliki z sekretami (%s)" % (b, ", ".join(bad[:3])))
                    continue
                marks = conflict_markers(top, target, b)
                if marks:
                    conflict = conflict or (b, target, marks)
                    continue
                title = (rec or {}).get("title") or b
                msg = "Scalenie %s: %s" % (b, title)
                scratch = os.path.join(top, ".agent", "scalanie-%d-%d" % (os.getpid(), n))
                res, info = merge_branch(top, target, b, msg, scratch)
                if res == "dirty" and target == cur:
                    commit_manual(top, include_standard=True)
                    res, info = merge_branch(top, target, b, msg, scratch)
                if res == "merged":
                    merged_any = True
                    targets.add(target)
                    delete_local(top, b, target)
                    self._mark_merged(rec, info)
                elif res == "conflict":
                    conflict = conflict or (b, target, info)
                else:
                    errors.append("%s: %s" % (b, info if isinstance(info, str) else ", ".join(info[:3])))
            left = [b for b in agent_branches(top) if b not in busy]
        task = ""
        if conflict:
            task = self._conflict_task(pid, p, top, *conflict)
            if not task:
                errors.insert(0, "%s: konflikt w %s, agent go nie rozwiązał" % (conflict[0], ", ".join(conflict[2][:3])))
        push_note = self._publish(pid, top, p, (targets | {cur}) if merged_any or targets else {cur})
        at = _now() if merged_any else ""
        working = sorted(busy & set(agent_branches(top)))
        if task:
            return self._set(pid, "conflict", "Agent rozwiązuje konflikt: %s" % task, task=task, pending=len(left),
                             at=at)
        if errors:
            self.log("Scalanie %s: %s" % (pid, "; ".join(errors)))
            return self._set(pid, "error", "Nie scalono: %s" % errors[0].split(": ", 1)[-1], pending=len(left), at=at)
        if push_note:
            return self._set(pid, "local", push_note, pending=len(left), at=at)
        if working:
            return self._set(pid, "ok", "Wszystko scalone; agent pracuje nad kolejną zmianą", pending=0, at=at)
        return self._set(pid, "ok", "Wszystko scalone", pending=0, at=at)

    def _mark_merged(self, rec, sha):
        if not rec:
            return
        with self.m._lock:
            if not rec.get("_part"):
                for live in self.m._runs.values():
                    if live.get("kind") == "task" and live.get("branch") == rec.get("branch") and \
                            live.get("project") == rec.get("project") and not live.get("merged"):
                        live.update(merged=_now(), mergeCommit=sha)
                        self.m._save(live)
        try:
            self.m.site.after_merge(rec)
        except Exception as e:  # noqa: BLE001
            self.log("Podgląd strony po scaleniu: %s" % e)

    # ----- konflikt: zadanie dla agenta -----
    def _conflict_task(self, pid, p, top, branch, target, files):
        """Zadanie „Rozwiąż konflikt scalania <gałąź>” (kto: claude, na gałęzi agenta). Otwarte zadanie: bez zmian;
        zamknięte, a konflikt wciąż jest: wraca do zrobienia. Zwraca tytuł."""
        title = (CONFLICT_TASK + branch)[:160]
        _, index = self.m.load_projects(resolve=False)
        folder = index.get(pid)
        if not folder:
            return ""
        files = [f for f in files if f][:8]
        detail = {
            "cel": ("Gałąź %s nie scala się automatycznie z %s (konflikt w: %s). Panel zaczął już scalanie w Twoim "
                    "katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki "
                    "tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod "
                    "drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam."
                    % (branch, target, ", ".join(files) or "?")),
            "gotowe gdy": "pliki bez znaczników konfliktu, obie wersje treści zachowane",
            "gałąź": branch}
        fresh = False
        with self.m.write_lock:
            tasks = self.m.projekt.read_project(folder, pid)["tasks"]
            old = next((t for t in tasks if t["title"] == title), None)
            busy = next((t for t in tasks if t["title"].startswith(CONFLICT_TASK) and t["title"] != title
                         and t["state"] != "done"), None)
            if busy is not None and (old is None or old["state"] in ("done", "blocked")):
                if busy["state"] != "blocked":
                    return busy["title"]        # jedno zadanie konfliktu naraz w projekcie (limit subskrypcji)
                old, title = busy, busy["title"]                     # najpierw wraca zablokowane
                m = re.search(r"\(konflikt w: ([^)]*)\)", (busy.get("detail") or {}).get("goal") or "")
                tm = TARGET_RE.search((busy.get("detail") or {}).get("goal") or "")
                detail["cel"] = re.sub(r"^Gałąź \S+ nie scala się automatycznie z \S+ \(konflikt w: [^)]*\)",
                                       "Gałąź %s nie scala się automatycznie z %s (konflikt w: %s)" % (
                                           title[len(CONFLICT_TASK):], tm.group(1) if tm else target,
                                           m.group(1) if m else "?"), detail["cel"])
            if old is None:
                self.m._add_task(folder, pid, title, {"executor": "claude", "machine": self.m.machine,
                                                      "date": datetime.date.today().isoformat()}, detail)
                fresh = True
            elif old["state"] in ("done", "blocked"):
                with self.m._lock:
                    tries = self.m._state.setdefault("scalanieProby", {})
                    tries[title] = tries.get(title, 1) + 1
                    n = tries[title]
                    self.m._save_state()
                if n > CONFLICT_TRIES:
                    return ""                   # agent nie rozwiązał 3 razy: stan error, bez kolejnych uruchomień
                self.m.projekt.update_task(folder, old["file"], old["line"], title,
                                           {"state": "todo", "needsYou": "", "blocked": "",
                                            "date": datetime.date.today().isoformat()})
                old = next(t for t in self.m.projekt.read_project(folder, pid)["tasks"] if t["title"] == title)
                self.m.projekt.set_detail(folder, old["file"], old["line"], title, "cel", detail["cel"])
                fresh = True
        if fresh:
            self._launch(pid, title)
        return title

    def _launch(self, pid, title):
        """Zadanie konfliktu startuje od razu (bez czekania na Automat); gdy się nie da, weźmie je Automat."""
        try:
            data, _ = self.m.load_projects(resolve=False)
            t = next((x for x in data["tasks"] if x["project"] == pid and x["title"] == title), None)
            if t and t["state"] == "todo":
                code, err, _ = self.m.run_task(t["id"], title)
                if code != 200:
                    self.log("Scalanie %s: zadanie konfliktu czeka (%s)" % (pid, err))
        except Exception as e:  # noqa: BLE001
            self.log("Scalanie %s: zadanie konfliktu: %s" % (pid, e))

    # ----- GitHub -----
    def _publish(self, pid, top, p, targets):
        """Wysyła gałęzie bazowe na GitHub i usuwa tam scalone gałęzie agentów. "" albo opis, czemu nie wysłano."""
        code, origin, _ = _git(top, ["config", "--get", "remote.origin.url"], timeout=15)
        origin = origin.strip() if code == 0 else ""
        if not origin:
            return ""
        github = kopie.repo_name(p.get("github") or "") or kopie.repo_name(origin)
        if not github and not os.environ.get("PANEL_GITHUB_URL"):
            return ""                                        # origin poza GitHubem: panel nie wysyła
        if p.get("github") and not kopie.origin_matches(origin, kopie.repo_name(p["github"])):
            return "Scalone na serwerze; origin to inne repozytorium niż w karcie, nie wysyłam"
        # gałęzie właściciela, których nie ma na GitHubie (np. nowa-koncepcja), zostają tylko na serwerze
        own = kopie.branch_name(p.get("githubBranch") or "")
        def pushable():
            return [t for t in sorted(targets) if t and exists(top, "refs/heads/" + t) and
                    (exists(top, "refs/remotes/origin/" + t) or t in ("main", "master", own))]
        names = pushable()
        ahead = [t for t in names if not exists(top, "refs/remotes/origin/" + t) or
                 _count(top, "refs/remotes/origin/%s..refs/heads/%s" % (t, t)) > 0]
        stale = remote_agent_branches(top)
        now = datetime.datetime.now().timestamp()
        need_fetch = bool(ahead) or now - self._fetched.get(top, 0) > FETCH_EVERY
        if not need_fetch and not stale:
            return ""
        if need_fetch:
            with kopie.folder_lock(top):
                ok, why = kopie.fetch(top, github)
            self._fetched[top] = now
            if not ok:
                return "Scalone na serwerze; GitHub: %s" % why
            names = pushable()                               # po fetch: gałęzie, które są na GitHubie
        notes = []
        for t in names:
            if deploy_on_push(top, t):
                if _count(top, "refs/remotes/origin/%s..refs/heads/%s" % (t, t)) > 0:
                    notes.append("Scalone na serwerze; %s nie wysyłam sam: GitHub wdraża po wysłaniu" % t)
                continue
            if exists(top, "refs/remotes/origin/" + t) and \
                    _count(top, "refs/heads/%s..refs/remotes/origin/%s" % (t, t)) > 0:
                with self.m._git_lock, kopie.folder_lock(top):
                    res, info = merge_branch(top, t, "origin/" + t, "Scalenie %s z GitHuba" % t,
                                             os.path.join(top, ".agent", "scalanie-gh-%d" % os.getpid()))
                if res != "merged":
                    notes.append("Scalone na serwerze; GitHub ma nowsze zmiany w %s, których panel nie scalił"
                                 % t)
                    continue
            if exists(top, "refs/remotes/origin/" + t) and \
                    _count(top, "refs/remotes/origin/%s..refs/heads/%s" % (t, t)) == 0:
                continue
            with kopie.folder_lock(top):
                results = kopie.push(top, [t], github)
            for r in results:
                if r["result"] not in ("sent", "nothing"):
                    notes.append("Scalone na serwerze; nie wysłano na GitHub: %s" % r["message"])
        if not notes:
            with kopie.folder_lock(top):
                self._delete_remote(top, names)
        return notes[0] if notes else ""

    def _delete_remote(self, top, targets):
        """Usuwa na GitHubie gałęzie agentów zawarte w wysłanej gałęzi bazowej (origin/<baza>)."""
        bases = ["refs/remotes/origin/" + t for t in targets if exists(top, "refs/remotes/origin/" + t)]
        local = set(agent_branches(top))
        gone = [b for b in remote_agent_branches(top) if b not in local and
                any(contained(top, "refs/remotes/origin/" + b, x) for x in bases)]
        for i in range(0, len(gone), 20):
            chunk = gone[i:i + 20]
            code, _, err = _git_net(top, ["push", "--porcelain", "origin"] + [":refs/heads/" + b for b in chunk])
            if code != 0:
                self.log("Scalanie: nie usunięto gałęzi na GitHubie: %s" % (err.strip().splitlines() or [""])[-1][:160])
                return
