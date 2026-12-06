"""Materiał zadania podany adresem pliku na GitHubie (materiał: https://github.com/<repo>/blob/<gałąź>/<ścieżka>):
/api/plik czyta go z kopii repozytorium w folderze projektu (origin = to repozytorium), a bez kopii, bez gałęzi albo bez
pliku odpowiada komunikatem z polem "github" (link do pliku). Szuflada pokazuje wtedy „Otwórz na GitHubie”."""
import json
import os
import subprocess
import unittest
from urllib.parse import urlencode

from test_blokady import NODE
from test_instagram import PANEL, panel_parts, read
from test_serwer import Serwer

BRIEF = "# Design brief\n\n## 1. Ekrany\n\nEkrany 1–7 i 9–11.\n"
URL = "https://github.com/firma/aplikacja/blob/main/docs/04-design-brief.md"


def git(folder, *args):
    subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "-c", "init.defaultBranch=main",
                    "-c", "commit.gpgsign=false"] + list(args), cwd=folder, check=True, capture_output=True)


class Api(Serwer):
    def setUp(self):
        super().setUp()
        with open(os.path.join(self.folder, "ZADANIA.md"), "a", encoding="utf-8") as f:
            f.write("\n- [ ] Zaprojektuj ekrany według design briefu | kto: ty\n  materiał: %s\n" % URL)

    def repo(self, origin="git@github.com:firma/aplikacja.git"):
        os.makedirs(os.path.join(self.folder, "docs"), exist_ok=True)
        with open(os.path.join(self.folder, "docs", "04-design-brief.md"), "w", encoding="utf-8") as f:
            f.write(BRIEF)
        git(self.folder, "init", "-q")
        git(self.folder, "remote", "add", "origin", origin)
        git(self.folder, "add", "-A")
        git(self.folder, "commit", "-q", "-m", "start")
        git(self.folder, "checkout", "-q", "-b", "dev")
        with open(os.path.join(self.folder, "docs", "inny.md"), "w", encoding="utf-8") as f:
            f.write("# Tylko na dev\n")
        git(self.folder, "add", "-A")
        git(self.folder, "commit", "-q", "-m", "dev")
        git(self.folder, "checkout", "-q", "main")

    def get(self, path, **q):
        status, _, text = self.request("GET", "/api/plik?" + urlencode(dict({"project": "projekt-testowy", "path": path}, **q)))
        return status, json.loads(text)

    def test_material_w_danych_zadania(self):
        t = next(x for x in self.data()["tasks"] if x["title"].startswith("Zaprojektuj ekrany"))
        self.assertEqual(t["detail"]["refs"], [{"path": URL, "anchor": ""}])

    def test_bez_kopii_repozytorium_link(self):
        status, answer = self.get(URL)
        self.assertEqual(status, 404)
        self.assertEqual(answer["error"], "Panel nie ma kopii repozytorium firma/aplikacja. Plik otworzysz na GitHubie.")
        self.assertEqual(answer["github"], URL)

    def test_plik_z_kopii_na_dysku(self):
        self.repo()
        status, answer = self.get(URL)
        self.assertEqual(status, 200, answer)
        self.assertEqual((answer["text"], answer["title"]), (BRIEF, "Design brief"))
        # kotwica wiersza GitHuba (#L3) nie jest sekcją; sekcja po numerze działa
        self.assertEqual(self.get(URL, anchor="L3")[0], 200)
        status, answer = self.get(URL, anchor="1")
        self.assertEqual((status, answer["title"]), (200, "1. Ekrany"))

    def test_plik_z_innej_galezi(self):
        self.repo()
        status, answer = self.get("https://github.com/firma/aplikacja/blob/dev/docs/inny.md")
        self.assertEqual((status, answer.get("text")), (200, "# Tylko na dev\n"))
        status, answer = self.get("https://github.com/firma/aplikacja/blob/main/docs/inny.md")
        self.assertEqual(status, 404)
        self.assertEqual(answer["error"], "Pliku docs/inny.md nie ma w repozytorium firma/aplikacja na gałęzi main.")
        self.assertTrue(answer["missing"])
        self.assertEqual(answer["github"], "https://github.com/firma/aplikacja/blob/main/docs/inny.md")

    def test_brak_galezi_i_inne_repozytorium(self):
        self.repo()
        status, answer = self.get("https://github.com/firma/aplikacja/blob/stara/docs/04-design-brief.md")
        self.assertEqual(status, 404)
        self.assertIn("nie ma gałęzi stara", answer["error"])
        self.assertEqual(answer["github"], "https://github.com/firma/aplikacja/blob/stara/docs/04-design-brief.md")
        status, answer = self.get("https://github.com/inna/aplikacja/blob/main/docs/04-design-brief.md")
        self.assertEqual(status, 404)
        self.assertIn("nie ma kopii repozytorium inna/aplikacja", answer["error"])

    def test_obraz_i_odmowa_wyjscia(self):
        self.repo()
        with open(os.path.join(self.tmp, "poza.md"), "w", encoding="utf-8") as f:
            f.write("tajne\n")
        status, answer = self.get("https://github.com/firma/aplikacja/blob/main/docs/ekran.png")
        self.assertEqual(status, 404)
        self.assertIn("tylko pliki .md, .txt i .csv", answer["error"])
        for bad in ("https://github.com/firma/aplikacja/blob/main/../poza.md",
                    "https://github.com/firma/aplikacja/blob/main/docs/%2e%2e/%2e%2e/poza.md",
                    "https://github.com/firma/aplikacja/blob/..%2f/poza.md",
                    "javascript://github.com/firma/aplikacja/blob/main/docs/04-design-brief.md"):
            status, answer = self.get(bad)
            self.assertEqual(status, 404, bad)
            self.assertNotIn("tajne", json.dumps(answer))
            self.assertNotIn("github", answer, bad)


