"""Zlecenie shield-tydzien (1.12.2026):
- zadanie marketingowe z plikami w „gotowe gdy” nie dostaje [x] bez tych plików (posty dnia 3.12–7.12 zamknięte bez
  pracy), a Codex nie dostaje Drive (montowanie tylko do odczytu) jako katalogu do zapisu;
- stan publikatora i wyniki postów po dniu publikacji (posty dnia o tym samym tytule dostawały link i liczby 1.12),
  łączenie po tekście tylko jednoznaczne, film bez pliku filmu bez połączenia;
- indeks zdjęć z Drive: baza, nowe zdjęcia co 30 min, zadanie przy najbliższym poście, znaczek, jedno powiadomienie."""
import datetime
import json
import os
import shutil
import tempfile
import threading
import unittest

from wspolne import Baza, projekt
import agents  # noqa: E402  (ścieżki ustawia wspolne)
import drive_indeks  # noqa: E402
import publikacja  # noqa: E402
import wyniki  # noqa: E402

import test_grafiki_drive as TG

PNG = b"\x89PNG\r\n\x1a\n"


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


class GotoweGdy(unittest.TestCase):
    def test_sciezki_z_gotowe_gdy(self):
        text = ("na każdy z tych dni jest folder (posty/2026-12-03-post-dnia/, posty/2026-12-04-post-dnia/) "
                "z wariant-1…4.png, post.md; w kampanie/zima-bez-kompromisow.md jest wpis; posty/<folder>/post.md; "
                "zrodla/*.html; tak/nie; media/drive; https://example.com/a/b.html; /etc/x.conf.")
        self.assertEqual(projekt.done_paths(text), ["posty/2026-12-03-post-dnia/", "posty/2026-12-04-post-dnia/",
                                                    "kampanie/zima-bez-kompromisow.md"])

    def test_brakujace_pliki(self):
        tmp = tempfile.mkdtemp()
        try:
            card, wt = os.path.join(tmp, "karta"), os.path.join(tmp, "wt")
            write(os.path.join(card, "posty", "2026-12-03-post-dnia", "post.md"), "x")
            os.makedirs(os.path.join(card, "posty", "2026-12-04-post-dnia"))       # pusty folder to brak
            write(os.path.join(wt, "kampanie", "zima.md"), "x")                      # plik w katalogu roboczym
            text = "posty/2026-12-03-post-dnia/, posty/2026-12-04-post-dnia/, kampanie/zima.md i notatka.md/"
            self.assertEqual(projekt.missing_done(text, [card, wt]), ["posty/2026-12-04-post-dnia/", "notatka.md/"])
        finally:
            shutil.rmtree(tmp)

    def test_codex_bez_drive_jako_katalogu_zapisu(self):
        extra = ["--add-dir", "/karty", "--add-dir", "/proj/media/drive", "--add-dir", "/wt/czesc"]
        self.assertEqual(agents.codex_dirs(extra, "/proj/media/drive"), ["--add-dir", "/karty", "--add-dir", "/wt/czesc"])
        self.assertEqual(agents.codex_dirs(extra, ""), extra)

    def test_nowe_zdjecie_to_marketing(self):
        self.assertTrue(projekt.is_marketing({"title": drive_indeks.task_title("Cupra/Po/a.jpg", "2026-12-03")}))


class ZamkniecieBezPlikow(Baza):
    TITLE = "Przygotuj posty dnia na 3.12 (po 3 warianty)"

    def setUp(self):
        super().setUp()
        self.pid = os.path.basename(self.folder)
        with open(os.path.join(self.folder, "ZADANIA.md"), "a", encoding="utf-8") as f:
            f.write("\n- [~] %s | kto: codex | kiedy: 2026-12-01\n"
                    "  gotowe gdy: folder posty/2026-12-03-post-dnia/ z post.md; nic nie opublikowano\n" % self.TITLE)

    def rec(self):
        return {"id": "r1", "project": self.pid, "file": "ZADANIA.md", "title": self.TITLE, "kind": "task"}

    def test_brak_plikow_wraca_do_zrobienia(self):
        self.assertEqual(self.manager._missing_done(self.rec(), {}), ["posty/2026-12-03-post-dnia/"])
        self.manager._settle_task(self.rec(), "error")
        self.assertEqual(self.task(self.TITLE)["state"], "todo")

    def test_pliki_sa_zadanie_zamkniete(self):
        write(os.path.join(self.folder, "posty", "2026-12-03-post-dnia", "post.md"), "x")
        self.assertEqual(self.manager._missing_done(self.rec(), {}), [])
        self.manager._settle_task(self.rec(), "done")
        self.assertEqual(self.task(self.TITLE)["state"], "done")

    def test_pliki_w_katalogu_roboczym_uruchomienia(self):
        wt = os.path.join(self.tmp, "wt")
        write(os.path.join(wt, "posty", "2026-12-03-post-dnia", "post.md"), "x")
        self.assertEqual(self.manager._missing_done(self.rec(), {"git": {"worktree": wt, "rel": "."}}), [])

    def test_zwykle_zadanie_bez_kontroli(self):
        rec = dict(self.rec(), title="Zadanie A")
        self.assertEqual(self.manager._missing_done(rec, {"task": {"detail": {"doneWhen": "plik x/y.md"}}}), [])


