"""Silnik „Marketing”: API panelu (marketing/api.py) przez HTTP serwera i wprost.

GET /api/marketing (profil, kurs, kontrola), 404 nieznanego projektu, zapis kursu z wersją (409 przy złej),
rejestr w tymczasowym PANEL_MARKETING_DIR (pliki 0600, katalogi 0700), odrzucenie telefonu, /api/data bez wpisów
rejestru, ścieżki z ../ w dokumentach i wiedzy, projekty przykładowe (409 przy zapisie), import wskazniki.csv
(idempotentnie, ciało ponad 4 KB), synchronizacja z Analizą Meta (atrapa folderu), orkiestrator w tle (202)."""
import json
import os
import shutil
import stat
import sys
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
from marketing import kontrola as kontrola_m  # noqa: E402
from test_marketing_harmonogram import atrapa_decyzje, wynik_kontroli  # noqa: E402
from marketing import harmonogram as H  # noqa: E402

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
DANE_KLUCZE = {"swiatlo", "nastepny_krok", "propozycje_czeka", "kierunek"}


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
        self.assertEqual(set(m[PID]), DANE_KLUCZE)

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

    def test_kontrola_pobiera_wskazniki(self):
        """Kontrola z harmonogramu bierze świeże wskazniki.csv, także gdy nikt nie otworzył widoku Marketing."""
        folder = os.path.join(self.tmp, "meta-analiza", PID)
        os.makedirs(folder)
        with open(os.path.join(folder, "wskazniki.csv"), "w", encoding="utf-8") as f:
            f.write(CSV)

        class Atrapa:
            def folder(self, pid):
                return folder if pid == PID else None
        stare = api._S["szukaj"]
        api._S["szukaj"] = lambda name: (lambda: Atrapa()) if name == "get_meta_analiza" else None
        api._SYNC[PID] = time.time()             # przed chwilą zsynchronizowane: bez wymuszenia nic by nie weszło
        try:
            self.assertEqual(self.post("/api/marketing/kontrola", {"project": PID})[0], 200)
        finally:
            api._S["szukaj"] = stare
            api._SYNC.clear()
        self.assertEqual(len(self.get("/api/marketing/rejestr?project=" + PID)[1]["wskazniki"]), 2)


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
                           ("/api/marketing/import-wskaznikow", {"csv": CSV}),
                           ("/api/marketing/propozycja/przyjmij", {"id": "p1"}),
                           ("/api/marketing/propozycja/odrzuc", {"id": "p1", "powod": "x"}),
                           ("/api/marketing/konkurencja/zbierz", {}),
                           ("/api/marketing/harmonogram", {"dane": {}})):
            code, _ = self.post(path, dict(body, project=pid))
            self.assertEqual(code, 409, path)


class Bezposrednio(Baza):
    def test_writes_i_sciezki(self):
        w = api.writes()
        self.assertEqual(len(w), 14)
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
            self.assertEqual(set(api.do_danych(projekty, index)[PID]), DANE_KLUCZE)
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


# ---------- Runda 4: decyzje, kierunek, harmonogram, rynek (atrapy modułów decyzje, konkurencja, virale) ----------

