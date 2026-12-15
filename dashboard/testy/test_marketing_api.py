"""Silnik „Marketing”: API panelu (marketing/api.py) przez HTTP serwera i wprost.

GET /api/marketing (profil, kurs, kontrola), 404 nieznanego projektu, zapis kursu z wersją (409 przy złej),
rejestr w tymczasowym PANEL_MARKETING_DIR (pliki 0600, katalogi 0700), odrzucenie telefonu, /api/data bez wpisów
rejestru, ścieżki z ../ w dokumentach i wiedzy, projekty przykładowe (409 przy zapisie), import wskazniki.csv
(idempotentnie, ciało ponad 4 KB), synchronizacja z Analizą Meta (atrapa folderu), orkiestrator w tle (202)."""
import json
import os
import shutil
import stat
import time
import types
import unittest

os.environ["PANEL_MARKETING_SKRZYNKA"] = ""   # testy nie ruszają skrzynki wysyłek z Maca
from unittest import mock
from urllib.parse import quote

from test_serwer import Serwer
from wspolne import Baza, server

from marketing import api  # noqa: E402  (dashboard/ na ścieżce przez wspolne)
from marketing import orkiestrator  # noqa: E402

PID = "projekt-testowy"
HERE = os.path.dirname(os.path.abspath(__file__))
SS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "szkice", "shield-silent", "marketing")
CSV = ("data;pora;kanal;nazwa;wydane_zl;wyswietlenia;zasieg;klikniecia;rozmowy;zgloszenia_formularz;koszt_kontaktu_zl;uwagi\n"
       "2026-12-14;poludnie;reklama_7d;F4 Lepsze audio formularz;27,63;2089;1652;9;;1;27,63;okres 7-13.12, CTR link 0,43%\n"
       "2026-12-14;poludnie;kampania_7d;Formularz Cisza;49,43;3744;;26;;1;49,43;okres 7-13.12\n")
PROFIL = {"firma": "Firma testowa", "branza": "usługi", "miasto": "Wrocław", "opis": "", "cennik": [{"usluga": "A", "cena_od": 100}],
          "kanaly": ["meta"], "limit_budzetu_mies": 1500}
KURS = {"okres": {"od": "2026-12-16", "do": "2027-01-15"}, "budzet": {"dzienny_limit": 50},
        "progi": {"koszt_zgloszenia": 25}, "cele": [], "kamienie": [], "plan": []}


