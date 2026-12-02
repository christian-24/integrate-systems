"""Grafiki postów według trzech propozycji (właściciel 1.12.2026): zdjęcie z Drive, zdjęcie zmienione, rysunek.
Opis zadań grafiki ma rodzaje w kolejności; zadania „Przerób grafiki posta …” powstają tylko dla nieopublikowanych
postów w zakresie dat, bez reklam, filmów, grafik wybranych ręcznie (post dnia 30.11) i postów już przerobionych.
Kontrola jakości obejmuje każdy wariant."""
import contextlib
import datetime
import io
import os
import subprocess
import sys
import tempfile
import unittest

from wspolne import Baza, projekt
import agents  # noqa: E402  (ścieżki ustawia wspolne)
import kontrola  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n"
DNIA = "Opublikuj post dnia (wybierz 1 z 4 wariantów)"
KAMPANIA = """# Kampania: Zima

- stan: w toku
- kanały: instagram, facebook

## Grupa docelowa
x

## Przekaz
x

## Harmonogram
- [ ] {dnia} | kto: ty | kanał: instagram, facebook | kiedy: 2026-11-30 | czas: 10
  materiał: posty/2026-11-30-post-dnia/post.md
- [ ] {dnia} | kto: ty | kanał: instagram, facebook | kiedy: 2026-12-01 | czas: 10
  materiał: posty/2026-12-01-post-dnia/post.md
- [x] {dnia} | kto: ty | kanał: instagram, facebook | kiedy: 2026-12-02 | czas: 10
  materiał: posty/2026-12-02-post-dnia/post.md
- [ ] Opublikuj film Wygłuszanie: „Drzwi” | kto: ty | kanał: reels, tiktok | kiedy: 2026-12-03 | czas: 15
  materiał: posty/2026-12-03-film-drzwi/post.md
- [ ] Przygotuj reklamę G1: Kod na wygłuszenie | kto: codex | kiedy: 2026-12-04 | czas: 15
- [ ] Opublikuj story „Prognoza hałasu” | kto: ty | kanał: instagram story | kiedy: 2026-12-05 | czas: 10
  materiał: posty/2026-12-05-memy/scenariusze.md
- [ ] Opublikuj post „Grudzień: -10% z kodem ŚWIĘTA” | kto: ty | kanał: instagram, facebook | kiedy: 2026-12-07 | czas: 10
  materiał: posty/2026-12-07-grudzien-kod/post.md
- [ ] Opublikuj story „Szept opon” | kto: ty | kanał: instagram story | kiedy: 2026-12-08 | czas: 5
  materiał: posty/2026-12-08-mem-szept/post.md
- [ ] {dnia} | kto: ty | kanał: instagram, facebook | kiedy: 2026-12-20 | czas: 10
  materiał: posty/2026-12-20-post-dnia/post.md

## Wyniki i wnioski
""".format(dnia=DNIA)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


