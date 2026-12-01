"""Okno publikacji po wysłaniu (właściciel 1.12: „jak już wysłałem, to warianty powinny się kasować i nie być widoczne”;
„strasznie długo trwa i zacina się wczytywanie”): wyslane.json, archiwum wariantów w stare/, „Anuluj plan” przywraca
warianty, migracja wysłanych postów tylko przenosi pliki, zmniejszone podglądy z nagłówkami cache."""
import datetime
import hashlib
import io
import json
import os
import shutil
import unittest
from urllib.parse import quote

import test_publikacja as tp
from test_serwer import Serwer

import server  # noqa: E402  (ścieżki ustawia test_serwer)
import wyslane  # noqa: E402

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

TODAY = datetime.date.today().isoformat()
SEKCJA = "## Warianty\n\n### Wariant 1 · Zdjęcie\n\nPodpis pierwszy.\n\n### Wariant 2 · Rysunek\n\nPodpis drugi.\n"
POST_MD = "# Post dnia\n\n## Post\n\nTekst wysłany.\n\n" + SEKCJA
PNG = b"\x89PNG\r\n\x1a\n"


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def png(w=1080, h=1350, color=(200, 30, 30)):
    if Image is None:
        return PNG + os.urandom(64)
    buf = io.BytesIO()
    Image.new("RGB", (w, h), color).save(buf, "PNG")
    return buf.getvalue()


def files(folder):
    """{ścieżka względna: sha} wszystkich plików folderu (bez wyslane.json, post.md i .podglad)."""
    out = {}
    for root, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d != ".podglad"]
        for n in names:
            rel = os.path.relpath(os.path.join(root, n), folder)
            if rel in ("wyslane.json", "post.md"):
                continue
            with open(os.path.join(root, n), "rb") as f:
                out[rel] = hashlib.sha256(f.read()).hexdigest()
    return out


def warianty(folder):
    write(os.path.join(folder, "post.md"), POST_MD)
    write(os.path.join(folder, "grafika.png"), PNG + b"g2")
    write(os.path.join(folder, "grafika-story.png"), PNG + b"s2")
    write(os.path.join(folder, "wariant-1.png"), PNG + b"w1")
    write(os.path.join(folder, "wariant-1-story.png"), PNG + b"s1")
    write(os.path.join(folder, "wariant-2.png"), PNG + b"g2")


