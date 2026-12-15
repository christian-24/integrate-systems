"""Silnik „Marketing”, moduł rejestru: zapis 0600/0700 poza repozytorium, walidacja (bez danych osób), nadawanie id,
odtwarzanie stanu kampanii z osi zdarzeń, import wskazniki.csv i zasilenie z pliku JSON.

Wszystko w katalogu tymczasowym; ~/dane nie jest czytane ani zapisywane.
"""
import datetime
import json
import multiprocessing
import os
import shutil
import stat
import sys
import tempfile
import time
import unittest

TESTY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTY))
from marketing import importy, rejestr, wspolne  # noqa: E402

PID = "shield-silent"

KAMPANIE = [
    {"nazwa": "Wiadomości - Cisza", "kanal": "meta", "cel": "rozmowy", "przekaz": "cisza", "start": "2026-11-26",
     "budzet_dzienny": 12, "stan": "wl", "reklamy": ["S1", "S4", "S5"], "zrodlo": "historia Meta"},
    {"nazwa": "Formularz - Cisza", "kanal": "meta", "cel": "zgloszenia", "przekaz": "cisza",
     "start": "2026-12-05T10:00", "budzet_dzienny": "12", "stan": "wl", "reklamy": ["F1", "F4"],
     "zrodlo": "historia Meta"},
]
ZDARZENIA = [
    {"kiedy": "2026-12-10T21:30", "kanal": "meta", "obiekt": "Wiadomości - Cisza", "pole": "stan", "z": "wl",
     "na": "wyl", "kto": "właściciel", "zrodlo": "historia Meta"},
    {"kiedy": "2026-12-15 16:19", "kanal": "meta", "obiekt": "Wiadomosci - Cisza", "pole": "stan", "z": "wyl",
     "na": "wl", "kto": "właściciel", "zrodlo": "historia Meta"},
    {"kiedy": "2026-12-14T17:00", "kanal": "meta", "obiekt": "Formularz - Cisza", "pole": "budzet_dzienny", "z": 12,
     "na": "42", "kto": "właściciel", "zrodlo": "historia Meta"},
    {"kiedy": "2026-12-15T16:26", "kanal": "meta", "obiekt": "Formularz - Cisza", "pole": "budzet_dzienny", "z": 42,
     "na": "15,00", "kto": "właściciel", "zrodlo": "historia Meta"},
    # zdarzenie reklamy z listy kampanii: nie zmienia stanu kampanii
    {"kiedy": "2026-12-12T09:00", "kanal": "meta", "obiekt": "S1", "pole": "stan", "z": "wl", "na": "wyl",
     "kto": "właściciel", "zrodlo": "historia Meta"},
]

CSV = """data;pora;kanal;nazwa;wydane_zl;wyswietlenia;zasieg;klikniecia;rozmowy;zgloszenia_formularz;koszt_kontaktu_zl;uwagi
2026-12-14;poludnie;reklama_7d;X1 Testowa reklama;27,63;2089;1652;9;;1;27,63;okres 7-13.12, czestotliwosc 1,26
2026-12-14;poludnie;kampania_7d;Formularz - Test (X1+X2);49,43;3744;;26;;1;49,43;okres 7-13.12
2026-12-14;poludnie;reklama_7d;B9 Bon testowy;65,29;7512;5505;157;;;;okres 7-13.12, 48 wejsc na strone (1,36 zl), CTR 2,09%
2026-12-14;poludnie;reklama_7d;C2 Inna;10;100;90;5;;;;okres 28.11-4.12
2026-12-14;poludnie;reklama_dzis;Ruch - test (B9);0,93;328;;12;;;;do 16:05
2026-12-14;wieczor;reklama_dzis;Ruch - test (B9);8,01;944;855;19;;;;CTR 2,01%, 6 wyswietlen strony docelowej (1,14 zl)
2026-12-14;wieczor;kampania_dzis;Formularz - Test (X1+X2);5,32;522;;7;;0;;do 20:10
2026-12-15;rano;reklama_dzis;X1 Testowa reklama;0,00;1;1;0;;0;;
2026-12-14;poludnie;post_ig;Testowy post (zdjecie 13.12);;196;114;;;;;15 interakcji
2026-12-14;poludnie;post_fb;Testowa rolka (rolka 3.12);;23;;;;;;
2026-12-15;wieczor;post_fbig;Rolka o detailingu (rolka detailing 15.12);;1 012;215;;;;;
2026-12-14;wieczor;obserwujacy;FB i IG lacznie;;;;;;;;FB 7, IG 40
2026-12-14;wieczor;reklama_dzis;Ruch - test (B9);9,50;1000;900;20;;;;CTR 2%, 7 wyswietlen strony docelowej
"""


class Baza(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="marketing-rejestr-")
        self.katalog = os.path.join(self.tmp, "dane", "marketing")
        self.r = rejestr.Rejestr(self.katalog)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def zasiej(self):
        kod, blad, _ = self.r.zasil(PID, {"kampanie": KAMPANIE, "zdarzenia": ZDARZENIA})
        self.assertEqual((kod, blad), (200, None))
        return self.r.wczytaj(PID)


