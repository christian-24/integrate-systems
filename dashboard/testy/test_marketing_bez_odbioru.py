"""Marketing bez odbioru (właściciel 30.11): praca agentów przy postach kończy się [x] bez `wymaga: odbiór`,
publikacje nie dają spraw właściciela (decyzje, odbiory, „po terminie”) w panelu i w raporcie PM, panel nie zakłada
„Wpisz wynik publikacji…”, a publikacja starsza niż 2 dni i niezrobiona zamyka się jako pominięta."""
import datetime
import os
import re
import sys
import unittest

from test_runda2 import Wspolne
from wspolne import agents, projekt, server

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "standard"))
import pm  # noqa: E402

DAY = datetime.date.today()
HERE = os.path.dirname(os.path.abspath(__file__))


def day(n):
    return (DAY + datetime.timedelta(days=n)).isoformat()


KAMPANIA = """# Kampania: Stały rytm

- stan: w toku
- kanały: facebook
- start: %(m10)s
- koniec: %(t30)s

## Harmonogram

- [ ] Opublikuj post „Dziś” | kto: ty | kanał: facebook | kiedy: %(t0)s | czas: 10
- [ ] Opublikuj post „Wczoraj” | kto: ty | kanał: facebook | kiedy: %(m1)s | czas: 10
- [ ] Opublikuj post „Dawno” | kto: ty | kanał: facebook | kiedy: %(m3)s | czas: 10
- [x] Opublikuj post „Zrobiony dawno” | kto: ty | kanał: facebook | kiedy: %(m5)s
- [ ] Opublikuj post „Z odbiorem” | kto: ty | kanał: facebook | kiedy: %(t2)s | wymaga: zgoda
- [ ] Przygotuj reklamę S1: Wygłuszenie | kto: claude | kiedy: %(m3)s
- [ ] Wgraj S1 do kampanii | kto: ty | kanał: meta ads | kiedy: %(m3)s
""" % {"t0": day(0), "m1": day(-1), "m3": day(-3), "m5": day(-5), "t2": day(2), "m10": day(-10), "t30": day(30)}

ZADANIA = """# Zadania: Projekt testowy

## Do rozplanowania

- [~] Przygotować post na %(t1)s: Post jutro | kto: claude | kiedy: %(t0)s
- [x] Popraw post na %(t1)s: krótszy tekst | kto: claude | kiedy: %(t0)s | wymaga: odbiór
- [~] Przygotuj scenariusz nagrania na %(t2)s: Film | kto: claude | kiedy: %(m3)s | wymaga: odbiór
- [~] Zaplanuj publikacje na %(t0)s–%(t7)s | kto: claude | kiedy: %(t0)s
- [ ] Wpisz wynik publikacji Opublikuj post „Stary” | kto: ty | kiedy: %(m3)s | czas: 3
- [ ] Obejrzyj film A | kto: ty | kiedy: %(m1)s
- [~] Przygotuj analizę | kto: claude | kiedy: %(t0)s
- [ ] Zatwierdź budżet | kto: ty | kiedy: %(m1)s
""" % {"t0": day(0), "t1": day(1), "t2": day(2), "t7": day(7), "m1": day(-1), "m3": day(-3)}


class Baza(Wspolne):
    def setUp(self):
        super().setUp()
        self.write("ZADANIA.md", ZADANIA)
        self.write("kampanie/staly-rytm.md", KAMPANIA)

    def tasks(self):
        return {t["title"]: t for t in server.load_projects()[0]["tasks"]}

    def settle(self, title, state="done"):
        t = self.tasks()[title]
        rec = {"project": "projekt-testowy", "file": t["file"], "title": title,
               "taskId": "projekt-testowy|%s|%d" % (t["file"], t["line"])}
        self.manager._settle_task(rec, state)
        return self.tasks()[title]


