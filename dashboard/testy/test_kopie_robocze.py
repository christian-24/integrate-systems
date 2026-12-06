"""Sprzątanie kopii roboczych zleceń (kopie_robocze.py, ROZWOJ.md „Sprzątanie kopii roboczych”): tymczasowe
repozytorium z gałęzią rozwoj i kopiami wt-*, atrapa /proc. Kopia czysta i scalona znika (gałąź zostaje), brudna,
niescalona i w użyciu zostają, świeża bez pracy czeka dzień, zakończone zlecenie dostaje jeden dopisek."""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kopie_robocze as kr  # noqa: E402

GIT_ID = ["-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "init.defaultBranch=rozwoj"]


def git(cwd, *args):
    r = subprocess.run(["git", *GIT_ID, *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise AssertionError("git %s: %s" % (" ".join(args), r.stderr))
    return r.stdout.strip()


class KopieRobocze(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = os.path.join(self.tmp, "IntegrateSystems")
        os.makedirs(self.repo)
        git(self.repo, "init", "-q")
        self.write(self.repo, "a.txt", "a\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "start")
        self.proc = os.path.join(self.tmp, "proc")
        os.makedirs(self.proc)

    # ----- pomocnicze -----
    def write(self, where, rel, text):
        path = os.path.join(where, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def wt(self, name, work=True, merge=False):
        path = os.path.join(self.tmp, "wt-" + name)
        git(self.repo, "worktree", "add", "-q", "-b", "zlecenie-" + name, path, "rozwoj")
        if work:
            self.write(path, "praca-" + name + ".txt", name + "\n")
            git(path, "add", "-A")
            git(path, "commit", "-q", "-m", "praca " + name)
        if merge:
            git(self.repo, "merge", "-q", "--no-ff", "-m", "scal " + name, "zlecenie-" + name)
        return path

    def process(self, pid, cmd, cwd=None):
        d = os.path.join(self.proc, str(pid))
        os.makedirs(d)
        with open(os.path.join(d, "cmdline"), "wb") as f:
            f.write("\0".join(cmd).encode() + b"\0")
        if cwd:
            os.symlink(cwd, os.path.join(d, "cwd"))

    def clean(self, **kw):
        kw.setdefault("orders", self.tmp)
        kw.setdefault("proc", self.proc)
        return {r["name"]: r for r in kr.clean(self.repo, **kw)}

    def listed(self):
        return git(self.repo, "worktree", "list", "--porcelain")

    def order(self, name, text="", result="Gotowe.\n"):
        self.write(self.tmp, "ZLECENIE-%s.md" % name, "# Zlecenie %s\n%s" % (name, text))
        if result is not None:
            self.write(self.tmp, "ZLECENIE-%s.wynik.md" % name, result)

    def report(self, name):
        with open(os.path.join(self.tmp, "ZLECENIE-%s.wynik.md" % name), encoding="utf-8") as f:
            return f.read()

    # ----- po scaleniu -----
    def test_czysta_scalona_znika_galaz_zostaje(self):
        path = self.wt("a", merge=True)
        res = self.clean()
        self.assertEqual(res["wt-a"]["state"], "removed")
        self.assertFalse(os.path.exists(path))
        self.assertNotIn("wt-a", self.listed())
        self.assertIn("zlecenie-a", git(self.repo, "branch", "--list", "zlecenie-a"))
        self.assertTrue(os.path.isfile(os.path.join(self.repo, "a.txt")))

    def test_szybkie_scalenie_ff_tez_znika(self):
        path = self.wt("ff")
        git(self.repo, "merge", "-q", "--ff-only", "zlecenie-ff")
        self.assertEqual(self.clean()["wt-ff"]["state"], "removed")
        self.assertFalse(os.path.exists(path))

    def test_brudna_zostaje_z_jednym_dopiskiem(self):
        path = self.wt("b", merge=True)
        self.write(path, "nowy.txt", "x\n")
        self.order("b")
        res = self.clean()
        self.assertEqual(res["wt-b"]["state"], "dirty")
        self.assertTrue(res["wt-b"]["noted"])
        self.assertTrue(os.path.isdir(path))
        self.clean()
        text = self.report("b")
        self.assertEqual(text.count("Kopia robocza wt-b zostaje"), 1)
        self.assertIn("niezatwierdzone zmiany (1)", text)
        self.assertTrue(text.startswith("Gotowe."))

    def test_zmieniony_plik_sledzony_tez_brudna(self):
        path = self.wt("c", merge=True)
        self.write(path, "a.txt", "zmiana\n")
        self.assertEqual(self.clean()["wt-c"]["state"], "dirty")
        self.assertTrue(os.path.isdir(path))

    def test_niescalona_zostaje_z_dopiskiem(self):
        path = self.wt("d")
        self.order("d")
        res = self.clean()
        self.assertEqual(res["wt-d"]["state"], "unmerged")
        self.assertTrue(os.path.isdir(path))
        self.assertIn("Kopia robocza wt-d zostaje: gałąź zlecenie-d nie jest scalona z rozwoj.", self.report("d"))

    def test_zlecenie_w_toku_bez_dopisku(self):
        self.wt("e")
        self.order("e", result=None)
        res = self.clean()
        self.assertEqual(res["wt-e"]["state"], "unmerged")
        self.assertFalse(res["wt-e"]["noted"])
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "ZLECENIE-e.wynik.md")))

    def test_zlecenie_o_innej_nazwie_po_tresci(self):
        self.wt("odbiorcy")
        self.order("odbiorcy-pora", text="Pracuj w %s.\n" % os.path.join(self.tmp, "wt-odbiorcy"))
        self.order("inne", text="Pracuj w %s.\n" % os.path.join(self.tmp, "wt-odbiorcy-stare"))
        self.clean()
        self.assertIn("Kopia robocza wt-odbiorcy zostaje", self.report("odbiorcy-pora"))
        self.assertNotIn("wt-odbiorcy", self.report("inne"))

    # ----- w użyciu -----
    def test_proces_w_kopii_blokuje(self):
        path = self.wt("f", merge=True)
        self.process(4242, ["bash"], cwd=os.path.join(path, "dashboard"))
        self.assertEqual(self.clean()["wt-f"]["state"], "busy")
        self.assertTrue(os.path.isdir(path))

    def test_agent_ze_sciezka_kopii_blokuje(self):
        path = self.wt("g", merge=True)
        self.process(4243, ["/home/agent/.local/bin/claude", "-p", "--verbose", "Pracuj w %s." % path])
        self.assertEqual(self.clean()["wt-g"]["state"], "busy")
        self.assertTrue(os.path.isdir(path))

    def test_codex_i_przebieg_blokuja(self):
        p1, p2 = self.wt("h", merge=True), self.wt("i", merge=True)
        self.process(4244, ["codex", "exec", "-C", p1, "zrób"])
        self.process(4245, ["/usr/bin/python3", "/x/dashboard/przebieg.py", p2 + "/run"])
        res = self.clean()
        self.assertEqual((res["wt-h"]["state"], res["wt-i"]["state"]), ("busy", "busy"))

    def test_inny_proces_ze_sciezka_nie_blokuje_ani_podobna_nazwa(self):
        path = self.wt("j", merge=True)
        self.process(4246, ["less", path + "/a.txt"])
        self.process(4247, ["claude", "-p", "Pracuj w %s-stare" % path])
        self.assertEqual(self.clean()["wt-j"]["state"], "removed")

    def test_procesy_z_prawdziwego_proc(self):
        if not os.path.isdir("/proc/self"):
            self.skipTest("brak /proc")
        path = self.wt("k", merge=True)
        child = subprocess.Popen(["sleep", "30"], cwd=path)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        self.assertEqual(self.clean(proc="/proc")["wt-k"]["state"], "busy")

    # ----- zabezpieczenie okresowe -----
    def test_swieza_bez_pracy_czeka_dzien(self):
        path = self.wt("l", work=False)
        self.assertEqual(self.clean()["wt-l"]["state"], "young")
        self.assertTrue(os.path.isdir(path))
        res = self.clean(now=time.time() + kr.MIN_AGE + 60)
        self.assertEqual(res["wt-l"]["state"], "removed")
        self.assertFalse(os.path.exists(path))

    def test_stara_brudna_i_niescalona_zostaja(self):
        later = time.time() + 3 * kr.MIN_AGE
        p1, p2 = self.wt("m", work=False), self.wt("n")
        self.write(p1, "x.txt", "x\n")
        res = self.clean(now=later)
        self.assertEqual((res["wt-m"]["state"], res["wt-n"]["state"]), ("dirty", "unmerged"))
        self.assertTrue(os.path.isdir(p1) and os.path.isdir(p2))

    def test_jawna_kopia_bez_czekania_inne_nietkniete(self):
        p1, p2 = self.wt("o", work=False), self.wt("p", work=False)
        res = self.clean(paths=[p1])
        self.assertEqual(list(res), ["wt-o"])
        self.assertEqual(res["wt-o"]["state"], "removed")
        self.assertTrue(os.path.isdir(p2))

    def test_kopie_spoza_wt_i_zablokowane_pomijane(self):
        other = os.path.join(self.tmp, "inna")
        git(self.repo, "worktree", "add", "-q", "-b", "inna", other, "rozwoj")
        locked = self.wt("q", merge=True)
        git(self.repo, "worktree", "lock", locked)
        res = self.clean(now=time.time() + 3 * kr.MIN_AGE)
        self.assertNotIn("inna", res)
        self.assertEqual(res["wt-q"]["state"], "locked")
        self.assertTrue(os.path.isdir(other) and os.path.isdir(locked))

    def test_usuniety_katalog_prune(self):
        path = self.wt("r", merge=True)
        shutil.rmtree(path)
        self.clean()
        self.assertNotIn("wt-r", self.listed())

    # ----- włączenie -----
    def test_wlaczone_tylko_z_prawem_zapisu(self):
        self.assertTrue(kr.enabled(self.repo))
        self.assertFalse(kr.enabled(os.path.join(self.tmp, "brak")))
        self.assertFalse(kr.enabled(""))
        self.assertFalse(kr.start(os.path.join(self.tmp, "brak")))
        if os.geteuid() != 0:
            gitdir = os.path.join(self.repo, ".git")
            os.chmod(gitdir, 0o555)
            self.addCleanup(os.chmod, gitdir, 0o755)
            self.assertFalse(kr.enabled(self.repo))

    def test_panel_startuje_sprzatanie(self):
        with open(os.path.join(os.path.dirname(kr.__file__), "server.py"), encoding="utf-8") as f:
            self.assertIn("kopie_robocze.start(DEV_REPO)", f.read())


if __name__ == "__main__":
    unittest.main()