class Wspolne(Serwer):
    def setUp(self):
        super().setUp()
        self.mdir = os.path.join(self.tmp, "marketing-dane")
        self._mdir = os.environ.get("PANEL_MARKETING_DIR")
        os.environ["PANEL_MARKETING_DIR"] = self.mdir
        api.wyczysc_dane()
        api._SYNC.clear()
        api._ORK.clear()
        mk = os.path.join(self.folder, "marketing")
        os.makedirs(os.path.join(mk, "dokumenty", "rynek"))
        for name, d in (("profil.json", PROFIL), ("kurs.json", KURS)):
            with open(os.path.join(mk, name), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
        with open(os.path.join(mk, "dokumenty", "rynek", "00-OCENA.md"), "w", encoding="utf-8") as f:
            f.write("# Ocena rynku\n\nStan na 15.12.2026\n")
        with open(os.path.join(mk, "dokumenty", "rynek", "dane.csv"), "w", encoding="utf-8") as f:
            f.write("a;b\n1;2\n")

    def tearDown(self):
        if self._mdir is None:
            os.environ.pop("PANEL_MARKETING_DIR", None)
        else:
            os.environ["PANEL_MARKETING_DIR"] = self._mdir
        api.wyczysc_dane()
        super().tearDown()

    def get(self, path):
        status, _, text = self.request("GET", path)
        return status, json.loads(text)

    def mstan(self):
        status, d = self.get("/api/marketing?project=" + PID)
        self.assertEqual(status, 200, d)
        return d


class Odczyt(Wspolne):
    def test_profil_kurs_kontrola(self):
        d = self.mstan()
        self.assertTrue(d["ma_profil"])
        self.assertEqual(d["profil"]["firma"], "Firma testowa")
        self.assertEqual(d["kurs"]["okres"]["od"], "2026-12-16")
        self.assertEqual(len(d["wersja"]["kurs"]), 12)
        self.assertIn(d["kontrola"]["swiatlo"], ("zielone", "zolte", "czerwone", "brak_danych"))
        self.assertIsInstance(d["kontrola"]["wyniki"], list)
        self.assertTrue(d["kontrola"]["wyniki"])
        self.assertIn("glowny", d["modele"])
        self.assertEqual(d["progi"]["koszt_zgloszenia"], 25)

    def test_nieznany_projekt_404(self):
        for path in ("/api/marketing?project=nie-ma", "/api/marketing/rejestr?project=nie-ma",
                     "/api/marketing/dokumenty?project=nie-ma", "/api/marketing/dokument?project=nie-ma&sciezka=x.md"):
            self.assertEqual(self.get(path)[0], 404, path)
        self.assertEqual(self.post("/api/marketing/wpis", {"project": "nie-ma", "rodzaj": "decyzje", "wpis": {}})[0], 404)

    def test_bez_profilu_i_zalozenie(self):
        os.remove(os.path.join(self.folder, "marketing", "profil.json"))
        d = self.mstan()
        self.assertFalse(d["ma_profil"])
        self.assertEqual(d["wersja"]["profil"], "")
        code, r = self.post("/api/marketing/profil", {"project": PID, "wersja": "", "dane": {
            "firma": "Projekt testowy", "branza": "", "miasto": "", "opis": "", "cennik": [], "kanaly": [],
            "zasady_wlasciciela": [], "wiedza": []}})
        self.assertEqual(code, 200, r)
        self.assertTrue(self.mstan()["ma_profil"])

    def test_dokumenty_i_sciezki(self):
        code, d = self.get("/api/marketing/dokumenty?project=" + PID)
        self.assertEqual(code, 200, d)
        self.assertIn("marketing/dokumenty/rynek/00-OCENA.md", [x["sciezka"] for x in d["dokumenty"]])
        self.assertTrue(d["wiedza"])
        code, d = self.get("/api/marketing/dokument?project=%s&sciezka=%s" % (PID, quote("marketing/dokumenty/rynek/00-OCENA.md")))
        self.assertEqual(code, 200, d)
        self.assertIn("Ocena rynku", d["tekst"])
        self.assertEqual(self.get("/api/marketing/dokument?project=%s&sciezka=%s" % (PID, quote("marketing/dokumenty/rynek/dane.csv")))[1]["rodzaj"], "csv")
        for bad in ("../KARTA.md", "marketing/dokumenty/../../KARTA.md", "/etc/passwd", "KARTA.md", "marketing/profil.json"):
            code, _ = self.get("/api/marketing/dokument?project=%s&sciezka=%s" % (PID, quote(bad)))
            self.assertIn(code, (400, 404), bad)
        nazwa = d and self.get("/api/marketing/dokumenty?project=" + PID)[1]["wiedza"][0]["nazwa"]
        code, w = self.get("/api/marketing/wiedza?nazwa=" + quote(nazwa))
        self.assertEqual(code, 200, w)
        self.assertTrue(w["tekst"])
        for bad in ("../api.py", "../../server.py", "..%2Fapi.py", "nie-ma.md"):
            code, _ = self.get("/api/marketing/wiedza?nazwa=" + bad)
            self.assertIn(code, (400, 404), bad)

    def test_prywatne_poza_repozytorium(self):
        pr = os.path.join(self.mdir, PID, "prywatne")
        os.makedirs(pr)
        with open(os.path.join(pr, "leady.md"), "w", encoding="utf-8") as f:
            f.write("# Leady\n\n#1 Jan\n")
        d = self.get("/api/marketing/dokumenty?project=" + PID)[1]
        self.assertEqual([x["nazwa"] for x in d["prywatne"]], ["leady.md"])
        code, t = self.get("/api/marketing/prywatny?project=%s&nazwa=leady.md" % PID)
        self.assertEqual(code, 200, t)
        self.assertIn("Jan", t["tekst"])
        self.assertIn(self.get("/api/marketing/prywatny?project=%s&nazwa=%s" % (PID, quote("../rejestr.json")))[0], (400, 404))


class Zapis(Wspolne):
    def test_kurs_wersja(self):
        d = self.mstan()
        nowy = dict(d["kurs"], budzet={"dzienny_limit": 40})
        code, r = self.post("/api/marketing/kurs", {"project": PID, "dane": nowy, "wersja": "zla-wersja00"})
        self.assertEqual(code, 409, r)
        code, r = self.post("/api/marketing/kurs", {"project": PID, "dane": nowy, "wersja": d["wersja"]["kurs"]})
        self.assertEqual(code, 200, r)
        self.assertNotEqual(r["wersja"], d["wersja"]["kurs"])
        self.assertEqual(self.mstan()["kurs"]["budzet"]["dzienny_limit"], 40)

    def test_wpis_w_rejestrze_0600(self):
        code, r = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "decyzje", "wpis": {
            "kiedy": "2026-12-15T10:00", "kto": "właściciel", "co": "Włączam formularz", "dlaczego": "test", "zrodlo": "panel"}})
        self.assertEqual(code, 200, r)
        self.assertTrue(r["wpis"]["id"])
        plik = os.path.join(self.mdir, PID, "rejestr.json")
        self.assertEqual(stat.S_IMODE(os.stat(plik).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.dirname(plik)).st_mode), 0o700)
        code, rej = self.get("/api/marketing/rejestr?project=" + PID)
        self.assertEqual(code, 200)
        self.assertEqual(rej["decyzje"][0]["co"], "Włączam formularz")
        self.assertEqual(len(rej["lejek"]), 7)
        wid = r["wpis"]["id"]
        self.assertEqual(self.post("/api/marketing/wpis/zmien", {"project": PID, "rodzaj": "decyzje", "id": wid,
                                                                 "zmiany": {"wynik": "działa"}})[0], 200)
        self.assertEqual(self.post("/api/marketing/wpis/usun", {"project": PID, "rodzaj": "decyzje", "id": wid})[0], 200)
        self.assertEqual(self.get("/api/marketing/rejestr?project=" + PID)[1]["decyzje"], [])

    def test_telefon_odrzucony(self):
        lead = {"kanal": "meta", "zrodlo": "wiadomosci", "pierwszy_kontakt": "2026-12-15T10:00", "etap": "zapytanie"}
        code, _ = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "leady", "wpis": dict(lead, telefon="600700800")})
        self.assertEqual(code, 400)
        code, _ = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "leady", "wpis": dict(lead, uwagi="dzwonić 600 700 800")})
        self.assertEqual(code, 400)
        self.assertFalse(os.path.exists(os.path.join(self.mdir, PID, "rejestr.json")) and
                         self.get("/api/marketing/rejestr?project=" + PID)[1]["leady"])

    def test_api_data_bez_wpisow_rejestru(self):
        znak = "Notatka-ZNACZNIK-rejestru"
        self.assertEqual(self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "decyzje", "wpis": {
            "kiedy": "2026-12-15", "kto": "właściciel", "co": znak, "zrodlo": "panel"}})[0], 200)
        self.assertEqual(self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "leady", "wpis": {
            "kanal": "meta", "zrodlo": "wiadomosci", "pierwszy_kontakt": "2026-12-15T10:00", "etap": "zapytanie",
            "uwagi": znak}})[0], 200)
        api.wyczysc_dane()
        bodies = []

        def jest():
            status, _, body = self.request("GET", "/api/data")
            self.assertEqual(status, 200)
            bodies.append(body)
            return PID in json.loads(body)["marketing"]
        self.wait_for(jest)        # światło liczone w tle: pierwsze /api/data może oddać pustą wartość
        for body in bodies:
            self.assertNotIn(znak, body)
        m = json.loads(bodies[-1])["marketing"]
        self.assertIn(PID, m)
        self.assertEqual(set(m[PID]), {"swiatlo", "nastepny_krok"})

    def test_import_wskaznikow_idempotentny_i_duzy(self):
        code, r = self.post("/api/marketing/import-wskaznikow", {"project": PID, "csv": CSV})
        self.assertEqual(code, 200, r)
        self.assertEqual(r["liczby"]["dodane"], 2)
        code, r = self.post("/api/marketing/import-wskaznikow", {"project": PID, "csv": CSV})
        self.assertEqual((code, r["liczby"]["dodane"]), (200, 0))
        self.assertEqual(len(self.get("/api/marketing/rejestr?project=" + PID)[1]["wskazniki"]), 2)
        with open(os.path.join(SS, "dokumenty", "meta", "wskazniki.csv"), encoding="utf-8") as f:
            duzy = f.read()
        self.assertGreater(len(duzy.encode("utf-8")), 4096)
        code, r = self.post("/api/marketing/import-wskaznikow", {"project": PID, "csv": duzy})
        self.assertEqual(code, 200, r)

    def test_kontrola_zapisuje_raport(self):
        code, r = self.post("/api/marketing/kontrola", {"project": PID})
        self.assertEqual(code, 200, r)
        self.assertTrue(r["raport"].startswith("marketing/raporty/kontrola-"))
        self.assertTrue(os.path.isfile(os.path.join(self.folder, r["raport"])))
        self.assertIn(r["raport"], self.mstan()["raporty"])

    def test_orkiestrator_w_tle(self):
        stary = orkiestrator.analizuj
        wywolania = []

        def atrapa(pid, nazwa, kontrola, kurs, podsumowanie, folder=None, agenci=None):
            wywolania.append((pid, nazwa, bool(kontrola), isinstance(kurs, dict), isinstance(podsumowanie, dict), folder))
            time.sleep(0.3)
            return {"model": "claude-test", "nazwa": "Test", "nastepny_krok": "Krok testowy", "analiza": ["a"],
                    "propozycje": [{"tytul": "P", "kto": "ty", "dlaczego": "bo"}],
                    "raport": os.path.join(folder, "marketing", "raporty", "orkiestrator-2026-12-15.md")}
        orkiestrator.analizuj = atrapa
        try:
            code, r = self.post("/api/marketing/orkiestrator", {"project": PID})
            self.assertEqual(code, 202, r)
            self.assertEqual(r["orkiestrator"]["stan"], "w_toku")
            self.assertEqual(self.post("/api/marketing/orkiestrator", {"project": PID})[0], 409)
            self.wait_for(lambda: (self.mstan()["orkiestrator"] or {}).get("stan") == "gotowe")
        finally:
            orkiestrator.analizuj = stary
        st = self.mstan()["orkiestrator"]
        self.assertEqual(st["wynik"]["nastepny_krok"], "Krok testowy")
        self.assertEqual(st["wynik"]["raport"], "marketing/raporty/orkiestrator-2026-12-15.md")
        self.assertEqual(wywolania[0][:5], (PID, "Projekt testowy", True, True, True))

    def test_modele_zla_lista_400(self):
        code, _ = self.post("/api/marketing/modele", {"dane": {"glowny": "nie-ma", "modele": []}})
        self.assertEqual(code, 400)


