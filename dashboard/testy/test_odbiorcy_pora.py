"""Odbiorcy i polecana pora (zlecenie 5.12): odczyt odbiorców z Graph API raz na dobę (atrapa, bez sieci), zapis
atomowy 0660, brak metryki, małe konto, błąd przejściowy i brak uprawnienia; własne publikacje wg pory (zasięg po
ok. 24 h); wybór pory z próbek, test pory co 5. publikację; okno „Wyślij”: pubDef z polecaną porą, „Dziś o”,
odstęp 3 h, „Przesuń na”, druga opcja w „Wyślij wszystkie”; widok Odbiorcy."""
import datetime
import json
import os
import shutil
import stat
import tempfile
import threading
import unittest
import urllib.parse

from test_okno_publikacji import DATY, JS_BASE, NODE, js_fn, run_js
from wspolne import Baza  # noqa: F401  (ścieżka do modułów panelu)

import odbiorcy  # noqa: E402
import server  # noqa: E402
import wyniki  # noqa: E402
import wyslane  # noqa: E402

NOW = datetime.datetime(2026, 12, 5, 7, 30)        # sobota, po 6:00
HTML = open(os.path.join(os.path.dirname(server.__file__), "panel.html"), encoding="utf-8").read()


def online_values(peak_pt=10, days=30, followers=500):
    """online_followers: 30 dni, szczyt o peak_pt czasu pacyficznego (w grudniu = peak_pt + 9 w Warszawie)."""
    out = []
    for i in range(days):
        end = datetime.date(2026, 11, 6) + datetime.timedelta(days=i)
        val = {str(h): (followers // 2 if h == peak_pt else 10 + h) for h in range(24)}
        out.append({"value": val, "end_time": "%sT08:00:00+0000" % end.isoformat()})
    return out


class Graph:
    """Atrapa Graph API: odpowiedzi wg ścieżki i metryki; calls: lista (ścieżka, metryka)."""

    def __init__(self, followers=500, online=True, online_missing=False, error=None):
        self.followers, self.online, self.online_missing, self.error = followers, online, online_missing, error
        self.calls = []

    def __call__(self, method, url, headers=None, body=None, timeout=120):
        assert method == "GET", "panel tylko czyta"
        u = urllib.parse.urlparse(url)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        path, metric = u.path.split("/", 2)[-1], q.get("metric", "")
        self.calls.append((path, metric))
        err = lambda code, msg: (400, {}, json.dumps({"error": {"code": code, "message": msg}}).encode())
        if self.error:
            return err(*self.error)
        ok = lambda d: (200, {}, json.dumps(d).encode())
        if path == "17841":
            return ok({"followers_count": self.followers, "username": "konto_testowe", "id": "17841"})
        if path == "17841/insights":
            if metric == "online_followers":
                if self.online_missing:
                    return err(100, "(#100) metric[0] must be one of the following values: reach, views")
                vals = online_values(followers=self.followers) if self.online else [{"value": {}, "end_time": "2026-12-04T08:00:00+0000"}]
                return ok({"data": [{"name": "online_followers", "period": "lifetime", "values": vals}]})
            if metric in ("follower_demographics", "engaged_audience_demographics"):
                if self.followers < 100:
                    return err(100, "(#100) Not enough followers")
                res = {"age": [("25-34", 200), ("35-44", 150), ("18-24", 50)], "gender": [("F", 260), ("M", 140)],
                       "city": [("Warszawa, Mazowieckie", 120), ("Kraków, Małopolskie", 60), ("Gdańsk, Pomorskie", 20)]}[q["breakdown"]]
                return ok({"data": [{"name": metric, "total_value": {"breakdowns": [{"dimension_keys": [q["breakdown"]],
                           "results": [{"dimension_values": [k], "value": v} for k, v in res]}]}}]})
            if metric == "reach":
                return ok({"data": [{"name": "reach", "values": [{"value": 321, "end_time": "2026-12-04T08:00:00+0000"}]}]})
        if path == "555":
            return ok({"followers_count": 900, "fan_count": 870, "id": "555"})
        if path == "555/insights":
            if metric == "page_total_media_view_unique":
                return ok({"data": [{"name": metric, "values": [{"value": 1500, "end_time": "2026-12-04T08:00:00+0000"}]}]})
            if metric == "page_daily_follows_unique":
                return err(100, "(#100) The value must be a valid insights metric")
            if metric == "page_follows":
                return ok({"data": [{"name": metric, "values": [{"value": 905, "end_time": "2026-12-04T08:00:00+0000"}]}]})
        return err(100, "(#100) Unsupported get request")


class Pub:
    """Atrapa publikatora: tylko facebook.json (strona projektu p z Instagramem)."""

    def __init__(self, ig=True):
        self.page = {"id": "555", "name": "Strona testowa", "project": "p", "token": "TOKEN-STRONY",
                     "ig": {"id": "17841"} if ig else {}}

    def _read(self, name, default):
        return {"pages": [self.page]} if name == "facebook.json" else default

    def _page(self, pid):
        return self.page if pid == "p" else None


class Odczyt(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="odbiorcy-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.now = [NOW]
        self.posts = {}
        self.data = {"projects": [{"id": "p", "name": "Projekt"}], "tasks": []}

    def W(self, http, ig=True):
        w = wyniki.Wyniki(lambda resolve=True: (self.data, {"p": self.tmp}), threading.Lock(), None,
                          post_folder=lambda pid, day, index=None, tid="": self.posts.get(tid),
                          publisher=Pub(ig), ads_dir=os.path.join(self.tmp, "reklamy"), http_call=http,
                          now=lambda: self.now[0])
        return w

    def test_odczyt_i_zapis(self):
        g = Graph()
        w = self.W(g)
        w.audience_tick(self.data, {"p": self.tmp})
        path = w.audience_file("p")
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o660)
        self.assertFalse([n for n in os.listdir(os.path.dirname(path)) if n.startswith(".odbiorcy-")])   # bez plików tymczasowych
        a = w.audience("p")
        I = a["instagram"]
        self.assertEqual((I["obserwujacy"], I["konto"], a["zrodlo"]), (500, "konto_testowe", "Meta, ostatnie 30 dni"))
        self.assertEqual(I["dniGodzin"], 30)
        for wd in range(7):                       # 10:00 czasu pacyficznego = 19:00 w Warszawie (grudzień)
            row = I["godziny"][wd]
            self.assertEqual(row.index(max(row)), 19, wd)
        self.assertEqual([x["k"] for x in I["wiek"]], ["25-34", "35-44", "18-24"])
        self.assertEqual(I["plec"][0], {"k": "kobiety", "v": 260})
        self.assertEqual(I["miasta"][0]["k"], "Warszawa, Mazowieckie")
        self.assertEqual(I["zasieg"], [{"d": "2026-12-04", "v": 321}])
        F = a["facebook"]
        self.assertEqual((F["obserwujacy"], F["zasieg"][0]["v"], F["nowi"][0]["v"]), (900, 1500, 905))   # zapasowa metryka
        self.assertIn(odbiorcy.FB_GONE, a["braki"])
        self.assertNotIn("TOKEN", json.dumps(a))
        self.assertEqual(w.state()["odbiorcy"]["p"], "2026-12-05")
        # raz na dobę: drugi cykl tego dnia nic nie pyta; przed 6:00 też nie
        n = len(g.calls)
        w.audience_tick(self.data, {"p": self.tmp})
        self.assertEqual(len(g.calls), n)
        # polecana pora z godzin obserwujących
        r = w.pora(self.data, {"p": self.tmp})
        self.assertEqual(r, {})                                 # brak publikacji: brak projektu w D.pora
        rec = odbiorcy.recommend(a, {}, 0)
        self.assertEqual((rec["5"]["post"]["time"], rec["5"]["post"]["why"]), ("19:00", "najwięcej obserwujących online"))

    def test_brak_metryki(self):
        w = self.W(Graph(online_missing=True))
        w.audience_tick(self.data, {"p": self.tmp})
        a = w.audience("p")
        self.assertIsNone(a["instagram"]["godziny"])
        self.assertTrue(any("online_followers niedostępna" in b for b in a["braki"]), a["braki"])
        self.assertEqual(a["instagram"]["wiek"][0]["k"], "25-34")        # reszta odczytu działa
        self.assertEqual(odbiorcy.recommend(a, {}, 0)["0"]["post"]["time"], "19:00")

    def test_male_konto(self):
        w = self.W(Graph(followers=40, online=False))
        w.audience_tick(self.data, {"p": self.tmp})
        a = w.audience("p")
        self.assertIsNone(a["instagram"]["godziny"])
        self.assertTrue(any("40 obserwujących" in b and "od 100" in b for b in a["braki"]), a["braki"])
        self.assertTrue(any("demografia obserwujących od 100" in b for b in a["braki"]), a["braki"])
        self.assertEqual(a["instagram"]["wiek"], [])
        rec = odbiorcy.recommend(a, {}, 0)["3"]["post"]
        self.assertEqual((rec["time"], rec["zrodlo"]), ("19:00", "domyślna"))

    def test_bez_instagrama(self):
        w = self.W(Graph(), ig=False)
        w.audience_tick(self.data, {"p": self.tmp})
        a = w.audience("p")
        self.assertIsNone(a["instagram"])
        self.assertEqual(a["facebook"]["obserwujacy"], 900)
        self.assertTrue(any("nie ma połączonego konta Instagram" in b for b in a["braki"]))

    def test_blad_przejsciowy_nie_blokuje(self):
        g = Graph(error=(2, "Service temporarily unavailable"))
        w = self.W(g)
        w.audience_tick(self.data, {"p": self.tmp})
        a = w.audience("p")
        self.assertIn("chwilowy błąd", a["blad"])
        self.assertTrue(w.state()["odbiorcy"]["p"].startswith("ponow "))
        n = len(g.calls)
        self.now[0] = NOW + datetime.timedelta(minutes=30)
        w.audience_tick(self.data, {"p": self.tmp})
        self.assertEqual(len(g.calls), n)                          # najwcześniej po godzinie
        g.error = None
        self.now[0] = NOW + datetime.timedelta(minutes=70)
        w.audience_tick(self.data, {"p": self.tmp})
        a = w.audience("p")
        self.assertNotIn("blad", a)
        self.assertEqual(w.state()["odbiorcy"]["p"], "2026-12-05")

    def test_brak_uprawnienia(self):
        w = self.W(Graph(error=(10, "(#10) Application does not have permission for this action")))
        w.audience_tick(self.data, {"p": self.tmp})
        a = w.audience("p")
        self.assertTrue(a["uprawnienia"])
        self.assertIn("brak uprawnienia", a["blad"])
        self.assertEqual(w.state()["odbiorcy"]["p"], "2026-12-05")   # następna próba jutro

    def post(self, tid, at, chans, reach, reels=False, read_after=24):
        d = os.path.join(self.tmp, "posty", tid)
        os.makedirs(d)
        self.posts[tid] = d
        wyslane.write(d, {"stan": "opublikowane", "czas": at, "kanaly": chans})
        t0 = datetime.datetime.fromisoformat(at.replace(" ", "T"))
        reads = [{"at": (t0 + datetime.timedelta(hours=6)).isoformat(), "zasieg": 1},
                 {"at": (t0 + datetime.timedelta(hours=read_after)).isoformat(), "zasieg": reach, "interakcje": 7}]
        with open(os.path.join(d, "wyniki.json"), "w", encoding="utf-8") as f:
            json.dump({"kanaly": {"instagram": {"reels": reels, "odczyty": reads}}}, f)
        self.data["tasks"].append({"id": tid, "project": "p", "kind": "publikacja", "date": at[:10], "title": tid,
                                   "state": "done"})

    def test_wlasne_wyniki_wg_pory_i_api(self):
        for i in range(6):                     # 6 postów o 12:00 z dużym zasięgiem
            self.post("a%d" % i, "2026-11-%02d 12:00" % (10 + i), ["instagram", "facebook"], 1000 + i)
        self.post("b1", "2026-11-20 19:00", ["instagram"], 200)
        self.post("r1", "2026-11-21 18:00", ["reels"], 5000, reels=True)
        self.post("s1", "2026-11-22 20:00", ["story"], 0)
        self.post("m1", "2026-11-23 21:00", ["instagram"], 300, read_after=8)   # odczyt za wcześnie: bez zasięgu
        w = self.W(Graph())
        samples, sent = w.own_samples("p", self.data, {"p": self.tmp})
        self.assertEqual((len(samples), sent), (10, 10))
        a1 = next(s for s in samples if s["tytul"] == "a1")
        self.assertEqual((a1["zasieg"], a1["interakcje"], a1["h"], a1["kind"]), (1001, 7, 12, "post"))  # odczyt po 24 h, nie po 6 h
        own = odbiorcy.own_stats(samples)
        h12 = next(r for r in own["post"]["godziny"] if r["h"] == 12)
        self.assertEqual((h12["n"], h12["zasieg"]), (6, 1002.5))
        self.assertEqual(own["reels"]["publikacje"], 1)
        self.assertEqual(own["story"]["publikacje"], 1)                       # story osobno
        self.assertEqual(own["post"]["zOdczytem"], 7)
        rec = odbiorcy.recommend({}, own, 1)["0"]
        self.assertEqual(rec["post"]["time"], "12:00")
        self.assertEqual(rec["post"]["why"], "Twoje posty o tej porze mają najwyższy zasięg (6 publikacji)")
        self.assertEqual(rec["story"]["time"], "19:00")          # bez danych o relacjach
        # /api/odbiorcy (widok) i D.pora
        code, out = w.api_get("/api/odbiorcy", {"project": ["p"]})
        self.assertEqual(code, 200)
        self.assertTrue(out["polaczone"])
        self.assertEqual(out["najlepsze"][0]["time"], "12:00")
        self.assertEqual(out["polecane"]["0"]["post"]["time"], "12:00")
        self.assertEqual(w.api_get("/api/odbiorcy", {"project": ["x"]})[0], 404)
        self.assertEqual(w.pora(self.data, {"p": self.tmp})["p"]["0"]["post"]["time"], "12:00")
        # 10 wysłanych: 11. publikacja bez testu; po wysłaniu kolejnych pora liczy się od razu, bez czekania na cache
        self.assertFalse(w.pora(self.data, {"p": self.tmp})["p"]["0"]["post"]["test"])
        for i in range(4):
            self.post("n%d" % i, "2026-12-0%d 12:00" % (1 + i), ["instagram"], 900)
        self.assertTrue(w.pora(self.data, {"p": self.tmp})["p"]["0"]["post"]["test"])     # 15. publikacja: test pory


class Wybor(unittest.TestCase):
    GRID = [[10 + (40 if h == 19 else 0) + (15 if h == 12 else 0) for h in range(24)] for _ in range(7)]

    def own(self, hours):
        """{godzina: (n, mediana)} -> own_stats["post"]."""
        return {"godziny": [{"h": h, "n": n, "nZasieg": n, "zasieg": z, "interakcje": None, "dni": []}
                            for h, (n, z) in hours.items()]}

    def test_bez_danych_19(self):
        r = odbiorcy.pick(None, None)
        self.assertEqual((r["time"], r["test"], r["zrodlo"]), ("19:00", False, "domyślna"))

    def test_obserwujacy_i_waga_probek(self):
        row = self.GRID[0]
        self.assertEqual(odbiorcy.pick(row, None)["time"], "19:00")
        # 2 dobre posty o 12:00: za mało, żeby przeważyć godziny obserwujących
        r = odbiorcy.pick(row, self.own({12: (2, 900), 19: (1, 300)}))
        self.assertEqual((r["time"], r["why"]), ("19:00", "najwięcej obserwujących online"))
        # 9 postów o 12:00 z wyraźnie większym zasięgiem: własne wyniki wygrywają
        r = odbiorcy.pick(row, self.own({12: (9, 900), 19: (2, 300)}))
        self.assertEqual((r["time"], r["why"]), ("12:00", "Twoje posty o tej porze mają najwyższy zasięg (9 publikacji)"))
        # Reels: osobny opis
        r = odbiorcy.pick(None, self.own({17: (4, 900), 20: (3, 100)}), "reels")
        self.assertEqual(r["why"], "Twoje Reels o tej porze mają najwyższy zasięg (4 publikacje)")
        # wygrywa godzina obserwujących, choć inna godzina miała większy zasięg: bez „najwyższy zasięg”
        r = odbiorcy.pick(row, self.own({19: (4, 800), 12: (2, 1000)}))
        self.assertEqual((r["time"], r["why"]), ("19:00", "najwięcej obserwujących online"))
        self.assertEqual([odbiorcy.publikacje(n) for n in (1, 2, 5, 12, 22)],
                         ["1 publikacja", "2 publikacje", "5 publikacji", "12 publikacji", "22 publikacje"])
        # jedna próbka bez obserwujących: za mało, domyślnie 19:00
        self.assertEqual(odbiorcy.pick(None, self.own({9: (1, 900)}))["time"], "19:00")

    def test_test_pory_co_piata(self):
        a = {"instagram": {"godziny": self.GRID}}
        own = {"post": self.own({19: (3, 500)})}
        self.assertFalse(odbiorcy.recommend(a, own, 3)["2"]["post"]["test"])
        r = odbiorcy.recommend(a, own, 4)["2"]["post"]             # 5. publikacja
        self.assertTrue(r["test"])
        self.assertGreaterEqual(abs(int(r["time"][:2]) - 19), 3)
        self.assertEqual(r["zwykle"], "19:00")
        self.assertIn("test pory", r["why"])
        self.assertEqual(r["time"], "12:00")         # bez własnych próbek, potem najwięcej online (12:00 > reszta)
        self.assertTrue(odbiorcy.recommend(a, own, 9)["2"]["post"]["test"])
        self.assertFalse(odbiorcy.recommend(a, own, 10)["2"]["post"]["test"])
        # przewidywalnie: ta sama odpowiedź przy tych samych danych
        self.assertEqual(odbiorcy.recommend(a, own, 4), odbiorcy.recommend(a, own, 4))

    def test_siatka_na_czas_lokalny(self):
        d = {"data": [{"name": "online_followers", "values": [
            {"value": {"10": 100, "23": 50}, "end_time": "2026-12-03T08:00:00+0000"},     # środa 2.12 czasu PT
            {"value": {}, "end_time": "2026-12-04T08:00:00+0000"}]}]}
        g, days = odbiorcy.online_grid(d)
        self.assertEqual(days, 1)
        self.assertEqual(g[2][19], 100)              # śr 10:00 PT = śr 19:00 w Warszawie
        self.assertEqual(g[3][8], 50)                # śr 23:00 PT = czw 8:00 w Warszawie


# ---------- okno „Wyślij” (node) ----------
@unittest.skipUnless(NODE, "brak node")
class Okno(unittest.TestCase):
    T = {"id": "a", "project": "p", "title": "Opublikuj post „Promocja”", "kind": "publikacja",
         "channel": "instagram, facebook", "date": "2026-12-01", "detail": {}, "state": "todo"}
    NAMES = DATY + ("osTyp", "okpChans", "pubDef", "okpWhen", "okpAct", "okpOn", "okpHow", "okpWarn", "okpSendBox",
                    "OKP_META", "okpMeta", "okpAllBox")
    # dzień tygodnia: 2026-11-30 poniedziałek (0), 2026-12-01 wtorek (1)
    PORA = {"p": {"0": {"post": {"time": "19:00", "why": "najwięcej obserwujących online", "test": False}},
                  "1": {"post": {"time": "18:00", "why": "Twoje posty o tej porze mają najwyższy zasięg (6 publikacji)", "test": False},
                        "reels": {"time": "20:00", "why": "najwięcej obserwujących online", "test": False}}}}

    def js(self, body, tasks=(), now="10:00", pora=None):
        return run_js(JS_BASE + "const OKP={send:'',step:0,sel:{},when:{},more:{},edv:{},all:'a'};CONNECTED=['facebook','instagram'];"
                      "D.pora=%s;D.tasks=%s;" % (json.dumps(self.PORA if pora is None else pora), json.dumps(list(tasks))) +
                      "".join(js_fn(n) for n in self.NAMES) + "\nfunction poraNowHm(){return %s}\n" % json.dumps(now) + body)

    def test_pubdef_z_polecana_pora(self):
        out = self.js("console.log(JSON.stringify([pubDef('2026-12-01',%s),pubDef('2026-12-01',%s),pubDef('2026-12-01'),"
                      "pubDef('2026-12-01',%s)]))" % (json.dumps(self.T), json.dumps(dict(self.T, channel="reels")),
                                                       json.dumps(dict(self.T, project="inny"))))
        self.assertEqual(out, [{"day": "2026-12-01", "time": "18:00"}, {"day": "2026-12-01", "time": "20:00"},
                               {"day": "2026-12-01", "time": "19:00"}, {"day": "2026-12-01", "time": "19:00"}])
        # okno: plan na przyszły dzień o polecanej porze, z powodem pod polem
        h = self.js("console.log(JSON.stringify(okpSendBox(%s)))" % json.dumps(self.T))
        self.assertIn('data-okptime value="18:00"', h)
        self.assertIn("Polecana 18:00: Twoje posty o tej porze mają najwyższy zasięg (6 publikacji)", h)

    def test_dzis_o(self):
        t = dict(self.T, date="2026-11-30")
        h = self.js("console.log(JSON.stringify(okpSendBox(%s)))" % json.dumps(t))
        self.assertIn('data-okpmode="now" aria-pressed="true"', h)            # domyślnie „Teraz” (4.12)
        self.assertIn('data-okpdzis="19:00"', h)
        self.assertIn(">Dziś o 19:00<", h)
        self.assertIn("Polecana 19:00: najwięcej obserwujących online", h)
        h = self.js("console.log(JSON.stringify(okpSendBox(%s)))" % json.dumps(t), now="19:30")
        self.assertNotIn("data-okpdzis", h)                                    # pora już minęła

    def test_odstep_3h(self):
        other = dict(self.T, id="b", title="Drugi", detail={"scheduled": "2026-12-01 18:00; facebook"})
        out = self.js("console.log(JSON.stringify(poraFor(%s,'2026-12-01')))" % json.dumps(self.T), tasks=[other])
        self.assertEqual(out["time"], "21:00")
        self.assertIn("odstęp 3 h", out["why"])
        # dwie publikacje bez planu: druga (wg id) 3 h od pierwszej; inny projekt nie przeszkadza
        b = dict(self.T, id="b", title="Drugi")
        out = self.js("console.log(JSON.stringify([poraFor(%s,'2026-12-01').time,poraFor(%s,'2026-12-01').time]))"
                      % (json.dumps(self.T), json.dumps(b)), tasks=[self.T, b, dict(b, id="c", project="q",
                                                                                     detail={"scheduled": "2026-12-01 18:00; facebook"})])
        self.assertEqual(out, ["18:00", "21:00"])

    def test_przesun_na(self):
        t = dict(self.T, detail={"scheduled": "2026-12-01 08:00; facebook, instagram"})
        h = self.js("console.log(JSON.stringify(okpSendBox(%s)))" % json.dumps(t), tasks=[t])
        self.assertIn('data-okpmove="18:00"', h)
        self.assertIn(">Przesuń na 18:00<", h)
        self.assertIn("Plan poza polecaną porą", h)
        # plan w polecanym oknie (do godziny): bez propozycji; zapisany plan sam się nie zmienia
        t2 = dict(self.T, detail={"scheduled": "2026-12-01 18:30; facebook"})
        h = self.js("console.log(JSON.stringify(okpSendBox(%s)))" % json.dumps(t2), tasks=[t2])
        self.assertNotIn("data-okpmove", h)
        self.assertIn("Zaplanowane: 2026-12-01, 18:30", h)

    def test_wyslij_wszystkie_druga_opcja(self):
        t = dict(self.T, date="2026-11-30")
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(t))
        self.assertIn(">Wyślij teraz<", h)
        self.assertIn('data-at="2026-11-30 19:00"', h)
        self.assertIn(">Dziś o 19:00<", h)
        # po polecanej porze: jutro
        h = self.js("console.log(JSON.stringify(okpAllBox(%s)))" % json.dumps(t), now="20:00")
        self.assertIn('data-at="2026-12-01 18:00"', h)
        self.assertIn("Zaplanuj na 2026-12-01, 18:00", h)

    def test_test_pory_oznaczony(self):
        pora = {"p": {"1": {"post": {"time": "15:00", "why": "test pory: co 5. publikacja inna godzina, żeby panel poznał "
                                     "wyniki (zwykle 18:00)", "test": True}}}}
        h = self.js("console.log(JSON.stringify(okpSendBox(%s)))" % json.dumps(self.T), pora=pora)
        self.assertIn('class="lz yellow">test pory<', h)
        self.assertIn("Test pory 15:00: co 5. publikacja inna godzina", h)

    def test_widok_odbiorcy_w_marketingu(self):
        self.assertIn("b('od','Odbiorcy')", HTML)
        self.assertIn("/api/odbiorcy?project=", HTML)
        for text in ("3 najlepsze pory", "Obserwujący online (Instagram)", "Twoje publikacje wg godziny", "Wiek obserwujących"):
            self.assertIn(text, HTML)
        self.assertNotIn("time:'08:00'", HTML)
        # nowe nazwy nie nadpisują funkcji innych widoków (np. odLoad widoku Odbiór)
        import re
        for name in ("odbLoad", "odbView", "odbOne", "odbHeat", "odbBars", "odbCard", "poraFor", "poraRaw", "poraFit",
                     "poraKind", "poraNote", "okpToday", "okpMove", "okpAllAt"):
            self.assertEqual(len(re.findall(r"function %s\(|(?:const |,)%s=" % (name, name), HTML)), 1, name)


if __name__ == "__main__":
    unittest.main()
