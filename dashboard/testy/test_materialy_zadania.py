"""Materiały zadania właściciela: lista w „Twój ruch” (materiał: zadania i pliki zadań z po:), podgląd .md sekcjami
z „Kopiuj”, .csv tabelą z pobraniem, kotwica sekcji; /api/plik dla .csv i pobierania, film z /api/plik/surowy,
odmowa ścieżek spoza folderu projektu."""
import json
import os
import re
import subprocess
import unittest
from urllib.parse import urlencode

from test_blokady import NODE
from test_instagram import PANEL, panel_parts, read
from test_serwer import Serwer
from wspolne import TODAY

SZKICE = """# Szkice pierwszej wiadomości: 10 firm A

Wysyła tylko właściciel.

Wspólny podpis:

```
Jan Kowalski
Firma, firma.pl
```

## 1. Alfa sp. z o.o., Wrocław

- Do: biuro@alfa.pl
- Dlaczego: ogłoszenie z 01.12.
- Temat: Zamówienia bez przepisywania

Dzień dobry,

w Państwa ogłoszeniu szukają Państwo osoby do zamówień.

Czy pasuje Państwu rozmowa?

## 2. Beta, Opole

- Do: formularz na stronie
- Temat: Integracja sklepu

Dzień dobry,

druga wiadomość.

## Zasady pracy agentów

Bez cen.

### Szczegóły

Tylko właściciel wysyła.
"""

CSV = 'Nr,Nazwa,Miasto,Kontakt firmowy,Źródło\n1,Alfa sp. z o.o.,Wrocław,biuro@alfa.pl,https://alfa.pl/kontakt\n' \
      '2,"Beta, ""Hurt""",Opole,"tel. 1;\nfax 2",\n'

ZADANIA = """# Zadania: Projekt testowy

## Etap: Leady

- [x] Wybierz 10 firm z nowej listy leadów i przygotuj szkice | kto: claude | kiedy: %(today)s
  cel: lista firm i szkice
  materiał: leady/leady.md
  materiał: leady/leady.csv
  materiał: leady/szkice.md
  wynik: 2 firmy, szkice w leady/szkice.md, podgląd leady/mapa.png
- [ ] Napisz do 10 wybranych firm z nowej listy leadów | kto: ty | kiedy: %(today)s | po: Wybierz 10 firm z nowej listy
  cel: pierwsza wiadomość wysłana
  materiał: KARTA.md#Zasady pracy agentów
  materiał: kampanie/pozyskanie.md
  pyta: Data wysłania [data]; Kanał wysyłki [tekst, np. nazwa kanału]
""" % {"today": TODAY}