class Synchronizacja(Wspolne):
    def test_wskazniki_z_analizy_meta(self):
        folder = os.path.join(self.tmp, "meta-analiza", PID)
        os.makedirs(folder)
        with open(os.path.join(folder, "wskazniki.csv"), "w", encoding="utf-8") as f:
            f.write(CSV)

        class Atrapa:
            def folder(self, pid):
                return folder if pid == PID else None
        stare = api._S["szukaj"]
        api._S["szukaj"] = lambda name: (lambda: Atrapa()) if name == "get_meta_analiza" else None
        try:
            self.assertEqual(api.synchronizuj_wskazniki(PID, teraz=1000.0)["dodane"], 2)
            self.assertIsNone(api.synchronizuj_wskazniki(PID, teraz=1100.0))          # najwyżej raz na 10 min
            self.assertEqual(api.synchronizuj_wskazniki(PID, teraz=1700.0)["dodane"], 0)   # idempotentnie
        finally:
            api._S["szukaj"] = stare
        self.assertEqual(len(self.get("/api/marketing/rejestr?project=" + PID)[1]["wskazniki"]), 2)
        api._SYNC.clear()
        self.assertIsNone(api.synchronizuj_wskazniki(PID))      # serwer bez Analizy Meta: nic


class PierwszeZasilenie(Wspolne):
    def test_rejestr_start_raz(self):
        start = {"decyzje": [{"kiedy": "2026-12-10", "kto": "właściciel", "co": "Start rejestru", "zrodlo": "test"}],
                 "leady": [{"id": "#1", "kanal": "meta", "zrodlo": "wiadomosci", "pierwszy_kontakt": "2026-12-10T10:00",
                            "etap": "zapytanie"}]}
        with open(os.path.join(self.folder, "marketing", "rejestr-start.json"), "w", encoding="utf-8") as f:
            json.dump(start, f, ensure_ascii=False)
        self.assertEqual(self.mstan()["podsumowanie"]["decyzje"], 1)
        znacznik = os.path.join(self.mdir, PID, "zasilono.json")
        with open(znacznik, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["zasilono_z"], "marketing/rejestr-start.json")
        self.assertEqual(stat.S_IMODE(os.stat(znacznik).st_mode), 0o600)
        rej = self.get("/api/marketing/rejestr?project=" + PID)[1]
        self.assertEqual(self.post("/api/marketing/wpis/usun", {"project": PID, "rodzaj": "decyzje",
                                                                "id": rej["decyzje"][0]["id"]})[0], 200)
        os.remove(os.path.join(self.mdir, PID, "rejestr.json"))      # nawet bez pliku rejestru: znacznik blokuje
        self.assertEqual(self.mstan()["podsumowanie"]["decyzje"], 0)

    def test_bez_pliku_startowego_nic(self):
        self.assertEqual(self.mstan()["podsumowanie"]["decyzje"], 0)
        self.assertFalse(os.path.exists(os.path.join(self.mdir, PID, "zasilono.json")))


