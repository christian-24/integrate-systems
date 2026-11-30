"""Postęp wdrożenia z liczbą testów (właściciel 30.11): runner testy_postep.py (N z M, błędy, ostatni plik),
pola stanu ze skryptu wdroz-panel.sh (etap, czasy etapów, historia 10 wdrożeń), parsowanie w server.deploy_progress,
szacunek „zostało ok. N min” (server.deploy_estimate) i teksty paska oraz Szczegółów w panelu, także na starym stanie."""
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_blokady import NODE, PANEL
from test_instagram import panel_parts
from test_postep_wdrozenia import JS_STUB
from wspolne import server

HERE = os.path.dirname(os.path.abspath(__file__))
SERWER = os.path.join(HERE, "..", "..", "uruchom", "serwer")
RUNNER = os.path.join(SERWER, "testy_postep.py")
SKRYPT = os.path.join(SERWER, "wdroz-panel.sh")
NOW = datetime.datetime(2026, 11, 30, 18, 40, 0)
START = "2026-11-30T18:30:00"


def hist(*totals, tests=600):
    """Historia udanych wdrożeń: (check, tests, merge, restart, verify) w sekundach."""
    out = []
    for c, t, m, r, v in totals:
        out.append({"at": START, "state": "ok", "sha": "abc", "tests": tests, "total": c + t + m + r + v,
                    "stages": {"check": c, "tests": t, "merge": m, "restart": r, "verify": v}})
    return out


HIST = hist((5, 600, 10, 20, 30), (5, 660, 10, 20, 30), (5, 540, 10, 20, 30))     # mediana testów 600 s


def stan(state="running", text="Testy", stage="tests", stage_at="2026-11-30T18:35:00", tests=None, stages=None):
    d = {"state": state, "text": text, "startedAt": START, "at": "2026-11-30T18:39:55", "sha": "abc1234",
         "prev": "", "new": "", "commits": 0}
    if stage is not None:
        d.update(stage=stage, stageAt=stage_at, stages=stages if stages is not None else [{"key": "check", "s": 4}])
    if tests is not None:
        d["tests"] = tests
    return d


class Parsowanie(unittest.TestCase):
    def test_run_i_etapy(self):
        r = server.deploy_run(stan(tests={"done": 612, "total": 990, "failed": 1, "file": "test_serwer",
                                          "failedNames": ["test_a.K.test_b", "zła nazwa; rm -rf", 5]}))
        self.assertEqual(r, {"done": 612, "total": 990, "failed": 1, "file": "test_serwer",
                             "failedNames": ["test_a.K.test_b"]})
        self.assertIsNone(server.deploy_run(stan()))                                          # stary stan
        self.assertIsNone(server.deploy_run(stan(tests={"done": "1", "total": 0})))
        self.assertEqual(server.deploy_run(stan(tests={"done": 2000, "total": 990}))["done"], 990)
        self.assertEqual(server.deploy_stages(stan(stages=[{"key": "check", "s": 4}, {"key": "x", "s": 1},
                                                            {"key": "tests", "s": -3}, "zle"])),
                         [{"key": "check", "s": 4}, {"key": "tests", "s": 0}])

    def test_historia(self):
        h = server.deploy_history(HIST + [{"state": "error", "total": 50}, "x", {"state": "ok", "total": 0}])
        self.assertEqual(len(h), 3)
        self.assertEqual(server.deploy_history(hist(*[(1, 1, 1, 1, 1)] * 15))[-1]["total"], 5)
        self.assertEqual(len(server.deploy_history(hist(*[(1, 1, 1, 1, 1)] * 15))), 10)
        self.assertEqual(server.deploy_history(None), [])

    def test_etap_wprost_i_postep(self):
        p = server.deploy_progress(stan(tests={"done": 300, "total": 900, "failed": 0, "file": "test_x"}), 1, "abc1234",
                                   "", now=NOW, history=HIST)
        self.assertEqual((p["stage"], p["since"]), ("tests", "2026-11-30T18:35:00"))
        self.assertEqual(p["run"]["done"], 300)
        # testy: 300 w 300 s, zostało 600 testów → 600 s; potem scalanie 10, restart 20, kontrola 30
        self.assertEqual(p["left"], 660)
        p = server.deploy_progress(stan(stage="verify", text="Kontrola strony", stage_at="2026-11-30T18:39:50"), 1,
                                   "abc1234", "", now=NOW, history=HIST)
        self.assertEqual((p["stage"], p["left"]), ("verify", 20))

    def test_poczatek_testow_z_historii(self):
        p = server.deploy_progress(stan(tests={"done": 5, "total": 900, "failed": 0}), 1, "abc1234", "", now=NOW,
                                   history=HIST)
        self.assertEqual(p["left"], 600 - 300 + 60)                       # mediana testów minus 5 min, plus dalsze etapy

    def test_stary_stan_bez_pol(self):
        old = stan(stage=None)
        p = server.deploy_progress(old, 1, "abc1234", "", now=NOW, history=HIST)
        self.assertEqual((p["stage"], p["run"], p["stages"]), ("tests", None, []))
        self.assertEqual(p["left"], 665 - 600)                          # mediana całości (665 s) minus 10 min od startu
        self.assertIsNone(server.deploy_progress(old, 1, "abc1234", "", now=NOW)["left"])     # bez historii
        old = stan(stage=None, text="Restart i kontrola")
        self.assertEqual(server.deploy_progress(old, 1, "abc1234", "", now=NOW, history=HIST)["stage"], "restart")

    def test_blad_z_nazwami(self):
        st = stan(state="error", text="testy nie przeszły (dziennik wdrożenia)", stage="",
                  tests={"done": 990, "total": 990, "failed": 2, "failedNames": ["test_a.K.t1", "test_b.K.t2"]})
        p = server.deploy_progress(st, 1, "abc", "", now=NOW, history=HIST)
        self.assertEqual((p["stage"], p["left"], p["run"]["failedNames"]), ("error", None, ["test_a.K.t1", "test_b.K.t2"]))