class TestWspolne(unittest.TestCase):
    def test_czas_i_liczby(self):
        self.assertEqual(wspolne.parse_kiedy("2026-12-10").hour, 0)
        self.assertEqual(wspolne.parse_kiedy("2026-12-10T21:30").minute, 30)
        self.assertEqual(wspolne.parse_kiedy("2026-12-10 21:30").hour, 21)
        for zle in (None, "", "10.12", "2026-13-01", 5):
            self.assertIsNone(wspolne.parse_kiedy(zle))
        self.assertEqual(wspolne.liczba("27,63"), 27.63)
        self.assertEqual(wspolne.liczba("1 590 zł"), 1590.0)
        self.assertEqual(wspolne.liczba(12), 12.0)
        self.assertIsNone(wspolne.liczba(""))
        self.assertIsNone(wspolne.liczba("abc"))

    def test_teksty(self):
        self.assertEqual(wspolne.bez_myslnikow("Cisza \u2013 bony"), "Cisza: bony")
        self.assertEqual(wspolne.bez_myslnikow("7\u201413.12"), "7-13.12")
        for z in wspolne.MYSLNIKI:
            self.assertNotIn(z, wspolne.bez_myslnikow("a %s b%sc" % (z, z)))
        self.assertEqual(wspolne.dzien_pl("2026-12-10T21:30"), "10.12 21:30")
        self.assertEqual(wspolne.dzien_pl("2026-12-10"), "10.12")
        self.assertEqual(wspolne.zl(112), "112 zł")
        self.assertEqual(wspolne.zl(27.63), "27,63 zł")
        self.assertEqual(wspolne.proc(31.2), "31%")
        self.assertTrue(wspolne.TELEFON.search("tel 600 123 456"))
        self.assertIn("telefon", wspolne.PRYWATNE_POLA)


class TestPliki(Baza):
    def test_uprawnienia(self):
        self.zasiej()
        sciezka = self.r.sciezka(PID)
        self.assertEqual(stat.S_IMODE(os.stat(sciezka).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.dirname(sciezka)).st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(os.stat(self.katalog).st_mode), 0o700)
        self.assertFalse(os.path.exists(sciezka + ".tmp"))

    def test_poza_repo(self):
        with self.assertRaises(ValueError):
            rejestr.Rejestr(os.path.join(rejestr.REPO, "dane-marketingu"))
        stare = os.environ.pop("PANEL_MARKETING_DIR", None)
        try:
            domyslny = rejestr.Rejestr()   # tylko ścieżka, nic nie zapisujemy
            self.assertEqual(domyslny.katalog, os.path.expanduser("~/dane/marketing"))
            self.assertFalse(os.path.realpath(domyslny.katalog).startswith(os.path.realpath(rejestr.REPO) + os.sep))
            os.environ["PANEL_MARKETING_DIR"] = self.katalog
            self.assertEqual(rejestr.Rejestr().katalog, self.katalog)
        finally:
            os.environ.pop("PANEL_MARKETING_DIR", None)
            if stare is not None:
                os.environ["PANEL_MARKETING_DIR"] = stare

    def test_pusty_i_pid(self):
        d = self.r.wczytaj(PID)
        self.assertEqual(d["wersja"], 1)
        for r in rejestr.RODZAJE:
            self.assertEqual(d[r], [])
        self.assertTrue(self.r.sciezka("../etc").startswith(self.katalog + os.sep))