@unittest.skipUnless(NODE, "brak node")
class Widok(unittest.TestCase):
    """Szuflada materiału z adresem GitHuba: komunikat serwera i przycisk „Otwórz na GitHubie”."""

    def run_js(self, body):
        html = read(PANEL).decode("utf-8")
        code = panel_parts(html, ["esc", "pl", "shortT", "MDSEP", "mdCells", "mdInl", "md", "MO_EXT", "MO_TAG", "MO_NAMES",
                                  "moGh", "moGhLabel", "moGhBtn", "moKind", "moKey", "moHuman", "moName", "moMatch", "mdSecs",
                                  "mdSecText", "mdMsg", "mdSig", "csvParse", "moVal", "moCp", "moBody", "moMdHtml",
                                  "moCsvHtml", "moUrl", "moView", "matKey", "refLabel", "matInner"])
        js = """let LIVE=true,DR=null,MOC=[];const MV={},loads=[];
const loadMat=(pid,r,br)=>loads.push(pid+'|'+r.path+'#'+r.anchor);
const t={id:'b',project:'p',title:'Zaprojektuj ekrany',detail:{refs:[]}};
const v=(path)=>({path:path,anchor:'',br:'',k:'p|'+path+'#',kind:moKind(path)});
const out={};
%s
%s
JSON.stringify(out);
""" % (code, body)
        lines = js.rstrip().split("\n")
        lines[-1] = "console.log(" + lines[-1].rstrip(";") + ");"
        r = subprocess.run([NODE, "-"], input="\n".join(lines), capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_blad_z_przyciskiem(self):
        o = self.run_js("""MV['p|%s#']={ok:false,error:'Panel nie ma kopii repozytorium firma/aplikacja. Plik otworzysz na GitHubie.',github:'%s'};
out.h=moView(t,v('%s'));out.m=matInner(t,{path:'%s',anchor:''});""" % (URL, URL, URL, URL))
        h = o["h"]
        self.assertIn("Panel nie ma kopii repozytorium firma/aplikacja.", h)
        self.assertIn('<a class="btn sm" href="%s" target="_blank" rel="noopener noreferrer">Otwórz na GitHubie</a>' % URL, h)
        self.assertIn("GitHub: firma/aplikacja · docs/04-design-brief.md", h)
        self.assertIn(">Otwórz na GitHubie</a>", o["m"])

    def test_tresc_bez_pobierania(self):
        o = self.run_js("""MV['p|%s#']={ok:true,title:'Design brief',text:%s};out.h=moView(t,v('%s'));
out.img=moView(t,v('https://github.com/firma/aplikacja/blob/main/docs/ekran.png'));out.loads=loads;
out.zly=moGh('javascript:alert(1)');""" % (URL, json.dumps(BRIEF), URL))
        self.assertIn("Ekrany 1–7 i 9–11.", o["h"])
        self.assertIn(">Otwórz na GitHubie</a>", o["h"])
        self.assertNotIn(">Pobierz</a>", o["h"])                  # pobieranie działa tylko dla plików z folderu projektu
        self.assertIn(">Otwórz na GitHubie</a>", o["img"])
        self.assertNotIn("/api/plik/surowy", o["img"])
        self.assertEqual(o["loads"], [])
        self.assertEqual(o["zly"], "")


if __name__ == "__main__":
    unittest.main()