class Runner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="testy-postep-")
        with open(os.path.join(self.tmp, "test_a.py"), "w") as f:
            f.write("import unittest\nclass K(unittest.TestCase):\n"
                    "    def test_1(self): pass\n    def test_2(self): self.assertEqual(1, 2)\n")
        with open(os.path.join(self.tmp, "test_b.py"), "w") as f:
            f.write("import unittest\nclass L(unittest.TestCase):\n    def test_3(self): pass\n")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_it(self):
        prog = os.path.join(self.tmp, ".postep.json")
        r = subprocess.run([sys.executable, os.path.abspath(RUNNER), prog], cwd=self.tmp, capture_output=True,
                           text=True, timeout=60)
        with open(prog, encoding="utf-8") as f:
            return r, json.load(f)

    def test_postep_i_wynik_jak_unittest(self):
        r, p = self.run_it()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Ran 3 tests", r.stderr)
        self.assertIn("FAILED (failures=1)", r.stderr)
        self.assertIn("FAIL: test_2 (test_a.K", r.stderr)            # dziennik czyta to server.deploy_tests
        self.assertEqual((p["done"], p["total"], p["failed"], p["failedNames"], p["file"]),
                         (3, 3, 1, ["test_a.K.test_2"], ""))
        t = server.deploy_tests(r.stderr.splitlines())
        self.assertEqual((t["ran"], t["failed"]), (3, 1))

    def test_udane(self):
        os.remove(os.path.join(self.tmp, "test_a.py"))
        r, p = self.run_it()
        self.assertEqual((r.returncode, p["done"], p["total"], p["failed"]), (0, 1, 1, 0))

    def test_blad_importu(self):
        with open(os.path.join(self.tmp, "test_c.py"), "w") as f:
            f.write("import nie_ma_takiego_modulu\n")
        r, p = self.run_it()
        self.assertEqual((r.returncode, p["total"], p["failed"]), (1, 4, 2))
        self.assertIn("test_c", p["failedNames"])