class TestWalidacja(Baza):
    def test_dane_osob_odrzucone(self):
        lead = {"pierwszy_kontakt": "2026-12-10T10:00", "kanal": "meta", "zrodlo": "wiadomosci"}
        for pole in ("imie", "Nazwisko", "telefon", "email", "osoba", "mail", "imię"):
            kod, blad, _ = self.r.dodaj(PID, "leady", dict(lead, **{pole: "x"}))
            self.assertEqual(kod, 400, pole)
            self.assertIn("Bez danych osób", blad)
        kod, blad, _ = self.r.dodaj(PID, "leady", dict(lead, uwagi="oddzwonić 600 123 456"))
        self.assertEqual(kod, 400)
        self.assertIn("telefon", blad)
        _, blad = rejestr.waliduj("decyzje", {"kiedy": "2026-12-10", "co": "zadzwoń +48 600-123-456"})
        self.assertIn("telefon", blad)
        self.assertEqual(self.r.wczytaj(PID)["leady"], [])
        # daty i kwoty to nie telefon
        w, blad = rejestr.waliduj("decyzje", {"kiedy": "2026-12-10", "co": "od 2026-12-16 budżet 1 590 zł",
                                             "zrodlo": "wskazniki.csv 2026-12-14 poludnie"})
        self.assertIsNone(blad)

    def test_stracony_wymaga_powodu(self):
        lead = {"pierwszy_kontakt": "2026-12-10T10:00", "kanal": "meta", "zrodlo": "formularz", "etap": "stracony"}
        kod, blad, _ = self.r.dodaj(PID, "leady", lead)
        self.assertEqual(kod, 400)
        self.assertIn("powodu utraty", blad)
        kod, blad, w = self.r.dodaj(PID, "leady", dict(lead, powod_utraty="za drogo"))
        self.assertEqual((kod, blad), (200, None))
        kod, blad, _ = self.r.zmien(PID, "leady", w["id"], {"powod_utraty": ""})
        self.assertEqual(kod, 400)

    def test_wartosci_dozwolone_i_typy(self):
        zle = [("kampanie", {"nazwa": "A", "kanal": "tv", "cel": "rozmowy", "start": "2026-12-01"}),
               ("kampanie", {"nazwa": "A", "kanal": "meta", "cel": "sprzedaz", "start": "2026-12-01"}),
               ("kampanie", {"nazwa": "A", "kanal": "meta", "cel": "rozmowy", "start": "1.12.2026"}),
               ("kampanie", {"nazwa": "A", "kanal": "meta", "cel": "rozmowy", "start": "2026-12-01",
                             "budzet_dzienny": "dużo"}),
               ("kampanie", {"nazwa": "A", "kanal": "meta", "cel": "rozmowy", "start": "2026-12-01", "stan": "x"}),
               ("zdarzenia", {"kiedy": "2026-12-01", "obiekt": "A", "pole": "stan", "na": "może"}),
               ("wskazniki", {"od": "2026-12-02", "do": "2026-12-01", "kanal": "meta", "poziom": "reklama",
                              "obiekt": "A"}),
               ("wskazniki", {"od": "2026-12-01", "do": "2026-12-02", "kanal": "meta", "poziom": "reklama",
                              "obiekt": "A", "klikniecia": -1}),
               ("leady", {"pierwszy_kontakt": "2026-12-01", "etap": "zamowienie"}),
               ("leady", {"pierwszy_kontakt": "2026-12-01", "id": "Jan"}),
               ("tresci", {"kiedy": "2026-12-01", "kanal": "snapchat", "tytul": "A"}),
               ("decyzje", {"kiedy": "2026-12-01", "co": "x" * 501}),
               ("inne", {})]
        for rodzaj, wpis in zle:
            w, blad = rejestr.waliduj(rodzaj, wpis)
            self.assertIsNone(w, (rodzaj, wpis))
            self.assertTrue(blad)
        w, blad = rejestr.waliduj("kampanie", {"nazwa": "Bony \u2013 film", "kanal": "Meta", "cel": "klikniecia",
                                              "start": "2026-12-01", "budzet_dzienny": "27,50"})
        self.assertIsNone(blad)
        self.assertEqual(w["budzet_dzienny"], 27.5)
        self.assertFalse(w["daje_kontakty"])
        self.assertEqual(w["nazwa"], "Bony - film")
        self.assertEqual(w["koniec"], None)
        w, _ = rejestr.waliduj("kampanie", {"nazwa": "A", "kanal": "meta", "cel": "zgloszenia", "start": "2026-12-01"})
        self.assertTrue(w["daje_kontakty"])

    def test_limit_wpisow(self):
        stary = rejestr.LIMIT_WPISOW
        rejestr.LIMIT_WPISOW = 2
        try:
            for _ in range(2):
                self.assertEqual(self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-01", "co": "x"})[0], 200)
            kod, blad, _ = self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-01", "co": "y"})
            self.assertEqual(kod, 400)
            self.assertIn("Limit", blad)
        finally:
            rejestr.LIMIT_WPISOW = stary


class TestId(Baza):
    def test_prefiksy_i_kolejne_numery(self):
        oczekiwane = {"kampanie": "k1", "zdarzenia": "z1", "wskazniki": "w1", "decyzje": "d1", "tresci": "t1"}
        wpisy = {"kampanie": KAMPANIE[0], "zdarzenia": ZDARZENIA[0],
                 "wskazniki": {"od": "2026-12-07", "do": "2026-12-13T23:59", "kanal": "meta", "poziom": "kampania",
                               "obiekt": "Formularz - Cisza", "wydane": "49,43", "zgloszenia": 1},
                 "decyzje": {"kiedy": "2026-12-15T16:19", "co": "Włącz Wiadomości"},
                 "tresci": {"kiedy": "2026-12-13", "kanal": "instagram", "tytul": "Nadkola", "rodzaj": "post"}}
        for rodzaj, wpis in wpisy.items():
            kod, blad, w = self.r.dodaj(PID, rodzaj, dict(wpis, id="x99"))
            self.assertEqual((kod, blad), (200, None))
            self.assertEqual(w["id"], oczekiwane[rodzaj])
        _, _, w2 = self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "Druga"})
        self.assertEqual(w2["id"], "d2")
        self.assertEqual(self.r.usun(PID, "decyzje", "d2"), (200, None))
        _, _, w3 = self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "Trzecia"})
        self.assertEqual(w3["id"], "d3")      # numery nie wracają po usunięciu
        self.assertEqual(self.r.usun(PID, "decyzje", "d2")[0], 404)

    def test_leady(self):
        lead = {"pierwszy_kontakt": "2026-12-10T10:00", "kanal": "meta", "zrodlo": "wiadomosci"}
        _, _, a = self.r.dodaj(PID, "leady", dict(lead, id="#4"))
        self.assertEqual(a["id"], "#4")
        _, _, b = self.r.dodaj(PID, "leady", lead)
        self.assertEqual(b["id"], "#5")
        self.assertEqual(self.r.dodaj(PID, "leady", dict(lead, id="#4"))[0], 409)
        kod, _, c = self.r.zmien(PID, "leady", "#5", {"etap": "wycena", "id": "#9"})
        self.assertEqual((kod, c["id"], c["etap"]), (200, "#5", "wycena"))
        self.assertEqual(self.r.zmien(PID, "leady", "#77", {"etap": "wycena"})[0], 404)


