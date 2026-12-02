"""Strategia w Marketingu i kontrola grafik na 7 dni (zlecenie 3.12).

- strategia.py: odczyt pól kampanii, sekcji (z zapasem w KARTA.md), recenzji, wyglądu, wyników 4 tygodni; zapis
  edycji w plikach z kontrolą wersji; brak danych to puste miejsce, a nie błąd;
- agents.marketing_gaps i linia „Marketing: brakuje grafik na X dni (projekt)” na Asystencie;
- _plan_rhythm: post gotowy dopiero z post.md i grafika.png, wiersze z materiałem też, „Popraw post na …”, gdy
  zrobione zadanie nie zostawiło grafiki; _plan_week liczy typy rytmu (filmy się nie liczą);
- marketing bez odbioru: _settle_task zdejmuje też zgodę, a zadania zostawione z odbiorem zamyka obieg dzienny."""
import datetime
import json
import os
import re
import subprocess
import unittest

from test_runda2 import Wspolne
from wspolne import agents, projekt, server

import strategia  # noqa: E402  (dashboard/ jest na ścieżce przez wspolne)

DAY = datetime.date.today()
HERE = os.path.dirname(os.path.abspath(__file__))
PID = "projekt-testowy"


def day(n):
    return (DAY + datetime.timedelta(days=n)).isoformat()


KAMPANIA = """# Kampania: Stały rytm

- stan: w toku
- cel: 40 kont Free do końca roku
- miernik: konta
- cel liczbowy: 40
- wynik: 3
- kanały: facebook, linkedin
- start: %(m30)s
- koniec: %(t30)s
- rytm: memy 2, przeróbki 1, produkt 2

Opis kampanii.

## Przekaz
Opis mebla w 10 sekund.

## Harmonogram
- [ ] Opublikuj mem „Mem jutro” | kto: ty | kanał: facebook | kiedy: %(t1)s | czas: 10
- [ ] Opublikuj przeróbkę „Przeróbka” | kto: ty | kanał: facebook | kiedy: %(t2)s | czas: 10
  materiał: posty/%(t2)s-przerobka/post.md
- [ ] Opublikuj film „Film jeden” | kto: ty | kanał: reels | kiedy: %(t3)s | czas: 15
- [ ] Opublikuj film „Film dwa” | kto: ty | kanał: reels | kiedy: %(t4)s | czas: 15
- [ ] Opublikuj film „Film trzy” | kto: ty | kanał: reels | kiedy: %(t5)s | czas: 15
- [x] Opublikuj post „Stary” | kto: ty | kanał: facebook | kiedy: %(m3)s
  wyświetlenia: 120
  kliknięcia: 7

## Wyniki i wnioski
- %(m2)s · rozmowy 2 · Rozmowy z osobami z branży
""" % {"t1": day(1), "t2": day(2), "t3": day(3), "t4": day(4), "t5": day(5), "m2": day(-2), "m3": day(-3),
       "m30": day(-30), "t30": day(30)}

KARTA_GRUPA = "\n## Grupa docelowa\nSprzedawcy mebli na Allegro.\n"
RECENZJE = """# Recenzje postów

- %(m2)s | %(m2)s | Opublikuj mem „A” | tak, w tę stronę | dobry ton
- %(m1)s | %(m1)s | Opublikuj post „B” | odrzucam | zdjęcie wygląda na AI
""" % {"m1": day(-1), "m2": day(-2)}
WYGLAD = "# Wygląd grafik\n\nJeden jasny układ: papier, ciemne drewno, terakota.\n\n## Więcej\nSzczegóły.\n"


class Baza(Wspolne):
    def setUp(self):
        super().setUp()
        self.write("kampanie/staly-rytm.md", KAMPANIA)
        self.m = self.new_manager(PANEL_MACHINE="chmura")

    def data(self):
        return self.m.load_projects()

    def info(self, ads=None):
        data, index = self.data()
        return strategia.read(PID, index[PID], data, DAY, ads)

    def tasks(self, prefix=""):
        return [t for t in self.data()[0]["tasks"] if t["title"].startswith(prefix)]


