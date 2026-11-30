"""Okno publikacji na Osi czasu (Marketing): połączenie z reklamą i postem widoczne od razu, „Wyślij” z listą kanałów,
opis posta, podgląd Story bez przycinania. Bez sieci: Graph API i Marketing API na atrapach (tylko GET)."""
import json
import os
import re
import shutil
import subprocess
import unittest
import urllib.parse

import test_wyniki_polacz_reklame as TR
import test_wyniki_posty as TP
from wspolne import TESTY

import wyniki  # noqa: E402

HTML = open(os.path.join(TESTY, "..", "panel.html"), encoding="utf-8").read()
NODE = shutil.which("node")
W_REVIEW = {"id": "777", "name": "S4 · Lepsze audio", "effective_status": "PENDING_REVIEW"}   # bez insights: brak wyświetleń


def js_fn(name):
    """Źródło funkcji albo stałej z panel.html (do uruchomienia w node)."""
    m = re.search(r"\n(?:async )?function " + name + r"\(.*?\n}\n", HTML, re.S)
    if m:
        return m.group(0)
    m = re.search(r"\nconst " + name + r"=.*?;\n", HTML, re.S)
    return m.group(0) if m else ""


def run_js(code):
    out = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30)
    if out.returncode:
        raise AssertionError(out.stderr)
    return json.loads(out.stdout)


JS_BASE = """
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const shortT=(s,n)=>String(s||'').length>n?String(s).slice(0,n-1)+'…':String(s||'');
const isDay=v=>/^\\d{4}-\\d\\d-\\d\\d$/.test(v||'');
const ddl=d=>d;const PUBN={facebook:'Facebook',linkedin:'LinkedIn',reels:'Reels',instagram:'Instagram'};
const D={todayKey:'2026-11-30',tasks:[]};let OS={d:{},adinfo:{},q:{}};
const parseSched=v=>{const m=/^(\\d{4}-\\d\\d-\\d\\d) (\\d\\d:\\d\\d)(?:;\\s*(.*))?$/.exec(v||'');return m?{day:m[1],time:m[2],ch:(m[3]||'').split(/,\\s*/).filter(c=>PUBN[c])}:null};
const mkRow=t=>t.kind==='reklama'?'reklama':'publikacja';
let CONNECTED=['instagram'];const chanOk=(t,c)=>CONNECTED.indexOf(c)>=0;
"""


class ReklamaOdRazu(TR.PolaczReklame):
    """Połączenie z reklamą: po zapisie linku panel od razu czyta tę jedną reklamę (GET /<id>), także w recenzji."""

    def setUp(self):
        super().setUp()
        orig = self.api.__call__
        self.review = dict(W_REVIEW)

        def call(method, url, headers=None, body=None, timeout=120):
            if urllib.parse.urlparse(url).path.endswith("/777"):
                self.api.calls.append(url)
                return 200, {}, json.dumps(self.review).encode("utf-8")
            return orig(method, url, headers, body, timeout)
        self.w.http = call

    def os_(self, fresh=""):
        q = {"project": [self.pid]}
        if fresh:
            q["odswiez"] = [fresh]
        code, out = self.w.api_get("/api/wyniki/os", q)
        self.assertEqual(code, 200, out)
        return out

    def test_polaczenie_widoczne_od_razu_z_nazwa_i_stanem(self):
        self.connect()
        self.assertEqual(self.link("Przygotuj reklamę K2", wyniki.meta.ad_link("act_123456", "777")), (200, ""))
        t = self.task("Przygotuj reklamę K2")
        self.assertEqual(wyniki.meta.ad_link_id(t["detail"]["link"]), "777")        # dane panelu: link od razu
        a = self.os_(t["id"])["reklamyId"]["777"]
        self.assertEqual((a["nazwa"], a["stan"], a["wyswietlenia"]), ("S4 · Lepsze audio", "w weryfikacji", 0))
        # odczyt z pamięci przez 6 h, ale „odswiez” (zaraz po połączeniu) czyta jeszcze raz: stan już aktywny
        self.review["effective_status"] = "ACTIVE"
        self.assertEqual(self.os_()["reklamyId"]["777"]["stan"], "w weryfikacji")
        self.assertEqual(self.os_(t["id"])["reklamyId"]["777"]["stan"], "aktywna")

    def test_blad_odczytu_ponawiany(self):
        self.connect()
        self.link("Przygotuj reklamę K2", wyniki.meta.ad_link("act_123456", "777"))
        t = self.task("Przygotuj reklamę K2")
        self.review = {"error": {"code": 1, "message": "Chwilowy błąd"}}
        bad = self.w.http

        def fail(method, url, headers=None, body=None, timeout=120):
            if urllib.parse.urlparse(url).path.endswith("/777") and "error" in self.review:
                return 500, {}, json.dumps(self.review).encode("utf-8")
            return bad(method, url, headers, body, timeout)
        self.w.http = fail
        self.assertTrue(self.os_(t["id"])["reklamyId"]["777"]["error"])
        self.review = dict(W_REVIEW)
        self.assertEqual(self.os_(t["id"])["reklamyId"]["777"]["nazwa"], "S4 · Lepsze audio")

    def test_tylko_odczyt(self):
        self.connect()
        self.link("Przygotuj reklamę K2", wyniki.meta.ad_link("act_123456", "777"))
        self.os_(self.task("Przygotuj reklamę K2")["id"])
        self.assertTrue(all("access_token" in c for c in self.api.calls if "/777" in c))   # atrapa przyjmuje tylko GET