class PlanIAnulowanie(tp.Publikacja):
    """Publisher: plan i publikacja zapisują wyslane.json i przenoszą warianty; anulowanie planu je przywraca."""

    def setUp(self):
        super().setUp()
        self.pf = os.path.join(self.folder, "posty", "2026-11-21-start")
        warianty(self.pf)
        self.connect()

    def test_plan_archiwizuje_i_anulowanie_przywraca(self):
        t = self.task()
        before = files(self.pf)
        self.assertEqual(self.pub.plan({"id": t["id"], "title": t["title"], "channels": ["facebook"],
                                        "at": "2026-11-22 08:00"}), (200, ""))
        self.assertEqual(wyslane.variant_files(self.pf), [])
        d = wyslane.read(self.pf)
        self.assertEqual((d["stan"], d["czas"], d["kanaly"], d["grafika"]), ("zaplanowane", "2026-11-22 08:00",
                                                                             ["facebook"], "grafika.png"))
        self.assertEqual(d["tekst"]["facebook"], "Tekst wysłany.")
        arch = os.path.join(self.pf, d["archiwum"])
        self.assertTrue(d["archiwum"].startswith("stare/warianty-"))
        self.assertEqual(sorted(os.listdir(arch)), ["wariant-1-story.png", "wariant-1.png", "wariant-2.png", "warianty.md"])
        with open(os.path.join(self.pf, "post.md"), encoding="utf-8") as f:
            self.assertNotIn("## Warianty", f.read())
        self.assertEqual(sorted(before.values()), sorted(v for k, v in files(self.pf).items() if k != os.path.join(d["archiwum"], "warianty.md")))
        t = self.task()
        self.assertEqual(self.pub.cancel({"id": t["id"], "title": t["title"]}), (200, ""))
        self.assertEqual(files(self.pf), before)                                       # wszystko wróciło na miejsce
        with open(os.path.join(self.pf, "post.md"), encoding="utf-8") as f:
            self.assertEqual(f.read().count("### Wariant"), 2)
        self.assertIsNone(wyslane.read(self.pf))
        self.assertFalse(os.path.exists(arch))

    def test_publikacja_teraz_zapisuje_co_wyszlo(self):
        t = self.task()
        self.assertEqual(self.pub.plan({"id": t["id"], "title": t["title"], "channels": ["facebook"], "now": True})[0], 200)
        d = wyslane.read(self.pf)
        self.assertEqual((d["stan"], d["kanaly"], d["linki"]), ("opublikowane", ["facebook"],
                                                                {"facebook": "https://www.facebook.com/111_9"}))
        self.assertEqual(d["czas"], tp.NOW.strftime("%Y-%m-%d %H:%M"))
        self.assertEqual(wyslane.variant_files(self.pf), [])
        t = self.task()
        self.assertEqual(self.pub.cancel({"id": t["id"], "title": t["title"]})[0], 200)   # opublikowanego nie cofa
        self.assertEqual(wyslane.read(self.pf)["stan"], "opublikowane")
        self.assertEqual(wyslane.variant_files(self.pf), [])

    def test_nieudana_publikacja_oddaje_warianty(self):
        self.api.fail_fb = True
        t = self.task()
        self.pub.plan({"id": t["id"], "title": t["title"], "channels": ["facebook"], "now": True})
        self.assertIsNone(wyslane.read(self.pf))
        self.assertEqual(wyslane.variant_files(self.pf), ["wariant-1-story.png", "wariant-1.png", "wariant-2.png"])


KAMP = ("# Kampania: Zima\n\n- stan: w toku\n\n## Harmonogram\n"
        "- [x] Opublikuj post „Wysłany” | kto: ty | kanał: instagram, facebook | kiedy: {d}\n"
        "  materiał: posty/{d}-wyslany/post.md\n"
        "  link: https://www.instagram.com/p/abc/\n"
        "  wynik: opublikowane 01.12 07:51: instagram https://www.instagram.com/p/abc/, facebook https://www.facebook.com/1_2\n"
        "- [ ] Opublikuj post „Plan” | kto: ty | kanał: facebook | kiedy: {d}\n"
        "  materiał: posty/{d}-plan/post.md\n"
        "  zaplanowane: {d} 23:59; facebook\n"
        "- [ ] Opublikuj post „Szkic” | kto: ty | kanał: facebook | kiedy: {d}\n"
        "  materiał: posty/{d}-szkic/post.md\n\n## Wyniki i wnioski\n")


for _n in [n for n in dir(tp.Publikacja) if n.startswith("test_")]:
    setattr(PlanIAnulowanie, _n, None)            # testy bazy biegną w test_publikacja