class OpisZadan(Baza):
    def test_regula_ma_trzy_rodzaje_w_kolejnosci(self):
        self.assertEqual(agents.GRAPHIC_KINDS, ("Zdjęcie z Drive", "Inne prawdziwe zdjęcie", "Rysunek"))
        rule = agents.GRAPHIC_RULE
        pos = [rule.index("1) Zdjęcie z Drive"), rule.index("2) Inne prawdziwe zdjęcie"), rule.index("3) Rysunek")]
        self.assertIn("ZAKAZ obrazów z generatora, które udają prawdziwe zdjęcie", rule)                  # właściciel 2.12: bez obrazów AI
        self.assertIn("akapity", agents.POST_TEXT_RULE)
        self.assertEqual(pos, sorted(pos))
        for word in ("wariant-N.png", "wariant-N-story.png", "### Wariant 1 · Zdjęcie z Drive", "grafika.png",
                     "pierwsza propozycja", "nie pokazuje jasno tematu", "realizacji ani auta klienta"):
            self.assertIn(word, rule)

    def test_post_detail_i_posty_dnia_maja_regule(self):
        d = self.manager.post_detail(self.folder, "2026-12-09", "instagram, facebook", "Opublikuj post „Cisza”")
        self.assertIn(agents.GRAPHIC_SHORT, d["gotowe gdy"])
        self.assertIn("--warianty", d["gotowe gdy"])
        mem = self.manager.post_detail(self.folder, "2026-12-09", "instagram", "Opublikuj mem „Szept”")
        self.assertIn("3) Rysunek", mem["gotowe gdy"])
        daily = self.manager.daily_detail(self.folder, [datetime.date(2026, 12, 9)], {"days": 7, "variants": 4})
        self.assertIn("trzech propozycji", daily["gotowe gdy"])
        self.assertIn("--warianty", daily["gotowe gdy"])
        self.assertLessEqual(len(agents.GRAPHIC_SHORT), 500)       # szczegóły zadania: najwyżej 1000 znaków na pole

    def test_pelna_zasada_w_poleceniu(self):
        for title in (agents.REDO_TASK + "2026-12-01: post dnia", agents.DAILY_TASK + "3.12 (po 4 warianty)",
                      agents.POST_TASK + "2026-12-09: Cisza"):
            prompt = str(self.manager.task_prompt("codex", "Projekt", os.path.join(self.folder, "ZADANIA.md"),
                                                         5, title, ""))
            self.assertIn(agents.GRAPHIC_RULE, prompt, title)
            self.assertIn("--warianty", prompt)
        other = str(self.manager.task_prompt("claude", "Projekt", os.path.join(self.folder, "ZADANIA.md"),
                                                    5, "Napisz notatkę", ""))
        self.assertNotIn(agents.GRAPHIC_RULE, other)

    def test_zasady_codexa(self):
        text = " ".join(agents.CODEX_IMAGE_RULES)
        self.assertIn("rysunek", text)
        self.assertIn("realizacji ani auta klienta", text)

    def test_przerobka_jest_marketingiem_bez_odbioru(self):
        self.assertTrue(projekt.is_marketing({"title": agents.REDO_TASK + "2026-12-01: post dnia"}))


