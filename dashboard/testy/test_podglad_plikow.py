"""Podgląd plików (pliki.py, GET /api/pliki, /api/pliki/plik, /api/pliki/info, /api/pliki/zip; panel: fvOpen, Pliki).

Bezpieczeństwo: tylko folder projektu i karty, bez .., ukrytych, sekretów i dowiązań wychodzących; typ MIME z serwera,
nosniff; HTML z CSP sandbox bez sieci, SVG w piaskownicy; Range; bez logowania nic. Panel: rodzaje plików, JSON, JSONL,
Markdown z obrazami względnymi, tabela CSV/TSV, ścieżki w wyniku jako odnośniki do podglądu.
"""
import io
import json
import os
import re
import subprocess
import unittest
import zipfile
from urllib.parse import urlencode

from test_blokady import NODE
from test_instagram import PANEL, panel_parts, read
from test_serwer import REMOTE, Serwer
from wspolne import server

import pliki

HTML = "<!doctype html><title>x</title><script>document.title='skrypt'</script><p>koszyk</p>"


class Funkcje(unittest.TestCase):
    def test_rodzaje_i_typy(self):
        for name, kind in (("a.json", "json"), ("b.jsonl", "jsonl"), ("c.md", "md"), ("d.csv", "csv"), ("e.tsv", "tsv"),
                           ("f.log", "text"), ("g.py", "text"), ("Makefile", "text"), ("h.PNG", "image"), ("i.svg", "svg"),
                           ("j.pdf", "pdf"), ("k.mov", "video"), ("l.m4a", "audio"), ("m.html", "html"), ("n.bin", "other")):
            self.assertEqual(pliki.kind_of(name), kind, name)
        for name in ("a.json", "c.md", "f.log", "d.csv"):
            self.assertEqual(pliki.mime_of(name), ("text/plain; charset=utf-8", []), name)   # tekst nigdy wykonywany
        ctype, extra = pliki.mime_of("m.html")
        csp = dict(extra)["Content-Security-Policy"]
        self.assertTrue(csp.startswith("sandbox allow-scripts;"))
        self.assertNotIn("allow-same-origin", csp)
        self.assertIn("default-src 'none'", csp)
        self.assertIn("connect-src 'none'", csp)
        self.assertIn("sandbox;", dict(pliki.mime_of("i.svg")[1])["Content-Security-Policy"])
        self.assertEqual(pliki.mime_of("n.exe")[0], "application/octet-stream")

    def test_sciezki_i_sekrety(self):
        for rel in ("../x", "a/../../x", "/etc/passwd", "~/x", ".env", "a/.git/config", ".env.local", "klucz.pem",
                    "a/id_ed25519", "moj-token.txt", "panel.env", "serwer.key", "C:/x", "a\x00b", "sekrety/secret.json"):
            self.assertIsNone(pliki.clean_rel(rel), rel)
        self.assertEqual(pliki.clean_rel("./a//b/c.md"), "a/b/c.md")
        self.assertEqual(pliki.clean_rel(""), "")

    def test_zakres(self):
        self.assertIsNone(pliki.parse_range("", 100))
        self.assertEqual(pliki.parse_range("bytes=0-9", 100), (0, 9))
        self.assertEqual(pliki.parse_range("bytes=90-", 100), (90, 99))
        self.assertEqual(pliki.parse_range("bytes=-10", 100), (90, 99))
        self.assertEqual(pliki.parse_range("bytes=100-", 100), (-1, -1))
        self.assertEqual(pliki.parse_range("bytes=0-", 10 * pliki.RESPONSE_MAX)[1], pliki.RESPONSE_MAX - 1)