class PostOdRazu(TP.Posty):
    """Połączenie z postem: odczyt wyświetleń tej publikacji od razu, nie dopiero w pętli co 10 min."""

    def setUp(self):
        super().setUp()
        self.pub._write("stan.json", {})
        path = os.path.join(self.folder, "kampanie", "staly-rytm.md")
        with open(path, encoding="utf-8") as f:
            txt = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(txt.replace("kiedy: %s\n" % TP.DAY, "kiedy: %s\n  link: https://www.facebook.com/111_9\n" % TP.DAY))

    def test_odczyt_od_razu(self):
        data, index = self.load()
        t = data["tasks"][0]
        self.assertEqual(self.w.timeline("shield", data, index)["posty"], {})
        out = self.w.timeline("shield", data, index, fresh=t["id"])
        self.assertEqual(out["posty"][t["id"]]["facebook"]["liczby"]["wyswietlenia"], 1840)


def only_own(cls, base):
    """Klasa korzysta z przygotowania testów bazowych, ale nie powtarza ich testów."""
    for n in dir(base):
        if n.startswith("test") and n not in cls.__dict__:
            setattr(cls, n, None)
    return cls


only_own(ReklamaOdRazu, TR.PolaczReklame)
only_own(PostOdRazu, TP.Posty)