class Odczyt(Baza):
    def test_pola_kampanii_i_sekcje(self):
        self.write("KARTA.md", self.text("KARTA.md") + KARTA_GRUPA)
        info = self.info()
        [c] = info["campaigns"]
        self.assertEqual(c["fields"]["cel"], "40 kont Free do końca roku")
        self.assertEqual((c["fields"]["miernik"], c["fields"]["cel liczbowy"], c["fields"]["wynik"]), ("konta", "40", "3"))
        self.assertEqual(c["fields"]["rytm"], "memy 2, przeróbki 1, produkt 2")
        self.assertEqual(c["fields"]["kanały"], "facebook, linkedin")
        self.assertEqual((c["przekaz"]["text"], c["przekaz"]["source"]), ("Opis mebla w 10 sekund.", "kampanie/staly-rytm.md"))
        self.assertEqual((c["grupa"]["text"], c["grupa"]["source"]), ("Sprzedawcy mebli na Allegro.", "KARTA.md"))
        self.assertEqual(c["target"], 40)

    def test_kierunek_wyglad_i_dokument(self):
        self.write("marketing/recenzje.md", RECENZJE)
        self.write("marketing/wyglad-grafik.md", WYGLAD)
        info = self.info()
        k = info["kierunek"]
        self.assertEqual(k["counts"], {"tak, w tę stronę": 1, "odrzucam": 1})
        self.assertEqual([(r["tytul"], r["dlaczego"]) for r in k["rejected"]], [("Opublikuj post „B”", "zdjęcie wygląda na AI")])
        self.assertEqual(k["last"][0]["tytul"], "Opublikuj post „B”")                     # najnowsza pierwsza
        self.assertEqual(info["wyglad"]["summary"], "Jeden jasny układ: papier, ciemne drewno, terakota.")
        self.assertFalse(info["dokument"]["exists"])

    def test_wyniki_4_tygodni_z_danych(self):
        ads = {"meta": {"rows": [{"data": day(-1), "wyswietlenia": 1000, "klikniecia": 30, "rozmowy": 1, "wydano": 12.5}]},
               "google": {"rows": [{"data": day(-10), "wyswietlenia": 200, "klikniecia": 5, "konwersje": 0, "koszt": 4}]}}
        res = self.info(ads)["wyniki"]
        self.assertEqual(len(res["weeks"]), 4)
        w0, w1 = res["weeks"][0], res["weeks"][1]
        self.assertEqual((w0["wyswietlenia"], w0["klikniecia"], w0["rozmowy"], w0["koszt"], w0["posty"]),
                         (1120, 37, 3, 12.5, 1))           # post 120/7, Meta 1000/30/1/12,5, licznik rozmowy 2
        self.assertEqual((w1["wyswietlenia"], w1["koszt"]), (200, 4))
        self.assertIsNone(res["weeks"][3]["wyswietlenia"])                      # brak danych to None, nie 0
        self.assertEqual(res["zrodla"], ["Google Ads", "Meta Ads", "liczniki kampanii", "posty"])
        self.assertFalse(res["empty"])

    def test_brak_danych_to_puste_miejsce(self):
        os.remove(os.path.join(self.folder, "kampanie", "staly-rytm.md"))
        info = self.info()
        self.assertEqual(info["campaigns"], [])
        self.assertFalse(info["kierunek"]["exists"])
        self.assertEqual(info["kierunek"]["last"], [])
        self.assertEqual((info["wyglad"]["exists"], info["wyglad"]["summary"]), (False, ""))
        self.assertTrue(info["wyniki"]["empty"])
        self.assertIn("Rozmowa o strategii", strategia.chat_context(info, "Projekt"))

    def test_api_get(self):
        code, answer = server.strategy_get("project=" + PID)
        self.assertEqual(code, 200)
        self.assertTrue(answer["ok"])
        self.assertEqual(answer["campaigns"][0]["file"], "kampanie/staly-rytm.md")
        json.dumps(answer, ensure_ascii=False)                                   # da się wysłać jako JSON
        self.assertEqual(server.strategy_get("project=nie-ma")[0], 404)


