"""Grafika posta na osi czasu po id publikacji (zgłoszenie właściciela 30.11): dwa posty tego samego dnia (film bez
grafiki i post z memem), podgląd posta z memem pokazywał „Grafika jeszcze nie jest gotowa”, bo /api/reklama/grafika
szukał folderu tylko po dacie, a /api/reklama/tekst już po id."""
import datetime
import json
import os
from urllib.parse import quote

from test_serwer import Serwer

TODAY = datetime.date.today().isoformat()
FILM = "Opublikuj film Wygłuszanie: „Zdjąłem boczek z drzwi”"
MEM = "Opublikuj post „Balet z drapaczką” i story „Sól na drodze”"
DIR_FILM = TODAY + "-film-wygluszanie-zdjalem-boczek"          # alfabetycznie przed folderem memu
DIR_MEM = TODAY + "-mem-balet-z-drapaczka"


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


class GrafikaPoId(Serwer):
    def setUp(self):
        super().setUp()
        write(os.path.join(self.folder, "kampanie", "zima.md"),
              "# Kampania: Zima\n\n- stan: w toku\n- kanały: reels\n\n## Grupa docelowa\nx\n\n## Przekaz\nx\n\n## Harmonogram\n"
              "- [ ] %s | kto: ty | kanał: reels | kiedy: %s\n"
              "- [ ] %s | kto: ty | kanał: instagram, facebook, instagram story | kiedy: %s\n"
              "  materiał: posty/%s/post.md\n\n## Wyniki i wnioski\n" % (FILM, TODAY, MEM, TODAY, DIR_MEM))
        posty = os.path.join(self.folder, "posty")
        write(os.path.join(posty, DIR_FILM, "scenariusz.md"), "# Scenariusz nagrania: Film Wygłuszanie: „Zdjąłem boczek z drzwi”\n")
        write(os.path.join(posty, DIR_MEM, "post.md"), "# Balet z drapaczką\n\n## Post\n\nUkład na dziś.\n")
        write(os.path.join(posty, DIR_MEM, "grafika.png"), b"feed-mem")
        write(os.path.join(posty, DIR_MEM, "grafika-story.png"), b"story-mem")
        self.pid = self.data()["projects"][0]["id"]
        self.mem = next(t for t in self.data()["tasks"] if t["title"] == MEM)

    def get(self, route, extra=""):
        return self.request("GET", "/api/reklama/%s?project=%s&date=%s&kod=&id=%s%s"
                            % (route, self.pid, TODAY, quote(self.mem["id"]), extra))

    def test_grafika_i_story_z_folderu_publikacji(self):
        status, _, text = self.get("tekst")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(text)["story"])
        status, _, body = self.get("grafika")
        self.assertEqual(status, 200)
        self.assertEqual(body if isinstance(body, bytes) else body.encode(), b"feed-mem")
        status, _, body = self.get("grafika", "&wersja=story")
        self.assertEqual(status, 200)
        self.assertEqual(body if isinstance(body, bytes) else body.encode(), b"story-mem")

    def test_bez_id_po_dacie_jak_dotad(self):
        status, _, _ = self.request("GET", "/api/reklama/grafika?project=%s&date=%s&kod=" % (self.pid, TODAY))
        self.assertEqual(status, 404)                              # dwa foldery tego dnia, bez id nie zgadujemy