@unittest.skipUnless(NODE, "brak node")
class Widok(unittest.TestCase):
    """Funkcje listy i podglądu z panel.html w node."""

    def run_js(self, body):
        html = read(PANEL).decode("utf-8")
        code = panel_parts(html, ["esc", "pl", "shortT", "MDSEP", "mdCells", "mdInl", "md", "isTxt", "resFiles",
                                  "MO_EXT", "MO_TAG", "MO_NAMES", "moGh", "moGhLabel", "moGhBtn",
                                  "moKind", "moKey", "ownMatList", "moHuman", "moName",
                                  "moBox", "moMatch", "mdSecs", "mdSecText", "mdMsg", "mdSig", "csvParse", "moVal",
                                  "moCp", "moBody", "moMdHtml", "moCsvHtml", "moUrl", "moView"])
        js = """let LIVE=true,DR=null,MOC=[];const MV={},loads=[];
const loadMat=(pid,r,br)=>loads.push(pid+'|'+r.path+'#'+r.anchor);
function readBranch(){return ''}
%s
const det=(o)=>Object.assign({goal:'',doneWhen:'',refs:[],steps:[],result:'',left:'',notes:[],fields:[],asks:[],answers:[]},o);
const pre={id:'a',project:'p',title:'Wybierz 10 firm z nowej listy leadów i przygotuj szkice',state:'done',deps:[],
  detail:det({refs:[{path:'leady/leady.md',anchor:''},{path:'leady/leady.csv',anchor:''},{path:'leady/szkice.md',anchor:''},{path:'Reaserch/LeadyV2',anchor:''}],
  result:'2 firmy, szkice w leady/szkice.md, podgląd leady/mapa.png',left:'zdanie ze szkice.md do dopisania'})};
const old={id:'c',project:'p',title:'Wybierz 10 firm z listy LeadyV2',state:'cancelled',deps:[],detail:det({refs:[{path:'stare.md',anchor:''}]})};
const own={id:'b',project:'p',title:'Napisz do 10 wybranych firm',state:'todo',executor:'ty',deps:[],
  detail:det({refs:[{path:'KARTA.md',anchor:'Zasady pracy agentów'},{path:'kampanie/pozyskanie.md',anchor:''},{path:'leady/szkice.md',anchor:''}]})};
pre.deps.push(own);old.deps.push(own);
const D={tasks:[pre,old,own]};
const out={};
%s
JSON.stringify(out);
""" % (code, body)
        lines = js.rstrip().split("\n")
        lines[-1] = "console.log(" + lines[-1].rstrip(";") + ");"
        r = subprocess.run([NODE, "-"], input="\n".join(lines), capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_lista_materialow(self):
        o = self.run_js("""out.L=ownMatList(own).map(r=>[r.path,r.anchor,r.from?'pre':'own']);
MV['p|leady/szkice.md#']={ok:true,title:'Szkice pierwszej wiadomości',text:''};
out.box=moBox(own);out.loads=loads;out.names=ownMatList(own).map(r=>moName(own,r));""")
        # najpierw pliki poprzednika (wynik: i materiał:), bez folderu i bez anulowanego poprzednika, potem materiały zadania
        self.assertEqual(o["L"], [["leady/mapa.png", "", "pre"], ["leady/leady.md", "", "pre"], ["leady/leady.csv", "", "pre"],
                                  ["leady/szkice.md", "", "pre"], ["KARTA.md", "Zasady pracy agentów", "own"],
                                  ["kampanie/pozyskanie.md", "", "own"]])
        self.assertEqual(o["names"], ["Mapa", "Leady", "Leady", "Szkice pierwszej wiadomości",
                                      "Karta projektu · Zasady pracy agentów", "Pozyskanie"])
        box = o["box"]
        self.assertEqual(box.count('data-mopen="'), 6)
        self.assertEqual(box.count(">Otwórz</button>"), 6)
        self.assertIn("Przygotowane w zadaniu: Wybierz 10 firm z nowej listy leadów", box)
        self.assertIn("Do tego zadania", box)
        self.assertIn("tabela · leady.csv", box)
        self.assertNotIn("stare.md", box)
        # tytuły plików .md wczytywane od razu (nazwa po ludzku), bez kotwicy: cały plik
        self.assertIn("p|leady/leady.md#", o["loads"])
        self.assertIn("p|kampanie/pozyskanie.md#", o["loads"])

    def test_szkice_kopiuj_wiadomosc(self):
        o = self.run_js("""MOC=[];out.h=moMdHtml(%s,'');out.moc=MOC;out.secs=mdSecs(%s).map(s=>[s.level,s.title]);""" %
                        (json.dumps(SZKICE), json.dumps(SZKICE)))
        self.assertEqual(o["secs"], [[0, ""], [2, "1. Alfa sp. z o.o., Wrocław"], [2, "2. Beta, Opole"],
                                     [2, "Zasady pracy agentów"], [3, "Szczegóły"]])
        msg = "Dzień dobry,\n\nw Państwa ogłoszeniu szukają Państwo osoby do zamówień.\n\nCzy pasuje Państwu rozmowa?\n\nJan Kowalski\nFirma, firma.pl"
        self.assertIn(msg, o["moc"])                                   # treść z podpisem, bez wierszy „- Do:”, „- Temat:”
        self.assertIn("Zamówienia bez przepisywania", o["moc"])        # temat osobno
        self.assertIn("Jan Kowalski\nFirma, firma.pl", o["moc"])        # blok ``` z własnym „Kopiuj blok”
        self.assertIn("Bez cen.\n\n### Szczegóły\n\nTylko właściciel wysyła.", o["moc"])   # sekcja z podsekcją
        h = o["h"]
        self.assertEqual(h.count(">Kopiuj wiadomość<"), 2)
        self.assertEqual(h.count(">Napisz e-mail<"), 1)                # tylko szkic z adresem e-mail
        self.assertIn('href="mailto:biuro@alfa.pl?subject=Zam%C3%B3wienia%20bez%20przepisywania&amp;body=Dzie%C5%84', h)
        self.assertIn(">Kopiuj blok<", h)
        self.assertNotIn("Szkice pierwszej wiadomości", h)             # tytuł pliku jest nagłówkiem szuflady

    def test_szkice_do_temat_i_blok(self):
        # układ szkiców z pliku leadów: „Do:” i „Temat:” bez myślnika, treść w bloku ```, pod blokiem uwaga dla właściciela
        md = ("# Maile\n\n## A\n\n## 1. Gamma\nDo: biuro@gamma.pl\nTemat: Zamówienia z maila\n\n```\nDzień dobry,\n\n"
              "piszę w sprawie zamówień.\n```\nUwaga: sprawdź ogłoszenie.\n\n### 2. Delta\nDo: adres z biura\nTemat: Po telefonie\n\n"
              "```\nDzień dobry,\n\npo rozmowie.\n```\n")
        o = self.run_js("""MOC=[];out.h=moMdHtml(%s,'');out.moc=MOC;""" % json.dumps(md))
        h = o["h"]
        self.assertEqual(h.count(">Kopiuj wiadomość<"), 2)
        self.assertEqual(h.count(">Kopiuj temat<"), 2)
        self.assertEqual(h.count(">Napisz e-mail<"), 1)
        self.assertIn("Dzień dobry,\n\npiszę w sprawie zamówień.", o["moc"])
        self.assertNotIn("Dzień dobry,\n\npiszę w sprawie zamówień.\nUwaga", "\n".join(o["moc"]))
        self.assertIn("Zamówienia z maila", o["moc"])
        self.assertIn('href="mailto:biuro@gamma.pl?subject=Zam%C3%B3wienia%20z%20maila&amp;body=Dzie%C5%84', h)

    def test_kotwica_sekcji(self):
        o = self.run_js("""out.h=moMdHtml(%s,'Zasady pracy agentów');out.n=moMdHtml(%s,'2');out.none=moMdHtml(%s,'Nie ma');
out.m=[moMatch('5. Zaproszenia','5'),moMatch('5.1 Szczegóły','5'),moMatch('Zasady pracy agentów','zasady-pracy-agentow')];""" %
                        (json.dumps(SZKICE), json.dumps(SZKICE), json.dumps(SZKICE)))
        self.assertRegex(o["h"], r'<section class="mo-sec mo-hit" id="mo-s-3"')
        self.assertEqual(o["h"].count("mo-hit"), 1)
        self.assertRegex(o["n"], r'<section class="mo-sec mo-hit" id="mo-s-2"')
        self.assertNotIn("mo-hit", o["none"])
        self.assertEqual(o["m"], [True, False, True])

    def test_csv_tabela_i_karty(self):
        o = self.run_js("""out.rows=csvParse(%s);out.semi=csvParse('a;b\\n1;"x;y"');out.h=moCsvHtml(%s);""" %
                        (json.dumps(CSV), json.dumps(CSV)))
        self.assertEqual(o["rows"][2], ["2", 'Beta, "Hurt"', "Opole", "tel. 1;\nfax 2", ""])
        self.assertEqual(o["semi"], [["a", "b"], ["1", "x;y"]])
        h = o["h"]
        self.assertIn("2 wiersze", h)
        self.assertIn('<div class="mdt mo-tab"><table><thead><tr><th>Nr</th><th>Nazwa</th>', h)
        self.assertIn('<li class="mo-card"><h3>Alfa sp. z o.o.</h3>', h)  # na telefonie karta z nazwą firmy
        self.assertIn('<a href="mailto:biuro@alfa.pl">biuro@alfa.pl</a>', h)
        self.assertIn('<a href="https://alfa.pl/kontakt" target="_blank" rel="noopener">', h)

    def test_podglad_w_szufladzie(self):
        o = self.run_js("""MV['p|leady/leady.csv#']={ok:true,title:'leady.csv',text:%s};
const L=ownMatList(own),v=(i)=>Object.assign({},L[i],{k:moKey(own,L[i]),kind:moKind(L[i].path)});
out.csv=moView(own,v(2));out.img=moView(own,v(0));out.wait=moView(own,v(1));""" % json.dumps(CSV))
        self.assertIn(">← Wróć do zadania</button>", o["csv"])
        self.assertIn('href="/api/plik?project=p&amp;path=leady%2Fleady.csv&amp;pobierz=1" download="leady.csv">Pobierz CSV</a>', o["csv"])
        self.assertIn('<img src="/api/plik/surowy?project=p&amp;path=leady%2Fmapa.png"', o["img"])
        self.assertIn("Wczytuję", o["wait"])

    def test_lista_w_kartach_wlasciciela(self):
        html = read(PANEL).decode("utf-8")
        own = re.search(r"^function ownBox\(t\)\{.*?^\}", html, re.M | re.S).group(0)
        self.assertLess(own.index("moBox(t)"), own.index("<form"))      # na górze, przed polami
        ask = re.search(r"^function askBox\(t\)\{.*?^\}", html, re.M | re.S).group(0)
        self.assertLess(ask.index("moBox(t)"), ask.index("<form"))
        self.assertIn("if(DR&&DR.kind==='task'&&DR.view&&DR.id===t.id)return moView(t,DR.view);", html)


class Api(Serwer):
    def setUp(self):
        super().setUp()
        with open(os.path.join(self.folder, "ZADANIA.md"), "w", encoding="utf-8") as f:
            f.write(ZADANIA)
        os.makedirs(os.path.join(self.folder, "leady"))
        for name, text in (("leady.csv", CSV), ("szkice.md", SZKICE)):
            with open(os.path.join(self.folder, "leady", name), "w", encoding="utf-8") as f:
                f.write(text)
        with open(os.path.join(self.folder, "leady", "film.mp4"), "wb") as f:
            f.write(b"\x00\x00\x00\x18ftypmp42" + b"0" * 100)

    def get(self, route, **q):
        status, headers, text = self.request("GET", route + "?" + urlencode(dict({"project": "projekt-testowy"}, **q)))
        return status, headers, text

    def test_dane_zadania(self):
        t = next(x for x in self.data()["tasks"] if x["title"].startswith("Napisz do 10"))
        self.assertEqual([r["path"] for r in t["detail"]["refs"]], ["KARTA.md", "kampanie/pozyskanie.md"])
        self.assertEqual(t["detail"]["refs"][0]["anchor"], "Zasady pracy agentów")

    def test_csv_i_md(self):
        status, _, text = self.get("/api/plik", path="leady/leady.csv")
        self.assertEqual(status, 200)
        answer = json.loads(text)
        self.assertEqual((answer["ok"], answer["text"], answer["title"]), (True, CSV, "leady.csv"))
        status, _, text = self.get("/api/plik", path="leady/szkice.md")
        self.assertEqual((status, json.loads(text)["title"]), (200, "Szkice pierwszej wiadomości: 10 firm A"))

    def test_pobierz(self):
        status, headers, text = self.get("/api/plik", path="leady/leady.csv", pobierz="1")
        self.assertEqual(status, 200)
        self.assertEqual(text, CSV)
        h = {k.lower(): v for k, v in dict(headers).items()}
        self.assertTrue(h["content-type"].startswith("text/csv"))
        self.assertEqual(h["content-disposition"], "attachment; filename*=UTF-8''leady.csv")

    def test_film(self):
        status, headers, _ = self.get("/api/plik/surowy", path="leady/film.mp4")
        self.assertEqual(status, 200)
        self.assertEqual({k.lower(): v for k, v in dict(headers).items()}["content-type"], "video/mp4")

    def test_odmowa_spoza_projektu(self):
        outside = os.path.join(self.tmp, "poza.csv")
        with open(outside, "w", encoding="utf-8") as f:
            f.write("tajne,dane\n")
        with open(os.path.join(self.tmp, "poza.mp4"), "wb") as f:
            f.write(b"tajne")
        os.symlink(outside, os.path.join(self.folder, "leady", "dowiazanie.csv"))
        for path in ("../poza.csv", outside, "leady/../../poza.csv", "leady/dowiazanie.csv", "~/poza.csv", ""):
            for extra in ({}, {"pobierz": "1"}):
                status, _, text = self.get("/api/plik", path=path, **extra)
                self.assertEqual(status, 404, (path, extra))
                self.assertNotIn("tajne", text)
        for path in ("../poza.mp4", os.path.join(self.tmp, "poza.mp4")):
            status, _, text = self.get("/api/plik/surowy", path=path)
            self.assertEqual(status, 404, path)
            self.assertNotIn("tajne", text)
        self.assertEqual(self.get("/api/plik", path="leady/leady.csv", project="nie-ma")[0], 404)


if __name__ == "__main__":
    unittest.main()