class Zapis(Baza):
    def campaign(self):
        return self.info()["campaigns"][0]

    def save(self, **body):
        body.setdefault("project", PID)
        return server.strategy_save(body)

    def test_cel_zapisuje_pola_w_pliku(self):
        c = self.campaign()
        r = self.save(part="cel", file=c["file"], wersja=c["wersja"],
                      fields={"cel": "50 kont Free", "cel liczbowy": "50", "wynik": "4"})
        self.assertEqual(r[0], 200)
        text = self.text("kampanie/staly-rytm.md")
        self.assertIn("- cel: 50 kont Free\n", text)
        self.assertIn("- cel liczbowy: 50\n", text)
        self.assertIn("- wynik: 4\n", text)
        self.assertIn("- miernik: konta\n", text)                                # inne pola bez zmian
        self.assertIn("## Harmonogram", text)
        self.assertEqual(self.campaign()["result"], 4)

    def test_rytm_i_sekcje(self):
        c = self.campaign()
        self.assertEqual(self.save(part="rytm", file=c["file"], wersja=c["wersja"],
                                   fields={"rytm": "memy 1, produkt 3", "kanały": "facebook"})[0], 200)
        c = self.campaign()
        self.assertEqual(c["rhythm"], {"memy": 1, "przeróbki": 0, "produkt": 3})
        self.assertEqual(self.save(part="grupa", file=c["file"], wersja=c["wersja"], text="Małe firmy meblowe.")[0], 200)
        c = self.campaign()
        self.assertEqual(self.save(part="przekaz", file=c["file"], wersja=c["wersja"], text="Nowy przekaz.")[0], 200)
        text = self.text("kampanie/staly-rytm.md")
        self.assertIn("## Grupa docelowa\nMałe firmy meblowe.\n\n## Harmonogram", text)
        self.assertIn("## Przekaz\nNowy przekaz.\n\n", text)
        self.assertEqual(len(projekt.read_project(self.folder, PID)["tasks"]), len(self.tasks()))   # wiersze całe
        self.assertEqual(len([t for t in self.tasks("Opublikuj") if t["file"] == "kampanie/staly-rytm.md"]), 6)

    def test_pliki_wygladu_recenzji_i_dokumentu(self):
        info = self.info()
        self.assertEqual(server.strategy_save({"project": PID, "part": "wyglad", "wersja": info["wyglad"]["wersja"],
                                               "text": WYGLAD})[0], 200)
        self.assertEqual(self.text("marketing/wyglad-grafik.md"), WYGLAD)
        info = self.info()
        self.assertEqual(server.strategy_save({"project": PID, "part": "dokument", "wersja": info["dokument"]["wersja"],
                                               "text": "# Strategia\n\nKonkret."})[0], 200)
        self.assertTrue(self.info()["dokument"]["exists"])

    def test_konflikt_i_bledne_dane(self):
        c = self.campaign()
        self.assertEqual(self.save(part="cel", file=c["file"], wersja="stara", fields={"cel": "x"})[0], 409)
        self.assertEqual(self.save(part="cel", file=c["file"], wersja=c["wersja"], fields={"cel liczbowy": "dużo"})[0], 400)
        self.assertEqual(self.save(part="cel", file=c["file"], wersja=c["wersja"], fields={"stan": "x"})[0], 400)
        self.assertEqual(self.save(part="grupa", file=c["file"], wersja=c["wersja"], text="## Nagłówek")[0], 400)
        self.assertEqual(self.save(part="cel", file="kampanie/../ZADANIA.md", wersja=c["wersja"], fields={"cel": "x"})[0], 404)
        self.assertEqual(self.save(part="nic", file=c["file"], wersja=c["wersja"])[0], 400)
        self.assertEqual(self.text("kampanie/staly-rytm.md"), KAMPANIA)                  # nic się nie zmieniło

    def test_set_meta_bez_pol(self):
        self.assertEqual(strategia.set_meta("# K\n\nOpis\n\n## A\n", {"cel": "x"}), "# K\n\n- cel: x\n\nOpis\n\n## A\n")
        self.assertEqual(strategia.set_meta("# K\n- cel: a\n- wynik: 2\n", {"wynik": ""}), "# K\n- cel: a\n")


class Braki(Baza):
    def gaps(self):
        data, index = self.data()
        return agents.marketing_gaps(data, index, DAY, projekt.QUIET_STATES)

    def post(self, name, *files):
        d = os.path.join(self.folder, "posty", name)
        os.makedirs(d, exist_ok=True)
        for n in files:
            open(os.path.join(d, n), "w").close()

    def test_brakujace_grafiki_i_gotowe(self):
        [g] = self.gaps()
        self.assertEqual(g["project"], PID)
        self.assertEqual(g["days"], [day(1), day(2), day(3), day(4), day(5)])
        self.post(day(1) + "-mem", "post.md", "wariant-1.png")                  # sam wariant: dalej brak
        self.post(day(2) + "-przerobka", "post.md", "grafika.png")
        self.post(day(3) + "-film-jeden", "scenariusz.json")
        self.post(day(4) + "-film-dwa", "scenariusz.md")
        self.post(day(5) + "-film-trzy", "film.mp4")
        [g] = self.gaps()
        self.assertEqual(g["days"], [day(1)])
        self.post(day(1) + "-mem", "grafika.png")
        self.assertEqual(self.gaps(), [])

    def test_wstrzymany_projekt_bez_kontroli(self):
        self.set_card_state("wstrzymany")
        self.assertEqual(self.gaps(), [])

    def test_api_data_i_linia_na_asystencie(self):
        data = server.build_data()
        self.assertEqual([g["project"] for g in data["marketingGaps"]], [PID])
        with open(os.path.join(HERE, "..", "panel.html"), encoding="utf-8") as f:
            html = f.read()
        fn = re.search(r"function mkGapText\(G\)\{[\s\S]*?\.join\(', '\)\}", html).group(0)
        js = ("const pl=(n,a,b,c)=>n===1?a:(n%10>=2&&n%10<=4&&(n%100<12||n%100>14))?b:c;"
              "const pShort=p=>p.name;const P=id=>({id:id,name:'Opisarnia'});" + fn +
              "console.log(JSON.stringify([mkGapText([{project:'x',days:['a','b','c']}]),mkGapText([{project:'x',days:['a']}]),mkGapText([])]))")
        try:
            out = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30)
        except FileNotFoundError:
            self.skipTest("brak node")
        self.assertEqual(json.loads(out.stdout), ["Marketing: brakuje grafik na 3 dni (Opisarnia)",
                                                  "Marketing: brakuje grafik na 1 dzień (Opisarnia)", ""])
        self.assertIn("'+gap+'<h2 id=\"pth\"", html)                     # linia nad „Dziś do publikacji”


