"""„Wyślij wszystkie” (właściciel 4.12, na razie tylko Meta): przycisk i potwierdzenie z połączonymi kanałami Meta,
domyślnie „Teraz” dla publikacji na dziś, połączenie z postem i odczyt wyników od razu po publikacji, obraz 4:5 dla
Instagrama (wariant albo przycięty środek 9:16), jedno ponowienie przy błędzie przejściowym Graph API (kod 1, 2),
„Usuń treść” tylko przenosi folder posta do stare/. Bez sieci: Graph API na atrapie."""
import datetime
import io
import json
import os
import shutil
import threading
import time
import unittest
import urllib.parse

import test_publikacja as tp
from test_okno_publikacji import DATY, JS_BASE, NODE, js_fn, run_js
from wspolne import Baza

import kontrola  # noqa: E402
import projekt  # noqa: E402
import publikacja  # noqa: E402
import server  # noqa: E402
import wyniki  # noqa: E402
import wyniki_meta  # noqa: E402

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None

TODAY = datetime.date.today().isoformat()
HTML = open(os.path.join(os.path.dirname(server.__file__), "panel.html"), encoding="utf-8").read()


def png916(path, w=1080, h=1920):
    """Grafika 9:16: górne i dolne 285 px czerwone (tło), środek niebieski (treść marki)."""
    im = Image.new("RGB", (w, h), (220, 20, 20))
    im.paste((20, 20, 220), (0, 285, w, h - 285))
    im.save(path)


def png45(path, color=(20, 200, 20)):
    Image.new("RGB", (1080, 1350), color).save(path)


# ---------- okno publikacji (node) ----------
@unittest.skipUnless(NODE, "brak node")
class Okno(unittest.TestCase):
    T = {"id": "a", "project": "p", "title": "Opublikuj post i story „Promocja”", "kind": "publikacja",
         "channel": "instagram, facebook, instagram story", "date": "2026-11-30", "detail": {}}
    NAMES = DATY + ("osTyp", "okpChans", "pubDef", "okpWhen", "okpAct", "okpOn", "okpHow", "okpWarn", "okpSendBox",
                    "OKP_META", "okpMeta", "okpAllBox")

    def js(self, body, connected=("facebook", "instagram")):
        return run_js(JS_BASE + "const OKP={send:'',step:0,sel:{},when:{},more:{},edv:{},all:'a'};CONNECTED=%s;"
                      % json.dumps(list(connected)) + "".join(js_fn(n) for n in self.NAMES) + body)

    def test_potwierdzenie_z_kanalami_meta(self):
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(self.T))
        self.assertIn("Wysłać teraz na: Instagram, Facebook?", h)
        self.assertIn("Story: ręcznie", h)
        self.assertIn("Kopiuj obraz story", h)
        self.assertIn('data-okpallgo="a"', h)
        self.assertIn(">Wyślij teraz<", h)
        # TikTok i LinkedIn bez zmian: ręcznie
        t = dict(self.T, channel="facebook, instagram, tiktok, linkedin")
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(t))
        self.assertIn("Wysłać teraz na: Facebook, Instagram?", h)
        self.assertIn("ręcznie: TikTok, LinkedIn", h)
        # niepołączony Instagram: tylko Facebook, Instagram ręcznie
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(self.T), ("facebook",))
        self.assertIn("Wysłać teraz na: Facebook?", h)
        self.assertIn("ręcznie: Instagram", h)
        # nic połączonego: bez „Potwierdź”
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(self.T), ())
        self.assertIn("nie są połączone", h)
        self.assertNotIn("data-okpallgo", h)

    def test_przycisk_obok_wyslij_i_publikacja_teraz(self):
        m = js_fn("osModal")
        i = m.index('data-okpsend="')
        self.assertIn("Wyślij wszystkie", m[i:i + 900])
        self.assertIn("okpAllBox(t)", m)
        go = js_fn("okpGoAll")
        self.assertIn("'/api/publikacja/plan'", go)
        self.assertIn("now:true", go)
        self.assertIn("okpWatch(t)", go)
        self.assertNotIn("/api/reklama/draft", go)                 # tylko publikacja, bez szkiców i reklam

    def test_domyslnie_teraz_dla_dzis(self):
        out = self.js("console.log(JSON.stringify([%s].map(t=>okpWhen(t).mode)))" % ",".join(json.dumps(x) for x in (
            dict(self.T, id="dzis"), dict(self.T, id="wczoraj", date="2026-11-28"), dict(self.T, id="jutro", date="2026-12-01"),
            dict(self.T, id="plan", detail={"scheduled": "2026-11-30 18:00; facebook"}))))
        self.assertEqual(out, ["now", "now", "plan", "plan"])
        h = self.js("OKP.send='a';OKP.step=1;D.tasks=[T];console.log(JSON.stringify(okpSendBox(T)))".replace("T", json.dumps(self.T)))
        self.assertIn('data-okpmode="now" aria-pressed="true"', h)
        self.assertIn("opublikuj teraz", h)

    def test_polaczenie_po_wyslaniu_i_tresc(self):
        m = js_fn("osModal")
        self.assertIn("Połączenie: <span class=\"lz green\">połączono", m)
        self.assertIn("SN.linki", m)
        self.assertIn("Połącz z postem", m)                        # zostaje dla postów wysłanych poza panelem
        self.assertNotIn("Porozmawiaj o poście", m)
        for x in ("Kopiuj tekst", "Kopiuj obrazek", "Usuń treść", "Opis posta", "grp('rc','Recenzja'", "grp('pl','Połączenie'",
                  "grp('wy','Wyniki'"):
            self.assertIn(x, m)
        w = js_fn("okpWatch")
        self.assertIn("osLoad(x.project,true,id)", w)
        self.assertIn("'/api/post/usun'", HTML)
        self.assertIn("a.grafika===v.grafika&&a.story===v.story", HTML)   # kontrola od nowa po zmianie pliku


