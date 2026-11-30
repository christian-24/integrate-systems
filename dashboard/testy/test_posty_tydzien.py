"""Posty na tydzień: horyzont 7 dni dla „Przygotować post na …”, zadanie „Zaplanuj publikacje na <od>–<do>” według
pola „rytm:” kampanii, typ posta (mem, przeróbka) z grafiką, sekcja „Dziś do publikacji” (publishToday w /api/data)
i poranne powiadomienie raz na dzień (zlecenie właściciela 30.11)."""
import datetime
import os
import unittest
from unittest import mock

from wspolne import Baza, agents, projekt, server

TODAY = datetime.date.today()


def day(n):
    return (TODAY + datetime.timedelta(days=n)).isoformat()


HEAD = """# Kampania: Stały rytm

- stan: w toku
- cel: konta
- kanały: facebook, linkedin
- start: %(start)s
- koniec: %(end)s
%(rytm)s
## Grupa docelowa
Małe firmy.

## Przekaz
Prosto.

## Harmonogram
"""


def campaign(rows, rytm="- rytm: memy 2, przeróbki 1, produkt 2\n", end=None):
    return HEAD % {"start": day(-10), "end": end or day(60), "rytm": rytm} + rows


class PolaRytmu(unittest.TestCase):
    def test_parsowanie(self):
        self.assertEqual(projekt.parse_rhythm("memy 2, przeróbki 1, produkt 2"),
                         {"memy": 2, "przeróbki": 1, "produkt": 2})
        self.assertEqual(projekt.parse_rhythm("memy: 3; przerobki: 0; produkt 4"),
                         {"memy": 3, "przeróbki": 0, "produkt": 4})
        self.assertEqual(projekt.parse_rhythm("1 mem, 2 posty"), {"memy": 1, "przeróbki": 0, "produkt": 2})
        self.assertEqual(projekt.parse_rhythm(""), projekt.RHYTHM_DEFAULT)
        self.assertEqual(projekt.parse_rhythm("codziennie coś"), projekt.RHYTHM_DEFAULT)
        camp, _ = projekt.parse_campaign(campaign("", rytm="- rytm: memy 1, produkt 1\n"), "p", "kampanie/staly-rytm.md")
        self.assertEqual(camp["rhythm"], {"memy": 1, "przeróbki": 0, "produkt": 1})
        camp, _ = projekt.parse_campaign(campaign("", rytm=""), "p", "kampanie/staly-rytm.md")
        self.assertEqual(camp["rhythm"], {"memy": 2, "przeróbki": 1, "produkt": 2})

    def test_typ_posta(self):
        self.assertEqual(agents.post_kind("Opublikuj mem „Excel o 23:00”"), "mem")
        self.assertEqual(agents.post_kind("Opublikuj przeróbkę „Opis przed i po”"), "przeróbka")
        self.assertEqual(agents.post_kind("Opublikuj film „Pokaz”"), "film")
        self.assertEqual(agents.post_kind("Opublikuj post „Funkcja”", "reels, facebook"), "film")
        self.assertEqual(agents.post_kind("Opublikuj post „Membrana w drzwiach”"), "post")