def atrapa_konkurencja(opoznienie=0.3):
    m = types.ModuleType("marketing.konkurencja")
    m.od = []

    def waliduj_wpis(w, konkurenci=None):
        if not isinstance(w, dict) or not w.get("firma"):
            return None, "Podaj firmę."
        return dict(w), None

    def zmiany(dane, od):
        m.od.append(od)
        lista = [o for o in dane.get("konkurencja") or []]
        return [{"firma": "Konkurent 1", "wpisy": [o["id"] for o in lista], "zdanie": "Konkurent 1: nowe wpisy."}] \
            if lista else []

    m.wszystkie = []

    def zbierz(pid, profil, rej, teraz, uruchom=None, agenci=None, wszystkie=False, **kw):
        m.wszystkie.append(wszystkie)
        time.sleep(opoznienie)
        kod, blad, w = rej.dodaj(pid, "konkurencja", {
            "kiedy": teraz.strftime("%Y-%m-%d"), "firma": "Konkurent 1", "kanal": "strona", "co": "cena",
            "opis": "Nowy cennik", "surowe": "Cennik od 999 zł", "link": "https://example.com/cennik",
            "liczby": None, "zbieranie": teraz.strftime("%Y-%m-%d"), "zrodlo": "zbieranie konkurencji"})
        return {"nowe": 1 if kod == 200 else 0, "duplikaty": 0, "blad": None if kod == 200 else blad,
                "model": "claude-test", "firmy": ["Konkurent 1", "Konkurent 2"],
                "brak_dostepu": [{"firma": "Konkurent 2", "kanal": "instagram", "powod": "logowanie"}]}
    def porownanie_cen(dane, profil):
        return [{"usluga": "Wygłuszenie drzwi", "nasza_cena": 1590,
                 "konkurenci": [{"firma": "Konkurent 1", "cena_od": 1400, "kiedy": "2026-12-15"}]}]
    for f in (waliduj_wpis, zmiany, zbierz, porownanie_cen):
        setattr(m, f.__name__, f)
    return m


def atrapa_virale():
    m = types.ModuleType("marketing.virale")

    def wykryj(dane, kurs, teraz, folder=None, profil=None):
        return [{"id": "v1", "kto": "my", "firma": None, "kiedy": "2026-12-10", "gdzie": "instagram",
                 "co": "Rolka z warsztatu", "link": None, "liczby": {"zasieg": 4000}, "mediana": 900, "mnoznik": 4.4,
                 "skutek": None, "zdanie": "Rolka z warsztatu: zasięg 4,4 razy ponad medianę."}]
    m.wykryj = wykryj
    return m


class Runda4(Wspolne):
    def setUp(self):
        super().setUp()
        self.dec = atrapa_decyzje()
        self.konk = atrapa_konkurencja()
        self.czerwone = ("koszt_kontaktu",)
        p1 = mock.patch.dict(sys.modules, {"marketing.decyzje": self.dec, "marketing.konkurencja": self.konk,
                                           "marketing.virale": atrapa_virale()})
        p2 = mock.patch.object(kontrola_m, "uruchom",
                               side_effect=lambda dane, profil, kurs, teraz: wynik_kontroli(teraz, self.czerwone))
        for p in (p1, p2):
            p.start()
            self.addCleanup(p.stop)

    def decyzje(self):
        code, d = self.get("/api/marketing/decyzje?project=" + PID)
        self.assertEqual(code, 200, d)
        return d

    def w_danych(self):
        data, index = server.load_projects(resolve=False)
        return api.do_danych(data["projects"], index, czekaj=2).get(PID)

    def kontrola(self):
        code, r = self.post("/api/marketing/kontrola", {"project": PID})
        self.assertEqual(code, 200, r)
        return r