# ---------- Publisher: Instagram 4:5, ponowienie, połączenie po publikacji ----------
class Graf(tp.Api):
    """Atrapa Graph API: błąd kodu 1 na zdjęciu Facebooka przez fail1 wywołań."""

    def __init__(self):
        super().__init__()
        self.fail1 = 0

    def __call__(self, method, url, headers=None, body=None, timeout=120):
        if url.endswith("/111/photos") and self.fail1:
            self.fail1 -= 1
            self.calls.append((method, url, headers or {}, body))
            return 500, {}, json.dumps({"error": {"message": "An unknown error has occurred.", "code": 1,
                                                  "type": "OAuthException"}}).encode("utf-8")
        return super().__call__(method, url, headers, body, timeout)


@unittest.skipIf(Image is None, "brak Pillow")
class Wysylka(tp.Publikacja):
    def setUp(self):
        super().setUp()
        self.api = Graf()
        self.pub.http = self.api
        self.pf = os.path.join(self.folder, "posty", "2026-11-21-start")
        png916(os.path.join(self.pf, "grafika.png"))
        self.after = []
        self.pub.after = lambda t: self.after.append(t["id"])
        self.connect()
        publikacja.PUBLIC_URL, self._url = "https://panel.example", publikacja.PUBLIC_URL
        publikacja.RETRY_WAIT, self._wait = 0, publikacja.RETRY_WAIT

    def tearDown(self):
        publikacja.PUBLIC_URL, publikacja.RETRY_WAIT = self._url, self._wait
        super().tearDown()

    def plan_now(self, chans):
        t = self.task()
        return self.pub.plan({"id": t["id"], "title": t["title"], "channels": chans, "now": True})

    def test_instagram_9x16_przyciety_do_4x5(self):
        self.assertEqual(self.plan_now(["instagram", "facebook"]), (200, ""))
        with Image.open(os.path.join(self.pf, ".instagram.jpg")) as im:
            self.assertEqual(im.size, (1080, 1350))
            r, g, b = im.convert("RGB").getpixel((540, 3))              # górny pas tła (285 px) odcięty
            self.assertGreater(b, r)
        t = self.task()
        self.assertEqual(t["state"], "done")
        self.assertEqual(self.after, [t["id"]])                        # połączenie: wyniki z API od razu
        self.assertIn("https://www.instagram.com/p/abc/", t["detail"]["result"])
        self.assertIn("https://www.facebook.com/111_9", t["detail"]["result"])
        res = kontrola.check_post(self.pf, "instagram, facebook")
        ig = next(x for x in res if x["miejsce"] == "Instagram")
        self.assertIn("przycięty środek 4:5", ig["opis"])

    def test_instagram_wariant_4x5_z_folderu(self):
        shutil.copy(os.path.join(self.pf, "grafika.png"), os.path.join(self.pf, "wariant-1.png"))
        png45(os.path.join(self.pf, "wariant-2.png"))
        png45(os.path.join(self.pf, "wariant-3.png"), (200, 200, 20))
        with open(os.path.join(self.pf, "post.md"), "a", encoding="utf-8") as f:
            f.write("\n## Warianty\n\n### Wariant 1 · Rysunek · Prezent (9:16, post i Reels)\n\nA\n\n"
                    "### Wariant 2 · Rysunek · Prezent (4:5)\n\nA\n\n### Wariant 3 · Zdjęcie · Inne (4:5)\n\nB\n")
        self.assertEqual(kontrola.ig_source(self.pf, os.path.join(self.pf, "grafika.png"))[1], "wariant")
        self.assertEqual(self.plan_now(["instagram"]), (200, ""))
        with Image.open(os.path.join(self.pf, ".instagram.jpg")) as im:
            self.assertEqual(im.size, (1080, 1350))
            r, g, b = im.convert("RGB").getpixel((540, 600))
            self.assertGreater(g, 150)                                  # wariant-2 (zielony), nie wariant-3
            self.assertLess(r, 100)

    def test_ponowienie_przy_kodzie_1(self):
        self.api.fail1 = 1
        self.assertEqual(self.plan_now(["facebook"]), (200, ""))
        self.assertEqual(sum(1 for c in self.api.calls if c[1].endswith("/111/photos")), 2)
        self.assertEqual(self.task()["state"], "done")
        self.assertEqual(len(self.after), 1)

    def test_drugi_blad_kodu_1_czytelny_bez_polaczenia(self):
        self.api.fail1 = 2
        self.plan_now(["facebook"])
        self.assertEqual(sum(1 for c in self.api.calls if c[1].endswith("/111/photos")), 2)   # tylko jedno ponowienie
        t = self.task()
        self.assertEqual(t["state"], "todo")
        self.assertIn("chwilowy błąd po stronie Meta (kod 1", t["detail"]["left"])
        self.assertEqual(self.after, [])