class Przyklad(Serwer):
    registered = False

    def test_projekty_przykladowe_409(self):
        data, _ = server.load_projects(resolve=False)
        self.assertEqual(data["projectsSource"], "sample")
        pid = data["projects"][0]["id"]
        for path, body in (("/api/marketing/wpis", {"rodzaj": "decyzje", "wpis": {"kiedy": "2026-12-15", "co": "x"}}),
                           ("/api/marketing/kurs", {"dane": {}, "wersja": ""}),
                           ("/api/marketing/kontrola", {}), ("/api/marketing/orkiestrator", {}),
                           ("/api/marketing/import-wskaznikow", {"csv": CSV})):
            code, _ = self.post(path, dict(body, project=pid))
            self.assertEqual(code, 409, path)


class Bezposrednio(Baza):
    def test_writes_i_sciezki(self):
        w = api.writes()
        self.assertEqual(len(w), 9)
        self.assertTrue(all(k in server.WRITES for k in w))
        self.assertIsNone(api.api_get("/api/inne", {}))
        self.assertEqual(api.api_get("/api/marketing/wiedza", {"nazwa": ["../x.md"]})[0], 400)

    def test_bez_osob(self):
        out = api._bez_osob({"leady": [{"id": "#1", "imie": "Jan", "telefon": "1", "etap": "zapytanie"}]})
        self.assertEqual(out, {"leady": [{"id": "#1", "etap": "zapytanie"}]})