class Tydzien(Baza):
    def setUp(self):
        super().setUp()
        self.rytm = os.path.join(self.folder, "kampanie", "staly-rytm.md")
        os.makedirs(os.path.dirname(self.rytm), exist_ok=True)
        for rel in ("STYL.md", "DECYZJE.md"):
            with open(os.path.join(self.folder, rel), "w", encoding="utf-8") as f:
                f.write("# %s\n" % rel)
        self.m = self.new_manager(PANEL_MACHINE="chmura")

    def write(self, text):
        with open(self.rytm, "w", encoding="utf-8") as f:
            f.write(text)

    def titles(self, prefix):
        return [t for t in self.m.load_projects()[0]["tasks"] if t["title"].startswith(prefix)]

    def test_horyzont_7_dni(self):
        self.assertEqual(agents.RYTM_AHEAD, 7)
        self.write(campaign("- [ ] Opublikuj mem „Za tydzień” | kto: ty | kanał: facebook | kiedy: %s\n"
                            "- [ ] Opublikuj post „Za osiem dni” | kto: ty | kanał: facebook | kiedy: %s\n"
                            % (day(7), day(8))))
        data, index = self.m.load_projects()
        self.assertTrue(self.m._plan_rhythm(data, index, TODAY))
        [t] = self.titles(agents.POST_TASK)
        self.assertEqual(t["title"], "Przygotować post na %s: Opublikuj mem „Za tydzień”" % day(7))
        self.assertIn("grafika.png", t["detail"]["doneWhen"])                 # mem: grafika, nie sam post.md
        self.assertIn("bez prawdziwych osób", t["detail"]["doneWhen"])

    def test_plan_tygodnia_raz(self):
        self.write(campaign("- [ ] Opublikuj post „Jeden” | kto: ty | kanał: facebook | kiedy: %s\n" % day(2)))
        data, index = self.m.load_projects()
        self.assertTrue(self.m._plan_week(data, index, TODAY))
        [t] = self.titles(agents.WEEK_TASK)
        self.assertEqual(t["title"], "Zaplanuj publikacje na %s–%s" % (day(0), day(7)))
        self.assertEqual(t["executor"], "claude")
        d = t["detail"]
        for word in ("memy 2, przeróbki 1, produkt 2", "w zakresie jest już 1", "Bez wymyślonych cen",
                     "Opublikuj mem", "Opublikuj przeróbkę", "KARTA.md"):
            self.assertIn(word, d["goal"])
        self.assertIn("kanał: facebook, linkedin", d["doneWhen"])
        self.assertEqual([r["path"] for r in d["refs"]][:4], ["kampanie/staly-rytm.md", "KARTA.md", "STYL.md", "DECYZJE.md"])
        data, index = self.m.load_projects()
        self.assertFalse(self.m._plan_week(data, index, TODAY))              # otwarte zadanie: drugiego nie ma
        with open(os.path.join(self.folder, "ZADANIA.md"), encoding="utf-8") as f:
            projekt_rows = f.read()
        with open(os.path.join(self.folder, "ZADANIA.md"), "w", encoding="utf-8") as f:
            f.write(projekt_rows.replace("- [ ] Zaplanuj publikacje", "- [x] Zaplanuj publikacje"))
        data, index = self.m.load_projects()
        self.assertFalse(self.m._plan_week(data, index, TODAY))              # ten sam zakres: raz
        m2 = self.new_manager(PANEL_MACHINE="chmura")                         # stan po restarcie z stan.json
        self.assertEqual(m2._state["weekPlans"], {os.path.basename(self.folder): {"od": day(0), "do": day(7)}})
        data, index = m2.load_projects()
        self.assertFalse(m2._plan_week(data, index, TODAY + datetime.timedelta(days=2)))   # plan jeszcze wystarcza
        self.assertTrue(m2._plan_week(data, index, TODAY + datetime.timedelta(days=4)))    # kolejny zakres

    def test_pelny_tydzien_bez_planu(self):
        rows = "".join("- [ ] Opublikuj %s „P%d” | kto: ty | kanał: facebook | kiedy: %s\n" % (k, i, day(i))
                       for i, k in enumerate(("mem", "post", "przeróbkę", "mem", "post")))
        self.write(campaign(rows))
        data, index = self.m.load_projects()
        self.assertFalse(self.m._plan_week(data, index, TODAY))
        self.assertEqual(self.titles(agents.WEEK_TASK), [])
        self.write(campaign(rows, rytm="- rytm: memy 2, przeróbki 2, produkt 2\n"))     # 6 w rytmie: brakuje
        data, index = self.m.load_projects()
        self.assertTrue(self.m._plan_week(data, index, TODAY))

    def test_bez_planu_poza_kampania_w_toku(self):
        self.write(campaign("").replace("- stan: w toku", "- stan: wstrzymana"))
        data, index = self.m.load_projects()
        self.assertFalse(self.m._plan_week(data, index, TODAY))
        self.write(campaign("", end=day(-1)))
        data, index = self.m.load_projects()
        self.assertFalse(self.m._plan_week(data, index, TODAY))

    # ---------- Dziś do publikacji ----------
    def rows_today(self):
        post = os.path.join(self.folder, "posty", "%s-gotowy" % day(0))
        os.makedirs(post)
        with open(os.path.join(post, "post.md"), "w", encoding="utf-8") as f:
            f.write("# Gotowy\n\n## Facebook\nTekst posta.\n")
        self.write(campaign(
            "- [ ] Opublikuj post „Gotowy” | kto: ty | kanał: facebook, linkedin | kiedy: %s\n"
            "  materiał: posty/%s-gotowy/post.md\n"
            "- [ ] Opublikuj mem „Bez grafiki” | kto: ty | kanał: facebook | kiedy: %s\n"
            "- [ ] Opublikuj post „Wczoraj” | kto: ty | kanał: linkedin | kiedy: %s\n"
            "- [ ] Opublikuj post „Jutro” | kto: ty | kanał: linkedin | kiedy: %s\n"
            % (day(0), day(0), day(0), day(-1), day(1))))

    def test_dzis_do_publikacji_w_api(self):
        self.rows_today()
        out = server.build_data()
        got = {x["title"]: x for x in out["publishToday"]}
        self.assertEqual(sorted(got), ["Opublikuj mem „Bez grafiki”", "Opublikuj post „Gotowy”", "Opublikuj post „Wczoraj”"])
        self.assertEqual(got["Opublikuj post „Gotowy”"]["state"], "gotowy")
        self.assertEqual(got["Opublikuj post „Gotowy”"]["channels"], ["facebook", "linkedin"])
        self.assertEqual((got["Opublikuj mem „Bez grafiki”"]["state"], got["Opublikuj mem „Bez grafiki”"]["type"]),
                         ("do przygotowania", "mem"))
        self.assertEqual(got["Opublikuj post „Wczoraj”"]["state"], "po terminie")
        ids = {t["id"] for t in out["tasks"]}
        self.assertTrue(all(x["id"] in ids for x in out["publishToday"]))     # klik: podgląd po id publikacji
        self.write(campaign(""))
        self.assertEqual(server.build_data()["publishToday"], [])

    def test_panel_sekcja(self):
        with open(os.path.join(os.path.dirname(server.__file__), "panel.html"), encoding="utf-8") as f:
            html = f.read()
        self.assertIn("Dziś do publikacji", html)
        self.assertIn("Dziś nic do publikacji", html)
        self.assertIn('data-osopen="\'+esc(x.id)', html)                       # ten sam podgląd co oś czasu
        self.assertIn("ptHtml()+'<div class=\"ap-cv\">", html)                 # Karty: na górze
        self.assertIn('<div class="as-pub"></div>', html)                      # Sceny: na górze ekranu startowego

    def test_powiadomienie_raz_na_dzien(self):
        self.rows_today()
        m = self.new_manager(PANEL_MACHINE="chmura", PANEL_NTFY_URL="http://127.0.0.1:9/test")
        at = lambda h, d=0: datetime.datetime.combine(TODAY + datetime.timedelta(days=d), datetime.time(h, 5))  # noqa: E731
        with mock.patch.object(m, "_send_ntfy") as send:
            self.assertFalse(m._morning_notice(at(6)))                        # przed 7:00 nic
            self.assertTrue(m._morning_notice(at(7)))
            self.assertFalse(m._morning_notice(at(8)))                        # raz na dzień
            self.assertEqual(send.call_count, 1)
            body, link = send.call_args[0]
            self.assertEqual(link, "#asystent")
            self.assertIn("Dziś do publikacji: 2", body)
            self.assertIn("Opublikuj post „Gotowy”", body)
            self.assertNotIn("Wczoraj", body)
        m2 = self.new_manager(PANEL_MACHINE="chmura", PANEL_NTFY_URL="http://127.0.0.1:9/test")
        self.assertEqual(m2._state["morningNotice"], TODAY.isoformat())       # stan w stan.json
        with mock.patch.object(m2, "_send_ntfy") as send:
            self.assertFalse(m2._morning_notice(at(7)))
            self.assertFalse(m2._morning_notice(at(7, 2)))                    # pojutrze nic: bez powiadomienia
            self.assertEqual(send.call_count, 0)


if __name__ == "__main__":
    unittest.main()