for _n in [n for n in dir(tp.Publikacja) if n.startswith("test_")]:
    setattr(Wysylka, _n, None)                    # testy bazy biegną w test_publikacja


class OdczytWynikow(unittest.TestCase):
    """„facebook: błąd 1: An unknown error has occurred.” z odczytu wyników Reels: jedno ponowienie, potem błąd
    przejściowy bez zatrzymania odczytu; stare wpisy z „stop” wracają do odczytu."""

    def test_graph_ponawia_i_nie_zatrzymuje(self):
        calls = []

        def http(method, url, headers=None, body=None, timeout=120):
            calls.append(url)
            if len(calls) == 1:
                return 500, {}, json.dumps({"error": {"code": 1, "message": "An unknown error has occurred."}}).encode()
            return 200, {}, b'{"data": []}'
        self.assertEqual(wyniki_meta.graph("1/video_insights", {"access_token": "x"}, http), {"data": []})
        self.assertEqual(len(calls), 2)
        bad = lambda *a, **k: (500, {}, json.dumps({"error": {"code": 2, "message": "Service unavailable"}}).encode())
        with self.assertRaises(wyniki_meta.TransientError) as e:
            wyniki_meta.graph("1/video_insights", {"access_token": "x"}, bad)
        self.assertIn("chwilowy błąd", str(e.exception))
        self.assertTrue(wyniki._transient("błąd 1: An unknown error has occurred."))
        self.assertTrue(wyniki._transient(str(e.exception)))
        self.assertFalse(wyniki._transient("post nie istnieje (usunięty?)"))

    def test_metryki_po_jednej_przy_kodzie_1(self):
        def http(method, url, headers=None, body=None, timeout=120):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            if "," in q["metric"][0]:
                return 500, {}, json.dumps({"error": {"code": 1, "message": "An unknown error has occurred."}}).encode()
            name = q["metric"][0]
            if name != "blue_reels_play_count":
                return 400, {}, json.dumps({"error": {"code": 100, "message": "invalid metric"}}).encode()
            return 200, {}, json.dumps({"data": [{"name": name, "values": [{"value": 758}]}]}).encode()
        bad = set()
        out = wyniki_meta.insights("9", "video_insights", wyniki_meta.FB_VIDEO_METRICS, "x", bad, http)
        self.assertEqual(out, {"blue_reels_play_count": 758})


# ---------- serwer: odczyt wyników po publikacji, „Usuń treść” ----------
KAMP = ("# Kampania: Zima\n\n- stan: w toku\n\n## Harmonogram\n"
        "- [ ] Opublikuj post „Promocja” | kto: ty | kanał: instagram, facebook | kiedy: {d}\n"
        "  materiał: posty/{d}-promocja/post.md\n"
        "  zaplanowane: {d} 23:59; facebook\n"
        "- [x] Opublikuj post „Wysłany” | kto: ty | kanał: facebook | kiedy: {d}\n"
        "  materiał: posty/{d}-wyslany/post.md\n"
        "  wynik: opublikowane 01.12 07:51: facebook https://www.facebook.com/1_2\n\n## Wyniki i wnioski\n")


