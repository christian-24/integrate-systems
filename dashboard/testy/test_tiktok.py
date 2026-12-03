"""TikTok: logowanie (konta.py), osobny film na TikToka i wysyłka przez Content Posting API (publikacja.py, tiktok.py),
na atrapie API, bez sieci."""
import datetime
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.parse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "standard"))
import konta  # noqa: E402
import projekt  # noqa: E402
import publikacja  # noqa: E402
import tiktok  # noqa: E402

NOW = datetime.datetime(2026, 12, 3, 7, 55)
KAMPANIA = """# Kampania: Filmy

- stan: w toku
- kanały: instagram, tiktok

## Harmonogram
- [ ] Opublikuj film „SQ7” | kto: ty | kanał: reels, instagram, tiktok | kiedy: 2026-12-03

## Wyniki i wnioski
"""
POST = "# SQ7\n\n## Instagram\nOpis IG\n\n## TikTok\nOpis TikTok #detailing\n"


class Api:
    """Atrapa TikTok API v2 (OAuth, profil, start wysyłki, części filmu, stan)."""

    def __init__(self):
        self.calls = []
        self.privacy = ["PUBLIC_TO_EVERYONE", "SELF_ONLY"]
        self.status = []

    def __call__(self, method, url, headers=None, body=None, timeout=120):
        self.calls.append((method, url, headers or {}, body))
        ok = lambda d: (200, {}, json.dumps({"data": d, "error": {"code": "ok", "message": ""}}).encode("utf-8"))
        if url == tiktok.API + "/oauth/token/":
            form = urllib.parse.parse_qs(body.decode())
            assert form["client_key"] == ["klucz12345"] and form["client_secret"] == ["sekret-tt-1"]
            if form["grant_type"] == ["authorization_code"]:
                assert form["redirect_uri"] == ["https://panel.test/api/konta/powrot"] and form["code"] == ["KOD"]
                d = {"access_token": "TT-AT", "refresh_token": "TT-RT", "open_id": "oid-1", "expires_in": 86400,
                     "refresh_expires_in": 31536000, "scope": "user.info.basic,video.upload"}
            else:
                assert form["refresh_token"] == ["TT-RT"]
                d = {"access_token": "TT-AT2", "refresh_token": "TT-RT2", "open_id": "oid-1", "expires_in": 86400,
                     "refresh_expires_in": 31536000}
            return 200, {}, json.dumps(d).encode("utf-8")
        if url.startswith(tiktok.API + "/user/info/"):
            return ok({"user": {"open_id": "oid-1", "display_name": "Shield & Silent"}})
        if url == tiktok.API + "/post/publish/creator_info/query/":
            return ok({"creator_username": "shieldnsilent", "privacy_level_options": self.privacy})
        if url in (tiktok.API + "/post/publish/inbox/video/init/", tiktok.API + "/post/publish/video/init/"):
            if not any(h == "Authorization" and v.startswith("Bearer TT-AT") for h, v in headers.items()):
                raise AssertionError(headers)
            return ok({"publish_id": "p_1", "upload_url": "https://open-upload.tiktokapis.com/video/?upload_id=1"})
        if url.startswith("https://open-upload.tiktokapis.com/"):
            return 201, {}, b""
        if url == tiktok.API + "/post/publish/status/fetch/":
            return ok(self.status.pop(0) if self.status else {"status": "SEND_TO_USER_INBOX"})
        raise AssertionError(url)


