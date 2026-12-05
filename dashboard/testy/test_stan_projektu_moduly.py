"""Projekty wstrzymane i wyłączone w modułach (kontrakt stan-projektow-KONTRAKT.md, gałąź stan-moduly): Automat, PM
„Uruchom:”, ręczny start (409), kolejka, rozmowy, asystent, plan dnia, marketing (posty, filmy, grafiki, studio,
publikacja automatyczna, zadania z wyników), terminy.ics.

Stan `off` (wyłączony) do scalenia gałęzi stan-rdzen nie jest w projekt.QUIET_STATES: przypadki z `off` podstawiają
QUIET_STATES z kontraktu (paused, off, backlog) na czas testu."""
import datetime
import os
import re
import shutil
import tempfile
import threading
import unittest
from unittest import mock

from wspolne import TODAY, Baza, agents, projekt, server  # noqa: I100  (wspolne ustawia sys.path)
import film  # noqa: E402
import stan_projektu  # noqa: E402
import test_publikacja  # noqa: E402  (atrapa API i kampania publikacji)
from test_serwer import Serwer  # noqa: E402

QUIET = ("paused", "off", "backlog")       # projekt.QUIET_STATES po scaleniu gałęzi stan-rdzen
RESUME = "2027-01-15"


def at(hour):
    return datetime.datetime.combine(datetime.date.today(), datetime.time(hour, 0))


class Pomocnik(unittest.TestCase):
    def test_komunikaty_i_czesci(self):
        ps = [{"id": "a", "state": "paused", "resumeOn": RESUME}, {"id": "b", "state": "paused", "resumeOn": None},
              {"id": "c", "state": "off"}, {"id": "d", "state": "backlog"}, {"id": "e", "state": "active"},
              {"id": "a-czesc", "state": "active", "partOf": "a"}, {"id": "f", "state": "done"}]
        self.assertEqual(stan_projektu.quiet_ids(ps, QUIET), {"a", "b", "c", "d", "a-czesc"})
        self.assertEqual(stan_projektu.quiet_ids(ps, ("paused", "backlog")), {"a", "b", "d", "a-czesc"})
        why = lambda pid: stan_projektu.project_reason(ps, pid, QUIET)  # noqa: E731
        self.assertEqual(why("a"), "Projekt wstrzymany do 15.01")
        self.assertEqual(why("b"), "Projekt wstrzymany")
        self.assertEqual(why("c"), "Projekt wyłączony")
        self.assertEqual(why("a-czesc"), "Projekt wstrzymany do 15.01")          # część dzieli stan projektu
        self.assertEqual((why("d"), why("e"), why("f"), why("nie-ma")), ("", "", "", ""))   # backlog: ręcznie jak dotąd


class Stan(Baza):
    """Projekt testowy z podstawionym stanem (state, resumeOn) w danych zarządcy i serwera."""

    def setUp(self):
        super().setUp()
        self.pid = os.path.basename(self.folder)
        self.state, self.resume = "active", None
        self._load = server.load_projects

        def load(resolve=True):
            data, index = self._load(resolve)
            for p in data["projects"]:
                if p["id"] == self.pid:
                    p["state"], p["resumeOn"] = self.state, self.resume
            return data, index
        server.load_projects = load
        self.manager = self.new_manager()           # zarządca czyta dane przez podstawioną funkcję
        server._agents = self.manager
        open(os.path.join(self.notes, TODAY + ".md"), "w").close()        # raport PM z dziś już jest

    def tearDown(self):
        server.load_projects = self._load
        super().tearDown()

    def stop(self, state="paused", resume=RESUME):
        self.state, self.resume = state, resume

    def assertNoRuns(self):
        self.assertEqual([r for r in self.manager.snapshot()["runs"] if r["kind"] == "task"], [])