class TestStanKampanii(Baza):
    def test_scenariusz(self):
        d = self.zasiej()
        st = lambda kiedy: rejestr.stan_kampanii(d, kiedy)
        w, f = "Wiadomości - Cisza", "Formularz - Cisza"
        self.assertEqual(st("2026-11-25")[w]["stan"], "wyl")                      # przed startem
        self.assertEqual(st("2026-11-26")[w]["stan"], "wl")
        self.assertEqual(st("2026-12-10T21:29")[w]["stan"], "wl")
        self.assertEqual(st("2026-12-10T21:30")[w]["stan"], "wyl")
        self.assertEqual(st("2026-12-12T10:00")[w]["stan"], "wyl")                # zdarzenie S1 nie zmienia kampanii
        self.assertEqual(st("2026-12-11T10:00")[w]["zmiana"], "2026-12-10T21:30")
        self.assertEqual(st("2026-12-15T16:18")[w]["stan"], "wyl")
        self.assertEqual(st("2026-12-15T16:19")[w]["stan"], "wl")
        self.assertEqual(st("2026-12-15T16:19")[w]["budzet_dzienny"], 12)
        self.assertTrue(st("2026-12-15T16:19")[w]["daje_kontakty"])
        self.assertEqual(st("2026-12-14T16:59")[f]["budzet_dzienny"], 12)
        self.assertEqual(st("2026-12-14T17:00")[f]["budzet_dzienny"], 42)
        self.assertEqual(st("2026-12-15T16:25")[f]["budzet_dzienny"], 42)
        self.assertEqual(st("2026-12-15T16:26")[f]["budzet_dzienny"], 15)
        self.assertEqual(st("2026-12-15T16:26")[f]["stan"], "wl")
        self.assertEqual(st("2026-12-05T09:59")[f]["stan"], "wyl")
        self.assertEqual(set(st("2026-12-15T16:26")[f]),
                         {"stan", "budzet_dzienny", "kanal", "cel", "przekaz", "daje_kontakty", "zmiana"})

    def test_koniec(self):
        d = rejestr.pusty()
        k, _ = rejestr.waliduj("kampanie", {"nazwa": "Bony", "kanal": "meta", "cel": "klikniecia",
                                           "start": "2026-12-01", "koniec": "2026-12-19", "budzet_dzienny": 10})
        d["kampanie"].append(k)
        self.assertEqual(rejestr.stan_kampanii(d, "2026-12-19T23:00")["Bony"]["stan"], "wl")
        self.assertEqual(rejestr.stan_kampanii(d, "2026-12-20")["Bony"]["stan"], "wyl")

    def test_kontakty_i_podsumowanie(self):
        self.zasiej()
        for nr, kiedy, etap in ((1, "2026-12-07T10:00", "zapytanie"), (2, "2026-12-10T21:00", "wycena"),
                                (3, "2026-12-14", "zapytanie")):
            self.r.dodaj(PID, "leady", {"id": "#%d" % nr, "pierwszy_kontakt": kiedy, "kanal": "meta",
                                        "zrodlo": "wiadomosci", "kampania": "Wiadomości - Cisza", "etap": etap})
        self.r.dodaj(PID, "wskazniki", {"od": "2026-12-07", "do": "2026-12-13T23:59", "kanal": "meta",
                                        "poziom": "kampania", "obiekt": "Formularz - Cisza", "wydane": 49.43})
        d = self.r.wczytaj(PID)
        self.assertEqual([l["id"] for l in rejestr.kontakty(d, "2026-12-07", "2026-12-14")], ["#1", "#2"])
        self.assertEqual(len(rejestr.kontakty(d, "2026-12-14", None)), 1)
        p = rejestr.podsumowanie(d, "2026-12-15T17:00")
        self.assertEqual(p["kampanie_wl"], 2)
        self.assertEqual(p["leady_etapy"]["zapytanie"], 2)
        self.assertEqual(p["zdarzenia"], 5)
        self.assertEqual(p["ostatnia_migawka"], "2026-12-13T23:59")
        self.assertEqual(rejestr.podsumowanie(d, "2026-12-12")["kampanie_wl"], 1)
        self.assertNotIn("wiadomosci", json.dumps(p))       # same liczby, bez wpisów