class UsunTresc(Baza):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.folder, "kampanie"), exist_ok=True)
        with open(os.path.join(self.folder, "kampanie", "zima.md"), "w", encoding="utf-8") as f:
            f.write(KAMP.format(d=TODAY))
        self.files = {}
        for name in ("promocja", "wyslany"):
            d = os.path.join(self.folder, "posty", "%s-%s" % (TODAY, name))
            os.makedirs(os.path.join(d, "zrodla"))
            for rel, data in (("post.md", "# Post\n\n## Post\n\nTekst.\n"), ("grafika.png", "PNG"), ("zrodla/a.html", "<p>")):
                with open(os.path.join(d, rel), "w", encoding="utf-8") as f:
                    f.write(data)
            self.files[name] = sorted(os.path.relpath(os.path.join(r, n), d) for r, _, ns in os.walk(d) for n in ns)
        data, _ = server.load_projects(resolve=False)
        self.pid = data["projects"][0]["id"]
        self.t = {t["title"]: t for t in data["tasks"] if t.get("kind") == "publikacja"}

    def test_usun_tylko_przenosi_i_anuluje(self):
        t = self.t["Opublikuj post „Promocja”"]
        res = server.post_remove({"project": self.pid, "id": t["id"]})
        self.assertEqual(res[0], 200, res)
        src = os.path.join(self.folder, "posty", "%s-promocja" % TODAY)
        dest = os.path.join(self.folder, "stare", "posty", "%s-promocja" % TODAY)
        self.assertFalse(os.path.exists(src))
        self.assertEqual(sorted(os.path.relpath(os.path.join(r, n), dest) for r, _, ns in os.walk(dest) for n in ns),
                         self.files["promocja"])                       # nic nie skasowane
        self.assertEqual(res[2]["moved"], os.path.join("stare", "posty", "%s-promocja" % TODAY))
        with open(os.path.join(self.folder, "kampanie", "zima.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertIn("- [-] Opublikuj post „Promocja” | kto: ty | kanał: instagram, facebook | kiedy: %s | anulowano: %s"
                      " | powód: usunięte przez właściciela" % (TODAY, TODAY), text)
        self.assertNotIn("zaplanowane:", text)                         # plan znika: pętla niczego nie wyśle
        # drugi post o tej samej nazwie w stare/: nowa nazwa, stary zostaje
        os.makedirs(src)
        with open(os.path.join(src, "post.md"), "w", encoding="utf-8") as f:
            f.write("# Post\n")
        path = os.path.join(self.folder, "kampanie", "zima.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("\n## Wyniki", "- [ ] Opublikuj post „Druga” | kto: ty | kanał: facebook | kiedy: %s\n"
                                 "  materiał: posty/%s-promocja/post.md\n\n## Wyniki" % (TODAY, TODAY)))
        server.data_invalidate()
        data, _ = server.load_projects(resolve=False)
        t2 = next(x for x in data["tasks"] if x["title"] == "Opublikuj post „Druga”")
        self.assertEqual(server.post_remove({"project": self.pid, "id": t2["id"]})[0], 200)
        self.assertTrue(os.path.isdir(dest + "-2"))
        self.assertTrue(os.path.isfile(os.path.join(dest, "grafika.png")))

    def test_opublikowanego_nie_rusza(self):
        t = self.t["Opublikuj post „Wysłany”"]
        code, err = server.post_remove({"project": self.pid, "id": t["id"]})[:2]
        self.assertEqual(code, 409)
        self.assertIn("już opublikowany", err)
        self.assertTrue(os.path.isdir(os.path.join(self.folder, "posty", "%s-wyslany" % TODAY)))
        self.assertFalse(os.path.exists(os.path.join(self.folder, "stare")))
        self.assertEqual(server.post_remove({"project": self.pid, "id": "nie-ma"})[0], 404)

    def test_wyniki_czytane_od_razu_po_publikacji(self):
        calls = []

        class W:
            def organic_tick(self, data, index, only=""):
                calls.append(only)
        old = server.get_wyniki
        server.get_wyniki = lambda: W()
        try:
            server._read_results_now({"id": "abc"})
            for _ in range(50):
                if calls:
                    break
                time.sleep(0.05)
        finally:
            server.get_wyniki = old
        self.assertEqual(calls, ["abc"])
        with open(server.__file__, encoding="utf-8") as f:
            src = f.read()
        self.assertIn("_publisher.after = _read_results_now", src)
        self.assertIn('"/api/post/usun": post_remove', src)


if __name__ == "__main__":
    unittest.main()