class Planowanie(Baza):
    def test_post_z_materialem_i_poprawka_bez_grafiki(self):
        data, index = self.data()
        self.assertTrue(self.m._plan_rhythm(data, index, DAY))
        titles = sorted(t["title"] for t in self.tasks(agents.POST_TASK))
        self.assertIn("Przygotować post na %s: Opublikuj przeróbkę „Przeróbka”" % day(2), titles)   # wiersz z materiałem
        self.assertIn("Przygotować post na %s: Opublikuj film „Film jeden”" % day(3), titles)
        # agent skończył, ale zostawił tylko wariant-1.png: poprawka z brakami, raz dziennie
        t = next(x for x in self.tasks(agents.POST_TASK) if "Mem jutro" in x["title"])
        projekt.update_task(self.folder, t["file"], t["line"], t["title"], {"state": "done"})
        d = os.path.join(self.folder, "posty", day(1) + "-mem-jutro")
        os.makedirs(d)
        for n in ("post.md", "wariant-1.png"):
            open(os.path.join(d, n), "w").close()
        data, index = self.data()
        self.assertTrue(self.m._plan_rhythm(data, index, DAY))
        [fix] = self.tasks(agents.FIX_POST_TASK)
        self.assertEqual(fix["title"], "Popraw post na %s: Opublikuj mem „Mem jutro”" % day(1))
        self.assertIn("grafika.png", fix["detail"]["fix"])
        self.assertTrue(projekt.is_marketing(fix))
        data, index = self.data()
        self.assertFalse(self.m._plan_rhythm(data, index, DAY))                  # otwarta poprawka: bez dubla

    def test_plan_tygodnia_liczy_typy(self):
        data, index = self.data()
        self.assertTrue(self.m._plan_week(data, index, DAY))                     # 5 wierszy, ale 3 to filmy
        [t] = self.tasks(agents.WEEK_TASK)
        self.assertIn("Brakuje: memy 1, produkt 2.", t["detail"]["goal"])
        self.assertEqual(agents.rhythm_counts([{"title": "Opublikuj mem „a”"}, {"title": "Opublikuj film „b”", "channel": "reels"},
                                               {"title": "Opublikuj post „c”"}]), {"memy": 1, "produkt": 1})


class BezOdbioru(Baza):
    def setUp(self):
        super().setUp()
        self.write("ZADANIA.md", self.text() + (
            "- [~] Przygotować post na %s: Opublikuj mem „Mem jutro” | kto: claude | kiedy: %s | wymaga: odbiór | wymaga: zgoda\n"
            "- [~] Przygotuj analizę rynku | kto: claude | kiedy: %s | wymaga: odbiór\n" % (day(1), day(-2), day(-2))))

    def test_zostawione_z_odbiorem_zamyka_obieg(self):
        data, index = self.m.load_projects(resolve=False)
        self.assertEqual(self.m._close_market_reviews(data, index), 1)
        t = {x["title"]: x for x in self.data()[0]["tasks"]}
        post = t["Przygotować post na %s: Opublikuj mem „Mem jutro”" % day(1)]
        self.assertEqual((post["state"], post["needs"]), ("done", []))
        self.assertEqual(t["Przygotuj analizę rynku"]["state"], "doing")       # nie marketing: bez zmian

    def test_settle_zdejmuje_zgode(self):
        title = "Przygotować post na %s: Opublikuj mem „Mem jutro”" % day(1)
        t = next(x for x in self.data()[0]["tasks"] if x["title"] == title)
        self.m._settle_task({"project": PID, "file": t["file"], "title": title,
                             "taskId": "%s|%s|%d" % (PID, t["file"], t["line"])}, "done")
        t = next(x for x in self.data()[0]["tasks"] if x["title"] == title)
        self.assertEqual((t["state"], t["needs"]), ("done", []))