class TestImport(Baza):
    def migawki(self):
        return importy.wczytaj_wskazniki_csv(CSV)

    def znajdz(self, migawki, obiekt, **warunki):
        out = [m for m in migawki if m["obiekt"] == obiekt and all(m[k] == v for k, v in warunki.items())]
        self.assertEqual(len(out), 1, (obiekt, warunki, out))
        return out[0]

    def test_okresy_i_liczby(self):
        m = self.migawki()
        self.assertEqual(len(m), 12)              # ostatni wiersz zastąpił wcześniejszy z tej samej pory
        a = self.znajdz(m, "X1 Testowa reklama", poziom="reklama", od="2026-12-07T00:00")
        self.assertEqual((a["do"], a["kanal"], a["wydane"], a["wyswietlenia"], a["zgloszenia"], a["rozmowy"]),
                         ("2026-12-13T23:59", "meta", 27.63, 2089, 1, None))
        self.assertFalse(a["narastajaco"])
        k = self.znajdz(m, "Formularz - Test", od="2026-12-07T00:00")
        self.assertEqual(k["poziom"], "kampania")
        self.assertIn("X1+X2", k["uwagi"])
        self.assertIsNone(k["zasieg"])
        c = self.znajdz(m, "C2 Inna")
        self.assertEqual((c["od"], c["do"]), ("2026-11-28T00:00", "2026-12-04T23:59"))
        b = self.znajdz(m, "B9 Bon testowy")
        self.assertEqual((b["klikniecia"], b["wyswietlenia_strony"]), (157, 48))
        r1 = self.znajdz(m, "Ruch - test (B9)", do="2026-12-14T16:05")
        self.assertEqual((r1["od"], r1["wydane"]), ("2026-12-14T00:00", 0.93))
        r2 = self.znajdz(m, "Ruch - test (B9)", od="2026-12-14T00:00", do="2026-12-14T20:10")
        self.assertEqual((r2["wyswietlenia_strony"], r2["wydane"]), (7, 9.5))
        self.assertEqual(self.znajdz(m, "Formularz - Test", do="2026-12-14T20:10")["wydane"], 5.32)
        self.assertEqual(self.znajdz(m, "X1 Testowa reklama", od="2026-12-15T00:00")["do"], "2026-12-15T08:00")
        p = self.znajdz(m, "Testowy post (zdjecie 13.12)")
        self.assertEqual((p["poziom"], p["kanal"], p["od"], p["do"], p["narastajaco"]),
                         ("post", "instagram", "2026-12-13T00:00", "2026-12-14T16:00", True))
        self.assertEqual(self.znajdz(m, "Rolka o detailingu (rolka detailing 15.12)")["wyswietlenia"], 1012)
        o = self.znajdz(m, "FB i IG lacznie")
        self.assertEqual((o["poziom"], o["wyswietlenia"]), ("konto", None))
        for x in m:
            self.assertTrue(x["zrodlo"].startswith("wskazniki.csv 2026-12-1"))

    def test_rok_i_bledy(self):
        m = importy.wczytaj_wskazniki_csv(CSV.replace("2026-12-14;poludnie;reklama_7d;C2", "2027-01-02;poludnie;reklama_7d;C2")
                                          .replace("okres 28.11-4.12", "okres 26-31.12"))
        c = self.znajdz(m, "C2 Inna")
        self.assertEqual((c["od"], c["do"]), ("2026-12-26T00:00", "2026-12-31T23:59"))
        naglowek = CSV.splitlines()[0]
        for zly in ("2026-12-14;poludnie;tv_7d;X;1;;;;;;;", "14 grudnia;poludnie;reklama_dzis;X;1;;;;;;;",
                    "2026-12-14;noc;reklama_dzis;X;1;;;;;;;", "2026-12-14;rano;reklama_dzis;X;dużo;;;;;;;",
                    "2026-12-14;rano;reklama_dzis;X 600 123 456;1;;;;;;;"):
            with self.assertRaises(ValueError):
                importy.wczytaj_wskazniki_csv(naglowek + "\n" + zly + "\n")
        with self.assertRaises(ValueError):
            importy.wczytaj_wskazniki_csv("a;b\n1;2\n")

    def test_idempotencja(self):
        kod, blad, l1 = importy.importuj_csv(self.r, PID, CSV)
        self.assertEqual((kod, blad, l1["dodane"]), (200, None, 12))
        kod, blad, l2 = importy.importuj_csv(self.r, PID, CSV)
        self.assertEqual((kod, l2["dodane"], l2["zmienione"]), (200, 0, 12))
        d = self.r.wczytaj(PID)
        self.assertEqual(len(d["wskazniki"]), 12)
        self.assertEqual(sorted(w["id"] for w in d["wskazniki"]), sorted("w%d" % i for i in range(1, 13)))
        # ten sam dzień i pora, inna godzina „do”: zastępuje, nie dubluje
        kod, _, l3 = importy.importuj_csv(self.r, PID, CSV.replace("do 16:05", "do 16:20"))
        self.assertEqual((kod, l3["dodane"]), (200, 0))
        d = self.r.wczytaj(PID)
        self.assertEqual(len(d["wskazniki"]), 12)
        self.assertTrue(any(w["do"] == "2026-12-14T16:20" for w in d["wskazniki"]))
        self.assertEqual(importy.importuj_csv(self.r, PID, "a;b\n")[0], 400)

    def test_tresci_z_wskaznikow(self):
        t = importy.tresci_z_wskaznikow(self.migawki())
        self.assertEqual([(x["kiedy"], x["kanal"], x["rodzaj"], x["tytul"]) for x in t],
                         [("2026-12-03", "facebook", "rolka", "Testowa rolka"),
                          ("2026-12-13", "instagram", "post", "Testowy post"),
                          ("2026-12-15", "instagram", "rolka", "Rolka o detailingu")])
        kod, blad, _ = self.r.zasil(PID, {"tresci": t})
        self.assertEqual((kod, blad), (200, None))
        self.assertEqual(self.r.zasil(PID, {"tresci": t})[2]["dodane"], 0)


def _pracuj(katalog, n, tag):
    rej = rejestr.Rejestr(katalog)
    for i in range(n):
        kod = rej.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "%s %d" % (tag, i)})[0]
        assert kod == 200, kod


