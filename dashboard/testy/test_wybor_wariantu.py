"""Wybór wariantu posta w podglądzie osi czasu (właściciel 30.11: „4 warianty na dzień, wchodzę i wybieram”):
wariant-N.png staje się grafiką, podpis spod „### Wariant N” tekstem posta, wariant-N-story.png grafiką story.
Dzień ma też inny folder posta (film), więc wszystko idzie po id publikacji."""
import datetime
import json
import os
from urllib.parse import quote

from test_serwer import Serwer

TODAY = datetime.date.today().isoformat()
FILM = "Opublikuj film Wygłuszanie: „Zdjąłem boczek z drzwi”"
DNIA = "Opublikuj post „Post dnia”: wybierz 1 z 4 wariantów"
DIR_FILM = TODAY + "-film-wygluszanie-zdjalem-boczek"
DIR_DNIA = TODAY + "-post-dnia"
POST_MD = ("# Post dnia\n\n## Post\n\nPodpis pierwszy. Napisz model auta.\n\n## Warianty\n\n"
           "### Wariant 1 · Puk\n\nPodpis pierwszy. Napisz model auta.\n\n"
           "### Wariant 2 · Sól\n\nSól nie śpi. Napisz model auta.\n")


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


class WyborWariantu(Serwer):
    def setUp(self):
        super().setUp()
        write(os.path.join(self.folder, "kampanie", "zima.md"),
              "# Kampania: Zima\n\n- stan: w toku\n- kanały: reels\n\n## Grupa docelowa\nx\n\n## Przekaz\nx\n\n## Harmonogram\n"
              "- [ ] %s | kto: ty | kanał: reels | kiedy: %s\n"
              "- [ ] %s | kto: ty | kanał: instagram, facebook | kiedy: %s\n"
              "  materiał: posty/%s/post.md\n\n## Wyniki i wnioski\n" % (FILM, TODAY, DNIA, TODAY, DIR_DNIA))
        posty = os.path.join(self.folder, "posty")
        write(os.path.join(posty, DIR_FILM, "scenariusz.md"), "# Scenariusz nagrania: Film Wygłuszanie: „Zdjąłem boczek z drzwi”\n")
        self.dir = os.path.join(posty, DIR_DNIA)
        write(os.path.join(self.dir, "post.md"), POST_MD)
        png = b"\x89PNG\r\n\x1a\n"
        write(os.path.join(self.dir, "wariant-1.png"), png + b"w1")
        write(os.path.join(self.dir, "wariant-2.png"), png + b"w2")
        write(os.path.join(self.dir, "wariant-2-story.png"), png + b"s2")
        write(os.path.join(self.dir, "grafika.png"), png + b"w1")
        write(os.path.join(self.dir, "grafika-story.png"), png + b"s1")
        self.pid = self.data()["projects"][0]["id"]
        self.pub = next(t for t in self.data()["tasks"] if t["title"] == DNIA)

    def read(self, name, mode="rb"):
        with open(os.path.join(self.dir, name), mode) as f:
            return f.read()

    def test_lista_wariantow_po_id(self):
        status, _, text = self.request("GET", "/api/post/warianty?project=%s&date=%s&id=%s"
                                       % (self.pid, TODAY, quote(self.pub["id"])))
        self.assertEqual(status, 200, text)
        d = json.loads(text)
        self.assertEqual(d["folder"], DIR_DNIA)
        self.assertEqual([v["name"] for v in d["variants"]], ["wariant-1.png", "wariant-2.png"])   # bez -story

    def test_wybor_zmienia_grafike_tekst_i_story(self):
        status, out = self.post("/api/post/wariant", {"project": self.pid, "date": TODAY, "id": self.pub["id"],
                                                      "name": "wariant-2.png", "akcja": "grafika"})
        self.assertEqual(status, 200, out)
        self.assertTrue(self.read("grafika.png").endswith(b"w2"))
        self.assertTrue(self.read("grafika-story.png").endswith(b"s2"))
        text = self.read("post.md", "r")
        self.assertIn("## Post\n\nSól nie śpi. Napisz model auta.\n\n## Warianty", text)
        self.assertIn("### Wariant 1 · Puk\n\nPodpis pierwszy.", text)                 # warianty zostają
        status, _, body = self.request("GET", "/api/reklama/tekst?project=%s&date=%s&kod=&id=%s"
                                       % (self.pid, TODAY, quote(self.pub["id"])))
        self.assertIn("Sól nie śpi", json.loads(body)["text"])

    def test_wariant_bez_podpisu_i_story_zmienia_tylko_grafike(self):
        os.remove(os.path.join(self.dir, "wariant-2-story.png"))
        write(os.path.join(self.dir, "post.md"), "# Post\n\n## Post\n\nStały tekst.\n")
        status, out = self.post("/api/post/wariant", {"project": self.pid, "date": TODAY, "id": self.pub["id"],
                                                      "name": "wariant-2.png", "akcja": "grafika"})
        self.assertEqual(status, 200, out)
        self.assertTrue(self.read("grafika.png").endswith(b"w2"))
        self.assertTrue(self.read("grafika-story.png").endswith(b"s1"))
        self.assertEqual(self.read("post.md", "r"), "# Post\n\n## Post\n\nStały tekst.\n")

    def test_przelaczanie_wariantow_niczego_nie_gubi(self):
        """Okno publikacji (zostaw): wariant zostaje na liście, kolejne kliknięcia przełączają (iPhone 1.12:
        po wyborze miniatury innych wariantów znikały, bo plik wariantu był przenoszony)."""
        for name, tail in (("wariant-2.png", b"w2"), ("wariant-1.png", b"w1"), ("wariant-2.png", b"w2")):
            status, out = self.post("/api/post/wariant", {"project": self.pid, "date": TODAY, "id": self.pub["id"],
                                                          "name": name, "akcja": "grafika", "zostaw": True})
            self.assertEqual(status, 200, out)
            self.assertTrue(self.read("grafika.png").endswith(tail))
        names = sorted(os.listdir(self.dir))
        self.assertIn("wariant-1.png", names)
        self.assertIn("wariant-2.png", names)
        self.assertFalse([n for n in names if n.startswith("grafika-poprzednia")])   # grafika była kopią wariantu 1

    def test_warianty_grafiki_reklamy_po_kodzie(self):
        """1.12: propozycje grafik reklamy Meta (folder posty/<dzień>-reklama-s9) wybierane w oknie podglądu."""
        ad = os.path.join(self.folder, "posty", TODAY + "-reklama-s9")
        png = b"\x89PNG\r\n\x1a\n"
        write(os.path.join(ad, "post.md"), "# S9 · Test\n\n**Tekst główny:** Tekst.\n")
        write(os.path.join(ad, "grafika.png"), png + b"old")
        write(os.path.join(ad, "wariant-1.png"), png + b"a1")
        write(os.path.join(ad, "wariant-2.png"), png + b"a2")
        status, _, text = self.request("GET", "/api/post/warianty?project=%s&date=%s&kod=S9" % (self.pid, TODAY))
        self.assertEqual(status, 200, text)
        d = json.loads(text)
        self.assertEqual((d["folder"], [v["name"] for v in d["variants"]]), (TODAY + "-reklama-s9", ["wariant-1.png", "wariant-2.png"]))
        status, out = self.post("/api/post/wariant", {"project": self.pid, "date": TODAY, "kod": "S9",
                                                      "name": "wariant-2.png", "akcja": "grafika", "zostaw": True})
        self.assertEqual(status, 200, out)
        with open(os.path.join(ad, "grafika.png"), "rb") as f:
            self.assertTrue(f.read().endswith(b"a2"))
        self.assertTrue(os.path.isfile(os.path.join(ad, "wariant-2.png")))
        self.assertTrue([n for n in os.listdir(ad) if n.startswith("grafika-poprzednia")])   # stara grafika reklamy zostaje
