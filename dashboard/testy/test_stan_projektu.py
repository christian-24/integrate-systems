"""Stan projektu: wstrzymany, wyłączony, wznowienie (kontrakt rozwoj/zlecenia/stan-projektow-KONTRAKT.md, część rdzeń).

Parsowanie karty i stan efektywny (projekt.card_fields, is_quiet, link_parts), przepisanie karty po dniu wznowienia
(projekt.resume_due, server.resume_cards), POST /api/project/meta ze stanem, polecenie „projekt.py stan” i pm.py.
"""
import datetime
import os
import stat
import unittest

from test_serwer import Serwer
from wspolne import Baza, projekt, quiet, server
import pm

DAY = datetime.date.today()


def day(n):
    return (DAY + datetime.timedelta(days=n)).isoformat()


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Parsowanie(unittest.TestCase):
    def fields(self, **meta):
        return projekt.card_fields(meta, None, DAY)

    def test_wylaczony_i_bez_polskich_znakow(self):
        for raw in ("wyłączony", "wylaczony", "Wyłączony"):
            f = self.fields(stan=raw)
            self.assertEqual((f["state"], f["resumeOn"], f["resumeDue"], f["errors"]), ("off", None, False, []))
        self.assertEqual(self.fields(stan="wstrzymany")["state"], "paused")
        self.assertEqual(self.fields()["state"], "active")
        self.assertEqual(self.fields()["resumeOn"], None)

    def test_wznowienie_w_przyszlosci(self):
        for stan, state in (("wstrzymany", "paused"), ("wyłączony", "off")):
            f = self.fields(stan=stan, wznowienie=day(10))
            self.assertEqual((f["state"], f["resumeOn"], f["resumeDue"], f["errors"]), (state, day(10), False, []))

    def test_wznowienie_dzis_albo_wczesniej_to_aktywny(self):
        for n in (0, -3):
            f = self.fields(stan="wstrzymany", wznowienie=day(n))
            self.assertEqual((f["state"], f["resumeOn"], f["resumeDue"], f["errors"]), ("active", None, True, []))

    def test_data_wzgledna_z_danych_przykladowych(self):
        f = self.fields(stan="wyłączony", wznowienie="+4")
        self.assertEqual((f["state"], f["resumeOn"]), ("off", day(4)))

    def test_zla_data_to_brak_karty_a_stan_zostaje(self):
        for raw in ("15.01", "2027-02-30", "jutro"):
            f = self.fields(stan="wstrzymany", wznowienie=raw)
            self.assertEqual((f["state"], f["resumeOn"], f["resumeDue"]), ("paused", None, False))
            self.assertEqual(len(f["errors"]), 1)
            self.assertTrue(f["errors"][0].startswith("wznowienie: "))

    def test_wznowienie_przy_innym_stanie_to_brak_karty(self):
        for stan in ("aktywny", "backlog", "zakończony"):
            f = self.fields(stan=stan, wznowienie=day(5))
            self.assertEqual(f["resumeOn"], None)
            self.assertEqual(f["errors"], ["wznowienie: tylko przy stanie wstrzymany albo wyłączony"])

    def test_is_quiet(self):
        self.assertEqual(projekt.QUIET_STATES, ("paused", "off", "backlog"))
        for state in ("paused", "off", "backlog"):
            self.assertTrue(projekt.is_quiet({"state": state}))
            self.assertTrue(projekt.is_quiet(state))
        for state in ("active", "done", None):
            self.assertFalse(projekt.is_quiet({"state": state}))
        self.assertFalse(projekt.is_quiet({}))

    def test_czesc_dziedziczy_zatrzymanie_glownego(self):
        ps = [{"id": "glowny", "name": "Główny", "state": "paused", "resumeOn": day(9)},
              {"id": "czesc", "name": "Główny – Strona", "state": "active", "resumeOn": None, "partOfRaw": "glowny"},
              {"id": "gotowa", "name": "Główny – Stara", "state": "done", "resumeOn": None, "partOfRaw": "glowny"}]
        projekt.link_parts(ps)
        self.assertEqual((ps[1]["state"], ps[1]["resumeOn"], ps[1]["stateFrom"]), ("paused", day(9), "glowny"))
        self.assertEqual(ps[2]["state"], "done")
        self.assertNotIn("stateFrom", ps[0])