class Api(Serwer):
    def setUp(self):
        super().setUp()
        d = os.path.join(self.folder, "pakiety-do-auta")
        os.makedirs(os.path.join(d, "wizualizacje"))
        os.makedirs(os.path.join(self.folder, ".git"), exist_ok=True)
        files = {"warianty.json": '{"a": [1, 2]}', "BRIEF.md": "# Brief\n\n![k](karta.png)\n", "koszyk.html": HTML,
                 "logo.svg": "<svg xmlns='http://www.w3.org/2000/svg'><script>alert(1)</script></svg>",
                 "agent.log": "".join("wiersz %d\n" % i for i in range(1000)), ".env": "TOKEN=tajne",
                 "klucz.pem": "tajne", "api-token.txt": "tajne", "wizualizacje/przod.png": "\x89PNG",
                 "dane.bin": "\x00\x01"}
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
        with open(os.path.join(self.folder, ".git", "config"), "w") as f:
            f.write("tajne")
        self.outside = os.path.join(self.tmp, "poza")
        os.makedirs(self.outside)
        with open(os.path.join(self.outside, "tajne.txt"), "w") as f:
            f.write("tajne")
        os.symlink(os.path.join(self.outside, "tajne.txt"), os.path.join(d, "dowiazanie.txt"))
        os.symlink(self.outside, os.path.join(d, "folder-poza"))

    def get(self, route, headers=None, **q):
        return self.request("GET", route + "?" + urlencode(dict({"project": "projekt-testowy"}, **q)), headers=headers)

    def raw(self, route, headers=None, **q):
        import http.client
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        try:
            conn.request("GET", route + "?" + urlencode(dict({"project": "projekt-testowy"}, **q)), headers=headers or {})
            r = conn.getresponse()
            return r.status, {k.lower(): v for k, v in r.getheaders()}, r.read()
        finally:
            conn.close()

    def test_lista_folderu(self):
        status, _, text = self.get("/api/pliki")
        self.assertEqual(status, 200)
        j = json.loads(text)
        self.assertEqual(j["root"], "projekt")
        self.assertIn("pakiety-do-auta", [x["name"] for x in j["items"] if x["dir"]])
        self.assertNotIn(".git", text)
        status, _, text = self.get("/api/pliki", path="pakiety-do-auta")
        j = json.loads(text)
        names = {x["name"]: x for x in j["items"]}
        self.assertEqual(set(names), {"warianty.json", "BRIEF.md", "koszyk.html", "logo.svg", "agent.log", "wizualizacje",
                                      "dane.bin"})                         # bez .env, *.pem, *token*, dowiązań poza
        self.assertEqual(names["warianty.json"]["kind"], "json")
        self.assertEqual(names["koszyk.html"]["kind"], "html")
        self.assertTrue(names["wizualizacje"]["dir"])
        self.assertIsInstance(names["agent.log"]["mtime"], int)
        for path in ("..", "../poza", "pakiety-do-auta/folder-poza", ".git", "nie-ma"):
            self.assertEqual(self.get("/api/pliki", path=path)[0], 404, path)
        self.assertEqual(self.get("/api/pliki", project="nie-ma")[0], 404)

    def test_typy_i_naglowki(self):
        status, h, body = self.raw("/api/pliki/plik", path="pakiety-do-auta/warianty.json")
        self.assertEqual((status, body), (200, b'{"a": [1, 2]}'))
        self.assertEqual(h["content-type"], "text/plain; charset=utf-8")
        self.assertEqual(h["x-content-type-options"], "nosniff")
        self.assertTrue(h["content-disposition"].startswith("inline"))
        status, h, body = self.raw("/api/pliki/plik", path="pakiety-do-auta/koszyk.html")
        self.assertEqual(status, 200)
        self.assertEqual(h["content-type"], "text/html; charset=utf-8")
        self.assertTrue(h["content-security-policy"].startswith("sandbox allow-scripts;"))
        self.assertNotIn("allow-same-origin", h["content-security-policy"])
        status, h, _ = self.raw("/api/pliki/plik", path="pakiety-do-auta/logo.svg")
        self.assertEqual(h["content-type"], "image/svg+xml")
        self.assertIn("sandbox;", h["content-security-policy"])
        self.assertNotIn("allow-scripts", h["content-security-policy"])
        status, h, _ = self.raw("/api/pliki/plik", path="pakiety-do-auta/dane.bin")
        self.assertEqual(h["content-type"], "application/octet-stream")
        self.assertTrue(h["content-disposition"].startswith("attachment"))     # nieznany typ tylko do pobrania
        status, h, _ = self.raw("/api/pliki/plik", path="pakiety-do-auta/BRIEF.md", pobierz="1")
        self.assertEqual(h["content-disposition"], "attachment; filename*=UTF-8''BRIEF.md")
        status, _, text = self.get("/api/pliki/info", path="pakiety-do-auta/agent.log")
        j = json.loads(text)
        self.assertEqual((j["name"], j["kind"], j["size"]), ("agent.log", "text", sum(len("wiersz %d\n" % i) for i in range(1000))))

    def test_odmowa(self):
        for path in ("pakiety-do-auta/.env", "pakiety-do-auta/klucz.pem", "pakiety-do-auta/api-token.txt", ".git/config",
                     "pakiety-do-auta/dowiazanie.txt", "pakiety-do-auta/folder-poza/tajne.txt", "../poza/tajne.txt",
                     os.path.join(self.outside, "tajne.txt"), "pakiety-do-auta/../../poza/tajne.txt", "", "nie-ma.md"):
            for route in ("/api/pliki/plik", "/api/pliki/info"):
                status, _, body = self.raw(route, path=path)
                self.assertEqual(status, 404, (route, path))
                self.assertNotIn(b"tajne", body)
        status, _, body = self.raw("/api/pliki/zip", path="pakiety-do-auta")
        self.assertEqual(status, 200)
        names = zipfile.ZipFile(io.BytesIO(body)).namelist()
        self.assertIn("warianty.json", names)
        self.assertIn("wizualizacje/przod.png", names)
        self.assertFalse([n for n in names if ".env" in n or ".pem" in n or "token" in n or "tajne" in n or "poza" in n], names)

    def test_zakres(self):
        status, h, body = self.raw("/api/pliki/plik", headers={"Range": "bytes=0-9"}, path="pakiety-do-auta/agent.log")
        self.assertEqual((status, body), (206, b"wiersz 0\nw"))
        self.assertEqual(h["accept-ranges"], "bytes")
        self.assertTrue(h["content-range"].startswith("bytes 0-9/"))
        status, h, _ = self.raw("/api/pliki/plik", headers={"Range": "bytes=999999-"}, path="pakiety-do-auta/agent.log")
        self.assertEqual(status, 416)

    def test_bez_logowania_nic(self):
        saved = server.TOKEN
        server.TOKEN = "haslo-do-testow"
        try:
            for route in ("/api/pliki", "/api/pliki/plik", "/api/pliki/info", "/api/pliki/zip"):
                status, _, body = self.raw(route, headers=REMOTE, path="pakiety-do-auta/warianty.json")
                self.assertIn(status, (401, 403), route)
                self.assertNotIn(b'"a"', body)
        finally:
            server.TOKEN = saved

    def test_karta_w_innym_folderze(self):
        card = os.path.join(self.tmp, "szkice", "projekt-testowy")
        os.makedirs(os.path.join(card, "posty"))
        os.replace(os.path.join(self.folder, "KARTA.md"), os.path.join(card, "KARTA.md"))
        os.symlink(os.path.join(card, "KARTA.md"), os.path.join(self.folder, "KARTA.md"))
        with open(os.path.join(card, "posty", "post.md"), "w") as f:
            f.write("# Post")
        j = json.loads(self.get("/api/pliki")[2])
        self.assertEqual([r["id"] for r in j["roots"]], ["projekt", "karta"])
        j = json.loads(self.get("/api/pliki", root="karta")[2])
        self.assertIn("posty", [x["name"] for x in j["items"]])
        self.assertEqual(self.raw("/api/pliki/plik", root="karta", path="posty/post.md")[2], b"# Post")
        self.assertEqual(self.raw("/api/pliki/plik", path="posty/post.md")[2], b"# Post")      # bez root: jak materiał:
        self.assertEqual(self.raw("/api/pliki/plik", path="KARTA.md")[0], 200)                 # dowiązanie do karty
        self.assertEqual(self.raw("/api/pliki/plik", root="inny", path="posty/post.md")[0], 404)


