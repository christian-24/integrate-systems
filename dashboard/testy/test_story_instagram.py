"""Story z panelu (właściciel 4.12: „Nie mogę story zaznaczyć”): relacja na Instagramie przez Graph API (kontener
media_type=STORIES z grafika-story.png jako JPEG 1080×1920, media_publish), relacja strony na Facebooku
(/photo_stories), plan z kanałem story, link i stan w stan.json, kanał Story w oknie „Wyślij” i „Wyślij wszystkie”.
Bez sieci: Graph API na atrapie."""
import datetime
import json
import os
import unittest
import urllib.parse

import test_publikacja as tp
from test_okno_publikacji import DATY, JS_BASE, NODE, js_fn, run_js

import kontrola  # noqa: E402
import publikacja  # noqa: E402
import server  # noqa: E402
import wyslane  # noqa: E402

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    Image = None


def form(body):
    return {k: v[0] for k, v in urllib.parse.parse_qs((body or b"").decode("utf-8", "replace")).items()}


class Graf(tp.Api):
    """Atrapa Graph API z relacjami: kontener STORIES na Instagramie i photo_stories strony."""

    def __init__(self):
        super().__init__()
        self.story_status = "FINISHED"
        self.fail_story = False
        self.fail_fbstory = False

    def __call__(self, method, url, headers=None, body=None, timeout=120):
        ok = lambda d: (200, {}, json.dumps(d).encode("utf-8"))
        if url.endswith("/555/media") and form(body).get("media_type") == "STORIES":
            self.calls.append((method, url, headers or {}, body))
            if self.fail_story:
                return 400, {}, json.dumps({"error": {"message": "Invalid image", "code": 9004}}).encode("utf-8")
            return ok({"id": "s1"})
        if "/s1?" in url:
            self.calls.append((method, url, headers or {}, body))
            return ok({"status_code": self.story_status})
        if url.endswith("/555/media_publish") and form(body).get("creation_id") == "s1":
            self.calls.append((method, url, headers or {}, body))
            return ok({"id": "sm1"})
        if "/sm1?" in url:
            self.calls.append((method, url, headers or {}, body))
            return ok({"permalink": "https://www.instagram.com/stories/opisarnia/sm1/"})
        if url.endswith("/111/photos") and b'name="published"\r\n\r\nfalse' in (body or b""):
            self.calls.append((method, url, headers or {}, body))
            return ok({"id": "88"})
        if url.endswith("/111/photo_stories"):
            self.calls.append((method, url, headers or {}, body))
            if self.fail_fbstory:
                return 403, {}, json.dumps({"error": {"message": "Permissions error", "code": 200}}).encode("utf-8")
            return ok({"success": True, "post_id": "111_77"})
        return super().__call__(method, url, headers, body, timeout)