class Regula(Baza):
    def test_is_marketing(self):
        t = self.tasks()
        for title in ("Opublikuj post „Dziś”", "Przygotować post na %s: Post jutro" % day(1),
                      "Popraw post na %s: krótszy tekst" % day(1), "Przygotuj scenariusz nagrania na %s: Film" % day(2),
                      "Zaplanuj publikacje na %s–%s" % (day(0), day(7)), "Obejrzyj film A",
                      "Wpisz wynik publikacji Opublikuj post „Stary”"):
            self.assertTrue(projekt.is_marketing(t[title]), title)
        for title in ("Przygotuj reklamę S1: Wygłuszenie", "Wgraj S1 do kampanii", "Przygotuj analizę", "Zatwierdź budżet"):
            self.assertFalse(projekt.is_marketing(t[title]), title)       # reklamy i zwykłe zadania bez zmian

    def test_sprawy_wlasciciela_bez_marketingu(self):
        t = self.tasks()
        self.assertFalse(projekt.for_owner(t["Opublikuj post „Dawno”"]))
        self.assertEqual(projekt.owner_needs(t["Opublikuj post „Z odbiorem”"]), [])
        self.assertEqual(projekt.task_status(t["Przygotuj scenariusz nagrania na %s: Film" % day(2)]), "")
        self.assertFalse(projekt.state_flags(t["Przygotuj scenariusz nagrania na %s: Film" % day(2)], day(-10), False, DAY)[1])
        self.assertTrue(projekt.for_owner(t["Zatwierdź budżet"]))
        self.assertTrue(projekt.for_owner(t["Wgraj S1 do kampanii"]))
        data, _ = server.load_projects()
        c = projekt.owner_counts(data["projects"], data["stages"], data["tasks"], DAY)
        # zostaje: Zatwierdź budżet (po terminie) i Wgraj S1 (po terminie); reklama agenta po terminie liczy się do late
        self.assertEqual((c["youToday"], c["youLate"]), (2, 2))
        self.assertEqual(c["late"], 3)

    def test_skip_due(self):
        t = self.tasks()
        self.assertTrue(projekt.skip_due(t["Opublikuj post „Dawno”"], DAY))
        self.assertFalse(projekt.skip_due(t["Opublikuj post „Wczoraj”"], DAY))           # 1 dzień: jeszcze nie
        self.assertFalse(projekt.skip_due(t["Opublikuj post „Zrobiony dawno”"], DAY))    # zrobione zostaje
        self.assertFalse(projekt.skip_due(t["Wgraj S1 do kampanii"], DAY))                # krok reklamy: nie


class Zakonczenie(Baza):
    def test_post_konczy_sie_x_bez_odbioru(self):
        t = self.settle("Przygotować post na %s: Post jutro" % day(1))
        self.assertEqual((t["state"], t["needs"]), ("done", []))

    def test_agent_dopisal_odbior_panel_go_usuwa(self):
        t = self.settle("Przygotuj scenariusz nagrania na %s: Film" % day(2))
        self.assertEqual((t["state"], t["needs"]), ("done", []))
        t = self.settle("Popraw post na %s: krótszy tekst" % day(1))         # już [x], ale z odbiorem
        self.assertEqual((t["state"], t["needs"]), ("done", []))

    def test_plan_tygodnia_bez_odbioru(self):
        t = self.settle("Zaplanuj publikacje na %s–%s" % (day(0), day(7)))
        self.assertEqual((t["state"], t["needs"]), ("done", []))

    def test_blad_wraca_do_todo(self):
        t = self.settle("Przygotować post na %s: Post jutro" % day(1), "error")
        self.assertEqual(t["state"], "todo")

    def test_inne_zadanie_dalej_z_odbiorem(self):
        t = self.settle("Przygotuj analizę")
        self.assertEqual((t["state"], t["needs"]), ("doing", ["odbiór"]))

    def test_polecenie_agenta(self):
        post = self.manager.task_prompt("claude", "Projekt testowy", "ZADANIA.md", 5,
                                        "Przygotować post na %s: Post jutro" % day(1), "")
        self.assertIn("bez `wymaga: odbiór` (to marketing", post)
        self.assertNotIn("potrzebny przegląd właściciela to `[~]`", post)
        other = self.manager.task_prompt("claude", "Projekt testowy", "ZADANIA.md", 11, "Przygotuj analizę", "")
        self.assertIn("potrzebny przegląd właściciela to `[~]`", other)
        self.assertIn("Nie zakładaj zadań „Obejrzyj film…” ani „Wpisz wynik publikacji…”", other)