class TestRunda2(Baza):
    """Poprawki rundy 2 (UMOWA.md, sekcja Runda 2) i błędy z sond."""

    def test_uszkodzony_plik_nie_jest_nadpisywany(self):
        for i in range(3):
            self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-1%d" % i, "co": "decyzja %d" % i})
        p = self.r.sciezka(PID)
        with open(p, encoding="utf-8") as f:
            tekst = f.read()
        uciety = tekst[:-5]
        with open(p, "w", encoding="utf-8") as f:
            f.write(uciety)
        d = self.r.wczytaj(PID)                          # odczyt: szkielet z błędem
        self.assertEqual(d["decyzje"], [])
        self.assertIn("uszkodzony", d["_blad"])
        kod, blad, _ = self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "nowa"})
        self.assertEqual(kod, 500)
        self.assertIn("uszkodzony", blad)
        self.assertEqual(self.r.zmien(PID, "decyzje", "d1", {"co": "x"})[0], 500)
        self.assertEqual(self.r.usun(PID, "decyzje", "d1")[0], 500)
        self.assertEqual(self.r.zasil(PID, {"decyzje": [{"kiedy": "2026-12-15", "co": "y"}]})[0], 500)
        self.assertEqual(importy.importuj_csv(self.r, PID, CSV)[0], 500)
        with self.assertRaises(rejestr.Uszkodzony):
            self.r.zapisz(PID, rejestr.pusty())
        with self.assertRaises(rejestr.Uszkodzony):
            self.r.zapisz(PID, d)                        # szkielet z „_blad” nie wraca na dysk
        with open(p, encoding="utf-8") as f:
            self.assertEqual(f.read(), uciety)           # plik bez zmian
        with open(p + ".bad", encoding="utf-8") as f:
            self.assertEqual(f.read(), uciety)
        self.assertEqual(stat.S_IMODE(os.stat(p + ".bad").st_mode), 0o600)
        with open(p, "w", encoding="utf-8") as f:
            f.write("[]")                                # inne uszkodzenie: kopia .bad zostaje pierwsza
        self.assertEqual(self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "z"})[0], 500)
        with open(p + ".bad", encoding="utf-8") as f:
            self.assertEqual(f.read(), uciety)
        os.remove(p)                                     # po usunięciu pliku zapis znów działa
        self.assertEqual(self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "z"})[0], 200)

    def test_zapis_tmp_i_blokada(self):
        self.zasiej()
        katalog = os.path.dirname(self.r.sciezka(PID))
        self.assertEqual(sorted(os.listdir(katalog)), ["rejestr.json", "rejestr.lock"])
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(katalog, "rejestr.lock")).st_mode), 0o600)

    @unittest.skipIf(rejestr.fcntl is None, "brak fcntl")
    def test_wyscig_dwoch_procesow(self):
        ps = [multiprocessing.Process(target=_pracuj, args=(self.katalog, 60, t)) for t in ("serwer", "cli")]
        for p in ps:
            p.start()
        for p in ps:
            p.join(60)
        self.assertEqual([p.exitcode for p in ps], [0, 0])
        d = self.r.wczytaj(PID)
        ids = [w["id"] for w in d["decyzje"]]
        self.assertEqual((len(ids), len(set(ids))), (120, 120))
        self.assertNotIn("_blad", d)

    def test_wydajnosc_stanu_kampanii(self):
        d = rejestr.pusty()
        start = datetime.datetime(2025, 1, 1)
        d["kampanie"] = [{"nazwa": "Kampania %d" % i, "kanal": "meta", "cel": "rozmowy", "start": "2025-01-01",
                          "budzet_dzienny": 20, "stan": "wl", "reklamy": []} for i in range(20)]
        d["zdarzenia"] = [{"kiedy": (start + datetime.timedelta(minutes=37 * i)).strftime("%Y-%m-%dT%H:%M"),
                           "obiekt": "Kampania %d" % (i % 20), "pole": "stan" if i % 2 else "budzet_dzienny",
                           "na": ("wl" if i % 4 == 1 else "wyl") if i % 2 else 10 + i % 3} for i in range(20000)]
        a = time.time()
        st = rejestr.stan_kampanii(d, start + datetime.timedelta(days=600))
        self.assertLess(time.time() - a, 0.5)
        self.assertEqual(len(st), 20)
        # ostatnie zdarzenia: i=19999 (stan, 19999 % 4 = 3: wyl) dla Kampania 19, i=19998 budżet 10 + 0 dla Kampania 18
        self.assertEqual(st["Kampania 19"]["stan"], "wyl")
        self.assertEqual(st["Kampania 18"]["budzet_dzienny"], 10)

    def test_liczby_skonczone(self):
        baza = {"od": "2026-12-01", "do": "2026-12-02", "kanal": "meta", "poziom": "kampania", "obiekt": "X"}
        for v in (float("nan"), float("inf"), float("-inf"), "9" * 400, 10 ** 400, "NaN", "Infinity"):
            for pole in ("wydane", "klikniecia", "opinie"):
                w, blad = rejestr.waliduj("wskazniki", dict(baza, **{pole: v}))
                self.assertIsNone(w, (pole, v))
                self.assertIn("liczba", blad)
            self.assertIsNone(wspolne.liczba(v))
        _, blad = rejestr.waliduj("zdarzenia", {"kiedy": "2026-12-01", "obiekt": "A", "pole": "inne",
                                               "na": float("nan")})
        self.assertIn("liczba", blad)
        csv = "data;pora;kanal;nazwa;wydane_zl\n2026-12-15;rano;kampania_dzis;X;%s\n" % ("9" * 400)
        kod, blad, _ = importy.importuj_csv(self.r, PID, csv)
        self.assertEqual(kod, 400)
        self.assertLess(len(blad), 120)
        # stary plik z NaN (zapis sprzed poprawki) czyta się jako brak liczby i da się dalej zapisywać
        self.r.dodaj(PID, "wskazniki", dict(baza, wydane=5))
        p = self.r.sciezka(PID)
        with open(p, encoding="utf-8") as f:
            t = f.read().replace('"wydane": 5', '"wydane": NaN')
        with open(p, "w", encoding="utf-8") as f:
            f.write(t)
        self.assertIsNone(self.r.wczytaj(PID)["wskazniki"][0]["wydane"])
        self.assertEqual(self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "x"})[0], 200)

    def test_telefony(self):
        for t in ("tel. 600.123.456", "600/123/456", "(600) 123 456", "600 12 34 56", "+48 600-123-456",
                  "+48600123456", "0048 600 123 456", "tel 600 123 456, 1 590 zł"):
            self.assertTrue(wspolne.ma_telefon(t), t)
            _, blad = rejestr.waliduj("decyzje", {"kiedy": "2026-12-15", "co": "x", "uwagi": t})
            self.assertIn("telefon", blad)
        for t in ("od 2026-12-16 budżet 1 590 zł", "1 234 567 zł", "1.590,00 zł i 2 790 zł", "10.12 21:30",
                  "okres 28.11-4.12", "26.11-10.12 21:30", "kontakt 2.01.2027", "13-15.12: 54 zł, 26 kliknięć",
                  "12:00-14:00 15:30", "5 690 z 5 890 wyświetleń", "wiersze 59-60", "2026-12-15T16:19"):
            self.assertFalse(wspolne.ma_telefon(t), t)
        for v in (600123456, 48600123456, 600123456.0):
            _, blad = rejestr.waliduj("zdarzenia", {"kiedy": "2026-12-15", "obiekt": "X", "pole": "inne", "na": v})
            self.assertIn("telefon", blad, v)
            _, blad = rejestr.waliduj("zdarzenia", {"kiedy": "2026-12-15", "obiekt": "X", "pole": "inne", "z": v,
                                                   "na": 1})
            self.assertIn("telefon", blad, v)
        w, blad = rejestr.waliduj("zdarzenia", {"kiedy": "2026-12-15", "obiekt": "X", "pole": "inne", "na": 1590})
        self.assertIsNone(blad)

    def test_unikalna_nazwa_kampanii(self):
        self.zasiej()
        google = {"nazwa": "Wiadomosci - cisza", "kanal": "google", "cel": "klikniecia", "start": "2026-12-01"}
        kod, blad, _ = self.r.dodaj(PID, "kampanie", google)
        self.assertEqual(kod, 400)
        self.assertIn("unikalna", blad)
        kod, _, g = self.r.dodaj(PID, "kampanie", dict(google, nazwa="Google - Cisza"))
        self.assertEqual(kod, 200)
        self.assertEqual(self.r.zmien(PID, "kampanie", g["id"], {"nazwa": "Formularz \u2013 Cisza"})[0], 400)
        self.assertEqual(self.r.zmien(PID, "kampanie", g["id"], {"budzet_dzienny": 5})[0], 200)
        self.assertEqual(self.r.zmien(PID, "kampanie", "k1", {"stan": "wyl"})[0], 200)   # ta sama nazwa, ten sam wpis
        kod, blad, _ = self.r.zasil(PID, {"kampanie": [google]})                          # ta sama nazwa, inny kanał
        self.assertEqual(kod, 400)
        kod, blad, _ = self.r.zasil("inny", {"kampanie": [KAMPANIE[0], dict(KAMPANIE[0], kanal="google")]})
        self.assertEqual(kod, 400)
        self.assertIn("unikalna", blad)
        self.assertEqual(self.r.zasil(PID, {"kampanie": KAMPANIE})[2]["zmienione"], 2)      # ponowny import: bez zmian
        self.assertEqual(len(self.r.wczytaj(PID)["kampanie"]), 3)
        self.assertEqual(rejestr.powtorzone_nazwy(KAMPANIE + [dict(KAMPANIE[1], kanal="google")]),
                         ["Formularz - Cisza"])

    def test_okres_z_polpauza_i_nieczytelny(self):
        nag = "data;pora;kanal;nazwa;wydane_zl;uwagi\n"
        for uw in ("okres 7\u201313.12", "okres 7\u201413.12", "okres 7 \u2013 13.12", "okres 7 - 13.12"):
            m = importy.wczytaj_wskazniki_csv(nag + "2026-12-15;;kampania_7d;X;10;%s\n" % uw)[0]
            self.assertEqual((m["od"], m["do"]), ("2026-12-07T00:00", "2026-12-13T23:59"), uw)
        for uw in ("okres tydzien", "okres 7-13", "okres 31-31.02"):
            with self.assertRaises(ValueError) as e:
                importy.wczytaj_wskazniki_csv(nag + "2026-12-15;;kampania_7d;X;10;%s\n" % uw)
            self.assertIn("Wiersz 2", str(e.exception))
        m = importy.wczytaj_wskazniki_csv(nag + "2026-12-15;;kampania_7d;X;10;\n")[0]   # bez „okres”: 7 dni przed
        self.assertEqual((m["od"], m["do"]), ("2026-12-08T00:00", "2026-12-14T23:59"))

    def test_tysiace_z_kropka(self):
        self.assertEqual(wspolne.liczba("1.590"), 1590)
        self.assertEqual(wspolne.liczba("1.590 zł"), 1590)
        self.assertEqual(wspolne.liczba("12.500.000"), 12500000)
        self.assertEqual(wspolne.liczba("1.590,50"), 1590.5)
        self.assertEqual(wspolne.liczba("27.63"), 27.63)
        self.assertEqual(wspolne.liczba("1.5"), 1.5)
        w, _ = rejestr.waliduj("leady", {"pierwszy_kontakt": "2026-12-10", "wartosc": "1.590 zł"})
        self.assertEqual(w["wartosc"], 1590)

    def test_teraz_czas_polski(self):
        t = wspolne.teraz()
        self.assertIsNone(t.tzinfo)
        self.assertEqual((t.second, t.microsecond), (0, 0))
        try:
            from zoneinfo import ZoneInfo
            pl = datetime.datetime.now(ZoneInfo("Europe/Warsaw")).replace(tzinfo=None)
        except Exception:  # noqa: BLE001
            self.skipTest("brak bazy stref")
        self.assertLess(abs((pl - t).total_seconds()), 120)

    def test_nowe_pola_leada(self):
        w, blad = rejestr.waliduj("leady", {"id": "#3", "pierwszy_kontakt": "2026-12-07T22:33",
                                           "ostatnia_wiadomosc": "2026-12-07", "kolej": "klient", "szkic": "tak"})
        self.assertIsNone(blad)
        self.assertEqual((w["ostatnia_wiadomosc"], w["kolej"], w["szkic"]), ("2026-12-07", "klient", True))
        w, _ = rejestr.waliduj("leady", {"pierwszy_kontakt": "2026-12-07", "kolej": "Właściciel", "szkic": False})
        self.assertEqual((w["kolej"], w["szkic"], w["ostatnia_wiadomosc"]), ("wlasciciel", False, None))
        w, _ = rejestr.waliduj("leady", {"pierwszy_kontakt": "2026-12-07", "kolej": "", "szkic": None})
        self.assertEqual((w["kolej"], w["szkic"]), (None, None))
        for zle in ({"kolej": "studio"}, {"szkic": "może"}, {"ostatnia_wiadomosc": "9.12"},
                    {"ostatnia_wiadomosc": "2026-12-06"}, {"ostatnia_wiadomosc": "2026-12-07T08:00"}):
            w, blad = rejestr.waliduj("leady", dict({"pierwszy_kontakt": "2026-12-07T09:00"}, **zle))
            self.assertIsNone(w, zle)
            self.assertTrue(blad)

    def test_runda3_nastepny_kontakt_i_na_prosbe(self):
        w, blad = rejestr.waliduj("leady", {"id": "#3", "pierwszy_kontakt": "2026-12-05", "nastepny_kontakt": "2027-01-02"})
        self.assertIsNone(blad)
        self.assertEqual(w["nastepny_kontakt"], "2027-01-02")
        w, _ = rejestr.waliduj("leady", {"pierwszy_kontakt": "2026-12-05"})
        self.assertIsNone(w["nastepny_kontakt"])
        for zle in ("2.01", "2026-12-04"):
            w, blad = rejestr.waliduj("leady", {"pierwszy_kontakt": "2026-12-05", "nastepny_kontakt": zle})
            self.assertIsNone(w, zle)
            self.assertTrue(blad)
        baza = {"kiedy": "2026-12-15T16:19", "obiekt": "A", "pole": "stan", "z": "wyl", "na": "wl"}
        w, blad = rejestr.waliduj("zdarzenia", dict(baza, kto="agent", na_prosbe="tak"))
        self.assertIsNone(blad)
        self.assertIs(w["na_prosbe"], True)
        w, _ = rejestr.waliduj("zdarzenia", dict(baza, kto="agent"))
        self.assertIsNone(w["na_prosbe"])
        for zle in (dict(baza, kto="agent", na_prosbe="może"), dict(baza, kto="właściciel", na_prosbe=True)):
            w, blad = rejestr.waliduj("zdarzenia", zle)
            self.assertIsNone(w, zle)
            self.assertTrue(blad)

    def test_nowe_pola_migawki(self):
        baza = {"od": "2026-12-15", "do": "2026-12-15", "kanal": "wizytowka", "poziom": "konto",
                "obiekt": "Wizytówka Google"}
        w, blad = rejestr.waliduj("wskazniki", dict(baza, opinie="0"))
        self.assertIsNone(blad)
        self.assertEqual((w["opinie"], w["kod"]), (0, None))
        w, _ = rejestr.waliduj("wskazniki", dict(baza, poziom="reklama", kanal="meta", obiekt="F1 Drzwi", kod="F1"))
        self.assertEqual(w["kod"], "F1")
        for zle in ({"opinie": -1}, {"opinie": "dużo"}, {"kod": "x" * 41}, {"kod": "600 123 456"}):
            w, blad = rejestr.waliduj("wskazniki", dict(baza, **zle))
            self.assertIsNone(w, zle)
        self.assertNotIn("opinie", rejestr.podsumowanie({"wskazniki": [dict(baza, opinie=3)]}))

    def test_kod_z_nazwy_w_imporcie(self):
        m = importy.wczytaj_wskazniki_csv(CSV)
        kody = {(x["obiekt"], x["poziom"], x["od"]): x["kod"] for x in m}
        self.assertEqual(kody[("X1 Testowa reklama", "reklama", "2026-12-07T00:00")], "X1")
        self.assertEqual(kody[("B9 Bon testowy", "reklama", "2026-12-07T00:00")], "B9")
        self.assertEqual(kody[("C2 Inna", "reklama", "2026-11-28T00:00")], "C2")
        self.assertEqual(kody[("Formularz - Test", "kampania", "2026-12-07T00:00")], None)      # (X1+X2)
        self.assertEqual(kody[("Ruch - test (B9)", "reklama", "2026-12-14T00:00")], "B9")
        self.assertEqual(kody[("Testowy post (zdjecie 13.12)", "post", "2026-12-13T00:00")], None)
        nag = "data;pora;kanal;nazwa;wydane_zl;uwagi\n"
        for nazwa, kod in (("F1 Drzwi od 1590", "F1"), ("S4 Lepsze audio", "S4"), ("B1 Bon film", "B1"),
                           ("Formularz - Cisza (F1+F4)", None), ("Drzwi F1", None)):
            x = importy.wczytaj_wskazniki_csv(nag + "2026-12-15;;reklama_7d;%s;1;okres 7-13.12\n" % nazwa)[0]
            self.assertEqual(x["kod"], kod, nazwa)