@unittest.skipIf(Image is None, "brak Pillow")
class Story(tp.Publikacja):
    def setUp(self):
        super().setUp()
        self.api = Graf()
        self.pub.http = self.api
        self.pf = os.path.join(self.folder, "posty", "2026-11-21-start")
        Image.new("RGB", (1080, 1350), (20, 200, 20)).save(os.path.join(self.pf, "grafika.png"))
        self.story_png()
        self.after = []
        self.pub.after = lambda t: self.after.append(t["id"])
        self.connect()
        publikacja.PUBLIC_URL, self._url = "https://panel.example", publikacja.PUBLIC_URL
        publikacja.RETRY_WAIT, self._wait = 0, publikacja.RETRY_WAIT

    def tearDown(self):
        publikacja.PUBLIC_URL, publikacja.RETRY_WAIT = self._url, self._wait
        super().tearDown()

    def story_png(self, w=1080, h=1920):
        Image.new("RGB", (w, h), (20, 20, 220)).save(os.path.join(self.pf, "grafika-story.png"))

    def plan(self, chans, now=True, at=""):
        t = self.task()
        return self.pub.plan({"id": t["id"], "title": t["title"], "channels": chans, "now": now, "at": at})

    def state(self):
        with open(os.path.join(self.tmp, "dane", "stan.json"), encoding="utf-8") as f:
            return publikacja.pub_state(json.load(f), self.task())

    def test_story_na_instagramie(self):
        self.assertEqual(self.plan(["instagram", "story"]), (200, ""))
        box = [form(c[3]) for c in self.api.calls if c[1].endswith("/555/media")]
        st = next(b for b in box if b.get("media_type") == "STORIES")
        self.assertTrue(st["image_url"].startswith("https://panel.example/media/"))
        self.assertTrue(st["image_url"].endswith("/.story.jpg"))
        self.assertNotIn("caption", st)                                 # relacja nie ma opisu
        token = st["image_url"].split("/media/")[1].split("/")[0]
        path = self.pub.media_file(token)                               # publiczny adres wskazuje JPEG 1080×1920
        with Image.open(path) as im:
            self.assertEqual((im.format, im.size), ("JPEG", (1080, 1920)))
        self.assertTrue(any(c[1].endswith("/555/media_publish") and form(c[3]).get("creation_id") == "s1"
                            for c in self.api.calls))
        t = self.task()
        self.assertEqual(t["state"], "done")
        self.assertIn("story https://www.instagram.com/stories/opisarnia/sm1/", t["detail"]["result"])
        s = self.state()
        self.assertTrue(s["story"]["ok"])
        self.assertEqual(s["story"]["link"], "https://www.instagram.com/stories/opisarnia/sm1/")
        self.assertTrue(s["instagram"]["ok"])
        self.assertEqual(self.after, [t["id"]])
        d = wyslane.read(self.pf)
        self.assertEqual(d["linki"]["story"], "https://www.instagram.com/stories/opisarnia/sm1/")
        self.assertEqual(d["story"], "grafika-story.png")

    def test_wieksza_grafika_9x16_zmniejszona(self):
        self.story_png(1440, 2560)
        self.assertEqual(self.plan(["story"]), (200, ""))
        with Image.open(os.path.join(self.pf, ".story.jpg")) as im:
            self.assertEqual(im.size, (1080, 1920))
        self.assertEqual(self.task()["state"], "done")

    def test_kontrola_przed_wyslaniem(self):
        os.remove(os.path.join(self.pf, "grafika-story.png"))
        code, msg = self.plan(["story"])
        self.assertEqual(code, 409)
        self.assertIn("brak grafika-story.png", msg)
        self.story_png(1080, 1350)
        code, msg = self.plan(["story"])
        self.assertEqual(code, 409)
        self.assertIn("1080×1350, potrzebne 1080×1920", msg)
        self.assertEqual(kontrola.story_problem(self.pf), msg)
        self.story_png()
        self.assertEqual(kontrola.story_problem(self.pf), "")
        publikacja.PUBLIC_URL = ""
        self.assertIn("PANEL_PUBLIC_URL", self.plan(["story"])[1])
        publikacja.PUBLIC_URL = "https://panel.example"
        fb = self.pub._read("facebook.json", {})
        fb["pages"][0]["ig"] = None                                     # strona bez konta Instagram
        self.pub._write("facebook.json", fb)
        code, msg = self.plan(["story"])
        self.assertEqual(code, 409)
        self.assertIn("konta Instagram", msg)
        self.assertEqual(self.api.calls[-1][1].endswith("/media"), False)   # nic nie poszło do Instagrama

    def test_zaplanowane_ze_story(self):
        self.assertEqual(publikacja.parse_schedule("2026-11-21 10:00; instagram, story")[1], ["instagram", "story"])
        self.assertEqual(self.plan(["story"], now=False, at="2026-11-21 10:00"), (200, ""))
        self.assertEqual(self.task()["detail"]["scheduled"], "2026-11-21 10:00; story")
        self.pub.tick()                                                 # 9:05: jeszcze nie
        self.assertFalse(any("/555/media" in c[1] for c in self.api.calls))
        self.pub.now = lambda: datetime.datetime(2026, 11, 21, 10, 0)
        self.pub.tick()
        t = self.task()
        self.assertEqual(t["state"], "done")
        self.assertIn("story https://www.instagram.com/stories/", t["detail"]["result"])

    def test_blad_story_nie_blokuje_instagrama(self):
        self.api.fail_story = True
        self.assertEqual(self.plan(["instagram", "story"]), (200, ""))
        t = self.task()
        self.assertEqual(t["state"], "todo")
        self.assertIn("story: Story na Instagramie: przygotowanie: błąd 400: Invalid image", t["detail"]["left"])
        self.assertIn("opublikowane już: instagram https://www.instagram.com/p/abc/", t["detail"]["left"])
        s = self.state()
        self.assertFalse(s["story"]["ok"])
        self.assertTrue(s["instagram"]["ok"])
        # ponowna próba: Instagram nie wychodzi drugi raz, tylko story
        self.api.fail_story = False
        n = sum(1 for c in self.api.calls if c[1].endswith("/555/media"))
        self.assertEqual(self.plan(["instagram", "story"]), (200, ""))
        self.assertEqual(sum(1 for c in self.api.calls if c[1].endswith("/555/media")), n + 1)
        self.assertEqual(self.task()["state"], "done")

    def test_story_nie_przetworzone(self):
        self.api.story_status = "ERROR"
        self.plan(["story"])
        self.assertIn("Instagram nie przetworzył grafiki story", self.task()["detail"]["left"])
        self.assertFalse(any(c[1].endswith("/555/media_publish") for c in self.api.calls))

    def test_story_na_facebooku(self):
        self.assertEqual(self.plan(["fbstory"]), (200, ""))
        ph = next(c for c in self.api.calls if c[1].endswith("/111/photos"))
        self.assertIn(b'name="published"\r\n\r\nfalse', ph[3])
        self.assertIn(b"Content-Type: image/jpeg", ph[3])
        ps = next(c for c in self.api.calls if c[1].endswith("/111/photo_stories"))
        self.assertEqual(form(ps[3]), {"photo_id": "88", "access_token": "TOKEN-STRONY"})
        t = self.task()
        self.assertEqual(t["state"], "done")
        self.assertIn("fbstory https://www.facebook.com/111_77", t["detail"]["result"])
        self.assertEqual(self.state()["fbstory"]["link"], "https://www.facebook.com/111_77")
        self.api.fail_fbstory = True
        self.assertIn("Story na Facebooku: publikacja: błąd 403", str(self._fb_error()))

    def _fb_error(self):
        try:
            self.pub._fbstory(self.task(), self.pf, {})
        except publikacja.ApiError as e:
            return e
        return None

    def test_wyslane_linki_story_z_wyniku(self):
        r = "opublikowane 21.11 09:05: instagram https://www.instagram.com/p/abc/, story https://www.instagram.com/stories/opisarnia/sm1/"
        links = {m.group(1): m.group(2) for m in wyslane.LINK.finditer(r)}
        self.assertEqual(links["story"], "https://www.instagram.com/stories/opisarnia/sm1/")

    def test_serwer_podaje_stan_grafiki_story(self):
        self.assertEqual(server.story_problem(self.pf), "")
        self.assertIn("brak posta", server.story_problem(None))
        os.remove(os.path.join(self.pf, "grafika-story.png"))
        self.assertIn("brak grafika-story.png", server.story_problem(self.pf))
        with open(server.__file__, encoding="utf-8") as f:
            src = f.read()
        self.assertIn('"storyProblem": story_problem(folder)', src)