@unittest.skipUnless(shutil.which("bash"), "brak bash")
class Skrypt(unittest.TestCase):
    """Funkcje etap, stan i historia z wdroz-panel.sh w powłoce, z atrapą chown: pola stanu i historia 10 wdrożeń."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="wdroz-stan-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def funcs(self):
        with open(SKRYPT, encoding="utf-8") as f:
            text = f.read()
        a = text.index('ETAP="" ETAP_T0=0')
        b = text.index("powiadom() {")
        return text[a:b]

    def run_sh(self, body):
        prog = os.path.join(self.tmp, "postep.json")
        with open(prog, "w") as f:
            json.dump({"done": 7, "total": 9, "failed": 1, "file": "test_x", "failedNames": ["test_x.K.t", "zła$(nazwa)"]}, f)
        script = ("set -u\nDIR=%s\nSTAN=$DIR/stan.json\nHIST=$DIR/historia.json\nSTART=$(date -Iseconds)\n"
                  "SHA=abcdef1234567 PREV='' NEW='' N=0\nchown() { :; }\n%s\n%s\n") % (self.tmp, self.funcs(), body)
        r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=60, env=dict(os.environ, P=prog))
        self.assertEqual(r.returncode, 0, r.stderr)

    def read(self, name):
        with open(os.path.join(self.tmp, name), encoding="utf-8") as f:
            return json.load(f)

    def test_stan_z_etapami_i_testami(self):
        self.run_sh('etap check\nstan running "Sprawdzam"\netap tests\nTESTY="$P"\nstan running "Testy"')
        st = self.read("stan.json")
        self.assertEqual((st["state"], st["stage"], [x["key"] for x in st["stages"]]), ("running", "tests", ["check"]))
        self.assertTrue(re.match(r"^\d{4}-\d\d-\d\dT", st["stageAt"]))
        self.assertEqual(st["tests"], {"done": 7, "total": 9, "failed": 1, "file": "test_x", "failedNames": ["test_x.K.t"]})
        p = server.deploy_progress(st, 1, "abc", "", history=[])
        self.assertEqual((p["stage"], p["run"]["done"]), ("tests", 7))

    def test_historia_dziesiec(self):
        body = "for i in $(seq 12); do etap check; etap tests; TESTY=\"$P\"; historia ok; done\nhistoria error\nstan error x"
        self.run_sh(body)
        h = self.read("historia.json")
        self.assertEqual(len(h), 10)
        self.assertEqual((h[-1]["state"], h[-2]["state"], h[-2]["tests"], sorted(h[-2]["stages"])),
                         ("error", "ok", 9, ["check", "tests"]))
        st = self.read("stan.json")
        self.assertEqual((st["state"], st["stage"]), ("error", ""))

    def test_symlink_nie_jest_czytany(self):
        link = os.path.join(self.tmp, "link.json")
        os.symlink(os.path.join(self.tmp, "postep.json"), link)
        self.run_sh('etap tests\nTESTY=%s\nstan running "Testy"' % link)
        self.assertNotIn("tests", self.read("stan.json"))


@unittest.skipUnless(NODE, "brak node")
class Pasek(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(PANEL, encoding="utf-8") as f:
            cls.html = f.read()

    def js(self, expr, cases):
        code = JS_STUB + panel_parts(self.html, ["WD_OK_MS", "WD_ST", "wdDur", "wdLeft", "wdRunT", "wdFailT", "wdModel",
                                                 "wdSteps", "wdFailNames", "wdFails"])
        js = code + "\nconst C=%s,N=Date.parse('2026-11-30T18:40:00');\nprocess.stdout.write(JSON.stringify(C.map(c=>%s)))" % (
            json.dumps(cases, ensure_ascii=False), expr)
        r = subprocess.run([NODE, "-"], input=js, capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_pasek_testy_i_szacunek(self):
        run = {"done": 612, "total": 990, "failed": 0, "file": "test_serwer", "failedNames": []}
        cases = [{"ahead": 1, "progress": {"stage": "tests", "since": "2026-11-30T18:35:00", "run": run, "left": 250}},
                 {"ahead": 1, "progress": {"stage": "tests", "since": "2026-11-30T18:35:00", "run": None, "left": None}},
                 {"ahead": 1, "progress": {"stage": "tests", "since": "2026-11-30T18:35:00", "left": 30}},
                 {"ahead": 1, "progress": {"stage": "check", "since": "2026-11-30T18:35:00", "left": 700}},
                 {"ahead": 1, "progress": {"stage": "verify", "since": "2026-11-30T18:35:00"}},
                 {"ahead": 1, "progress": {"stage": "merge", "since": "2026-11-30T18:35:00", "left": 90}}]
        r = self.js("{const m=wdModel(c,N);return m&&[m.t,m.pct==null?null:m.pct]}", cases)
        self.assertEqual(r[0], ["testy 612 z 990, 0 błędów · zostało ok. 4 min", 62])
        self.assertEqual(r[1], ["testy w toku od 18:35", None])                  # stary stan: sam etap
        self.assertEqual(r[2], ["testy w toku od 18:35 · zostało < 1 min", None])  # stary stan z historią
        self.assertEqual(r[3][0], "sprawdzam zmiany · zostało ok. 12 min")
        self.assertEqual(r[4][0], "kontrola strony")
        self.assertEqual(r[5][0], "scalam · zostało ok. 2 min")

    def test_szczegoly_i_bledy(self):
        run = {"done": 612, "total": 990, "failed": 2, "file": "test_serwer",
               "failedNames": ["test_a.K.test_1", "test_b.L.test_2"]}
        cases = [{"progress": {"stage": "tests", "since": "2026-11-30T18:35:00", "run": run, "left": 250,
                               "stages": [{"key": "check", "s": 4}]}},
                 {"progress": {"stage": "error", "since": "2026-11-30T18:35:00", "run": run, "tests": None}},
                 {"progress": {"stage": "tests", "since": "2026-11-30T18:35:00"}}]
        r = self.js("[wdSteps(c),wdFails(c)]", cases)
        steps = r[0][0]
        for s in ("sprawdzam", "4 s", "<b>testy</b>", "trwa", "612 z 990, 2 błędy", "test_serwer", "progressbar",
                  "Zostało ok. 4 min"):
            self.assertIn(s, steps)
        fails = r[1][1]
        self.assertIn("Nieudane testy (2)", fails)
        self.assertIn("test_a.K.test_1", fails)
        self.assertIn("test_b.L.test_2", fails)
        self.assertNotIn("progressbar", r[2][0])                                # stary stan: bez paska testów
        self.assertIn("<b>testy</b>", r[2][0])

    def test_miejsca(self):
        self.assertIn("if(on)h+=wdSteps(d);", self.html)
        self.assertIn('class="wd-pg" role="progressbar"', self.html)


if __name__ == "__main__":
    unittest.main()