class Panel(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "..", "panel.html"), encoding="utf-8") as f:
            self.html = f.read()

    def test_zakladka_strategia(self):
        self.assertIn("b('os','Oś czasu')+b('st','Statystyki')+b('sg','Strategia')", self.html)
        self.assertIn("sb==='sg'?sgView(", self.html)                                  # Marketing w projekcie
        self.assertIn("sk==='sg'?sgView(", self.html)                                  # Marketing ogólny
        for word in ("Porozmawiaj o strategii", "'/api/strategia/rozmowa'", "post('/api/strategia',body)",
                     "Wyniki 4 tygodni", "Szczegóły", "„—” to brak danych, nie zero."):
            self.assertIn(word, self.html)


if __name__ == "__main__":
    unittest.main()


from test_asystent_duzy import PW  # noqa: E402
from test_serwer import Serwer  # noqa: E402

BROWSER = r"""
import sys, json
from playwright.sync_api import sync_playwright
url, shot = sys.argv[1:]
out = {}
with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(url + "#asystent")
    page.wait_for_selector(".as-today", timeout=15000)
    page.wait_for_selector(".pt-gap", state="attached", timeout=15000)
    out["gap"] = page.locator(".pt-gap").first.text_content()
    page.goto(url + "#marketing")
    page.locator("[data-mksub=sg]").first.click()
    page.wait_for_selector(".sg-p", timeout=15000)
    out["text"] = page.locator(".sg-p").first.inner_text()
    page.screenshot(path=shot, full_page=True)
    page.locator("[data-sged*='|cel|']").first.click()
    page.locator("[data-sgf=cel]").fill("50 kont Free")
    page.locator("[data-sgform] button[type=submit]").click()
    page.wait_for_function("() => !document.querySelector('[data-sgform]') && document.body.innerText.includes('50 kont Free')", timeout=15000)
    page.set_viewport_size({"width": 393, "height": 852})
    page.screenshot(path=shot.replace(".png", "-telefon.png"), full_page=True)
    out["errors"] = errors
    b.close()
print(json.dumps(out, ensure_ascii=False))
"""


@unittest.skipUnless(PW and not os.environ.get("PANEL_TESTY_BEZ_RENDERU"), "brak renderu Playwright")
class Przegladarka(Serwer):
    def test_strategia_i_linia_brakow(self):
        path = os.path.join(self.folder, "kampanie", "staly-rytm.md")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(KAMPANIA)
        os.makedirs(os.path.join(self.folder, "marketing"), exist_ok=True)
        with open(os.path.join(self.folder, "marketing", "recenzje.md"), "w", encoding="utf-8") as f:
            f.write(RECENZJE)
        data = json.loads(self.request("GET", "/api/data")[2])
        self.assertTrue(data.get("marketingGaps"), {k: data.get(k) for k in ("projectsSource", "marketingGaps")})
        env = dict(os.environ)
        if os.path.isdir("/opt/ms-playwright"):
            env.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/ms-playwright")
        shot = os.path.join(self.tmp, "strategia.png")
        r = subprocess.run([PW, "-c", BROWSER, "http://127.0.0.1:%d/" % self.port, shot], env=env,
                           capture_output=True, text=True, timeout=90)
        self.assertEqual(r.returncode, 0, r.stderr[:600] + r.stderr[-600:])
        out = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual(out["errors"], [])
        self.assertRegex(out["gap"], r"^Marketing: brakuje grafik na 5 dni \(")
        for word in ("Cel i miernik", "40 kont Free do końca roku", "Grupa docelowa", "Przekaz", "Rytm i kanały",
                     "Kierunek z recenzji", "zdjęcie wygląda na AI", "Wygląd grafik", "Wyniki 4 tygodni",
                     "Porozmawiaj o strategii"):
            self.assertIn(word, out["text"])
        with open(path, encoding="utf-8") as f:
            self.assertIn("- cel: 50 kont Free\n", f.read())
        if os.environ.get("STRATEGIA_ZRZUT"):
            import shutil
            shutil.copy(shot, os.environ["STRATEGIA_ZRZUT"])
            shutil.copy(shot.replace(".png", "-telefon.png"), os.environ["STRATEGIA_ZRZUT"].replace(".png", "-telefon.png"))