class SwiatloWDanych(Wspolne):
    """do_danych: kontrola najwyżej raz na DANE_TTL s na projekt, build_data czeka najwyżej ok. 0,2 s."""

    def args(self):
        data, index = server.load_projects(resolve=False)
        return data["projects"], index

    def test_wolna_kontrola_nie_blokuje(self):
        from marketing import kontrola
        prawdziwa = kontrola.uruchom
        wywolania = []

        def wolna(*a, **k):
            wywolania.append(1)
            time.sleep(1.0)
            return prawdziwa(*a, **k)
        projekty, index = self.args()
        with mock.patch.object(kontrola, "uruchom", side_effect=wolna):
            start = time.monotonic()
            pierwsze = api.do_danych(projekty, index)
            self.assertLess(time.monotonic() - start, 0.5)
            self.assertEqual(pierwsze, {})                       # brak poprzedniej wartości
            start = time.monotonic()
            api.do_danych(projekty, index)                       # liczenie trwa: bez drugiego wątku
            self.assertLess(time.monotonic() - start, 0.5)
            self.wait_for(lambda: PID in api.do_danych(projekty, index, czekaj=0))
            self.assertEqual(set(api.do_danych(projekty, index)[PID]), {"swiatlo", "nastepny_krok"})
            for _ in range(5):
                api.do_danych(projekty, index)
        self.assertEqual(len(wywolania), 1)                      # raz na DANE_TTL s

        api._DANE["kiedy"][PID] -= api.DANE_TTL + 1              # cache stary: poprzednia wartość od razu
        with mock.patch.object(kontrola, "uruchom", side_effect=wolna):
            start = time.monotonic()
            stare = api.do_danych(projekty, index)
            self.assertLess(time.monotonic() - start, 0.5)
            self.assertIn(PID, stare)
            api.wyczysc_dane()
        self.assertEqual(len(wywolania), 2)

    def test_kontrola_z_panelu_odswieza_bez_drugiej_kontroli(self):
        projekty, index = self.args()
        self.wait_for(lambda: PID in api.do_danych(projekty, index))
        from marketing import kontrola
        with mock.patch.object(kontrola, "uruchom", wraps=kontrola.uruchom) as ur:
            self.assertEqual(self.post("/api/marketing/kontrola", {"project": PID})[0], 200)
            api.do_danych(projekty, index)
        self.assertEqual(ur.call_count, 1)

    def test_bez_profilu_nic(self):
        os.remove(os.path.join(self.folder, "marketing", "profil.json"))
        projekty, index = self.args()
        self.assertEqual(api.do_danych(projekty, index, czekaj=2), {})