class Decyzje(Runda4):
    def test_kontrola_propozycja_i_przyjecie(self):
        r = self.kontrola()
        self.assertEqual(r["propozycje"]["nowe"], 1)
        self.assertEqual(self.w_danych()["propozycje_czeka"], 1)        # od razu, bez drugiej kontroli
        d = self.decyzje()
        self.assertEqual(set(d), {"ok", "project", "przyklad", "propozycje", "czeka", "kolejka", "decyzje", "kierunek",
                                  "harmonogram", "analiza", "autonomia", "weto", "plan_leadow"})
        self.assertEqual(d["czeka"], 1)
        self.assertEqual(d["kierunek"]["trend"], "za_malo_danych")
        self.assertEqual(set(d["harmonogram"]["nastepne"]), {"kontrola", "analiza", "konkurencja"})
        for z in ("kontrola", "analiza", "konkurencja"):
            self.assertEqual(set(d["harmonogram"]["nastepne"][z]), {"kiedy", "stan"})
            self.assertIn(d["harmonogram"]["nastepne"][z]["stan"], ("zalegle", "zaplanowane", "wylaczone"))
        ost = d["harmonogram"]["ostatnie"]["kontrola"]                  # „Sprawdź teraz” w ostatnie.kontrola
        self.assertEqual((ost["stan"], ost["tryb"]), ("ok", "reczna"))
        self.assertTrue(ost["kiedy"])
        self.assertFalse(d["harmonogram"]["wlaczony"])                  # testy nie startują harmonogramu
        prop = d["propozycje"][0]
        self.assertEqual(prop["stan"], "czeka")
        self.kontrola()                                                 # ta sama reguła: bez nowej propozycji
        d = self.decyzje()
        self.assertEqual((d["czeka"], d["kierunek"]["trend"]), (1, "bez_zmian"))

        for body, kod in (({}, 400), ({"id": "p999"}, 404), ({"id": prop["id"], "sprawdzic_po": "jutro"}, 400)):
            self.assertEqual(self.post("/api/marketing/propozycja/przyjmij", dict(body, project=PID))[0], kod, body)
        code, r = self.post("/api/marketing/propozycja/przyjmij", {"project": PID, "id": prop["id"],
                                                                   "co": "Budżet formularza 10 zł",
                                                                   "sprawdzic_po": "2026-12-23"})
        self.assertEqual(code, 200, r)
        dec = r["decyzja"]
        self.assertEqual(dec["co"], "Budżet formularza 10 zł")
        self.assertEqual(dec["propozycja"], prop["id"])
        self.assertEqual(dec["sprawdzic_po"], "2026-12-23")
        self.assertEqual(dec["zgodnosc"][0]["zrodlo"], "wiedza/zasady-meta.md, reguła 7")
        self.assertEqual((r["propozycja"]["stan"], r["propozycja"]["decyzja"]), ("przyjeta", dec["id"]))
        self.assertEqual(self.post("/api/marketing/propozycja/przyjmij", {"project": PID, "id": prop["id"]})[0], 409)
        self.assertEqual(self.w_danych()["propozycje_czeka"], 0)
        d = self.decyzje()
        self.assertEqual(d["czeka"], 0)
        self.assertEqual(d["decyzje"][0]["id"], dec["id"])

    def test_odrzucenie_to_decyzja(self):
        self.kontrola()
        pid_ = self.decyzje()["propozycje"][0]["id"]
        self.assertEqual(self.post("/api/marketing/propozycja/odrzuc", {"project": PID, "id": pid_})[0], 400)
        code, r = self.post("/api/marketing/propozycja/odrzuc", {"project": PID, "id": pid_,
                                                                 "powod": "Czekam na święta"})
        self.assertEqual(code, 200, r)
        self.assertTrue(r["decyzja"]["co"].startswith("Nie robić: "))
        self.assertEqual(r["decyzja"]["dlaczego"], "Czekam na święta")
        self.assertEqual((r["propozycja"]["stan"], r["propozycja"]["powod_odrzucenia"]), ("odrzucona", "Czekam na święta"))
        self.assertTrue(r["decyzja"]["zgodnosc"])

    def test_zle_typy_powodu_i_id(self):
        self.kontrola()
        pid_ = self.decyzje()["propozycje"][0]["id"]
        for body in ({"id": pid_, "powod": {"a": 1}}, {"id": pid_, "powod": ["x"]}, {"id": [pid_], "powod": "x"}):
            self.assertEqual(self.post("/api/marketing/propozycja/odrzuc", dict(body, project=PID))[0], 400, body)
        self.assertEqual(self.post("/api/marketing/propozycja/przyjmij", {"project": PID, "id": [pid_]})[0], 400)
        self.assertEqual(self.decyzje()["czeka"], 1)

    def test_wykonanie_decyzji(self):
        code, r = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "decyzje", "wpis": {
            "kiedy": "2026-12-16T10:00", "kto": "właściciel", "co": "Nagrać rolkę", "zrodlo": "panel"}})
        did = r["wpis"]["id"]
        for body, kod in (({"id": did, "stan": "zrobione"}, 400), ({"id": "d999", "stan": "wykonana"}, 404),
                          ({"stan": "wykonana"}, 400)):
            self.assertEqual(self.post("/api/marketing/decyzja/wykonanie", dict(body, project=PID))[0], kod, body)
        code, r = self.post("/api/marketing/decyzja/wykonanie", {"project": PID, "id": did, "stan": "wykonana"})
        self.assertEqual(code, 200, r)
        self.assertEqual((r["decyzja"]["wykonanie"]["stan"], r["decyzja"]["wykonanie"]["zrodlo"]),
                         ("wykonana", "wlasciciel"))
        self.assertEqual(self.decyzje()["decyzje"][0]["wykonanie"]["stan"], "wykonana")

    def test_zgodnosc_przy_odczycie_bez_zapisu(self):
        rej = api._rejestr()
        kod, _, d = rej.dodaj(PID, "decyzje", {"kiedy": "2026-12-14", "kto": "właściciel", "co": "Stara decyzja",
                                               "zrodlo": "import"})
        self.assertEqual(kod, 200)
        dd = next(x for x in self.decyzje()["decyzje"] if x["id"] == d["id"])
        self.assertEqual(dd["zgodnosc"][0]["zasada"], "Zmiana budżetu do 20%")
        self.assertTrue(dd["zgodnosc_przy_odczycie"])
        self.assertNotIn("zgodnosc", next(x for x in rej.wczytaj(PID)["decyzje"] if x["id"] == d["id"]))

    def test_kolejka_i_priorytet(self):
        rej = api._rejestr()
        baza = {"kiedy": "2026-12-16T07:00", "zrodlo_prop": "reczna", "co": "P", "miernik": "inne"}
        for i, (stan, pr) in enumerate((("kolejka", 4), ("czeka", 2), ("czeka", 1), ("odrzucona", None))):
            w = dict(baza, co="P%d" % i, klucz="k%d" % i, stan=stan, priorytet=pr)
            if stan == "odrzucona":
                w.update(powod_odrzucenia="nie", odpowiedz_kiedy="2026-12-16T08:00")
            self.assertEqual(rej.dodaj(PID, "propozycje", w)[0], 200)
        d = self.decyzje()
        self.assertEqual([x["co"] for x in d["propozycje"]], ["P2", "P1", "P0", "P3"])
        self.assertEqual((d["czeka"], d["kolejka"]), (2, 1))

    def test_wpis_decyzji_dostaje_zgodnosc(self):
        code, r = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "decyzje", "wpis": {
            "kiedy": "2026-12-16T10:00", "kto": "właściciel", "co": "Budżet 15 zł", "zrodlo": "panel",
            "zgodnosc": [{"zasada": "wpisana ręcznie", "zrodlo": "x", "uwaga": ""}],
            "ocena": {"kiedy": "2026-12-16", "swiatlo": "zielone", "zdanie": "ręczna", "przed": {}, "po": {}}}})
        self.assertEqual(code, 200, r)
        self.assertEqual(r["wpis"]["zgodnosc"][0]["zasada"], "Zmiana budżetu do 20%")
        self.assertNotIn("ocena", r["wpis"])
        code, r = self.post("/api/marketing/wpis/zmien", {"project": PID, "rodzaj": "decyzje", "id": r["wpis"]["id"],
                                                          "zmiany": {"co": "Budżet 12 zł", "zgodnosc": []}})
        self.assertEqual(code, 200, r)
        self.assertEqual(r["wpis"]["zgodnosc"][0]["zasada"], "Zmiana budżetu do 20%")
        self.assertEqual(self.dec.wywolania["zgodnosc"], 2)

    def test_bez_modulu_decyzji(self):
        with mock.patch.dict(sys.modules, {"marketing.decyzje": None}):
            d = self.decyzje()
            self.assertEqual(d["kierunek"]["trend"], "za_malo_danych")
            self.assertEqual(self.post("/api/marketing/propozycja/przyjmij", {"project": PID, "id": "p1"})[0], 503)
            code, r = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "decyzje", "wpis": {
                "kiedy": "2026-12-16", "kto": "właściciel", "co": "Bez modułu", "zrodlo": "panel"}})
            self.assertEqual(code, 200, r)
            self.assertNotIn("zgodnosc", r["wpis"])
            self.assertEqual(self.kontrola()["propozycje"]["nowe"], 0)

    def test_harmonogram_zapis(self):
        self.assertEqual(self.post("/api/marketing/harmonogram", {"project": PID, "dane": {"kontrola": ["25:00"]}})[0], 400)
        self.assertEqual(self.post("/api/marketing/harmonogram", {"project": PID, "dane": []})[0], 400)
        code, r = self.post("/api/marketing/harmonogram", {"project": PID, "dane": {
            "kontrola": ["8:00"], "analiza": None, "konkurencja": {"dzien": "pt", "godzina": "05:30"}}})
        self.assertEqual(code, 200, r)
        with open(os.path.join(self.folder, "marketing", "kurs.json"), encoding="utf-8") as f:
            kurs = json.load(f)
        self.assertEqual(kurs["harmonogram"]["kontrola"], ["08:00"])
        self.assertEqual(kurs["okres"], KURS["okres"])                   # reszta kursu bez zmian
        self.assertEqual(self.decyzje()["harmonogram"]["ustawienia"]["konkurencja"], {"dzien": "pt", "godzina": "05:30"})
        self.assertEqual(self.post("/api/marketing/harmonogram", {"project": PID, "dane": {}, "wersja": "zla-wersja00"})[0],
                         409)
        self.assertEqual(self.post("/api/marketing/harmonogram", {"project": PID, "dane": {}, "wersja": r["wersja"]})[0],
                         200)