class StanPublikatora(unittest.TestCase):
    T = "Opublikuj post dnia (wybierz 1 z 4 wariantów)"

    def pubs(self):
        return [{"kind": "publikacja", "project": "s", "file": "k.md", "title": self.T, "date": d}
                for d in ("2026-11-30", "2026-12-01", "2026-12-02")]

    def test_ten_sam_tytul_tylko_klucz_z_dniem(self):
        p30, p1, p2 = self.pubs()
        old = {publikacja.legacy_key(p1): {"instagram": {"ok": True, "link": "https://www.instagram.com/p/X/"}}}
        self.assertEqual(publikacja.pub_state(old, p2, self.pubs()), {})       # 2.12 nie dostaje wpisu z 1.12
        self.assertEqual(publikacja.pub_state(old, p30, self.pubs()), {})
        new = {publikacja.pub_key(p1): {"instagram": {"ok": True}}}
        self.assertTrue(publikacja.pub_state(new, p1, self.pubs()))
        self.assertEqual(publikacja.pub_state(new, p2, self.pubs()), {})

    def test_jedyny_tytul_czyta_stary_klucz(self):
        p = {"kind": "publikacja", "project": "s", "file": "k.md", "title": "Opublikuj post S1", "date": "2026-11-21"}
        old = {publikacja.legacy_key(p): {"facebook": {"ok": True}}}
        self.assertEqual(publikacja.pub_state(old, p, [p]), {"facebook": {"ok": True}})


KAMPANIA = """# Kampania: Zima

- stan: w toku
- kanały: instagram, facebook

## Grupa docelowa
x

## Przekaz
x

## Harmonogram
- [ ] {t} | kto: ty | kanał: instagram, facebook | kiedy: 2026-11-30 | czas: 10
  materiał: posty/2026-11-30-post-dnia/post.md
- [x] {t} | kto: ty | kanał: instagram, facebook | kiedy: 2026-12-01 | czas: 10
  materiał: posty/2026-12-01-post-dnia/post.md
- [ ] {t} | kto: ty | kanał: instagram, facebook | kiedy: 2026-12-02 | czas: 10
  materiał: posty/2026-12-02-post-dnia/post.md
- [ ] Opublikuj film Auto klienta (archiwum 2) | kto: ty | kanał: reels, tiktok, youtube | kiedy: 2026-12-02 | czas: 15

## Wyniki i wnioski
""".format(t=StanPublikatora.T)


