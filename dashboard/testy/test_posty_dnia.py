"""Posty dnia N dni do przodu: pole karty `posty dnia:` i reguła Automatu, która zakłada zadanie na brakujące dni."""
import datetime
import os
import re
import unittest

from wspolne import Baza, projekt
import agents  # noqa: E402  (ścieżki ustawia wspolne)

DZIS = datetime.date(2026, 11, 30)


class Pole(unittest.TestCase):
    def test_wartosci(self):
        for raw, want in (("7 dni, 4 warianty", {"days": 7, "variants": 4}), ("7", {"days": 7, "variants": 4}),
                          ("14 dni po 2 warianty", {"days": 14, "variants": 2}), ("3 dni, 5 wariantów.", {"days": 3, "variants": 5}),
                          ("", {}), ("0", {}), ("40 dni", {}), ("7 dni, 40 wariantów", {}), ("codziennie", {})):
            self.assertEqual(projekt.daily_posts_of(raw), want, raw)
        f = projekt.card_fields({"posty dnia": "codziennie"})
        self.assertEqual(f["dailyPosts"], {})
        self.assertTrue(any(e.startswith("posty dnia:") for e in f["errors"]))
        self.assertEqual(projekt.card_fields({})["errors"], [])

    def test_dni_z_zadania(self):
        def days(title, **detail):
            return sorted(d.isoformat() for d in agents.daily_days({"title": title, "detail": detail}, DZIS))
        self.assertEqual(days("Przygotuj posty dnia na 30.11, 1.12 i 2.12 (po 4 warianty)"),
                         ["2026-11-30", "2026-12-01", "2026-12-02"])
        self.assertEqual(days("Przygotuj posty dnia na 3.12–7.12 (po 4 warianty, 6.12 Mikołajki)"),
                         ["2026-12-0%d" % i for i in range(3, 8)])
        self.assertEqual(len(days("Zaplanuj publikacje 8.12–24.12 i przygotuj posty dnia do 14.12")), 17)
        self.assertEqual(days("Dorób posty dnia", doneWhen="posty/2026-12-28-post-dnia/ … posty/2027-01-02-post-dnia/"),
                         ["2026-12-%d" % i for i in range(28, 32)] + ["2027-01-0%d" % i for i in (1, 2)])
        self.assertEqual(days("Popraw post-dnia z 2.1"), ["2027-01-02"])           # rok najbliższy dziś
        self.assertEqual(days("Przygotuj reklamę na 3.12"), [])                    # nie o postach dnia
        self.assertEqual(days("Posty dnia 1.12–30.3"), [])                         # zbyt długi zakres to nie posty dnia

    def test_slowa(self):
        self.assertEqual([agents.variants_word(n) for n in (1, 2, 4, 5, 12, 22)],
                         ["1 wariant", "2 warianty", "4 warianty", "5 wariantów", "12 wariantów", "22 warianty"])