class KartaProjektu(Baza):
    def karta(self):
        return os.path.join(self.folder, "KARTA.md")

    def set_head(self, lines):
        text = read(self.karta()).replace("- stan: aktywny\n", lines, 1)
        write(self.karta(), text)

    def project(self):
        return projekt.read_project(self.folder)["project"]

    def karta_gaps(self, p):
        return next(d for d in p["docs"] if d["key"] == "karta")["gaps"]

    def test_odczyt_bez_falszywych_brakow(self):
        before = self.project()
        self.set_head("- stan: wstrzymany\n- wznowienie: %s\n" % day(20))
        p = self.project()
        self.assertEqual((p["state"], p["resumeOn"], p["resumeDue"]), ("paused", day(20), False))
        self.assertEqual(self.karta_gaps(p), self.karta_gaps(before))
        self.assertEqual(p["phase"], before["phase"])
        self.assertEqual(p["docsOk"], before["docsOk"])

    def test_przepisanie_po_dniu_wznowienia(self):
        self.set_head("- stan: wyłączony\n- wznowienie: %s\n" % day(-1))
        os.chmod(self.karta(), 0o664)
        before = read(self.karta())
        self.assertEqual(self.project()["state"], "active")
        self.assertTrue(projekt.resume_due(self.folder, DAY))
        text = read(self.karta())
        self.assertIn("- stan: aktywny\n", text)
        self.assertNotIn("wznowienie", text)
        self.assertEqual(text, before.replace("- stan: wyłączony\n- wznowienie: %s\n" % day(-1), "- stan: aktywny\n"))
        self.assertEqual(stat.S_IMODE(os.stat(self.karta()).st_mode), 0o664)     # write_atomic zachowuje tryb
        self.assertFalse(projekt.resume_due(self.folder, DAY))                   # drugi raz: nic do zrobienia
        self.assertEqual(read(self.karta()), text)
        self.assertFalse([f for f in os.listdir(self.folder) if f.startswith(".tmp")])

    def test_bez_przepisania_przed_terminem_i_bezterminowo(self):
        original = read(self.karta())
        for head in ("- stan: wstrzymany\n- wznowienie: %s\n" % day(1), "- stan: wstrzymany\n",
                     "- stan: wstrzymany\n- wznowienie: 15.01\n", "- stan: aktywny\n"):
            text = original.replace("- stan: aktywny\n", head, 1)
            write(self.karta(), text)
            self.assertFalse(projekt.resume_due(self.folder, DAY), head)
            self.assertEqual(read(self.karta()), text)

    def test_cli_stan(self):
        run = lambda *a: quiet(projekt.main, ["projekt.py", "stan", self.folder] + list(a))
        self.assertEqual(run("wstrzymany", "--do", day(14)), 0)
        p = self.project()
        self.assertEqual((p["state"], p["resumeOn"]), ("paused", day(14)))
        self.assertEqual(run("wyłączony"), 0)                     # bez --do: bezterminowo
        p = self.project()
        self.assertEqual((p["state"], p["resumeOn"]), ("off", None))
        self.assertNotIn("wznowienie", read(self.karta()))
        self.assertEqual(run("aktywny", "--do", day(3)), 1)
        self.assertEqual(run("wstrzymany", "--do", day(0)), 1)    # data musi być późniejsza niż dziś
        self.assertEqual(run("zakończony"), 1)
        self.assertEqual(run("aktywny"), 0)
        self.assertEqual(self.project()["state"], "active")
        self.assertEqual(read(self.karta()).count("- stan:"), 1)