for _n in [n for n in dir(tp.Publikacja) if n.startswith("test_")]:
    setattr(Story, _n, None)                      # testy bazy biegną w test_publikacja


# ---------- okno publikacji (node) ----------
@unittest.skipUnless(NODE, "brak node")
class Okno(unittest.TestCase):
    T = {"id": "a", "project": "p", "title": "Opublikuj post i story „Promocja”", "kind": "publikacja",
         "channel": "instagram, facebook, instagram story", "date": "2026-11-30", "detail": {}}
    NAMES = DATY + ("osTyp", "okpChans", "pubDef", "okpWhen", "okpAct", "okpOn", "okpHow", "okpWarn", "okpSendBox",
                    "OKP_META", "okpMeta", "okpAllBox")

    def js(self, body, connected=("facebook", "instagram", "story", "fbstory"), problem="", step=1, all_=""):
        x = "null" if problem is None else json.dumps({"text": "", "storyProblem": problem})
        return run_js(JS_BASE + "const OKP={send:'a',step:%d,sel:{},when:{},more:{},edv:{},all:%s};CONNECTED=%s;OS.txt={a:%s};"
                      % (step, json.dumps(all_), json.dumps(list(connected)), x)
                      + "".join(js_fn(n) for n in self.NAMES) + body)

    def chans(self, t=None, **kw):
        return {c["k"]: c for c in self.js("console.log(JSON.stringify(okpChans(%s)))" % json.dumps(t or self.T), **kw)}

    def test_story_do_zaznaczenia_i_domyslnie_wlaczone(self):
        L = self.chans()
        self.assertEqual(L["story"]["how"], "plan")
        self.assertFalse(L["story"].get("off"))
        h = self.js("D.tasks=[T];console.log(JSON.stringify(okpSendBox(T)))".replace("T", json.dumps(self.T)))
        i = h.index('data-okpch="story"')
        self.assertNotIn("disabled", h[i:i + 40])
        self.assertIn("checked", h[i:i + 40])
        self.assertIn("<b>Story</b></label><small>opublikuj teraz</small>", h)
        self.assertIn("Naklejki z linkiem API nie dodaje; link do strony jest w treści grafiki.", h)

    def test_zaplanuj_na(self):
        t = dict(self.T, date="2026-12-02")
        h = self.js("D.tasks=[T];console.log(JSON.stringify(okpSendBox(T)))".replace("T", json.dumps(t)))
        self.assertIn("<b>Story</b></label><small>zaplanuj na 2026-12-02, 08:00</small>", h)
        h = self.js("D.tasks=[T];console.log(JSON.stringify(okpSendBox(T)))".replace("T", json.dumps(t)), step=2)
        self.assertIn("<li><b>Story</b><small>zaplanuj na 2026-12-02, 08:00</small></li>", h)
        self.assertIn("Naklejki z linkiem", h)

    def test_bez_story_w_kanale_wylaczone(self):
        t = dict(self.T, channel="instagram, facebook")
        L = self.chans(t)
        self.assertTrue(L["story"]["off"])
        h = self.js("D.tasks=[T];console.log(JSON.stringify(okpSendBox(T)))".replace("T", json.dumps(t)))
        i = h.index('data-okpch="story"')
        self.assertNotIn("checked", h[i:i + 40])
        self.assertNotIn("Naklejki z linkiem", h)
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(t), all_="a")
        self.assertIn("Wysłać teraz na: Instagram, Facebook?", h)      # „Wyślij wszystkie” tylko z pola kanał:

    def test_story_recznie_gdy_brak_grafiki_albo_polaczenia(self):
        L = self.chans(problem="Story: grafika-story.png ma 1080×1350, potrzebne 1080×1920")
        self.assertEqual(L["story"]["how"], "manual")
        self.assertIn("1080×1350", L["story"]["note"])
        L = self.chans(connected=("facebook",))
        self.assertEqual(L["story"]["how"], "manual")
        self.assertIn("Instagram niepołączony", L["story"]["note"])
        L = self.chans(problem=None)                                    # tekst posta jeszcze się wczytuje
        self.assertEqual(L["story"]["how"], "manual")

    def test_wyslij_wszystkie_ze_story(self):
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(self.T), all_="a")
        self.assertIn("Wysłać teraz na: Instagram, Facebook, Story?", h)
        self.assertNotIn("Kopiuj obraz story", h)
        self.assertIn("Naklejki z linkiem API nie dodaje", h)
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(self.T), all_="a",
                    problem="Story: brak grafika-story.png (1080×1920)")
        self.assertIn("Wysłać teraz na: Instagram, Facebook?", h)
        self.assertIn("Story: ręcznie", h)
        self.assertIn("Kopiuj obraz story", h)

    def test_facebook_story(self):
        t = dict(self.T, channel="facebook, facebook story")
        L = self.chans(t)
        self.assertEqual((L["fbstory"]["name"], L["fbstory"]["how"]), ("Facebook Story", "plan"))
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(t), all_="a")
        self.assertIn("Wysłać teraz na: Facebook, Facebook Story?", h)

    def test_panel_story_w_planie_i_polaczeniu(self):
        with open(os.path.join(os.path.dirname(server.__file__), "panel.html"), encoding="utf-8") as f:
            html = f.read()
        self.assertIn("story:'Story',fbstory:'Facebook Story'", html)  # parseSched zachowuje kanał story
        self.assertIn("c!=='instagram'&&c!=='story'||p.instagram", html)


if __name__ == "__main__":
    unittest.main()