class Automat(Baza):
    def setUp(self):
        super().setUp()
        self.pid = os.path.basename(self.folder)
        self.m = self.new_manager(PANEL_MACHINE="cloud")
        self.karta("3 dni, 2 warianty")

    def karta(self, value):
        path = os.path.join(self.folder, "KARTA.md")
        with open(path, encoding="utf-8") as f:
            text = re.sub(r"\n- posty dnia:.*", "", f.read())
        if value:
            text = re.sub(r"(\n- stan:[^\n]*)", r"\1\n- posty dnia: %s" % value, text, count=1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def dzien(self, day, variants=2, post=True):
        base = os.path.join(self.folder, "posty", "%s-post-dnia" % day)
        os.makedirs(base, exist_ok=True)
        for i in range(1, variants + 1):
            with open(os.path.join(base, "wariant-%d.png" % i), "wb") as f:
                f.write(b"\x89PNG\r\n\x1a\n")
        if post:
            with open(os.path.join(base, "post.md"), "w", encoding="utf-8") as f:
                f.write("# Post dnia\n\n## Post\nPodpis\n")

    def dopisz(self, row):
        with open(os.path.join(self.folder, "ZADANIA.md"), "a", encoding="utf-8") as f:
            f.write(row + "\n")

    def plan(self, today=DZIS, m=None):
        data, index = (m or self.m).load_projects()
        return (m or self.m)._plan_daily_posts(data, index, today)

    def zadania(self):
        return [t for t in self.m.load_projects()[0]["tasks"] if t["title"].startswith(agents.DAILY_TASK)]

    def test_pole_w_danych_projektu(self):
        [p] = [p for p in self.m.load_projects()[0]["projects"] if p["id"] == self.pid]
        self.assertEqual(p["dailyPosts"], {"days": 3, "variants": 2})

    def test_brakujace_dni_dostaja_jedno_zadanie(self):
        self.dzien("2026-12-01")                     # komplet
        self.dzien("2026-12-02", variants=1)         # brak wariantu 2
        self.dzien("2026-11-30", variants=0, post=False)   # dziś się nie liczy
        self.assertTrue(self.plan())
        [t] = self.zadania()
        self.assertEqual(t["title"], agents.DAILY_TASK + "2.12, 3.12 (po 2 warianty)")
        self.assertEqual((t["executor"], t["machine"], t["date"], t["state"]), ("agent", "cloud", "2026-11-30", "todo"))
        d = t["detail"]
        self.assertIn("posty/2026-12-02-post-dnia/, posty/2026-12-03-post-dnia/", d["doneWhen"])
        self.assertIn("wariant-1…2.png", d["doneWhen"])
        self.assertIn("nic nie opublikowano", d["doneWhen"])
        self.assertEqual([r["path"] for r in d["refs"]][:2], ["KARTA.md", "DECYZJE.md"])
        # raz dziennie, a następnego dnia otwarte zadanie obejmuje swoje dni: brak duplikatu
        self.assertFalse(self.plan())
        m2 = self.new_manager(PANEL_MACHINE="cloud")          # stan z dysku (restart panelu)
        self.assertFalse(self.plan(m=m2))
        self.assertTrue(self.plan(DZIS + datetime.timedelta(days=1)))
        self.assertEqual(len(self.zadania()), 2)               # 1.12: nowy dzień okna (4.12) dostaje osobne zadanie
        self.assertEqual(self.zadania()[1]["title"], agents.DAILY_TASK + "4.12 (po 2 warianty)")

    def test_obieg_automatu(self):
        self.m.set_automat(True)
        started = []
        self.m.run_task = lambda tid, title, auto=False: (started.append(title), (409, "", {}))[1]
        self.m.tick(datetime.datetime(2026, 11, 30, 5, 0))   # przed raportem PM
        title = agents.DAILY_TASK + "1.12, 2.12, 3.12 (po 2 warianty)"
        self.assertEqual([t["title"] for t in self.zadania()], [title])
        self.assertIn(title, started)                         # Automat od razu bierze zadanie do pracy

    def test_komplet_bez_zadania(self):
        for day in ("2026-12-01", "2026-12-02", "2026-12-03"):
            self.dzien(day)
        self.assertFalse(self.plan())
        self.assertEqual(self.zadania(), [])

    def test_otwarte_zadanie_obejmuje_dni(self):
        self.dopisz("- [ ] Przygotuj posty dnia na 1.12–3.12 (po 2 warianty) | kto: agent | kiedy: 2026-11-30")
        self.assertFalse(self.plan())
        self.assertEqual(len(self.zadania()), 1)

    def test_zadanie_wlasciciela_i_zamkniete_nie_obejmuja(self):
        self.dopisz("- [ ] Przygotuj posty dnia na 1.12 | kto: ty")
        self.dopisz("- [x] Przygotuj posty dnia na 2.12 | kto: agent")
        self.dopisz("- [~] Przygotuj posty dnia na 3.12 | kto: agent | wymaga: odbiór")
        self.assertTrue(self.plan())
        self.assertEqual(self.zadania()[-1]["title"], agents.DAILY_TASK + "1.12, 2.12, 3.12 (po 2 warianty)")

    def test_do_odbioru_z_poprawka_obejmuje(self):
        self.dopisz("- [~] Przygotuj posty dnia na 1.12, 2.12 i 3.12 | kto: agent | wymaga: odbiór\n"
                    "  poprawka: zrób grafiki od nowa")
        self.assertFalse(self.plan())

    def test_bez_pola_wstrzymany_i_mac(self):
        mac = self.new_manager(PANEL_MACHINE="mac")
        self.assertFalse(self.plan(m=mac))                   # tylko węzeł domyślny (serwer)
        self.karta("")
        self.assertFalse(self.plan())
        self.karta("3 dni")
        path = os.path.join(self.folder, "KARTA.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(re.sub(r"\n- stan:[^\n]*", "\n- stan: wstrzymany", text, count=1))
        self.assertFalse(self.plan())
        self.assertEqual(self.zadania(), [])

    def test_ten_sam_tytul_zamkniety(self):
        self.dopisz("- [x] Przygotuj posty dnia na 1.12, 2.12, 3.12 (po 2 warianty) | kto: agent")
        self.assertTrue(self.plan())
        self.assertEqual(self.zadania()[-1]["title"], agents.DAILY_TASK + "1.12, 2.12, 3.12 (po 2 warianty), ponownie 30.11")
        self.assertEqual(self.zadania()[-1]["state"], "todo")


if __name__ == "__main__":
    unittest.main()