class WynikiPostowDnia(unittest.TestCase):
    """Przypadek z 2.12: publikator opublikował post dnia 1.12 (stan pod starym kluczem bez dnia); posty dnia 30.11
    i 2.12 mają ten sam tytuł. Wyniki czytają link tylko dla 1.12; film bez pliku nie łączy się po tekście."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.folder = os.path.join(self.tmp, "projekt")
        for d in ("2026-11-30", "2026-12-01", "2026-12-02"):
            write(os.path.join(self.folder, "posty", d + "-post-dnia", "post.md"),
                  "# Post dnia\n\n## Post\n\nPrezent dla kogoś, kto ma wszystko… oprócz ciszy w aucie. Napisz BON.\n")
        write(os.path.join(self.folder, "posty", "2026-12-02-film-auto-klienta-archiwum-2", "post.md"),
              "# Film\n\n## Post\n\nPrezent dla kogoś, kto ma wszystko… oprócz ciszy w aucie. Napisz BON.\n")
        write(os.path.join(self.folder, "kampanie", "zima.md"), KAMPANIA)
        now = lambda: datetime.datetime(2026, 12, 1, 15, 0)
        self.pub = publikacja.Publisher(self.load, threading.Lock(), projekt, None, None, None,
                                        data_dir=os.path.join(self.tmp, "publikacja"), now=now)
        self.pub._write("facebook.json", {"pages": [{"id": "1", "project": "shield", "token": "T", "ig": {"id": "5"}}]})
        self.pub._write("stan.json", {"shield|kampanie/zima.md|" + StanPublikatora.T: {
            "instagram": {"ok": True, "link": "https://www.instagram.com/p/DgZ/", "at": "2026-12-01T07:51:00"}}})
        self.w = wyniki.Wyniki(self.load, threading.Lock(), projekt, self.post_folder, publisher=self.pub,
                               klienci_dir=os.path.join(self.tmp, "k"), ads_dir=os.path.join(self.tmp, "r"), now=now)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def load(self, resolve=True):
        with open(os.path.join(self.folder, "kampanie", "zima.md"), encoding="utf-8") as f:
            camp, tasks = projekt.parse_campaign(f.read(), "shield", "kampanie/zima.md")
        return {"tasks": tasks, "projects": [{"id": "shield", "name": "Shield"}], "campaigns": [camp]}, {"shield": self.folder}

    def post_folder(self, pid, day, index=None, tid=""):
        t = next((x for x in self.load()[0]["tasks"] if x["id"] == tid), None)
        name = "film-auto-klienta-archiwum-2" if t and "film" in t["title"] else "post-dnia"
        path = os.path.join(self.folder, "posty", "%s-%s" % (day, name))
        return path if os.path.isdir(path) else None

    def test_link_publikatora_tylko_dla_pierwszego_grudnia(self):
        data, _ = self.load()
        days = [day for _, day, _ in self.w.organic_targets(data)]
        self.assertEqual(days, [])                      # trzy wiersze o tym samym tytule: stary klucz nie wystarcza
        st = self.pub._read("stan.json", {})
        one = next(t for t in data["tasks"] if str(t["date"]).startswith("2026-12-01"))
        st[publikacja.pub_key(one)] = st.pop("shield|kampanie/zima.md|" + StanPublikatora.T)
        self.pub._write("stan.json", st)
        self.assertEqual([day for _, day, _ in self.w.organic_targets(data)], ["2026-12-01"])

    def test_tekst_pasuje_do_kilku_publikacji_bez_polaczenia(self):
        data, index = self.load()
        items = [{"kanal": "instagram", "link": "https://www.instagram.com/p/DgZ/", "data": "2026-12-01",
                  "tekst": "Prezent dla kogoś, kto ma wszystko… oprócz ciszy w aucie. Napisz BON."}]
        self.assertEqual(self.w.auto_link_posts("shield", items, data, index), 0)
        self.assertFalse(any((t.get("detail") or {}).get("link") for t in self.load()[0]["tasks"]))

    def test_film_bez_pliku_filmu_bez_polaczenia(self):
        film = os.path.join(self.folder, "posty", "2026-12-02-film-auto-klienta-archiwum-2")
        for d in ("2026-11-30", "2026-12-01", "2026-12-02"):
            shutil.rmtree(os.path.join(self.folder, "posty", d + "-post-dnia"))
        data, index = self.load()
        items = [{"kanal": "instagram", "link": "https://www.instagram.com/p/DgZ/", "data": "2026-12-01",
                  "tekst": "Prezent dla kogoś, kto ma wszystko… oprócz ciszy w aucie. Napisz BON."}]
        self.assertEqual(self.w.auto_link_posts("shield", items, data, index), 0)
        write(os.path.join(film, "film.mp4"), b"x")
        self.assertEqual(self.w.auto_link_posts("shield", items, *self.load()), 1)


class IndeksDrive(Baza):
    def setUp(self):
        super().setUp()
        self.pid = os.path.basename(self.folder)
        write(os.path.join(self.folder, "kampanie", "zima.md"), TG.KAMPANIA)
        posty = os.path.join(self.folder, "posty")
        for name in ("2026-12-01-post-dnia", "2026-12-02-post-dnia", "2026-12-07-grudzien-kod"):
            write(os.path.join(posty, name, "post.md"), "# Post\n\n## Post\n\nTekst.\n")
        write(os.path.join(posty, "2026-12-03-film-drzwi", "post.md"), "# Film\n")
        write(os.path.join(posty, "2026-12-05-memy", "scenariusze.md"), "# Scenariusze\n")
        self.drive = os.path.join(self.tmp, "atrapa-drive")
        write(os.path.join(self.drive, "Cupra ", "Po", "IMG_1.jpg"), b"a")
        write(os.path.join(self.drive, "Cupra ", "Po", "film.MOV"), b"m")
        write(os.path.join(self.drive, ".ukryte", "x.jpg"), b"h")
        self.manager.drive_mount = lambda pid, folder: self.drive
        self.manager.default_node = True
        self.sent = []
        self.manager._send_ntfy = lambda body, link="": self.sent.append(body)

    def run_at(self, when):
        data, index = self.manager.load_projects()
        return self.manager._drive_photos(data, index, when)

    def idx(self):
        return drive_indeks.read(self.folder)

    def tasks(self):
        return [t for t in projekt.read_project(self.folder, self.pid)["tasks"]
                if t["title"].startswith(drive_indeks.TASK_PREFIX)]

    def test_pierwszy_skan_to_baza(self):
        t0 = datetime.datetime(2026, 12, 1, 18, 0)
        self.assertFalse(self.run_at(t0))
        files = self.idx()["pliki"]
        self.assertEqual(list(files), ["Cupra /Po/IMG_1.jpg"])          # bez filmów i ukrytych
        self.assertFalse(files["Cupra /Po/IMG_1.jpg"]["nowe"])
        self.assertEqual(self.tasks(), [])
        self.assertEqual(self.sent, [])

    def test_nowe_zdjecie_zadanie_znaczek_i_jedno_powiadomienie(self):
        t0 = datetime.datetime(2026, 12, 1, 18, 0)
        self.run_at(t0)
        write(os.path.join(self.drive, "Skoda", "nowe.HEIC"), b"n")
        self.assertFalse(self.run_at(t0 + datetime.timedelta(minutes=10)))     # przed upływem 30 min bez skanu
        self.assertNotIn("Skoda/nowe.HEIC", self.idx()["pliki"])
        self.assertTrue(self.run_at(t0 + datetime.timedelta(minutes=31)))
        rec = self.idx()["pliki"]["Skoda/nowe.HEIC"]
        # 2.12 opublikowany ([x]), 3.12 film, 5.12 story ze scenariusza: najbliższy post to 7.12
        self.assertEqual((rec["nowe"], rec["post"], rec["dzien"]), (True, "posty/2026-12-07-grudzien-kod", "2026-12-07"))
        [task] = self.tasks()
        self.assertEqual(task["title"], "Nowe zdjęcie z Drive: nowe.HEIC → post 2026-12-07")
        self.assertEqual(task["executor"], "codex")
        self.assertIn("Nowe zdjęcie z Drive (Skoda)", task["detail"]["doneWhen"])
        self.assertEqual(len(self.sent), 1)
        self.assertIn("1 nowe zdjęcie", self.sent[0])
        # drugie zdjęcie tego samego dnia: zadanie tak, powiadomienie dopiero następnego dnia
        write(os.path.join(self.drive, "Skoda", "drugie.jpg"), b"d")
        self.run_at(t0 + datetime.timedelta(minutes=70))
        self.assertEqual(len(self.tasks()), 2)
        self.assertEqual(len(self.sent), 1)
        self.run_at(t0 + datetime.timedelta(hours=15))
        self.assertEqual(len(self.sent), 2)
        self.assertIn("1 nowe zdjęcie", self.sent[1])
        self.assertEqual(drive_indeks.photos_by_folder(self.folder),
                         {"posty/2026-12-07-grudzien-kod": ["Skoda/drugie.jpg", "Skoda/nowe.HEIC"]})

    def test_odmontowany_drive_nie_usuwa(self):
        t0 = datetime.datetime(2026, 12, 1, 18, 0)
        self.run_at(t0)
        shutil.rmtree(self.drive)
        os.makedirs(self.drive)
        self.run_at(t0 + datetime.timedelta(hours=1))
        self.assertNotIn("usuniete", self.idx()["pliki"]["Cupra /Po/IMG_1.jpg"])

    def test_tekst_powiadomienia(self):
        self.assertIn("5 nowych zdjęć", drive_indeks.notice_text(5, "S"))
        self.assertIn("3 nowe zdjęcia", drive_indeks.notice_text(3, "S"))
        self.assertIn("12 nowych zdjęć", drive_indeks.notice_text(12, "S"))


if __name__ == "__main__":
    unittest.main()