class Rynek(Runda4):
    def rynek(self):
        status, _, text = self.request("GET", "/api/marketing/rynek?project=" + PID)
        self.assertEqual(status, 200, text)
        return text, json.loads(text)

    def test_obserwacje_bez_surowego(self):
        code, r = self.post("/api/marketing/wpis", {"project": PID, "rodzaj": "konkurencja", "wpis": {
            "kiedy": "2026-12-15", "firma": "Konkurent 1", "kanal": "facebook", "co": "promocja",
            "opis": "Promocja -10%", "surowe": "SUROWY-ZNACZNIK pełny tekst posta", "link": None, "liczby": None,
            "zbieranie": None, "zrodlo": "ręcznie"}})
        self.assertEqual(code, 200, r)
        oid = r["wpis"]["id"]
        tekst, d = self.rynek()
        self.assertNotIn("SUROWY-ZNACZNIK", tekst)
        self.assertEqual(set(d), {"ok", "project", "przyklad", "konkurenci", "obserwacje", "zmiany", "virale",
                                  "ceny", "zbieranie", "bledy", "ranking", "slabe", "raport_cen"})
        self.assertEqual(d["ceny"][0]["usluga"], "Wygłuszenie drzwi")
        self.assertTrue(d["obserwacje"][0]["ma_surowe"])
        self.assertEqual(d["zmiany"][0]["firma"], "Konkurent 1")
        self.assertEqual(d["virale"][0]["mnoznik"], 4.4)
        self.assertEqual(d["bledy"], [])
        self.assertEqual(set(d["zbieranie"]), {"ostatnie", "nastepne", "stan", "wynik"})
        code, o = self.get("/api/marketing/obserwacja?project=%s&id=%s" % (PID, oid))
        self.assertEqual(code, 200, o)
        self.assertIn("SUROWY-ZNACZNIK", o["obserwacja"]["surowe"])
        self.assertEqual(self.get("/api/marketing/obserwacja?project=%s&id=k999" % PID)[0], 404)

    def test_zbieranie_w_tle(self):
        self.assertEqual(self.post("/api/marketing/konkurencja/zbierz", {"project": PID})[0], 400)   # brak konkurentów
        with open(os.path.join(self.folder, "marketing", "profil.json"), "w", encoding="utf-8") as f:
            json.dump(dict(PROFIL, konkurenci=[{"nazwa": "Konkurent 1", "strona": "https://example.com"}]), f)
        code, r = self.post("/api/marketing/konkurencja/zbierz", {"project": PID})
        self.assertEqual(code, 202, r)
        self.assertEqual(r["zbieranie"]["stan"], "w_toku")
        self.assertEqual(self.post("/api/marketing/konkurencja/zbierz", {"project": PID})[0], 409)
        self.wait_for(lambda: self.rynek()[1]["zbieranie"]["stan"] == "gotowe")
        d = self.rynek()[1]
        self.assertEqual(len(d["obserwacje"]), 1)
        self.assertEqual(d["zbieranie"]["ostatnie"]["nowe"], 1)
        self.assertEqual(self.konk.wszystkie, [True])                      # „Zbierz teraz”: wszystkie firmy
        o = d["zbieranie"]["ostatnie"]
        self.assertEqual((o["firmy"], o["brak_dostepu"], o["wszystkie"]), (2, 1, True))
        self.assertEqual(o["brak_dostepu_gdzie"], [{"firma": "Konkurent 2", "kanal": "instagram"}])
        self.assertEqual(d["zbieranie"]["ostatnie"]["stan"], "gotowe")
        self.assertTrue(d["zbieranie"]["ostatnie"]["kiedy"])
        self.assertEqual(self.get("/api/marketing/decyzje?project=" + PID)[1]["harmonogram"]["ostatnie"]["konkurencja"]
                         ["stan"], "gotowe")
        self.assertEqual(d["konkurenci"][0]["nazwa"], "Konkurent 1")
        self.assertEqual(len(self.konk.od[-1]), 10)                        # „co nowego” od dnia zbierania

    def test_w_toku_po_restarcie_to_przerwane(self):
        kat = H.katalog(api._rejestr(), PID)
        H.stan_zmien(kat, lambda s: s["ostatnie"].update(konkurencja={"od": "2026-12-16T06:00", "stan": "w_toku"},
                                                         analiza={"od": "2026-12-16T07:15", "stan": "uruchomione"}))
        d = self.rynek()[1]
        self.assertEqual((d["zbieranie"]["stan"], d["zbieranie"]["ostatnie"]["stan"]), ("przerwane", "przerwane"))
        h = self.get("/api/marketing/decyzje?project=" + PID)[1]["harmonogram"]["ostatnie"]
        self.assertEqual((h["analiza"]["stan"], h["konkurencja"]["stan"]), ("przerwane", "przerwane"))

    def test_rynek_bez_modulow(self):
        with mock.patch.dict(sys.modules, {"marketing.konkurencja": None, "marketing.virale": None}):
            d = self.rynek()[1]
        self.assertEqual((d["zmiany"], d["virale"]), ([], []))
        self.assertEqual(len(d["bledy"]), 2)


