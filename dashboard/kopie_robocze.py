"""Sprzątanie kopii roboczych zleceń rozwoju (git worktree `wt-*` obok kopii roboczej agenta, ROZWOJ.md).

Kopia znika przez `git worktree remove` bez `--force`, potem `git worktree prune`; gałąź zostaje. Usuwana jest tylko
kopia czysta (bez zmian i plików nieśledzonych), której HEAD jest przodkiem gałęzi `rozwoj` i w której nic nie działa
(proces z katalogiem bieżącym w kopii albo `claude -p`, `codex exec`, `dashboard/przebieg.py` ze ścieżką kopii).

- Po scaleniu: kopia, której gałąź dostała commity po utworzeniu i jest już w `rozwoj`, znika od razu.
- Zabezpieczenie: inna scalona, czysta kopia znika, gdy jest starsza niż 1 dzień (świeża kopia z `rozwoj` zostaje).
- Kopia zlecenia zakończonego (jest `ZLECENIE-<nazwa>.wynik.md`), która zostaje, bo ma zmiany albo nie jest scalona:
  jeden dopisek w tym wyniku, który panel pokazuje w widoku Agenci.

Działa w procesie, który może pisać w repozytorium (na serwerze panel testowy jako `agent`); panel produkcyjny nie ma
tego prawa i nic nie robi. Ręcznie (np. w skrypcie po `git merge`): `python3 dashboard/kopie_robocze.py [kopia…]`.
"""
import os
import re
import subprocess
import sys
import threading
import time

BASE = "rozwoj"
PREFIX = "wt-"
MIN_AGE = 24 * 3600
FIRST = 60
PERIOD = 15 * 60
AGENT_CMD = re.compile(r"(?:^|/)claude\0(?:.*\0)?-p(?:\0|$)|(?:^|/)codex\0exec(?:\0|$)|dashboard/przebieg\.py")
NOTE = "Kopia robocza %s zostaje: %s."


def _git(cwd, *args, timeout=60):
    try:
        r = subprocess.run(["git", "--no-optional-locks", "-C", cwd, *args], capture_output=True, text=True,
                           timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return r.returncode, r.stdout


def enabled(repo):
    """Repozytorium istnieje i ten proces może w nim pisać (właściciel kopii roboczej)."""
    gitdir = os.path.join(repo or "", ".git")
    return bool(repo) and os.path.isdir(gitdir) and os.access(gitdir, os.W_OK | os.X_OK)


def worktrees(repo):
    """Kopie `wt-*` w katalogu nadrzędnym repozytorium: [{path, head, branch, locked}]."""
    code, out = _git(repo, "worktree", "list", "--porcelain")
    if code != 0:
        return []
    parent = os.path.realpath(os.path.dirname(os.path.realpath(repo)))
    result, cur = [], None
    for line in out.splitlines() + [""]:
        if line.startswith("worktree "):
            cur = {"path": line[9:], "head": "", "branch": "", "locked": False}
        elif cur is None:
            continue
        elif line.startswith("HEAD "):
            cur["head"] = line[5:]
        elif line.startswith("branch "):
            cur["branch"] = line[7:]
        elif line == "locked" or line.startswith("locked "):
            cur["locked"] = True
        elif line == "":
            path = os.path.realpath(cur["path"])
            if os.path.dirname(path) == parent and os.path.basename(path).startswith(PREFIX):
                cur["path"] = path
                result.append(cur)
            cur = None
    return result


def processes(proc="/proc", skip=()):
    """[(cwd albo None, cmdline z \\0)] procesów widocznych dla tego użytkownika, bez pid z skip."""
    result = []
    try:
        names = os.listdir(proc)
    except OSError:
        return result
    for pid in names:
        if not pid.isdigit() or int(pid) in skip:
            continue
        try:
            with open(os.path.join(proc, pid, "cmdline"), "rb") as f:
                cmd = f.read(65536).decode("utf-8", "replace").rstrip("\0")
        except OSError:
            continue
        try:
            cwd = os.path.realpath(os.readlink(os.path.join(proc, pid, "cwd")))
        except OSError:
            cwd = None
        result.append((cwd, cmd))
    return result


def in_use(path, procs):
    """Proces z katalogiem bieżącym w kopii albo agent (claude -p, codex exec, przebieg.py) ze ścieżką kopii."""
    for cwd, cmd in procs:
        if cwd and (cwd == path or cwd.startswith(path + os.sep)):
            return True
        if AGENT_CMD.search(cmd) and re.search(re.escape(path) + r"(?![\w-])", cmd):
            return True
    return False


def _changes(wt):
    code, out = _git(wt, "status", "--porcelain", "--untracked-files=normal")
    return None if code != 0 else len([x for x in out.splitlines() if x.strip()])


def _merged(repo, head, base):
    return bool(head) and _git(repo, "merge-base", "--is-ancestor", head, base)[0] == 0


def _own_work(repo, branch, head):
    """Gałąź kopii dostała commity po utworzeniu (pierwszy wpis reflogu gałęzi to inny commit niż HEAD)."""
    if not branch or not head:
        return False
    code, out = _git(repo, "reflog", "show", "--format=%H", branch, "--")
    shas = out.split()
    return code == 0 and bool(shas) and shas[-1] != head


def _age(repo, wt, head, now):
    stamps = []
    code, out = _git(repo, "show", "-s", "--format=%ct", head)
    if code == 0 and out.strip().isdigit():
        stamps.append(int(out.strip()))
    try:
        stamps.append(os.stat(wt["path"]).st_mtime)
    except OSError:
        pass
    code, out = _git(wt["path"], "rev-parse", "--git-dir")
    if code == 0 and out.strip():
        try:
            stamps.append(os.stat(os.path.join(wt["path"], out.strip(), "HEAD")).st_mtime)
        except OSError:
            pass
    return now - max(stamps) if stamps else 0


def check(repo, wt, base=BASE, procs=(), now=None, min_age=MIN_AGE, force_age=False):
    """Stan jednej kopii: removable, busy, locked, dirty, unmerged, young, error."""
    now = time.time() if now is None else now
    path, head = wt["path"], wt["head"]
    res = {"path": path, "name": os.path.basename(path), "branch": wt["branch"].replace("refs/heads/", "", 1)}
    if wt.get("locked"):
        return dict(res, state="locked")
    if in_use(path, procs):
        return dict(res, state="busy")
    if not os.path.isdir(path):
        return dict(res, state="missing")
    n = _changes(path)
    if n is None:
        return dict(res, state="error")
    if n:
        return dict(res, state="dirty", changes=n)
    if not _merged(repo, head, base):
        return dict(res, state="unmerged")
    if not force_age and not _own_work(repo, wt["branch"], head) and _age(repo, wt, head, now) < min_age:
        return dict(res, state="young")
    return dict(res, state="removable")


def remove(repo, res):
    """git worktree remove bez --force; wynik w res["state"]: removed albo error."""
    code, _ = _git(repo, "worktree", "remove", res["path"], timeout=300)
    return dict(res, state="removed" if code == 0 else "error")


def _reason(res, base):
    if res["state"] == "dirty":
        return "niezatwierdzone zmiany (%d)" % res.get("changes", 0)
    return "gałąź %s nie jest scalona z %s" % (res["branch"] or "bez nazwy", base)


def order_result(orders, name):
    """Wynik zlecenia kopii wt-<nazwa>: ZLECENIE-<nazwa>.wynik.md albo wynik zlecenia, którego treść podaje kopię."""
    short = name[len(PREFIX):]
    direct = os.path.join(orders, "ZLECENIE-%s.wynik.md" % short)
    if os.path.isfile(direct):
        return direct
    try:
        files = sorted(os.listdir(orders))
    except OSError:
        return None
    for file in files:
        if not (file.startswith("ZLECENIE-") and file.endswith(".md")) or file.endswith(".wynik.md"):
            continue
        report = os.path.join(orders, file[:-3] + ".wynik.md")
        if not os.path.isfile(report):
            continue
        try:
            with open(os.path.join(orders, file), encoding="utf-8", errors="replace") as f:
                text = f.read(256 * 1024)
        except OSError:
            continue
        if re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(name), text):
            return report
    return None


