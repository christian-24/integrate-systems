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
from wspolne import TESTY, TODAY, Baza, server

import kontrola  # noqa: E402

import wyniki  # noqa: E402

HTML = open(os.path.join(TESTY, "..", "panel.html"), encoding="utf-8").read()
DATY = ("pad", "key", "fromKey", "addDays", "addK")           # daty panelu (addK: dzień + n) do pubDef
NODE = shutil.which("node")
W_REVIEW = {"id": "777", "name": "S4 · Lepsze audio", "effective_status": "PENDING_REVIEW"}   # bez insights: brak wyświetleń


PORA = ("poraDef", "poraWd", "poraMin", "poraHm", "poraNowHm", "poraKind", "poraRaw", "poraFit", "poraFor", "poraNote")
JS_DEPS = {"okpChans": ("okpStory", "OKP_STORY_NOTE", "okpIsStory"),   # pomocnicze funkcje okna razem z główną
           "pubDef": PORA, "okpSendBox": ("okpToday", "okpMove") + PORA, "okpAllBox": ("okpAllAt",) + PORA}


def js_fn(name):
    """Źródło funkcji albo stałej z panel.html (do uruchomienia w node), z funkcjami pomocniczymi z JS_DEPS."""
    return "".join(_js_one(n) for n in (name,) + JS_DEPS.get(name, ()))


def _js_one(name):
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
                      % json.dumps(t), "osAdId", "osAuto", "osLinkTxt")
        self.assertEqual(out[0], "połączona: S4 · Lepsze audio · w weryfikacji · brak wyświetleń")
        self.assertEqual(out[1], "połączony: post Instagram · brak wyświetleń")
        # dane z serwera mają pierwszeństwo przed listą z wyboru
        out = self.js("OS.d.p={reklamyId:{'1':{nazwa:'S4 z API',stan:'aktywna',wyswietlenia:0}}};"
                      "console.log(JSON.stringify(osLinkTxt({id:'a',project:'p',detail:{link:'https://adsmanager.facebook.com/adsmanager/manage/ads?selected_ad_ids=1'}})))",
                      "osAdId", "osAuto", "osLinkTxt")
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

    def chans(self, channel, kind="publikacja", connected=("instagram",), pre=""):
        t = {"id": "a", "project": "p", "title": "Opublikuj post S1", "kind": kind, "channel": channel, "date": "2026-12-01"}
        return self.js(pre + "CONNECTED=%s;console.log(JSON.stringify(okpChans(%s)))" % (json.dumps(list(connected)), json.dumps(t)),
                       "osTyp", "okpChans")

    def test_lista_kanalow_w_wyslij(self):
        L = self.chans("instagram, facebook, instagram story")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("instagram", "plan"), ("facebook", "draft"), ("story", "manual")])
        self.assertIn("Meta Business Suite", L[1]["note"])
        L = self.chans("reels, tiktok, youtube", connected=())
        self.assertEqual([(c["k"], c["how"]) for c in L], [("reels", "manual"), ("tiktok", "manual"), ("youtube", "manual")])
        self.assertIn("niepołączony", L[0]["note"])
        self.assertIn("Udostępnij na TikToku", L[1]["note"])
        # TikTok połączony: plan dopiero z osobnym filmem na TikToka (film-tiktok.mp4)
        L = self.chans("reels, tiktok", connected=("tiktok",), pre="OS.txt={a:{filmTiktok:null}};")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("reels", "manual"), ("tiktok", "manual")])
        self.assertIn("film na TikToka", L[1]["note"])
        L = self.chans("reels, tiktok", connected=("tiktok",), pre="OS.txt={a:{filmTiktok:{name:'film-tiktok.mp4'}}};")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("reels", "manual"), ("tiktok", "plan")])
        L = self.chans("linkedin, facebook")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("linkedin", "manual"), ("facebook", "draft")])
        # reklama Meta: panel nie tworzy reklam; jest szkic posta i wgranie ręczne
        L = self.chans("meta ads", kind="reklama")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("facebook", "draft"), ("meta", "manual")])
        self.assertEqual([c["k"] for c in self.chans("")], ["facebook", "instagram"])

    def test_wyslij_jedno_potwierdzenie_i_ostrzezenie(self):
        t = {"id": "a", "project": "p", "title": "Opublikuj post S1", "kind": "publikacja", "channel": "instagram, facebook",
             "date": "2026-12-01", "detail": {}}
        names = DATY + ("osTyp", "okpChans", "pubDef", "okpWhen", "okpAct", "okpOn", "okpHow", "okpWarn", "okpSendBox")
        base = "const OKP={send:'a',step:%d,sel:{},when:{},more:{},edv:{}};D.tasks=[T];"
        h = self.js(("const T=%s;" % json.dumps(t)) + (base % 1) + "console.log(JSON.stringify(okpSendBox(T)))", *names)
        self.assertIn("data-okpnext", h)
        self.assertNotIn("data-okpgo", h)                 # krok 1: lista, bez wysyłki
        self.assertIn("zaplanuj na 2026-12-01, 19:00", h)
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
        self.assertIn('data-okpfit="1"', m)
        self.assertIn("object-fit:contain", HTML[HTML.index(".okp-stpost img{"):][:200])
        self.assertIn("data-okpsave", m)                  # opis posta z zapisem do post.md
        self.assertIn("'/api/post/tekst'", HTML)
        for g in ("Treść", "Połączenie", "Wyniki"):
            self.assertIn("grp('", m)
            self.assertIn("'" + g + "'", m)
        out = self.js("console.log(JSON.stringify([okpSec('# T\\n\\n## Facebook\\nDługi FB\\n\\n## Instagram\\nIG tekst\\n','Instagram'),"
                      "okpSec('## Facebook\\nA\\nB','Facebook')]))", "okpSec")
        self.assertEqual(out, ["IG tekst", "A\nB"])