class TestZasil(Baza):
    def test_z_pliku(self):
        plik = os.path.join(self.tmp, "start.json")
        with open(plik, "w", encoding="utf-8") as f:
            json.dump({"wersja": 1, "kampanie": KAMPANIE, "zdarzenia": ZDARZENIA, "nieznane": [1]}, f,
                      ensure_ascii=False)
        kod, blad, l = importy.zasil_z_pliku(self.r, PID, plik)
        self.assertEqual((kod, blad, l["dodane"]), (200, None, 7))
        kod, _, l = importy.zasil_z_pliku(self.r, PID, plik)
        self.assertEqual((kod, l["dodane"], l["zmienione"]), (200, 0, 7))
        d = self.r.wczytaj(PID)
        self.assertEqual([k["id"] for k in d["kampanie"]], ["k1", "k2"])
        self.assertEqual(importy.zasil_z_pliku(self.r, PID, os.path.join(self.tmp, "brak.json"))[0], 400)

    def test_blad_nic_nie_zapisuje_i_zastap(self):
        self.zasiej()
        zle = {"decyzje": [{"kiedy": "2026-12-15", "co": "ok"}, {"kiedy": "2026-12-15", "co": "x", "telefon": "1"}]}
        kod, blad, _ = self.r.zasil(PID, zle)
        self.assertEqual(kod, 400)
        self.assertIn("decyzje, wpis 2", blad)
        self.assertEqual(self.r.wczytaj(PID)["decyzje"], [])
        kod, _, _ = self.r.zasil(PID, {"zdarzenia": ZDARZENIA[:1]}, zastap=True)
        d = self.r.wczytaj(PID)
        self.assertEqual((len(d["zdarzenia"]), len(d["kampanie"])), (1, 2))
        self.assertNotIn(d["zdarzenia"][0]["id"], ("z1",))       # numery nie wracają


if __name__ == "__main__":
    unittest.main()