class PostepCelow(unittest.TestCase):
    TERAZ = __import__("datetime").datetime(2026, 12, 20, 12, 0)

    def test_z_teraz(self):
        dostal = []
        m = types.SimpleNamespace(postep_celow=lambda kurs, fakty, teraz=None: dostal.append(teraz) or [])
        api.postep_celow(m, {}, {}, self.TERAZ)
        self.assertEqual(dostal, [self.TERAZ])

    def test_stara_wersja_bez_teraz(self):
        dostal = []
        m = types.SimpleNamespace(postep_celow=lambda kurs, fakty: dostal.append(1) or [{"id": "c1"}])
        self.assertEqual(api.postep_celow(m, {}, {}, self.TERAZ), [{"id": "c1"}])
        self.assertEqual(dostal, [1])

    def test_prawdziwy_modul(self):
        from marketing import kurs
        out = api.postep_celow(kurs, {"cele": [{"id": "c1", "nazwa": "Z", "kpi": "zgloszenia", "cel": 10,
                                                "kierunek": "min", "do_dnia": "2027-01-15"}],
                                      "okres": {"od": "2026-12-16", "do": "2027-01-15"}}, {"zgloszenia": 3}, self.TERAZ)
        self.assertEqual(out[0]["wartosc"], 3)


if __name__ == "__main__":
    unittest.main()