# ---------- część 2: kontrola jakości, automatyczne łączenie, recenzja, rozmowa o poście ----------
def picture(path, size=(1080, 1350), blur=0):
    """Obraz testowy z drobnymi szczegółami (napisy, paski); blur: rozmycie Gaussa."""
    from PIL import Image, ImageDraw, ImageFilter
    im = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(im)
    for y in range(0, size[1], 24):
        for x in range(0, size[0], 90):
            d.text((x + (y // 24) % 7, y), "Cisza %d" % (x + y), fill="black")
    for x in range(0, size[0], 7):
        d.line((x, size[1] // 2, x, size[1] // 2 + 60), fill="black")
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im.save(path)


class WyslijPlan(unittest.TestCase):
    """Zlecenie wyslij-plan: Facebook w „Wyślij” planuje jak Instagram (Zaplanuj, Teraz) i ma dodatkowo Szkic;
    domyślnie dzień publikacji o polecanej porze (bez danych 19:00) albo jutro; bez atrybutu onload z funkcją panelu; kolumny okna się nie nakładają."""
    T = {"id": "a", "project": "p", "title": "Opublikuj post S1", "kind": "publikacja", "channel": "facebook, instagram",
         "date": "2026-12-01", "detail": {}}
    NAMES = DATY + ("osTyp", "okpChans", "pubDef", "okpWhen", "okpAct", "okpOn", "okpHow", "okpWarn", "okpSendBox")

    def js(self, body, *names):
        return run_js(JS_BASE + "".join(js_fn(n) for n in names) + body)

    def box(self, t, pre="", step=1):
        return self.js(("const T=%s;const OKP={send:'a',step:%d,sel:{},when:{},more:{},edv:{}};D.tasks=[T];CONNECTED=['facebook','instagram'];"
                        % (json.dumps(t), step)) + pre + "console.log(JSON.stringify(okpSendBox(T)))", *self.NAMES)

    def test_facebook_zaplanuj_teraz_i_szkic(self):
        L = self.js("CONNECTED=['facebook','instagram'];console.log(JSON.stringify(okpChans(%s)))" % json.dumps(self.T),
                    "osTyp", "okpChans")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("facebook", "plan"), ("instagram", "plan")])
        self.assertTrue(L[0].get("draft"))
        self.assertFalse(L[1].get("draft"))
        h = self.box(self.T)
        for b in ('data-okpmode="plan"', 'data-okpmode="now"', 'data-okpmode="draft"'):
            self.assertIn(b, h)
        self.assertIn(">Zaplanuj<", h)
        self.assertIn(">Teraz<", h)
        self.assertIn(">Szkic<", h)
        self.assertEqual(h.count("zaplanuj na 2026-12-01, 19:00"), 2)       # Facebook i Instagram
        self.assertNotIn("Meta Business Suite", h)
        h = self.box(self.T, "okpWhen(T).mode='now';")
        self.assertEqual(h.count("opublikuj teraz"), 2)
        # Szkic: tylko Facebook (szkic w Meta Business Suite), Instagram pominięty
        h = self.box(self.T, "okpWhen(T).mode='draft';", step=2)
        self.assertIn("szkic w Meta Business Suite", h)
        self.assertNotIn("<b>Instagram</b>", h)
        act = self.js("const W={mode:'draft'},P={mode:'plan'};console.log(JSON.stringify([okpAct({how:'plan',draft:true},W),"
                      "okpAct({how:'plan'},W),okpAct({how:'plan',draft:true},P),okpAct({how:'draft'},P),okpAct({how:'manual'},P)]))", "okpAct")
        self.assertEqual(act, ["draft", "", "plan", "draft", ""])

    def test_facebook_niepolaczony_i_reklama_zostaja_szkicem(self):
        L = self.js("CONNECTED=[];console.log(JSON.stringify(okpChans(%s)))" % json.dumps(self.T), "osTyp", "okpChans")
        self.assertEqual(L[0]["how"], "draft")
        ad = dict(self.T, kind="reklama", channel="meta ads")
        L = self.js("CONNECTED=['facebook'];console.log(JSON.stringify(okpChans(%s)))" % json.dumps(ad), "osTyp", "okpChans")
        self.assertEqual([(c["k"], c["how"]) for c in L], [("facebook", "draft"), ("meta", "manual")])

    def test_wyslij_facebook_przez_plan(self):
        go = js_fn("okpGo")
        self.assertIn("okpAct(c,W)==='plan'", go)
        self.assertIn("okpAct(c,W)==='draft'", go)
        self.assertIn("'/api/publikacja/plan'", go)
        self.assertIn("Ta godzina już minęła", go)

    def test_domyslna_data_i_godzina(self):
        out = self.js("console.log(JSON.stringify([pubDef('2026-11-30'),pubDef('2026-11-20'),pubDef('2026-12-05'),pubDef(''),pubDef('2026-12-31')]))",
                      *DATY, "pubDef")
        self.assertEqual(out, [{"day": "2026-12-01", "time": "19:00"}, {"day": "2026-12-01", "time": "19:00"},
                               {"day": "2026-12-05", "time": "19:00"}, {"day": "2026-12-01", "time": "19:00"},
                               {"day": "2026-12-31", "time": "19:00"}])
        # koniec miesiąca i roku
        out = self.js("D.todayKey='2026-12-31';console.log(JSON.stringify(pubDef('2026-12-31')))", *DATY, "pubDef")
        self.assertEqual(out, {"day": "2027-01-01", "time": "19:00"})
        # dziś i po terminie: domyślnie „Teraz” (zlecenie 4.12); w przyszłości „Zaplanuj” na ten dzień o 19:00 (bez danych o odbiorcach)
        for d in ("2026-11-30", "2026-11-29"):
            h = self.box(dict(self.T, date=d))
            self.assertIn('data-okpmode="now" aria-pressed="true"', h)
            self.assertIn("opublikuj teraz", h)
            self.assertNotIn("data-okpday", h)
        h = self.box(dict(self.T, date="2026-12-03"))
        self.assertIn('data-okpday value="2026-12-03"', h)
        self.assertIn('data-okptime value="19:00"', h)
        # zapisany plan (zaplanowane:) ma pierwszeństwo
        h = self.box(dict(self.T, detail={"scheduled": "2026-12-04 10:30; facebook"}))
        self.assertIn('data-okpday value="2026-12-04"', h)
        self.assertIn('data-okptime value="10:30"', h)
        self.assertNotIn("'09:00'", HTML)            # stara domyślna godzina także w planie publikacji zadania

    def test_bez_onload_z_funkcja_panelu(self):
        self.assertNotIn('onload="okpFit', HTML)
        self.assertNotIn("onload=\\\"okpFit", HTML)
        self.assertIn("document.addEventListener('load',", HTML)
        self.assertIn("dataset.okpfit)okpFit(el)},true)", HTML)

    def test_kolumny_nie_nachodza(self):
        css = HTML[HTML.index(".okp-cols{"):][:1500]
        self.assertIn("grid-template-columns:minmax(0,380px) minmax(0,1fr)", css)
        self.assertIn(".okp-l>*,.okp-r>*{min-width:0;max-width:100%}", css)
        self.assertIn("@media (max-width:900px){.okp-cols{grid-template-columns:minmax(0,1fr)}", HTML)


class Kontrola(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.d = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.d)

    def test_ostry_i_rozmyty(self):
        picture(os.path.join(self.d, "ostry.png"))
        picture(os.path.join(self.d, "rozmyty.png"), blur=3)
        a, b = kontrola.check_image(os.path.join(self.d, "ostry.png")), kontrola.check_image(os.path.join(self.d, "rozmyty.png"))
        self.assertTrue(a["ostra"], a)
        self.assertEqual(a["opis"], "Grafika: ostra, 1080×1350")
        self.assertFalse(b["ostra"], b)
        self.assertIn("rozmazana", b["opis"])

    def test_rozmiar_i_story(self):
        picture(os.path.join(self.d, "grafika.png"), size=(800, 800))
        res = kontrola.check_post(self.d, "instagram, facebook, instagram story")
        self.assertEqual([r["miejsce"] for r in res], ["Facebook", "Instagram", "Story"])
        self.assertIn("za mała", res[0]["opis"])
        self.assertEqual(res[2]["opis"], "Story: brak grafika-story.png (1080×1920)")
        picture(os.path.join(self.d, "grafika.png"))
        picture(os.path.join(self.d, "grafika-story.png"), size=(1080, 1920))
        res = kontrola.check_post(self.d, "instagram story")
        self.assertEqual([(r["miejsce"], r["ok"]) for r in res], [("Story", True)])
        # wysoka grafika w kanale: kadr 4:5 utnie gęstą treść u góry i u dołu
        picture(os.path.join(self.d, "grafika.png"), size=(1080, 1920))
        res = kontrola.check_post(self.d, "facebook")
        self.assertFalse(res[0]["ok"])
        self.assertIn("kadr 4:5", res[0]["opis"])
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(kontrola.main([self.d, "facebook"]), 1)
        self.assertIn("UWAGA Facebook", out.getvalue())

    def test_kontrola_md(self):
        with open(os.path.join(self.d, "kontrola.md"), "w", encoding="utf-8") as f:
            f.write("ocena: do poprawy\n\n- literówka w drugim zdaniu\n- napis za mały na telefonie\n")
        r = kontrola.read_review(self.d)
        self.assertEqual((r["ocena"], r["punkty"]), ("do poprawy", ["literówka w drugim zdaniu", "napis za mały na telefonie"]))


class AutoPost(TP.Posty):
    """Automatyczne połączenie z postem: jeden pasujący post z API → link:, dwa → nic."""

    def setUp(self):
        super().setUp()
        self.pub._write("stan.json", {})
        with open(os.path.join(self.post, "post.md"), "w", encoding="utf-8") as f:
            f.write("# Drzwi\n\n## Facebook\nCisza w aucie zaczyna się od drzwi. Mata, folia i spokój na trasie.\n\n## Alt\nDrzwi\n")

    def item(self, link, day=TP.DAY, text="Cisza w aucie zaczyna się od drzwi! Mata, folia i spokój na trasie."):
        return {"kanal": "facebook", "link": link, "data": day, "tekst": text}

    def test_jeden_pasujacy(self):
        data, index = self.load()
        items = [self.item("https://www.facebook.com/111_9"), self.item("https://www.facebook.com/111_8", text="Inny post o kołach")]
        self.assertEqual(self.w.auto_link_posts("shield", items, data, index), 1)
        t = self.load()[0]["tasks"][0]
        self.assertEqual(t["detail"]["link"], "https://www.facebook.com/111_9")
        self.assertEqual(self.w.auto_links()[t["id"]], "https://www.facebook.com/111_9")
        # połączona publikacja nie łączy się drugi raz
        self.assertEqual(self.w.auto_link_posts("shield", items, *self.load()), 0)

    def test_dwa_pasujace_i_dzien_poza_zakresem(self):
        data, index = self.load()
        two = [self.item("https://www.facebook.com/111_9"), self.item("https://www.instagram.com/p/abc/")]
        self.assertEqual(self.w.auto_link_posts("shield", two, data, index), 0)
        far = [self.item("https://www.facebook.com/111_9", day="2026-11-25")]
        self.assertEqual(self.w.auto_link_posts("shield", far, data, index), 0)
        self.assertFalse(self.load()[0]["tasks"][0]["detail"].get("link"))


class AutoReklama(TR.PolaczReklame):
    def test_kod_w_nazwie_jedna_reklama(self):
        items = [{"id": "11", "nazwa": "K1 · Podłoga", "link": wyniki.meta.ad_link("act_123456", "11")},
                 {"id": "12", "nazwa": "K2 · Bagażnik A", "link": wyniki.meta.ad_link("act_123456", "12")},
                 {"id": "13", "nazwa": "K2 - Bagażnik B", "link": wyniki.meta.ad_link("act_123456", "13")}]
        self.assertEqual(self.w.auto_link_ads(self.pid, items), 1)
        self.assertEqual(wyniki.meta.ad_link_id(self.task("Przygotuj reklamę K1")["detail"]["link"]), "11")
        self.assertFalse(self.task("Przygotuj reklamę K2")["detail"].get("link"))        # dwie pasujące: nic
        self.assertIn(self.task("Przygotuj reklamę K1")["id"], self.w.auto_links())

    def test_lista_reklam_laczy_sama(self):
        self.connect(sync=False)
        code, out = self.get("/api/wyniki/reklamy-api")       # nazwy z atrapy: F2 i B1, kodów K1/K2 brak
        self.assertEqual(code, 200)
        self.assertFalse(self.task("Przygotuj reklamę K1")["detail"].get("link"))


only_own(AutoPost, TP.Posty)
only_own(AutoReklama, TR.PolaczReklame)

KAMP = """# Kampania: Posty

- stan: w toku

## Harmonogram
- [ ] Opublikuj post S1 „Drzwi” | kto: ty | kanał: instagram, facebook, instagram story | kiedy: %s

## Wyniki i wnioski
""" % TODAY


class Recenzja(Baza):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.join(self.folder, "kampanie"), exist_ok=True)
        with open(os.path.join(self.folder, "kampanie", "posty.md"), "w", encoding="utf-8") as f:
            f.write(KAMP)
        self.post = os.path.join(self.folder, "posty", TODAY + "-drzwi")
        os.makedirs(self.post)
        with open(os.path.join(self.post, "post.md"), "w", encoding="utf-8") as f:
            f.write("# Drzwi\n\n## Facebook\nCisza w aucie.\n")
        picture(os.path.join(self.post, "grafika.png"))
        self.pub = self.task("Opublikuj post S1 „Drzwi”")
        self.pid = self.pub["project"]

    def review(self, ocena, why=""):
        return server.post_review({"project": self.pid, "id": self.pub["id"], "ocena": ocena, "dlaczego": why})

    def read(self, *p):
        with open(os.path.join(self.folder, *p), encoding="utf-8") as f:
            return f.read()

    def test_tak_i_odrzucam(self):
        self.assertEqual(self.review("odrzuc")[0], 400)                    # bez „dlaczego”
        self.assertEqual(self.review("tak")[0], 200)
        self.assertEqual(self.review("odrzuc", "Za dużo tekstu na grafice.")[0], 200)
        rows = kontrola.read_reviews(self.folder)
        self.assertEqual([(r["ocena"], r["dzien"]) for r in rows], [("tak, w tę stronę", TODAY), ("odrzucam", TODAY)])
        self.assertIn("# Recenzje postów", self.read("marketing", "recenzje.md"))
        dec = self.read("DECYZJE.md")
        self.assertIn("Odrzucony post „Opublikuj post S1 „Drzwi””", dec)
        self.assertIn("Za dużo tekstu na grafice.", dec)
        st = server.post_state(self.pid, TODAY, self.pub["id"])[2]
        self.assertEqual(st["recenzje"][-1]["ocena"], "odrzucam")
        self.assertEqual([g["miejsce"] for g in st["grafika"]], ["Facebook", "Instagram", "Story"])

    def test_do_poprawy_zaklada_zadanie(self):
        code, err, extra = self.review("popraw", "Krótszy podpis, bez emotek.")
        self.assertEqual(code, 200, err)
        self.assertEqual(extra["title"], "Popraw post na %s: Krótszy podpis, bez emotek." % TODAY)
        self.assertTrue(self.task(extra["title"]))
        self.assertIn("do poprawy", self.read("marketing", "recenzje.md"))

    def test_tak_z_uwagami_zaklada_zadanie(self):
        """10.12: uwaga wpisana przy „Tak, w tę stronę” nie trafiła do agenta."""
        code, err, extra = self.review("tak", "Zmień haczyk na E36 i dodaj szkic auta.")
        self.assertEqual(code, 200, err)
        self.assertTrue(extra["title"].startswith("Popraw post na %s: Kierunek dobry" % TODAY))
        self.assertTrue(self.task(extra["title"]))
        self.assertIn("tak, w tę stronę", self.read("marketing", "recenzje.md"))
        code, err, extra = self.review("tak", "Super.")                     # krótka pochwała: bez zadania
        self.assertEqual((code, extra.get("title")), (200, None))

    def test_sprawdz_post_zadanie_agenta(self):
        code, err, extra = server.post_check({"project": self.pid, "date": TODAY, "id": self.pub["id"]})
        self.assertEqual(code, 200, err)
        self.assertEqual(extra["title"], "Sprawdź post na %s: Opublikuj post S1 „Drzwi”" % TODAY)
        t = self.task(extra["title"])
        self.assertEqual(t["executor"], "claude")
        self.assertIn("kontrola.md", t["detail"]["doneWhen"])
        self.assertIn("kontrola.py", t["detail"]["doneWhen"])
        self.assertEqual(server.post_check({"project": self.pid, "date": TODAY, "id": self.pub["id"]})[0], 409)

    def test_kontekst_rozmowy_o_poscie(self):
        data, index = server.load_projects()
        t = next(x for x in data["tasks"] if x["id"] == self.pub["id"])
        self.review("tak")
        ctx = "\n".join(server.post_chat_context(t, data, index))
        for x in ("Cisza w aucie.", "grafika.png", "instagram story", "tak, w tę stronę", "tylko w tym folderze"):
            self.assertIn(x, ctx)
        self.manager.post_context = server.post_chat_context
        self.assertIn("Tekst z post.md", self.manager.task_context(t, data, index))


class Polecenia(unittest.TestCase):
    def test_agenci_czytaja_recenzje_i_kontrole(self):
        src = open(os.path.join(TESTY, "..", "agents.py"), encoding="utf-8").read()
        body = src[src.index("    def post_detail("):src.index("    def result_detail(")]
        for x in ("REVIEW_FILE", "KONTROLA_PY", "POST_CHECK_FILE", "grafika-story.png 1080×1920", "wyższej rozdzielczości"):
            self.assertIn(x, body)
        week = src[src.index("    def week_detail("):][:3000]
        self.assertIn("marketing/recenzje.md", week)

    def test_okno_recenzja_i_znacznik(self):
        m = js_fn("osModal")
        for x in ("Tak, w tę stronę", "Do poprawy", "Odrzucam", "data-okpwhy", "Sprawdź post", "grp('rc','Recenzja'"):
            self.assertIn(x, m)
        self.assertIn("osRev(t)", js_fn("osRow"))
        self.assertIn("PJD.post", js_fn("dockTarget"))


if __name__ == "__main__":
    unittest.main()