class PrawdziwyModulDecyzji(Wspolne):
    def test_kontrola_i_widoki_bez_bledow(self):
        try:
            __import__("marketing.decyzje")
        except ImportError:
            self.skipTest("moduł decyzji jeszcze niegotowy")
        r = self.post("/api/marketing/kontrola", {"project": PID})[1]
        self.assertEqual(r["uwagi"], [])
        code, d = self.get("/api/marketing/decyzje?project=" + PID)
        self.assertEqual(code, 200, d)
        self.assertIn(d["kierunek"]["trend"], ("lepiej", "gorzej", "bez_zmian", "za_malo_danych"))
        for prop in d["propozycje"][:1]:
            code, r = self.post("/api/marketing/propozycja/przyjmij", {"project": PID, "id": prop["id"]})
            self.assertEqual(code, 200, r)
            self.assertIsInstance(r["decyzja"]["zgodnosc"], list)


class Harmonogram(Baza):
    def test_nie_startuje_w_testach_i_wylaczany(self):
        self.assertIsNone(api._HARM["obj"])                 # import server.py i testy serwera go nie startują
        with mock.patch.dict(os.environ, {"PANEL_MARKETING_HARMONOGRAM": "0"}):
            self.assertIsNone(api.start_harmonogram())
        self.assertIsNone(api._HARM["obj"])

    def test_tylko_na_serwerze(self):
        # Mac i PC (PANEL_MACHINE inny niż cloud) nie dublują kontroli ani powiadomień serwera
        for env in ({"PANEL_MACHINE": "mac", "PANEL_MARKETING_HARMONOGRAM": ""}, {"PANEL_MACHINE": "", "PANEL_MARKETING_HARMONOGRAM": ""},
                    {"PANEL_MACHINE": "cloud", "PANEL_MARKETING_HARMONOGRAM": "0"}):
            with mock.patch.dict(os.environ, env), mock.patch.object(api.H, "Harmonogram") as H:
                self.assertIsNone(api.start_harmonogram(), env)
                H.assert_not_called()
        with mock.patch.dict(os.environ, {"PANEL_MACHINE": "cloud", "PANEL_MARKETING_HARMONOGRAM": ""}), \
                mock.patch.object(api.H, "Harmonogram") as H, mock.patch.dict(api._HARM, {"obj": None}):
            api.start_harmonogram()
            H.assert_called_once()

    def test_projekty_harmonogramu(self):
        mk = os.path.join(self.folder, "marketing")
        os.makedirs(mk, exist_ok=True)
        with open(os.path.join(mk, "profil.json"), "w", encoding="utf-8") as f:
            json.dump(PROFIL, f)
        lista = api._projekty_harmonogramu()
        self.assertEqual([(p["pid"], p["aktywny"], p["sample"]) for p in lista], [(PID, True, False)])
        server.projekt.set_card_fields(self.folder, {"state": "wstrzymany"})
        self.assertEqual([(p["pid"], p["aktywny"]) for p in api._projekty_harmonogramu()], [(PID, False)])