class Panel(unittest.TestCase):
    """Funkcje podglądu z panel.html w node."""
    @classmethod
    def setUpClass(cls):
        html = read(PANEL).decode("utf-8")
        cls.html = html
        cls.code = panel_parts(html, ["esc", "pl", "shortT", "MDSEP", "mdCells", "mdInl", "md", "csvParse", "moVal",
                                      "FV_LIM", "FV", "FVR", "FV_K", "fvKind", "FV_TXT", "FV_LBL", "fvSize", "fvDate", "fvAdd",
                                      "fvUrl", "fvReg", "fvJoin", "fvBody", "fvText", "fvParsed", "fvMark", "fvJ",
                                      "fvJson", "fvJsonl", "fvMd", "fvTable", "FV_PATH", "fvPaths", "fvPhone"])

    def run_js(self, body):
        js = ("var MD_REL=null,LIVE=true,FVJ=0,matchMedia=q=>({matches:false});let out={};\n" + self.code + "\n" + body +
              "\nconsole.log(JSON.stringify(out));")
        p = subprocess.run([NODE, "-e", js], capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_rodzaj_jak_na_serwerze(self):
        names = ["a.json", "b.jsonl", "c.md", "d.csv", "e.tsv", "f.log", "g.py", "Makefile", "h.PNG", "i.svg", "j.pdf",
                 "k.mov", "l.m4a", "m.html", "n.bin", "o.yml", "p.webm"]
        o = self.run_js("out.k=%s.map(fvKind);" % json.dumps(names))
        self.assertEqual(o["k"], [pliki.kind_of(n) for n in names])

    def test_json_drzewo_i_szukanie(self):
        doc = {"projekt": "pakiety", "pakiety": [{"nazwa": "Podstawowy", "cena": 1290}, {"nazwa": "Pełny", "cena": 3490}],
               "aktywny": True, "uwagi": None}
        o = self.run_js("""FV.f={name:'w.json'};FV.kind='json';FV.txt=%s;FV.q='';out.all=fvBody();FV.parsed=undefined;
FV.q='pełny';out.q=fvBody();FV.q='nie-ma-tego';out.none=fvBody();FV.parsed=undefined;FV.txt='{zle';out.bad=fvBody();"""
                        % json.dumps(json.dumps(doc, ensure_ascii=False)))
        self.assertIn('<span class="fv-k">projekt</span>', o["all"])
        self.assertIn("<details class=\"fv-jd\" open>", o["all"])
        self.assertIn('class="fv-jb">true<', o["all"])
        self.assertIn("<mark>Pełny</mark>", o["q"])
        self.assertNotIn("Podstawowy", o["q"])                       # tylko gałęzie z trafieniem
        self.assertIn("Brak trafień", o["none"])
        self.assertIn("To nie jest poprawny JSON", o["bad"])
        self.assertIn('class="fv-code', o["bad"])                     # treść jako tekst z numerami wierszy

    def test_jsonl_tekst_tabela(self):
        o = self.run_js("""FV.f={name:'p.jsonl'};FV.kind='jsonl';FV.q='';FV.txt='{"type":"system"}\\n{"type":"result","x":1}\\nzly wiersz\\n';
out.l=fvBody();FV.kind='text';FV.wrap=false;FV.txt='a\\n<b>\\n';out.t=fvBody();
FV.kind='tsv';FV.txt='A\\tB\\n1\\t2\\n';out.tsv=fvBody();FV.kind='csv';FV.txt='a;b\\n"x;y";2\\n';out.csv=fvBody();""")
        self.assertEqual(o["l"].count('<details class="fv-jd fv-row">'), 2)
        self.assertIn("fv-bad", o["l"])
        self.assertIn('<span class="fv-n" aria-hidden="true">2</span><span class="fv-c">&lt;b&gt;</span>', o["t"])
        self.assertNotIn(" wrap", o["t"].split(">")[0])
        self.assertIn('<th scope="col">A</th><th scope="col">B</th>', o["tsv"])
        self.assertIn("<td>x;y</td>", o["csv"])

    def test_markdown_obrazy_i_odnosniki_wzgledne(self):
        o = self.run_js("""FV.f={name:'BRIEF.md',path:'pakiety/BRIEF.md',project:'p'};FV.kind='md';
FV.txt='# T\\n\\n![Karta](karta.png) [Oceny](oceny.csv) [poza](../../x.md) [www](https://example.com) ![z](https://zly.pl/a.png)';
out.h=fvBody();""")
        h = o["h"]
        self.assertIn('<img class="fv-mdimg" loading="lazy" src="/api/pliki/plik?project=p&amp;path=pakiety%2Fkarta.png" alt="Karta">', h)
        self.assertRegex(h, r'<a href="/api/pliki/plik\?project=p&amp;path=pakiety%2Foceny.csv" data-fvo="f\d+">Oceny</a>')
        self.assertNotIn("x.md", re.sub(r">[^<]*<", "><", h).replace("poza", ""))   # poza folderem: sam tekst
        self.assertIn('href="https://example.com"', h)
        self.assertNotIn("zly.pl/a.png\"", h)                         # bez obrazów z internetu

    def test_obraz_svg_html_pdf(self):
        o = self.run_js("""const k=n=>{FV.f={name:n,url:'/u',dl:'/u?pobierz=1',size:10};FV.kind=fvKind(n);FV.z={s:1,x:0,y:0};return fvBody()};
out.svg=k('a.svg');out.html=k('k.html');out.pdf=k('o.pdf');out.vid=k('f.mp4');out.bin=k('x.bin');""")
        self.assertIn('<img src="/u"', o["svg"])                       # SVG tylko jako obraz
        self.assertIn('sandbox="allow-scripts"', o["html"])
        self.assertNotIn("allow-same-origin", o["html"])
        self.assertIn('<iframe class="fv-frame fv-pdf" src="/u"', o["pdf"])
        self.assertIn("playsinline", o["vid"])
        self.assertIn(">Pobierz</a>", o["bin"])

    def test_sciezki_w_wyniku(self):
        o = self.run_js("""out.h=fvPaths('Gotowe: pakiety/koszyk.html i dane.json, a ../poza.md nie. <b>',{project:'p'});""")
        self.assertRegex(o["h"], r'<a class="fv-lk" href="/api/pliki/plik\?project=p&amp;path=pakiety%2Fkoszyk.html" data-fvo="f\d+"')
        self.assertIn(">dane.json</a>", o["h"])
        self.assertNotIn(">../poza.md<", o["h"])
        self.assertIn("&lt;b&gt;", o["h"])

    def test_zakladka_pliki_i_trasy(self):
        self.assertIn("['pliki','Pliki'],['polaczenia','Połączenia']", self.html)
        self.assertIn("else if(tab==='pliki')body=pfView(p);", self.html)
        self.assertIn("|strona|pliki|polaczenia)$/", self.html)


if __name__ == "__main__":
    unittest.main()