class Pominiete(Baza):
    def test_zamyka_stare_publikacje_raz_dziennie(self):
        self.assertEqual(self.manager._skip_publications(DAY), 1)
        t = self.tasks()
        old = t["Opublikuj post „Dawno”"]
        self.assertEqual((old["state"], old["cancelReason"]), ("cancelled", projekt.SKIP_REASON))
        self.assertTrue(projekt.is_skipped(old))
        self.assertEqual(t["Opublikuj post „Wczoraj”"]["state"], "todo")
        self.assertEqual(t["Wgraj S1 do kampanii"]["state"], "todo")
        self.assertIn("| powód: termin minął, nieopublikowane", self.text("kampanie/staly-rytm.md"))
        self.assertEqual(self.manager._skip_publications(DAY), 0)                     # drugi raz tego dnia: nic
        self.assertEqual(self.new_manager()._state["skipDay"], DAY.isoformat())     # stan przeżywa restart

    def test_wstrzymany_projekt_bez_zmian(self):
        self.set_card_state("wstrzymany")
        self.assertEqual(self.manager._skip_publications(DAY), 0)
        self.assertEqual(self.tasks()["Opublikuj post „Dawno”"]["state"], "todo")


class RaportPM(Baza):
    def test_raport_bez_marketingu(self):
        f = pm.facts(DAY, self.runs)
        titles = lambda L: [x["title"] for x in L]
        self.assertEqual(sorted(titles(f["decisions"])), ["Wgraj S1 do kampanii", "Zatwierdź budżet"])
        self.assertEqual(sorted(titles(f["late"])), ["Przygotuj reklamę S1: Wygłuszenie", "Wgraj S1 do kampanii",
                                                     "Zatwierdź budżet"])     # reklamy zostają, publikacje nie
        self.assertNotIn("Opublikuj post „Dziś”", titles(f["today_tasks"]))
        self.assertEqual(titles(f["publications"]), ["Opublikuj post „Dziś”", "Opublikuj post „Z odbiorem”"])
        self.assertFalse(f["reviewWaiting"])
        txt = pm.text(f)
        self.assertNotIn("Dawno", txt)
        self.assertNotIn("Obejrzyj film", txt)


class Dane(Baza):
    def test_api_data_ma_flage_marketing(self):
        data = server.build_data() if hasattr(server, "build_data") else None
        if data is None:
            self.skipTest("brak build_data")
        t = {x["title"]: x for x in data["tasks"]}
        self.assertTrue(t["Opublikuj post „Dziś”"]["marketing"])
        self.assertFalse(t["Zatwierdź budżet"]["marketing"])


class Panel(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "..", "panel.html"), encoding="utf-8") as f:
            self.html = f.read()

    def test_sprawy_i_os_czasu(self):
        self.assertIn("const needsMe=t=>!taskClosed(t)&&!t.marketing&&", self.html)
        self.assertIn("const isLate=t=>!taskClosed(t)&&!t.marketing&&", self.html)
        self.assertIn("if(osSkip(t))return ['grey','pominięte'];", self.html)
        self.assertRegex(self.html, r"const osItems=pids=>D\.tasks\.filter\(t=>\(t\.state!=='cancelled'\|\|osSkip\(t\)\)")
        self.assertNotRegex(re.search(r"function osState\(t\)\{[\s\S]*?\n\}", self.html).group(0),
                            r"day<D\.todayKey\?\['red','po terminie'\]:day===D\.todayKey")


class Dokumenty(unittest.TestCase):
    def test_zasady_opisane(self):
        root = os.path.join(HERE, "..", "..", "standard")
        with open(os.path.join(root, "STANDARD.md"), encoding="utf-8") as f:
            std = f.read()
        with open(os.path.join(root, "PM.md"), encoding="utf-8") as f:
            pmd = f.read()
        self.assertIn("### Marketing bez odbioru", std)
        self.assertIn("powód: termin minął, nieopublikowane", std)
        self.assertIn("Marketing bez odbioru", pmd)
        self.assertIn("propozycje", pmd)
        self.assertEqual(agents.MARKETING_STATE_RULE.count("%s"), 1)


if __name__ == "__main__":
    unittest.main()