class OknoIMigracja(Serwer):
    def setUp(self):
        super().setUp()
        write(os.path.join(self.folder, "kampanie", "zima.md"), KAMP.format(d=TODAY))
        self.dirs = {k: os.path.join(self.folder, "posty", "%s-%s" % (TODAY, k)) for k in ("wyslany", "plan", "szkic")}
        for d in self.dirs.values():
            warianty(d)
        self.pid = self.data()["projects"][0]["id"]
        self.t = {t["title"]: t for t in self.data()["tasks"]}

    def get(self, path, headers=None):
        import http.client
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        try:
            conn.request("GET", path, headers=headers or {})
            r = conn.getresponse()
            return r.status, dict(r.getheaders()), r.read()
        finally:
            conn.close()

    def q(self, title):
        return "project=%s&date=%s&kod=&id=%s" % (self.pid, TODAY, quote(self.t[title]["id"]))

    def test_migracja_tylko_przenosi(self):
        before = {k: files(d) for k, d in self.dirs.items()}
        done = server.migrate_sent()
        self.assertEqual(sorted(os.path.basename(f) for _, f, _ in done), sorted([TODAY + "-plan", TODAY + "-wyslany"]))
        for k in ("wyslany", "plan"):
            d, after = wyslane.read(self.dirs[k]), files(self.dirs[k])
            self.assertEqual(wyslane.variant_files(self.dirs[k]), [])
            self.assertEqual(sorted(before[k].values()), sorted(v for p, v in after.items() if not p.endswith("warianty.md")))
            with open(os.path.join(self.dirs[k], d["archiwum"], "warianty.md"), encoding="utf-8") as f:
                self.assertEqual(f.read(), SEKCJA)
        w = wyslane.read(self.dirs["wyslany"])
        self.assertEqual((w["stan"], w["czas"][5:], sorted(w["linki"])), ("opublikowane", "12-01 07:51", ["facebook", "instagram"]))
        self.assertEqual(wyslane.read(self.dirs["plan"])["stan"], "zaplanowane")
        self.assertEqual(files(self.dirs["szkic"]), before["szkic"])                    # niewysłany: bez zmian
        self.assertIsNone(wyslane.read(self.dirs["szkic"]))
        snap = {k: files(d) for k, d in self.dirs.items()}
        self.assertEqual(server.migrate_sent(), [])                                    # drugi raz nic nie robi
        self.assertEqual({k: files(d) for k, d in self.dirs.items()}, snap)

    def test_okno_wyslanego_bez_wariantow(self):
        status, _, body = self.request("GET", "/api/reklama/tekst?" + self.q("Opublikuj post „Wysłany”"))
        self.assertEqual(status, 200)
        j = json.loads(body)
        self.assertEqual(j["sent"]["stan"], "opublikowane")
        self.assertNotIn("## Warianty", j["text"])
        self.assertTrue(j["ver"]["grafika"])
        status, _, body = self.request("GET", "/api/post/warianty?project=%s&date=%s&id=%s"
                                       % (self.pid, TODAY, quote(self.t["Opublikuj post „Wysłany”"]["id"])))
        self.assertEqual(json.loads(body)["variants"], [])
        status, _, body = self.request("GET", "/api/reklama/tekst?" + self.q("Opublikuj post „Szkic”"))
        self.assertIsNone(json.loads(body)["sent"])                                    # niewysłany: warianty zostają
        self.assertEqual(len(wyslane.variant_files(self.dirs["szkic"])), 3)
        server.migrate_sent()                                                          # plan: zapis przy starcie panelu
        status, _, body = self.request("GET", "/api/wyniki/os?project=" + self.pid)
        sent = json.loads(body)["wyslane"]
        self.assertEqual(sent[self.t["Opublikuj post „Wysłany”"]["id"]]["stan"], "opublikowane")
        self.assertEqual(sent[self.t["Opublikuj post „Plan”"]["id"]]["stan"], "zaplanowane")
        self.assertNotIn(self.t["Opublikuj post „Szkic”"]["id"], sent)

    def test_plan_usuniety_z_wiersza_oddaje_warianty(self):
        server.migrate_sent()
        path = os.path.join(self.folder, "kampanie", "zima.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        write(path, text.replace("  zaplanowane: %s 23:59; facebook\n" % TODAY, ""))
        server.data_invalidate()
        status, _, body = self.request("GET", "/api/reklama/tekst?" + self.q("Opublikuj post „Plan”"))
        self.assertIsNone(json.loads(body)["sent"])
        self.assertEqual(len(wyslane.variant_files(self.dirs["plan"])), 3)
        self.assertIn("## Warianty", json.loads(body)["text"])

    @unittest.skipIf(Image is None, "brak Pillow")
    def test_podglad_zmniejszony_z_cache(self):
        d = self.dirs["szkic"]
        write(os.path.join(d, "grafika.png"), png())
        write(os.path.join(d, "wariant-1.png"), png(color=(0, 90, 200)))
        url = "/api/reklama/grafika?" + self.q("Opublikuj post „Szkic”")
        status, h, raw = self.get(url + "&rozmiar=720&v=abc")
        self.assertEqual((status, h["Content-Type"]), (200, "image/jpeg"))
        self.assertEqual(h["Cache-Control"], "private, max-age=31536000, immutable")
        im = Image.open(io.BytesIO(raw))
        self.assertEqual((im.format, im.width, im.height), ("JPEG", 720, 900))
        self.assertLess(len(raw), os.path.getsize(os.path.join(d, "grafika.png")))
        status, h2, _ = self.get(url + "&rozmiar=720", headers={"If-None-Match": h["ETag"]})
        self.assertEqual((status, h2["Cache-Control"]), (304, "private, no-cache"))
        status, h3, _ = self.get(url)                                       # bez rozmiaru: pełny PNG
        self.assertEqual((h3["Content-Type"], h3["Cache-Control"]), ("image/png", "no-store"))
        # zmiana pliku: nowy podgląd (inny ETag), stary znika z pamięci podręcznej
        write(os.path.join(d, "grafika.png"), png(540, 540))
        os.utime(os.path.join(d, "grafika.png"), ns=(1, 2))
        status, h4, _ = self.get(url + "&rozmiar=720&v=def")
        self.assertNotEqual(h4["ETag"], h["ETag"])
        self.assertEqual(len([n for n in os.listdir(os.path.join(d, ".podglad")) if n.startswith("grafika.png-720-")]), 1)
        # miniatura wariantu z /api/media/plik; pobranie zostaje pełnym plikiem
        m = "/api/media/plik?project=%s&path=%s" % (self.pid, quote("posty/%s-szkic/wariant-1.png" % TODAY))
        status, h5, _ = self.get(m + "&rozmiar=240&v=1")
        self.assertEqual((status, h5["Content-Type"]), (200, "image/jpeg"))
        status, h6, _ = self.get(m + "&rozmiar=240&pobierz=1")
        self.assertEqual(h6["Content-Type"], "image/png")
        status, _, body = self.request("GET", "/api/media?project=" + self.pid)
        self.assertNotIn(".podglad", body)                                             # pamięć podręczna nie jest medium


class Panel(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(os.path.dirname(server.__file__), "panel.html"), encoding="utf-8") as f:
            self.html = f.read()

    def test_okno_wyslanego_bez_wyboru_wariantow(self):
        h = self.html
        self.assertIn("const VV=SN?null:OS.vr[t.id]", h)                               # wysłany: bez wariantów
        self.assertIn("LIVE&&X&&!SN){OS.vr[t.id]=null;fetch('/api/post/warianty", h)  # i bez ich pobierania
        self.assertIn("okpSent(t,SN)", h)
        self.assertIn("data-pub=\"cancel\" data-id=\"'+esc(t.id)+'\" data-k=\"okpcancel\">Anuluj plan", h)
        self.assertIn("(sb&&!SN?okpSendBox(t):'')", h)

    def test_podglady_zmniejszone_ze_stalym_adresem(self):
        h = self.html
        self.assertIn("'&rozmiar=720&v='+encodeURIComponent(SV.grafika", h)
        self.assertIn("&rozmiar=240&v='+v.at+'\" alt=\"\" loading=\"lazy\"", h)
        self.assertIn("class=\"os-th\" loading=\"lazy\"", h)                            # miniatura na osi czasu
        self.assertNotIn("img='/api/reklama/grafika?'+q+vb", h)                          # dawny adres pełnego PNG


if __name__ == "__main__":
    unittest.main()