class Przerobka(Baza):
    def setUp(self):
        super().setUp()
        self.pid = os.path.basename(self.folder)
        write(os.path.join(self.folder, "kampanie", "zima.md"), KAMPANIA)
        posty = os.path.join(self.folder, "posty")
        for name in ("2026-11-30-post-dnia", "2026-12-01-post-dnia", "2026-12-02-post-dnia", "2026-12-20-post-dnia"):
            write(os.path.join(posty, name, "post.md"), "# Post dnia\n\n## Post\n\nTekst.\n")
            write(os.path.join(posty, name, "grafika.png"), PNG)
        # 30.11: właściciel wybrał rysunek ręcznie (poprzednia grafika w stare/)
        write(os.path.join(posty, "2026-11-30-post-dnia", "stare", "grafika-poprzednia-20261130-183150.png"), PNG)
        write(os.path.join(posty, "2026-12-03-film-drzwi", "post.md"), "# Film\n")
        write(os.path.join(posty, "2026-12-03-film-drzwi", "grafika.png"), PNG)
        write(os.path.join(posty, "2026-12-05-memy", "scenariusze.md"), "# Scenariusze\n")
        write(os.path.join(posty, "2026-12-05-memy", "wariant-1.png"), PNG)
        write(os.path.join(posty, "2026-12-07-grudzien-kod", "post.md"), "# Kod\n")
        write(os.path.join(posty, "2026-12-07-grudzien-kod", "grafika-20.png"), PNG)   # inna nazwa obrazu
        write(os.path.join(posty, "2026-12-08-mem-szept", "post.md"),
              "# Szept\n\n## Post\n\nTekst.\n\n## Warianty\n\n### Wariant 1 · Rysunek (opona)\n\nTekst.\n")
        write(os.path.join(posty, "2026-12-08-mem-szept", "wariant-1.png"), PNG)

    def plan(self, start, write_=False):
        return agents.plan_redo(projekt, self.folder, self.pid, start, 14, today=datetime.date(2026, 12, 1),
                                write=write_)

    def test_tylko_nieopublikowane_w_zakresie(self):
        titles = self.plan(datetime.date(2026, 12, 1))
        self.assertEqual(titles, [agents.REDO_TASK + "2026-12-01: post dnia (wybierz 1 z 4 wariantów)",
                                  agents.REDO_TASK + "2026-12-07: post „Grudzień: -10% z kodem ŚWIĘTA”"])
        # 2.12 opublikowany, 3.12 film, 4.12 reklama, 5.12 story ze scenariusza, 8.12 już przerobiony, 20.12 poza zakresem

    def test_post_30_11_pominiety(self):
        titles = self.plan(datetime.date(2026, 11, 30))
        self.assertFalse(any("2026-11-30" in t for t in titles), titles)
        self.assertTrue(agents.owner_picked(os.path.join(self.folder, "posty", "2026-11-30-post-dnia")))
        self.assertFalse(agents.owner_picked(os.path.join(self.folder, "posty", "2026-12-01-post-dnia")))

    def test_zapis_zadan_raz(self):
        titles = self.plan(datetime.date(2026, 12, 1), write_=True)
        tasks = {t["title"]: t for t in projekt.read_project(self.folder, self.pid)["tasks"]}
        for title in titles:
            t = tasks[title]
            self.assertEqual((t["executor"], t["machine"], t["date"], t["state"]), ("codex", "cloud", "2026-12-01", "todo"))
            self.assertIn("1) Zdjęcie z Drive", t["detail"]["doneWhen"])
            self.assertIn(agents.GRAPHIC_SHORT, t["detail"]["doneWhen"])                # nie przycięte
            self.assertIn("stare/", t["detail"]["goal"])
            self.assertIn("--warianty", t["detail"]["doneWhen"])
        self.assertEqual(self.plan(datetime.date(2026, 12, 1), write_=True), [])     # drugi raz nic nowego

    def test_skrypt_bez_zapisu(self):
        out = subprocess.run([sys.executable, os.path.join(os.path.dirname(agents.__file__), "przerob_grafiki.py"),
                              self.folder, "--od", "2026-12-01"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("do dodania: " + agents.REDO_TASK + "2026-12-01", out.stdout)
        with open(os.path.join(self.folder, "ZADANIA.md"), encoding="utf-8") as f:
            self.assertNotIn(agents.REDO_TASK, f.read())


class KontrolaWariantow(unittest.TestCase):
    def setUp(self):
        try:
            from PIL import Image  # noqa: F401
        except ImportError:
            self.skipTest("brak Pillow")
        self.dir = tempfile.mkdtemp(prefix="warianty-")

    def obraz(self, name, size, sharp=True):
        from PIL import Image, ImageDraw
        im = Image.new("RGB", size, (245, 243, 239))
        if sharp:
            d = ImageDraw.Draw(im)
            for x in range(0, size[0], 6):
                d.line([(x, 0), (x, size[1])], fill=(20, 20, 20) if x % 12 else (200, 200, 200))
        im.save(os.path.join(self.dir, name))

    def test_kazdy_wariant_i_story(self):
        self.obraz("wariant-1.png", (1080, 1350))
        self.obraz("wariant-1-story.png", (1080, 1920))
        self.obraz("wariant-2.png", (800, 1000))                    # za mały
        res = kontrola.check_variants(self.dir, "instagram, facebook")
        by = {r["plik"]: r["ok"] for r in res}
        self.assertTrue(by["wariant-1.png"])
        self.assertTrue(by["wariant-1-story.png"])
        self.assertFalse(by["wariant-2.png"])
        self.assertFalse(by["wariant-2-story.png"])                 # brak story przy Instagramie
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(kontrola.main([self.dir, "facebook", "--warianty"]), 1)


if __name__ == "__main__":
    unittest.main()