class Agenci(Stan):
    def test_reczny_start_409(self):
        self.stop()
        t = self.task("Auto dziś")
        self.assertEqual(self.manager.run_task(t["id"], t["title"]), (409, "Projekt wstrzymany do 15.01", {}))
        self.stop(resume=None)
        self.assertEqual(self.manager.run_task(t["id"], t["title"])[:2], (409, "Projekt wstrzymany"))
        self.stop("off", None)
        with mock.patch.object(projekt, "QUIET_STATES", QUIET):
            self.assertEqual(self.manager.run_task(t["id"], t["title"])[:2], (409, "Projekt wyłączony"))
        self.assertTrue(self.row("Auto dziś").startswith("- [ ] "))          # wiersz bez zmian
        self.assertNoRuns()
        self.assertEqual(self.calls(), [])
        self.stop("backlog", None)                                          # backlog: ręczny start jak dotąd
        self.set_mode("zostaw")
        code, err, extra = self.manager.run_task(t["id"], t["title"])
        self.assertEqual(code, 200, err)
        self.wait(extra["id"])

    def test_dokonczenie_po_restarcie_przechodzi(self):
        self.stop()
        self.set_mode("zostaw")
        t = self.task("Auto dziś")
        code, err, extra = self.manager.run_task(t["id"], t["title"], resume=True)
        self.assertEqual(code, 200, err)
        self.assertEqual(self.wait(extra["id"])["state"], "done")

    def test_automat_pomija(self):
        self.manager.set_automat(True)
        for state in ("paused", "backlog"):
            self.stop(state)
            self.assertEqual(self.manager.tick(at(10)), [])
            self.assertEqual(self.manager.tick(at(23)), [])                 # harmonogram nocny (pora: noc)
            self.assertEqual(self.manager.next_tasks(*self.manager.load_projects()), [])
        self.stop("off", None)
        with mock.patch.object(projekt, "QUIET_STATES", QUIET):
            self.assertEqual(self.manager.tick(at(10)), [])
        self.assertNoRuns()
        self.stop("active", None)                                           # po wznowieniu bierze jak dotąd
        started = self.manager.tick(at(10))
        self.assertEqual([self.manager.get(r)["title"] for r in started], ["Auto dziś"])
        self.wait(started[0])

    def test_pm_uruchom(self):
        self.stop()
        data, _ = self.manager.load_projects()
        self.assertEqual(self.manager._pm_tasks(data), ([], {}))
        allowed = {(self.pid, "Auto dziś")}                                 # nawet gdy lista z chwili startu raportu
        out = self.manager._pm_launches("Raport\nUruchom: %s | Auto dziś" % self.pid, allowed)
        self.assertIn("Nie uruchomiono „Auto dziś”", out)
        self.assertNoRuns()
        self.stop("active", None)
        ready, _ = self.manager._pm_tasks(self.manager.load_projects()[0])
        self.assertIn("Auto dziś", [t["title"] for t in ready])

    def test_plan_dnia_i_przyjecie(self):
        self.stop()
        self.assertEqual(self.manager.plan_candidates(), [])
        rec = self.manager._new("plan", "claude", "Plan dnia")
        t = self.task("Auto dziś")
        rec["plan"] = {"agents": [{"id": t["id"], "title": t["title"]}]}
        self.manager._runs[rec["id"]] = rec
        code, err, extra = self.manager.accept_plan(rec["id"], [t["id"]])
        self.assertEqual((code, err), (409, "Projekt wstrzymany do 15.01"))
        self.assertNoRuns()

    def test_rozmowy_nie_uruchamiaja(self):
        self.stop()
        text, msgs = self.manager.chat_launches("Dobrze.\nUruchom: %s | Auto dziś" % self.pid)
        self.assertEqual(msgs[0]["text"], "Nie uruchomiono „Auto dziś”: projekt wstrzymany do 15.01.")
        text, msgs = self.manager.chat_launches("Dobrze.\nPolecenie: %s | Zadanie A | Krótszy tytuł" % self.pid,
                                                pid=self.pid)
        self.assertEqual(msgs[0]["text"], "Nie uruchomiono „Zadanie A”: projekt wstrzymany do 15.01.")
        self.assertNotIn("poprawka", self.task("Zadanie A").get("detail") or {})     # polecenie niezapisane
        t = self.task("Zadanie A")
        code, _, extra = self.manager.review_fix(t["id"], t["title"], "Krótszy tytuł", [])   # „Do poprawy” w odbiorze
        self.assertEqual((code, extra["status"]["text"]),
                         (200, "Nie uruchomiono „Zadanie A”: projekt wstrzymany do 15.01."))
        self.assertNoRuns()

    def test_trwajace_dokancza_kolejka_nie_rusza(self):
        """Pierwsze zadanie pracuje, drugie tego projektu czeka w kolejce; projekt wstrzymany w trakcie: pierwsze
        kończy się normalnie, drugie nie rusza (stopped z komunikatem), wiersz wraca do [ ]."""
        self.set_mode("wolno")
        first = self.run_task("Zadanie A")
        self.assertEqual(first[0], 200, first[1])
        second = self.run_task("Auto dziś")
        self.assertEqual(second[0], 200, second[1])
        self.wait_for(lambda: self.manager.get(first[2]["id"])["state"] == "running")
        self.assertEqual(self.manager.get(second[2]["id"])["state"], "queued")
        self.stop()
        self.set_mode("zostaw")
        self.assertEqual(self.manager.get(first[2]["id"])["state"], "running")        # nie zabite
        self.manager.stop(first[2]["id"])                                   # właściciel kończy pierwsze
        rec = self.wait(second[2]["id"])
        self.assertEqual((rec["state"], rec["error"]),
                         ("stopped", "Projekt wstrzymany do 15.01: zadanie nie ruszyło z kolejki."))
        self.assertTrue(self.row("Auto dziś").startswith("- [ ] "))

    def test_trwajace_konczy_sie(self):
        """Uruchomienie trwające w chwili wstrzymania kończy się normalnie (stan done, wiersz [x])."""
        self.set_mode("czekaj")
        czeka, dalej = os.path.join(self.tmp, "czeka"), os.path.join(self.tmp, "dalej")
        m = self.new_manager(ATRAPA_CZEKA_PLIK=czeka, ATRAPA_DALEJ_PLIK=dalej)
        code, err, extra = self.run_task("Zadanie A", m)
        self.assertEqual(code, 200, err)
        self.wait_for(lambda: os.path.exists(czeka), timeout=20)
        self.stop()
        open(dalej, "w").close()
        self.assertEqual(self.wait(extra["id"], timeout=60, manager=m)["state"], "done")
        self.assertTrue(self.row("Zadanie A").startswith("- [x] "))

    def test_runblock_w_danych(self):
        self.stop()
        data, _ = self.manager.load_projects()
        self.manager.annotate(data["tasks"], data["projectsSource"], None, data["projects"])
        by = {t["title"]: t["runBlock"] for t in data["tasks"]}
        self.assertEqual(by["Auto dziś"], "Projekt wstrzymany do 15.01")
        self.assertEqual(by["Zadanie D"], "Zadanie po Twojej stronie")         # ważniejszy powód zostaje
        self.assertEqual(by["Zadanie F"], "Zrobione")
        out = server.build_data()
        self.assertEqual(next(t for t in out["tasks"] if t["title"] == "Auto dziś")["runBlock"],
                         "Projekt wstrzymany do 15.01")


