"""Scalanie automatyczne gałęzi agentów (scalanie.py, AGENCI.md „Scalanie automatyczne”): tymczasowe repozytorium
z atrapą GitHuba (repozytorium „bare” jako origin), bez sieci.

Scalenie i usunięcie gałęzi po uruchomieniu (lokalnie i na GitHubie), niezatwierdzone pliki nie blokują („Zmiany
ręczne”), konflikt tworzy zadanie agenta i po jego pracy scalenie idzie samo, gałęzie spoza agent/ nietknięte,
repozytorium z wdrożeniem po pushu nie jest wysyłane, UI bez listy gałęzi i pól wyboru."""
import os
import re
import unittest

from test_kopie_github import KopiaBaza, git
from wspolne import TODAY, server
import scalanie  # noqa: E402  (ścieżkę do dashboard/ ustawia wspolne)

PANEL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "panel.html")


class Scalanie(KopiaBaza):
    def setUp(self):
        super().setUp()
        self.m = self.new_manager(PANEL_SCALANIE="1")
        server._agents = self.m
        self.p = self.pid()

    # ----- pomocnicze -----
    def write(self, where, rel, text):
        path = os.path.join(where, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def agent_branch(self, name, files, start="main"):
        """Gałąź agenta z jednym commitem (jak po uruchomieniu), bez zmiany bieżącej gałęzi."""
        wt = os.path.join(self.tmp, "wt-" + name.replace("/", "-"))
        git(self.folder, "worktree", "add", "-q", "-b", name, wt, start)
        for rel, text in files.items():
            self.write(wt, rel, text)
        git(wt, "add", "-A")
        git(wt, "commit", "-q", "-m", "praca " + name)
        git(self.folder, "worktree", "remove", "--force", wt)

    def branches(self, where=None):
        out = git(where or self.folder, "for-each-ref", "--format=%(refname:short)", "refs/heads/")
        return set(out.split()) if out else set()

    def remote_branches(self):
        return self.branches(self.bare)

    def zadania(self):
        with open(os.path.join(self.folder, "ZADANIA.md"), encoding="utf-8") as f:
            return f.read()

    def sweep(self):
        return self.m.merger.run([self.p])[self.p]

    # ----- testy -----
    def test_po_uruchomieniu_scala_wysyla_i_usuwa_galaz(self):
        self.set_mode("plik")
        code, err, extra = self.run_task("Zadanie A", self.m)
        self.assertEqual(code, 200, err)
        rec = self.wait(extra["id"], manager=self.m)
        self.assertEqual(rec["state"], "done", rec)
        branch = rec["branch"]
        self.assertTrue(branch.startswith("agent/%s-" % TODAY))
        self.assertIn(self.p, self.m.merger._want)                  # koniec uruchomienia zgłasza scalanie
        git(self.folder, "push", "-q", "origin", branch)              # gałąź agenta była też na GitHubie
        st = self.sweep()
        self.assertEqual(st["state"], "ok", st)
        self.assertEqual(st["text"], "Wszystko scalone")
        self.assertTrue(st["at"])
        self.assertNotIn(branch, self.branches())                     # lokalnie usunięta
        self.assertNotIn(branch, self.remote_branches())              # na GitHubie usunięta
        self.assertTrue(os.path.isfile(os.path.join(self.folder, "notatki", "analiza.md")))
        self.assertEqual(len(git(self.folder, "log", "-1", "--format=%P").split()), 2)       # commit scalenia
        self.assertEqual(git(self.bare, "rev-parse", "main"), git(self.folder, "rev-parse", "main"))  # wysłane
        self.assertTrue(self.m.get(rec["id"])["merged"])
        # stan w /api/github/stan i w /api/data: jeden wiersz
        state = server.github_state({"project": self.p})[2]["state"]
        self.assertEqual(state["merge"]["text"], "Wszystko scalone")
        self.assertTrue(state["autoMerge"])

    def test_niezatwierdzone_pliki_nie_blokuja(self):
        self.agent_branch("agent/2026-12-02-reklamy", {"meta-ads/Nowe.md": "agent\n"})
        self.write(self.folder, "meta-ads/Reklamy-statyczne-Meta.md", "ręcznie\n")
        self.write(self.folder, "meta-ads/Styl-reklam-i-zasady.md", "ręcznie 2\n")
        self.write(self.folder, ".env.local", "SEKRET=1\n")                # sekret: panel nie zatwierdza
        st = self.sweep()
        self.assertEqual(st["state"], "ok", st)
        log = git(self.folder, "log", "--format=%s", "main")
        self.assertRegex(log, r"Zmiany ręczne \d{4}-\d\d-\d\d \d\d:\d\d")
        self.assertIn("Scalenie agent/2026-12-02-reklamy", log)
        self.assertEqual(git(self.folder, "show", "main:meta-ads/Reklamy-statyczne-Meta.md"), "ręcznie")
        self.assertEqual(git(self.folder, "show", "main:meta-ads/Nowe.md"), "agent")
        self.assertNotIn("agent/2026-12-02-reklamy", self.branches())
        self.assertEqual(git(self.folder, "status", "--porcelain"), "?? .env.local")   # sekret został na dysku
        self.assertNotIn(".env.local", git(self.bare, "ls-tree", "-r", "--name-only", "main"))

    def test_konflikt_tworzy_zadanie_agenta_a_potem_scala(self):
        self.agent_branch("agent/2026-12-02-tekst", {"opis.md": "wersja agenta\n"})
        self.commit(self.folder, "opis.md", "wersja z main\n")
        head = git(self.folder, "rev-parse", "HEAD")
        self.set_mode("zostaw")
        st = self.sweep()
        title = scalanie.CONFLICT_TASK + "agent/2026-12-02-tekst"
        self.assertEqual(st["state"], "conflict", st)
        self.assertEqual(st["text"], "Agent rozwiązuje konflikt: " + title)
        self.assertIn("agent/2026-12-02-tekst", self.branches())          # gałąź zostaje
        self.assertEqual(git(self.folder, "rev-parse", "HEAD"), head)      # main bez zmian, bez scalania w toku
        self.assertFalse(os.path.exists(os.path.join(self.folder, ".git", "MERGE_HEAD")))
        text = self.zadania()
        self.assertIn(title, text)
        self.assertIn("gałąź: agent/2026-12-02-tekst", text)
        self.assertIn("obie strony", text)
        task = self.task(title)
        self.assertEqual(task["tool"] if "tool" in task else task.get("executor"), "claude")
        # zadanie wystartowało od razu na gałęzi konfliktu, z prawem do git merge
        run = next(r for r in self.m.snapshot()["runs"] if r.get("title") == title)
        self.wait(run["id"], manager=self.m)
        call = [c for c in self.calls() if title in c.get("prompt", "")][-1]
        self.assertIn("Bash(git merge:*)", call["argv"][call["argv"].index("--allowedTools") + 1])
        self.assertEqual(self.m.get(run["id"])["branch"], "agent/2026-12-02-tekst")
        # panel zaczął scalanie w katalogu roboczym (agent nie ma zapisu w .git), a po pracy zatwierdził je sam:
        # agent nic nie poprawił, więc na gałęzi jest commit scalenia ze znacznikami i scalenie do main czeka
        self.assertEqual(len(git(self.folder, "log", "-1", "--format=%P", "agent/2026-12-02-tekst").split()), 2)
        self.assertIn("<<<<<<<", git(self.folder, "show", "agent/2026-12-02-tekst:opis.md"))
        self.assertIn("Nie uruchamiaj git", self.zadania())
        self.set_mode("wolno")
        st = self.sweep()
        self.assertEqual(st["state"], "conflict", st)
        self.assertEqual(git(self.folder, "rev-parse", "main"), head)
        for r in self.m.snapshot()["runs"]:
            if r["state"] in ("queued", "running"):
                self.m.stop(r["id"])
                self.wait(r["id"], manager=self.m)
        # poprawione pliki (obie strony): scalenie idzie samo
        wt = os.path.join(self.tmp, "wt-rozw")
        git(self.folder, "worktree", "add", "-q", wt, "agent/2026-12-02-tekst")
        self.write(wt, "opis.md", "wersja z main\nwersja agenta\n")
        git(wt, "add", "opis.md")
        git(wt, "commit", "-q", "-m", "rozwiązanie")
        git(self.folder, "worktree", "remove", "--force", wt)
        st = self.sweep()
        self.assertEqual(st["state"], "ok", st)
        self.assertEqual(git(self.folder, "show", "main:opis.md"), "wersja z main\nwersja agenta")
        self.assertNotIn("agent/2026-12-02-tekst", self.branches())

    def test_zadanie_konfliktu_najwyzej_trzy_razy(self):
        self.agent_branch("agent/2026-12-02-uparty", {"u.md": "agent\n"})
        self.commit(self.folder, "u.md", "main\n")
        self.set_mode("zostaw")
        for n in range(5):
            st = self.sweep()
            for r in self.m.snapshot()["runs"]:
                if r["state"] in ("queued", "running"):
                    self.wait(r["id"], manager=self.m)
        runs = [r for r in self.m.snapshot()["runs"] if r.get("title", "").startswith(scalanie.CONFLICT_TASK)]
        self.assertEqual(len(runs), scalanie.CONFLICT_TRIES)
        self.assertEqual(st["state"], "error", st)
        self.assertIn("agent go nie rozwiązał", st["text"])

    def test_nierozwiazany_konflikt_nie_trafia_do_main(self):
        self.agent_branch("agent/2026-12-02-znaczniki", {"a.md": "<<<<<<< HEAD\nx\n=======\ny\n>>>>>>> main\n"})
        head = git(self.folder, "rev-parse", "HEAD")
        self.set_mode("zostaw")
        st = self.sweep()
        self.assertEqual(st["state"], "conflict")
        self.assertEqual(git(self.folder, "rev-parse", "HEAD"), head)

    def test_galezie_spoza_agent_nietkniete(self):
        git(self.folder, "checkout", "-q", "-b", "nowa-koncepcja")
        self.commit(self.folder, "koncepcja.txt", "praca właściciela")
        self.agent_branch("agent/2026-12-02-koncepcja", {"k2.txt": "agent"}, start="nowa-koncepcja")
        git(self.folder, "checkout", "-q", "main")
        git(self.folder, "branch", "zrobiona")                             # zawarta w main, ale nie agent/
        main = git(self.folder, "rev-parse", "main")
        self.agent_branch("agent/2026-12-02-main", {"m.txt": "agent"})
        st = self.sweep()
        self.assertEqual(st["state"], "ok", st)
        self.assertTrue({"nowa-koncepcja", "zrobiona", "main"} <= self.branches())
        self.assertFalse({b for b in self.branches() if b.startswith("agent/")})
        # praca na koncepcji trafiła do nowa-koncepcja, nie do main
        self.assertEqual(git(self.folder, "show", "nowa-koncepcja:k2.txt"), "agent")
        files = git(self.folder, "ls-tree", "-r", "--name-only", "main").split()
        self.assertNotIn("koncepcja.txt", files)
        self.assertNotIn("k2.txt", files)
        self.assertIn("m.txt", files)
        self.assertEqual(git(self.folder, "rev-parse", "main^1"), main)
        self.assertEqual(git(self.folder, "symbolic-ref", "--short", "HEAD"), "main")

    def test_praca_z_koncepcji_nie_wchodzi_do_main(self):
        git(self.folder, "checkout", "-q", "-b", "nowa-koncepcja")
        self.commit(self.folder, "koncepcja.txt", "praca właściciela")
        git(self.folder, "checkout", "-q", "main")
        self.agent_branch("agent/2026-12-02-mieszana", {"x.txt": "agent"}, start="nowa-koncepcja")
        self.assertEqual(scalanie.foreign(self.folder, "agent/2026-12-02-mieszana", "main"), "nowa-koncepcja")
        self.assertEqual(scalanie.foreign(self.folder, "agent/2026-12-02-mieszana", "nowa-koncepcja"), "")

    def test_jedno_zadanie_konfliktu_naraz(self):
        for n in (1, 2):
            self.agent_branch("agent/2026-12-02-k%d" % n, {"wspolny.md": "agent %d\n" % n})
        self.commit(self.folder, "wspolny.md", "main\n")
        self.set_mode("wolno")
        st = self.sweep()
        self.assertEqual(st["state"], "conflict")
        self.assertEqual(self.zadania().count(scalanie.CONFLICT_TASK), 1)
        self.sweep()                                                    # gałąź k1 zajęta przez agenta: k2 czeka
        self.assertEqual(self.zadania().count(scalanie.CONFLICT_TASK), 1)
        for r in self.m.snapshot()["runs"]:
            if r["state"] in ("queued", "running"):
                self.m.stop(r["id"])

    def test_galaz_juz_zawarta_tylko_usuwa(self):
        self.agent_branch("agent/2026-11-21-stara", {"s.txt": "x"})
        git(self.folder, "merge", "-q", "--no-ff", "--no-edit", "agent/2026-11-21-stara")
        git(self.folder, "push", "-q", "origin", "main", "agent/2026-11-21-stara")
        git(self.folder, "branch", "-D", "agent/2026-11-21-stara")
        self.agent_branch("agent/2026-11-22-druga", {"d.txt": "x"})
        git(self.folder, "merge", "-q", "--no-ff", "--no-edit", "agent/2026-11-22-druga")
        before = git(self.folder, "rev-parse", "HEAD")
        st = self.sweep()
        self.assertEqual(st["state"], "ok", st)
        self.assertNotIn("agent/2026-11-22-druga", self.branches())
        self.assertFalse({b for b in self.remote_branches() if b.startswith("agent/")})   # zdalna też
        self.assertEqual(git(self.folder, "rev-parse", "HEAD"), before)                     # bez nowego scalenia

    def test_galaz_pracujacego_agenta_czeka(self):
        self.agent_branch("agent/2026-12-02-trwa", {"t.txt": "x"})
        wt = os.path.join(self.folder, ".agent", "trwa")
        git(self.folder, "worktree", "add", "-q", wt, "agent/2026-12-02-trwa")
        self.sweep()
        self.assertIn("agent/2026-12-02-trwa", self.branches())
        self.assertNotIn("t.txt", git(self.folder, "ls-tree", "-r", "--name-only", "main").split())

    def test_repozytorium_z_wdrozeniem_po_pushu_nie_jest_wysylane(self):
        self.write(self.folder, ".github/workflows/deploy.yml",
                   "name: Deploy\non:\n  push:\n    branches: [main]\njobs:\n  d:\n    runs-on: ubuntu-latest\n"
                   "    steps:\n      - run: rsync -a dist/ serwer:/var/www\n")
        git(self.folder, "add", "-A")
        git(self.folder, "commit", "-q", "-m", "ci")
        git(self.folder, "push", "-q", "origin", "main")
        remote = git(self.bare, "rev-parse", "main")
        self.agent_branch("agent/2026-12-02-strona", {"index.html": "nowa"})
        st = self.sweep()
        self.assertEqual(st["state"], "local", st)
        self.assertIn("GitHub wdraża po wysłaniu", st["text"])
        self.assertEqual(git(self.bare, "rev-parse", "main"), remote)       # nic nie wysłano
        self.assertIn("index.html", git(self.folder, "ls-tree", "-r", "--name-only", "main").split())

    def test_wykrywanie_wdrozenia(self):
        cases = [("on:\n  release:\n    types: [published]\njobs:\n  a:\n    steps:\n      - run: ssh x deploy\n", False),
                 ("on: [push, pull_request]\njobs:\n  a:\n    steps:\n      - run: npx vercel --prod\n", True),
                 ("on:\n  push:\n    branches: ['**']\njobs:\n  t:\n    steps:\n      - run: pytest\n", False)]
        for n, (text, want) in enumerate(cases):
            self.write(self.folder, ".github/workflows/w.yml", text)
            git(self.folder, "add", "-A")
            git(self.folder, "commit", "-q", "-m", "w%d" % n)
            self.assertEqual(scalanie.deploy_on_push(self.folder, "main"), want, text)

    def test_ui_bez_listy_galezi_i_pol_wyboru(self):
        with open(PANEL, encoding="utf-8") as f:
            html = f.read()
        for gone in ("Wyślij też", "data-ghb", "Zatwierdź jako zmiany agenta", "Odłóż na bok",
                     "Gałęzie agentów bez odpowiednika", "Gałęzie bez odpowiednika", "gh-sel", "GHSEL"):
            self.assertNotIn(gone, html)
        self.assertIn("function mgLine(", html)
        body = html[html.index("function ghBody("):html.index("function ghPanel(")]
        self.assertNotIn("type=\"checkbox\"", body)
        self.assertNotRegex(body, re.compile(r"s\.branches\.(filter|map)"))
        # przycisk „Połącz zmiany” i nazwa gałęzi znikają przy scalaniu automatycznym
        chg = html[html.index("function chgBlock("):html.index("function partRun(")]
        self.assertIn("AUTOMRG()", chg)
        self.assertTrue(self.m.snapshot()["autoMerge"])


if __name__ == "__main__":
    unittest.main()