if __name__ == "__main__":
    unittest.main()


class CenyRynku(Wspolne):
    """Runda 6 D: import cen z raportu rynku (raz), firmy do profilu, ranking i „Co u nas słabe” w Rynku."""

    def test_import_raz_i_ranking(self):
        import shutil
        mk = os.path.join(self.folder, "marketing")
        shutil.copy(os.path.join(SS, "ceny-rynku-2026-12-15.json"), mk)
        shutil.copy(os.path.join(SS, "dokumenty", "rynek", "firmy.csv"), os.path.join(mk, "dokumenty", "rynek"))
        p = api._projekt(PID)
        w = api.import_cen_rynku(p)
        self.assertGreater(w["obserwacje"], 20)
        self.assertEqual(w["konkurenci"], 45)
        self.assertEqual(api.import_cen_rynku(p), {"obserwacje": 0, "konkurenci": 0})
        dane = api._rejestr().wczytaj(PID)
        obs = dane["konkurencja"]
        self.assertEqual(len(obs), w["obserwacje"])
        self.assertTrue(all(o["co"] == "cena" and o["zbieranie"] is None and o["zrodlo"] == "raport rynku 15.12.2026"
                            for o in obs))
        with open(os.path.join(mk, "profil.json"), encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)["konkurenci"]), 45)
        code, d = self.get("/api/marketing/rynek?project=" + PID)
        self.assertEqual(code, 200, d)
        r = {x["usluga"]: x for x in d["ranking"]}
        self.assertEqual((r["Ceramika 5 lat"]["werdykt"], r["Ceramika 5 lat"]["miejsce"]), ("za_tanio", 1))
        self.assertEqual(r["Korekta 1-etapowa"]["werdykt"], "brak_ceny")
        self.assertIn("najtańszy z", r["Wygłuszanie: drzwi przód"]["zdanie"])
        self.assertTrue(d["slabe"] and d["slabe"][0]["obszar"])
        self.assertEqual(d["raport_cen"]["stan"], "2026-12-15")
        for x in d["ranking"]:
            self.assertFalse(set(x["zdanie"]) & {"\u2013", "\u2014"}, x["zdanie"])