def note(orders, res, base=BASE):
    """Jeden dopisek w wyniku zakończonego zlecenia; bez wyniku nic (zlecenie trwa albo go nie ma)."""
    report = orders and order_result(orders, res["name"])
    if not report:
        return False
    line = NOTE % (res["name"], _reason(res, base))
    try:
        with open(report, encoding="utf-8", errors="replace") as f:
            if (NOTE % (res["name"], "")).rstrip(".") in f.read():
                return False
        with open(report, "a", encoding="utf-8") as f:
            f.write("\n\n" + line + "\n")
    except OSError:
        return False
    return True


def clean(repo, base=BASE, paths=None, orders=None, proc="/proc", now=None, min_age=MIN_AGE, skip=None):
    """Przegląd kopii (wszystkich `wt-*` albo podanych ścieżek). Zwraca listę stanów, usunięte mają state=removed."""
    skip = {os.getpid()} if skip is None else set(skip)
    procs = processes(proc, skip)
    items = worktrees(repo)
    if paths is not None:
        wanted = {os.path.realpath(p) for p in paths}
        items = [w for w in items if w["path"] in wanted]
    results = []
    for wt in items:
        res = check(repo, wt, base, procs, now, min_age, force_age=paths is not None)
        if res["state"] == "removable":
            res = remove(repo, res)
        elif res["state"] in ("dirty", "unmerged") and orders:
            res["noted"] = note(orders, res, base)
        results.append(res)
    if any(r["state"] == "removed" for r in results) or items:
        _git(repo, "worktree", "prune")
    return results


def loop(repo, base=BASE, period=PERIOD, first=FIRST, sleep=time.sleep):
    sleep(first)
    while True:
        try:
            clean(repo, base, orders=os.path.dirname(os.path.realpath(repo)))
        except Exception:  # noqa: BLE001  (sprzątanie nie może zatrzymać panelu)
            pass
        sleep(period)


def start(repo, base=BASE):
    """Wątek sprzątania w procesie, który może pisać w repozytorium; inaczej nic."""
    if not enabled(repo):
        return False
    threading.Thread(target=loop, args=(repo, base), daemon=True, name="kopie-robocze").start()
    return True


LABEL = {"removed": "usunięta", "busy": "w użyciu", "locked": "zablokowana", "dirty": "niezatwierdzone zmiany",
         "unmerged": "nie scalona", "young": "świeża", "missing": "brak katalogu", "error": "błąd gita"}


def main(argv):
    repo = os.environ.get("PANEL_ROZWOJ_REPO", "").strip() or "/home/agent/rozwoj/IntegrateSystems"
    if not enabled(repo):
        print("Brak repozytorium albo prawa zapisu: %s" % repo)
        return 1
    paths = [os.path.abspath(p) for p in argv] or None
    results = clean(repo, paths=paths, orders=os.path.dirname(os.path.realpath(repo)),
                    skip={os.getpid(), os.getppid()})
    for r in results:
        print("%s: %s" % (r["name"], LABEL.get(r["state"], r["state"])))
    if paths and not results:
        print("Brak takich kopii roboczych.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