class Asystent(Stan):
    def test_kontekst_bez_zadan_ale_z_odpowiedzia(self):
        self.stop()
        data, index = self.manager.load_projects()
        facts = self.manager.assistant_facts(data, datetime.date.today())
        self.assertNotIn("Zadanie D", facts)                               # sprawy właściciela pominięte
        self.assertNotIn("Auto dziś", facts)
        self.assertIn("Projekty zatrzymane", facts)
        self.assertIn("(id %s): Projekt wstrzymany do 15.01" % self.pid, facts)
        prompt = self.manager.assistant_prompt(data, index, "Co z projektem testowym?", "#asystent")
        self.assertIn("(Projekt wstrzymany do 15.01: bez „Uruchom:” i „Polecenie:”)", prompt)
        self.assertIn("%s/ZADANIA.md" % self.folder, prompt)                 # pliki projektu dalej znane (pytania)
        p = next(x for x in data["projects"] if x["id"] == self.pid)
        chat = self.manager.project_chat_prompt(p, self.folder, self.folder, "Co dalej?")
        self.assertIn("Projekt wstrzymany do 15.01. Nie zakładasz i nie uruchamiasz zadań agentów", chat)
        self.stop("off", None)
        with mock.patch.object(projekt, "QUIET_STATES", QUIET):
            facts = self.manager.assistant_facts(self.manager.load_projects()[0], datetime.date.today())
        self.assertIn("Projekt wyłączony", facts)
        self.assertNotIn("Zadanie D", facts)
        self.stop("active", None)
        facts = self.manager.assistant_facts(self.manager.load_projects()[0], datetime.date.today())
        self.assertIn("Zadanie D", facts)
        self.assertNotIn("Projekty zatrzymane", facts)