class TikTok(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.folder = os.path.join(self.tmp, "projekt")
        self.post = os.path.join(self.folder, "posty", "2026-12-03-sq7")
        os.makedirs(os.path.join(self.folder, "kampanie"))
        os.makedirs(self.post)
        with open(os.path.join(self.folder, "kampanie", "filmy.md"), "w", encoding="utf-8") as f:
            f.write(KAMPANIA)
        with open(os.path.join(self.post, "post.md"), "w", encoding="utf-8") as f:
            f.write(POST)
        with open(os.path.join(self.post, "film.mp4"), "wb") as f:
            f.write(b"FILM-Z-MUZYKA-META")
        self.api = Api()
        self.notes = []
        self.pub = publikacja.Publisher(self.load, threading.Lock(), projekt, self.post_folder, self.post_info,
                                        lambda pf: None, notify=lambda text, link="": self.notes.append(text),
                                        data_dir=os.path.join(self.tmp, "dane"), http_call=self.api, now=lambda: NOW)
        self.pub.sync = True
        self.k = konta.Konta(self.pub, base_url="https://panel.test", http_call=self.api, now=lambda: NOW)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def load(self, resolve=True):
        with open(os.path.join(self.folder, "kampanie", "filmy.md"), encoding="utf-8") as f:
            _, tasks = projekt.parse_campaign(f.read(), "shield", "kampanie/filmy.md")
        for t in tasks:
            t.setdefault("waitingFor", [])
        return {"tasks": tasks, "projects": [{"id": "shield", "name": "Shield & Silent", "alias": None}]}, {"shield": self.folder}

    def post_folder(self, pid, day, index=None, tid=""):
        return self.post if day == "2026-12-03" else None

    def post_info(self, folder):
        return {"title": "SQ7", "sections": {"Instagram": "Opis IG", "TikTok": "Opis TikTok #detailing"}, "image": False}

    def task(self):
        return self.load()[0]["tasks"][0]

    def plan(self, **kw):
        t = self.task()
        return self.pub.plan(dict({"id": t["id"], "title": t["title"], "channels": ["tiktok"], "now": True}, **kw))

    def login(self, direct=False):
        self.assertEqual(self.k.save_app({"provider": "tiktok", "clientKey": "klucz12345", "secret": "sekret-tt-1",
                                          "direct": direct})[0], 200)
        code, err, extra = self.k.start({"provider": "tiktok", "project": "shield", "return": "#marketing"})
        self.assertEqual(code, 200, err)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(extra["url"]).query)
        self.assertTrue(extra["url"].startswith(tiktok.AUTH))
        self.assertEqual(q["client_key"], ["klucz12345"])
        self.assertEqual(q["redirect_uri"], ["https://panel.test/api/konta/powrot"])
        self.assertEqual("video.publish" in q["scope"][0], direct)
        self.assertEqual(self.k.back(urllib.parse.urlencode({"state": q["state"][0], "code": "KOD"})), (303, "/#marketing"))

    def film_tiktok(self, size=1000):
        with open(os.path.join(self.post, "film-tiktok.mp4"), "wb") as f:
            f.write(b"T" * size)

    def test_logowanie_przypisuje_konto_projektu_bez_tokenow_w_stanie(self):
        self.assertIn("TikTok nie jest połączony", self.plan()[1])
        self.login()
        st = self.k.status()
        self.assertTrue(st["apps"]["tiktok"]["ready"])
        self.assertEqual(st["logins"]["tiktok"][0]["name"], "Shield & Silent")
        self.assertEqual(st["logins"]["tiktok"][0]["accounts"], [{"id": "oid-1", "name": "Shield & Silent", "via": ""}])
        self.assertEqual(self.pub.status()["tiktok"], {"projects": ["shield"]})
        dump = json.dumps([st, self.pub.status()])
        for secret in ("TT-AT", "TT-RT", "sekret-tt-1"):
            self.assertNotIn(secret, dump)

    def test_bez_osobnego_filmu_nie_wysyla_filmu_z_muzyka_meta(self):
        self.login()
        code, err = self.plan()
        self.assertEqual(code, 409)
        self.assertIn("osobnego filmu na TikToka", err)
        self.assertFalse(any("/post/publish/" in c[1] for c in self.api.calls))

    def test_wysylka_do_skrzynki(self):
        self.login()
        self.film_tiktok(1000)
        code, err = self.plan()
        self.assertEqual(code, 200, err)
        init = next(c for c in self.api.calls if c[1].endswith("/inbox/video/init/"))
        self.assertEqual(json.loads(init[3])["source_info"], {"source": "FILE_UPLOAD", "video_size": 1000,
                                                               "chunk_size": 1000, "total_chunk_count": 1})
        put = next(c for c in self.api.calls if c[0] == "PUT")
        self.assertEqual(put[2]["Content-Range"], "bytes 0-999/1000")
        self.assertEqual(put[3], b"T" * 1000)                       # film-tiktok.mp4, nie film.mp4
        t = self.task()
        self.assertEqual(t["state"], "done")
        self.assertIn("w skrzynce TikToka", t["detail"]["result"])
        self.assertIn("w skrzynce TikToka", self.notes[-1])

    def test_odswiezenie_tokenu_i_publikacja_od_razu(self):
        self.login(direct=True)
        self.film_tiktok(12 * 1024 * 1024)
        L = self.pub._read("logowania.json", {})
        L["tiktok"][0]["tokenUntil"] = "2026-12-03T07:59:00"      # wygasa za 4 min: panel odświeża
        self.pub._write("logowania.json", L)
        self.api.status = [{"status": "PROCESSING_UPLOAD"},
                           {"status": "PUBLISH_COMPLETE", "publicaly_available_post_id": [7451]}]
        code, err = self.plan()
        self.assertEqual(code, 200, err)
        rec = self.pub._read("logowania.json", {})["tiktok"][0]
        self.assertEqual((rec["token"], rec["refresh"]), ("TT-AT2", "TT-RT2"))
        init = json.loads(next(c for c in self.api.calls if c[1].endswith("/post/publish/video/init/"))[3])
        self.assertEqual(init["post_info"]["privacy_level"], "PUBLIC_TO_EVERYONE")
        self.assertEqual(init["post_info"]["title"], "Opis TikTok #detailing")
        self.assertEqual(init["source_info"]["total_chunk_count"], 1)
        puts = [c for c in self.api.calls if c[0] == "PUT"]
        self.assertEqual([p[2]["Content-Range"] for p in puts], ["bytes 0-12582911/12582912"])
        self.assertEqual(self.task()["detail"]["link"], "https://www.tiktok.com/@shieldnsilent/video/7451")

    def test_od_razu_bez_audytu_daje_czytelny_blad(self):
        self.login(direct=True)
        self.film_tiktok()
        self.api.privacy = ["SELF_ONLY"]
        self.assertEqual(self.plan()[0], 200)
        t = self.task()
        self.assertEqual(t["state"], "todo")
        self.assertIn("audytu", t["detail"]["left"])

    def test_czesci_filmu(self):
        self.assertEqual(tiktok.chunks(1000), (1000, 1))
        self.assertEqual(tiktok.chunks(25 * 1024 * 1024), (tiktok.CHUNK, 2))     # ostatnia część bierze resztę (15 MB)
        self.assertEqual(tiktok.chunks(300 * 1024 * 1024), (tiktok.CHUNK, 30))


if __name__ == "__main__":
    unittest.main()