class Api(Serwer):
    def meta(self, **body):
        return self.post("/api/project/meta", dict({"id": "projekt-testowy"}, **body))

    def karta(self):
        return read(os.path.join(self.folder, "KARTA.md"))

    def project(self):
        return self.data()["projects"][0]

    def test_wstrzymaj_wylacz_wznow(self):
        before = self.karta()
        self.assertEqual(self.meta(stan="wstrzymany", wznowienie=day(15)), (200, {"ok": True, "error": ""}))
        head = self.karta().split("\n## ")[0]
        self.assertIn("- stan: wstrzymany\n", head)
        self.assertIn("- wznowienie: %s\n" % day(15), head)
        p = self.project()
        self.assertEqual((p["state"], p["resumeOn"], p["resumeDue"]), ("paused", day(15), False))
        # zmiana daty bez zmiany stanu
        self.assertEqual(self.meta(wznowienie=day(20))[0], 200)
        self.assertEqual(self.project()["resumeOn"], day(20))
        # wyłączenie bez daty: bezterminowo, wiersz wznowienia znika
        self.assertEqual(self.meta(stan="wyłączony")[0], 200)
        p = self.project()
        self.assertEqual((p["state"], p["resumeOn"]), ("off", None))
        self.assertNotIn("wznowienie", self.karta())
        self.assertEqual(self.meta(stan="wylaczony", wznowienie="")[0], 200)
        self.assertEqual(self.project()["state"], "off")
        self.assertEqual(self.meta(stan="aktywny")[0], 200)
        self.assertEqual(self.project()["state"], "active")
        self.assertEqual(self.karta(), before)                          # karta wraca do stanu wyjściowego
        self.assertFalse([f for f in os.listdir(self.folder) if f.startswith(".tmp")])

    def test_aktywny_usuwa_wznowienie(self):
        self.assertEqual(self.meta(stan="wstrzymany", wznowienie=day(3))[0], 200)
        self.assertEqual(self.meta(stan="aktywny", wznowienie="")[0], 200)
        self.assertNotIn("wznowienie", self.karta())
        self.assertEqual(self.project()["resumeOn"], None)

    def test_odmowy(self):
        before = self.karta()
        for body in ({"stan": "zakończony"}, {"stan": "backlog"}, {"stan": 1},
                     {"stan": "wstrzymany", "wznowienie": day(0)}, {"stan": "wstrzymany", "wznowienie": day(-2)},
                     {"stan": "wstrzymany", "wznowienie": "15.01.2027"}, {"stan": "wstrzymany", "wznowienie": 20270115},
                     {"stan": "aktywny", "wznowienie": day(5)}, {"wznowienie": day(5)}):
            status, out = self.meta(**body)
            self.assertEqual(status, 400, body)
            self.assertTrue(out["error"].startswith("Nie zapisano"), out)
        self.assertEqual(self.karta(), before)
        status, out = self.meta(stan="wstrzymany", wznowienie=day(0))
        self.assertIn("późniejsza niż dziś", out["error"])

    def test_dane_przepisuja_karte_po_terminie(self):
        path = os.path.join(self.folder, "KARTA.md")
        write(path, self.karta().replace("- stan: aktywny\n", "- stan: wstrzymany\n- wznowienie: %s\n" % day(-1), 1))
        p = self.project()
        self.assertEqual((p["state"], p["resumeOn"]), ("active", None))
        text = self.karta()
        self.assertIn("- stan: aktywny\n", text)
        self.assertNotIn("wznowienie", text)
        self.assertFalse(self.project()["resumeDue"])

    def test_dane_przykladowe_bez_zapisu(self):
        path = os.path.join(self.folder, "KARTA.md")
        write(path, self.karta().replace("- stan: aktywny\n", "- stan: wstrzymany\n- wznowienie: %s\n" % day(-1), 1))
        before = self.karta()
        p = projekt.read_project(self.folder, "projekt-testowy")["project"]
        self.assertEqual(server.resume_cards([p], {"projekt-testowy": self.folder}, "sample"), [])
        self.assertEqual(self.karta(), before)
        self.assertEqual(server.resume_cards([p], {"projekt-testowy": self.folder}, "registry"), ["projekt-testowy"])
        self.assertIn("- stan: aktywny\n", self.karta())


class RaportPM(Baza):
    def set_state(self, state, resume=None):
        changes = {"state": state}
        if resume:
            changes["resumeOn"] = resume
        projekt.set_card_fields(self.folder, changes)

    def test_zatrzymany_projekt_bez_spraw_ryzyk_i_dzis(self):
        active = pm.facts(DAY, self.runs)
        self.assertTrue(active["decisions"])
        self.assertTrue(active["today_tasks"])
        self.assertEqual(active["resuming"], [])
        for state in ("paused", "off"):
            self.set_state(state)
            f = pm.facts(DAY, self.runs)
            self.assertEqual((f["decisions"], f["top"], f["today_tasks"], f["tomorrow_tasks"], f["late"],
                              f["blocked"], f["stagesLate"], f["stagesRisk"], f["stagesNoSlack"]),
                             ([], [], [], [], [], [], [], [], []), state)
            self.assertEqual((f["counts"]["youToday"], f["counts"]["youWeek"], f["counts"]["youLater"],
                              f["counts"]["late"], f["counts"]["risk"]), (0, 0, 0, 0, 0))
            self.assertEqual(f["noNextStep"], [])
            self.assertEqual(len(f["projects"]), 1)                 # lista projektów zostaje

    def test_resuming_w_ciagu_7_dni(self):
        self.set_state("paused", day(7))
        r = pm.facts(DAY, self.runs)["resuming"]
        self.assertEqual(r, [{"id": "projekt-testowy", "name": "Projekt testowy", "state": "paused", "date": day(7)}])
        self.assertIn("WZNOWIENIA", pm.text(pm.facts(DAY, self.runs)))
        self.set_state("off", day(8))
        self.assertEqual(pm.facts(DAY, self.runs)["resuming"], [])
        self.set_state("off")
        self.assertEqual(pm.facts(DAY, self.runs)["resuming"], [])


if __name__ == "__main__":
    unittest.main()