class Marketing(Stan):
    def test_posty_rytmu_nie_powstaja(self):
        m = self.new_manager(PANEL_RYTM="%s=2" % self.pid, PANEL_MACHINE="cloud")
        os.makedirs(os.path.join(self.folder, "kampanie"), exist_ok=True)
        with open(os.path.join(self.folder, "kampanie", "staly-rytm.md"), "w", encoding="utf-8") as f:
            f.write("# Kampania: Stały rytm\n\n- stan: w toku\n- kanały: facebook\n\n## Harmonogram\n\n"
                    "- [ ] Post A | kanał: facebook | kiedy: 2026-11-18\n")
        day = datetime.date(2026, 11, 18)
        self.stop()
        data, index = m.load_projects()
        for plan in (m._plan_posts, m._plan_rhythm, m._plan_week, m._plan_scripts, m._plan_daily_posts):
            self.assertFalse(plan(data, index, day), plan.__name__)
        posts = [t for t in m.load_projects()[0]["tasks"] if t["title"].startswith(agents.POST_TASK)]
        self.assertEqual(posts, [])
        self.stop("active", None)
        self.assertTrue(m._plan_posts(*m.load_projects(), day))             # po wznowieniu jak dotąd

    def test_dzis_do_publikacji(self):
        data = {"projects": [{"id": "a", "name": "A", "state": "paused"},
                             {"id": "a-cz", "name": "A cz", "state": "active", "partOf": "a"},
                             {"id": "b", "name": "B", "state": "active"}],
                "tasks": [{"id": x + "|k|1", "project": x, "kind": "publikacja", "title": "Post " + x, "date": TODAY,
                           "state": "todo"} for x in ("a", "a-cz", "b")]}
        self.assertEqual([x["project"] for x in agents.today_publications(data, datetime.date.today())], ["b"])
        data["projects"][2]["state"] = "off"
        with mock.patch.object(projekt, "QUIET_STATES", QUIET):
            self.assertEqual(agents.today_publications(data, datetime.date.today()), [])

    def test_przyciski_marketingu_409(self):
        self.stop()
        self.assertEqual(server.record_film({"project": self.pid, "date": TODAY}),
                         (409, "Projekt wstrzymany do 15.01", {}))
        self.assertEqual(server.studio_request({"project": self.pid, "rodzaj": "marka", "uwaga": "Logo większe"}),
                         (409, "Projekt wstrzymany do 15.01"))
        self.assertEqual(server.project_stopped(self.pid), "Projekt wstrzymany do 15.01")
        self.assertFalse(any(t["title"].startswith(agents.STUDIO_TASK) for t in self.manager.load_projects()[0]["tasks"]))
        post = os.path.join(self.folder, "posty", TODAY + "-start")
        os.makedirs(post)
        self.assertEqual(self.manager.run_graphic(self.pid, TODAY, post, "Jaśniejsze tło zdjęcia", "nowa"),
                         (409, "Projekt wstrzymany do 15.01", {}))
        self.assertNoRuns()

    def test_kolejka_nagran_pomija(self):
        post = os.path.join(self.folder, "posty", TODAY + "-film")
        os.makedirs(post)
        with open(os.path.join(post, film.SCENARIO), "w", encoding="utf-8") as f:
            f.write("{}")
        _, index = server.load_projects(resolve=False)
        with mock.patch.object(server, "film_pending", lambda pf, **kw: 1.0):
            self.assertEqual(len(server.film_queue(index)), 1)
            self.stop()
            data, index = server.load_projects(resolve=False)
            self.assertEqual(server.film_queue(index, skip=server.quiet_projects(data)), [])
        self.assertEqual(server.film_blocked(post), "Projekt wstrzymany do 15.01")
        rec = film.Recorder()
        rec.blocked = server.film_blocked
        film.write_state(post, state="queued", scenario=1.0)
        rec.waiting.append((post, "Film"))
        with mock.patch.object(rec, "start", side_effect=AssertionError("nagranie ruszyło")):
            rec._next()
        st = film.read_state(post)
        self.assertEqual(st["state"], "error")
        self.assertIn("Projekt wstrzymany", st["error"])
        self.assertNotIn("scenario", st)                 # tę wersję nagra Automat nagrań po wznowieniu

    def test_terminy_ics_bez_przypomnien(self):
        self.assertIn("Termin: Pierwszy", server.build_ics())
        self.stop()
        self.assertNotIn("Termin: Pierwszy", server.build_ics())