@unittest.skipUnless(NODE, "brak node")
class Okno(unittest.TestCase):
    def js(self, body, *names):
        src = JS_BASE + "".join(js_fn(n) for n in names)
        return run_js(src + body)

    def test_napis_polaczonej_reklamy_bez_wyswietlen(self):
        t = {"id": "a", "project": "p", "title": "Przygotuj reklamę S4", "kind": "reklama",
             "detail": {"link": "https://adsmanager.facebook.com/adsmanager/manage/ads?act=1&selected_ad_ids=120252344709110040"}}
        out = self.js("OS.adinfo['120252344709110040']={nazwa:'S4 · Lepsze audio',stan:'w weryfikacji'};"
                      "console.log(JSON.stringify([osLinkTxt(%s),osLinkTxt({id:'b',detail:{link:'https://www.instagram.com/p/x/'}})]))"
                      % json.dumps(t), "osAdId", "osLinkTxt")
        self.assertEqual(out[0], "połączona: S4 · Lepsze audio · w weryfikacji · brak wyświetleń")
        self.assertEqual(out[1], "połączony: post Instagram · brak wyświetleń")
        # dane z serwera mają pierwszeństwo przed listą z wyboru
        out = self.js("OS.d.p={reklamyId:{'1':{nazwa:'S4 z API',stan:'aktywna',wyswietlenia:0}}};"
                      "console.log(JSON.stringify(osLinkTxt({id:'a',project:'p',detail:{link:'https://adsmanager.facebook.com/adsmanager/manage/ads?selected_ad_ids=1'}})))",
                      "osAdId", "osLinkTxt")
        self.assertEqual(out, "połączona: S4 z API · aktywna · brak wyświetleń")

    def test_link_w_danych_wiersza(self):
        """Przyczyna błędu: normDetail przenosił link: do detail.stats.link, a Oś czasu czytała detail.link (pusty),
        więc po zapisie wiersz i okno nadal pokazywały „Połącz z reklamą”."""
        src = JS_BASE + "const STATK={link:'link'};const parseNext=v=>v;const normFields=()=>[];" + js_fn("normDetail")
        out = run_js(src + "console.log(JSON.stringify(normDetail({link:'https://adsmanager.facebook.com/adsmanager/manage/ads?selected_ad_ids=5',views:12})))")
        self.assertEqual(out["link"], "https://adsmanager.facebook.com/adsmanager/manage/ads?selected_ad_ids=5")
        self.assertEqual(out["views"], "12")

    def test_wiersz_nie_pokazuje_polacz_po_polaczeniu(self):
        row = js_fn("osRow")
        self.assertIn("osLinkTxt(t)", row)
        self.assertLess(row.index("else if(lk)"), row.index("Połącz z postem"))
        self.assertNotIn("brak danych z reklamy</small></span>';\n  else if(typ==='meta'&&LIVE", row)
        # zapis połączenia: link od razu w danych wiersza i odczyt z API tej pozycji
        fn = js_fn("osSetLink")
        self.assertIn("t.detail=Object.assign({},t.detail,{link:v", fn)
        self.assertIn("osLoad(t.project,true,v?t.id:'')", fn)
        self.assertIn("'&odswiez='", js_fn("osLoad"))

    def chans(self, channel, kind="publikacja", connected=("instagram",)):
        t = {"id": "a", "project": "p", "title": "Opublikuj post S1", "kind": kind, "channel": channel, "date": "2026-12-01"}
        return self.js("CONNECTED=%s;console.log(JSON.stringify(okpChans(%s)))" % (json.dumps(list(connected)), json.dumps(t)),
                       "osTyp", "okpChans")

    def test_lista_kanalow_w_wyslij(self):
        L = self.chans("instagram, facebook, instagram story")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("instagram", "plan"), ("facebook", "draft"), ("story", "manual")])
        self.assertIn("Meta Business Suite", L[1]["note"])
        L = self.chans("reels, tiktok, youtube", connected=())
        self.assertEqual([(c["k"], c["how"]) for c in L], [("reels", "manual"), ("tiktok", "manual"), ("youtube", "manual")])
        self.assertIn("niepołączony", L[0]["note"])
        self.assertEqual(L[1]["note"], "ręcznie: kopiuj tekst i film")
        L = self.chans("linkedin, facebook")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("linkedin", "manual"), ("facebook", "draft")])
        # reklama Meta: panel nie tworzy reklam; jest szkic posta i wgranie ręczne
        L = self.chans("meta ads", kind="reklama")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("facebook", "draft"), ("meta", "manual")])
        self.assertEqual([c["k"] for c in self.chans("")], ["facebook", "instagram"])

    def test_wyslij_jedno_potwierdzenie_i_ostrzezenie(self):
        t = {"id": "a", "project": "p", "title": "Opublikuj post S1", "kind": "publikacja", "channel": "instagram, facebook",
             "date": "2026-12-01", "detail": {}}
        names = ("osTyp", "okpChans", "okpWhen", "okpOn", "okpHow", "okpWarn", "okpSendBox")
        base = "const OKP={send:'a',step:%d,sel:{},when:{},more:{},edv:{}};D.tasks=[T];"
        h = self.js(("const T=%s;" % json.dumps(t)) + (base % 1) + "console.log(JSON.stringify(okpSendBox(T)))", *names)
        self.assertIn("data-okpnext", h)
        self.assertNotIn("data-okpgo", h)                 # krok 1: lista, bez wysyłki
        self.assertIn("zaplanuj na 2026-12-01, 09:00", h)
        h = self.js(("const T=%s;" % json.dumps(t)) + (base % 2) + "console.log(JSON.stringify(okpSendBox(T)))", *names)
        self.assertIn("Potwierdź i wyślij", h)
        self.assertIn("data-okpgo", h)
        warn = "OS.q.a={ok:true,grafika:[{ok:false,opis:'Grafika rozmazana'}],kontrola:{ocena:'do poprawy',punkty:['literówka']}};"
        h = self.js(("const T=%s;" % json.dumps(t)) + (base % 2) + warn + "console.log(JSON.stringify(okpSendBox(T)))", *names)
        self.assertIn("Wyślij mimo uwag", h)
        self.assertIn("Grafika rozmazana", h)
        self.assertIn("kontrola: do poprawy", h)

    def test_wyslij_wola_tylko_szkic_i_plan(self):
        go = js_fn("okpGo")
        self.assertEqual(set(re.findall(r"post\('(/api/[^']+)'", go)), {"/api/reklama/draft", "/api/publikacja/plan"})
        self.assertNotIn("/act_", go)

    def test_wyswietl_wiecej_i_story(self):
        m = js_fn("osModal")
        self.assertIn("data-okpmore", m)
        self.assertIn("OKP.more[t.id]", m)
        self.assertIn("okp-stpost", m)                    # Story bez wersji story: cały obraz na tle
        self.assertIn("okpFit(this)", m)
        self.assertIn("object-fit:contain", HTML[HTML.index(".okp-stpost img{"):][:200])
        self.assertIn("data-okpsave", m)                  # opis posta z zapisem do post.md
        self.assertIn("'/api/post/tekst'", HTML)
        for g in ("Treść", "Połączenie", "Wyniki"):
            self.assertIn("grp('", m)
            self.assertIn("'" + g + "'", m)
        out = self.js("console.log(JSON.stringify([okpSec('# T\\n\\n## Facebook\\nDługi FB\\n\\n## Instagram\\nIG tekst\\n','Instagram'),"
                      "okpSec('## Facebook\\nA\\nB','Facebook')]))", "okpSec")
        self.assertEqual(out, ["IG tekst", "A\nB"])


if __name__ == "__main__":
    unittest.main()