class PublikacjaAutomatyczna(test_publikacja.Publikacja):
    """Zaplanowana publikacja projektu wstrzymanego nie wychodzi; po wznowieniu wychodzi przy następnym obiegu."""

    state = "active"

    def load(self, resolve=True):
        data, index = super().load(resolve)
        for p in data["projects"]:
            if p["id"] == "opis":
                p["state"], p["resumeOn"] = self.state, RESUME
        return data, index

    def test_zaplanowana_czeka_na_wznowienie(self):
        self.connect()
        t = self.task()
        code, err = self.pub.plan({"id": t["id"], "title": t["title"], "channels": ["facebook"],
                                   "at": "2026-11-21 09:00"})
        self.assertEqual(code, 200, err)
        self.state = "paused"
        self.pub.tick()
        self.assertEqual(self.task()["state"], "todo")
        self.assertFalse(any(c[1].endswith("/photos") for c in self.api.calls))
        self.assertEqual(self.task()["detail"]["scheduled"], "2026-11-21 09:00; facebook")     # plan zostaje
        self.assertEqual(self.pub.plan({"id": t["id"], "title": t["title"], "channels": ["facebook"], "now": True}),
                         (409, "Projekt wstrzymany do 15.01"))
        self.state = "off"
        with mock.patch.object(projekt, "QUIET_STATES", QUIET):
            self.pub.tick()
            self.assertEqual(self.pub.plan({"id": t["id"], "title": t["title"], "channels": ["facebook"],
                                            "now": True})[1], "Projekt wyłączony do 15.01")
        self.assertEqual(self.task()["state"], "todo")
        self.state = "active"
        self.pub.tick()
        self.assertEqual(self.task()["state"], "done")


class ZadaniaZWynikow(unittest.TestCase):
    """wyniki.owner_task (alerty Meta, Google, przypomnienie LinkedIn): bez zadań w zatrzymanym projekcie."""

    def setUp(self):
        import wyniki
        self.tmp = tempfile.mkdtemp()
        self.folder = os.path.join(self.tmp, "projekt")
        os.makedirs(self.folder)
        with open(os.path.join(self.folder, "ZADANIA.md"), "w", encoding="utf-8") as f:
            f.write("# Zadania: P\n\n## Etap: Jeden\n\n- [ ] A\n\n## Do rozplanowania\n")
        self.state = "paused"
        self.w = wyniki.Wyniki(self.load, threading.Lock(), projekt, None, klienci_dir=os.path.join(self.tmp, "k"),
                               ads_dir=os.path.join(self.tmp, "r"), now=lambda: datetime.datetime(2026, 11, 25, 12))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def load(self, resolve=True):
        d = projekt.read_project(self.folder, "p")
        d["project"]["state"] = self.state
        return {"tasks": d["tasks"], "projects": [d["project"]], "campaigns": d["campaigns"]}, {"p": self.folder}

    def titles(self):
        return [t["title"] for t in self.load()[0]["tasks"]]

    def test_bez_zadania_w_wstrzymanym(self):
        self.assertFalse(self.w.owner_task("p", self.folder, self.load()[0], "Sprawdź reklamę X", "cel"))
        self.assertNotIn("Sprawdź reklamę X", self.titles())
        self.state = "active"
        self.assertTrue(self.w.owner_task("p", self.folder, self.load()[0], "Sprawdź reklamę X", "cel"))
        self.assertIn("Sprawdź reklamę X", self.titles())


class RecznyStartPrzezSerwer(Serwer):
    def test_api_agent_run_409(self):
        path = os.path.join(self.folder, "KARTA.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(re.sub(r"(?m)^- stan: .*$", "- stan: wstrzymany", text))
        t = self.task("Auto dziś")
        code, body = self.post("/api/agent/run", {"id": t["id"], "title": t["title"]})[:2]
        self.assertEqual(code, 409)
        self.assertIn("Projekt wstrzymany", str(body))
        self.assertTrue(self.row("Auto dziś").startswith("- [ ] "))


if __name__ == "__main__":
    unittest.main()
