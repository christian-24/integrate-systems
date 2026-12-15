import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from marketing import kurs


CEL = {"nazwa": "Kontakty", "kpi": "kontakty", "cel": 10, "kierunek": "min"}
KAMIEN = {"nazwa": "Start", "kryterium": "Publikacja"}


class TestKurs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.katalog = self.folder / "marketing"

    def test_brak_plikow(self):
        wynik = kurs.wczytaj(self.folder)
        self.assertEqual(wynik["wersja"], {"profil": "", "kurs": ""})
        self.assertEqual(wynik["profil"], {
            "firma": "", "branza": "", "miasto": "", "opis": "", "cennik": [],
            "kanaly": [], "limit_budzetu_mies": None, "zasady_wlasciciela": [],
            "wiedza": [], "rejestr_zrodla": {}})
        self.assertEqual(wynik["kurs"], {
            "okres": {"od": None, "do": None},
            "budzet": {"dzienny_limit": None, "miesieczny_limit": None},
            "progi": {}, "cele": [], "kamienie": [], "plan": [], "martwe_okresy": [],
            "etap_spotkania": "oględziny"})
        self.assertNotIn("bledy", wynik)
        self.assertFalse(self.katalog.exists())

    def test_zapis(self):
        for co, dane in (("profil", {"firma": "Łódź"}), ("kurs", {"cele": [CEL]})):
            plik = self.katalog / (co + ".json")
            wersja = None
            for i in range(2):
                dane["opis"] = f"Próba {i}"
                kod, blad, wersja = kurs.zapisz(self.folder, co, dane, wersja)
                self.assertEqual((kod, blad), (200, None))
                tekst = plik.read_bytes()
                self.assertEqual(wersja, hashlib.sha1(tekst).hexdigest()[:12])
                self.assertEqual(tekst.decode(), json.dumps(json.loads(tekst), ensure_ascii=False, indent=2) + "\n")
                wynik = kurs.wczytaj(self.folder)
                self.assertEqual(wynik["wersja"][co], wersja)
                self.assertEqual(wynik[co]["opis"], dane["opis"])
                if i == 0:
                    plik.chmod(0o640)
                else:
                    self.assertEqual(plik.stat().st_mode & 0o777, 0o640)
        self.assertEqual(wynik["profil"]["firma"], "Łódź")
        self.assertEqual(wynik["kurs"]["cele"][0]["id"], "c1")
        self.assertFalse(list(self.katalog.glob(".tmp-*")))

    def test_konflikt(self):
        kurs.zapisz(self.folder, "profil", {}, None)
        plik = self.katalog / "profil.json"
        przed = plik.read_bytes()
        for wersja in ("inna", None):
            kod, _, nowa = kurs.zapisz(self.folder, "profil", [], wersja)
            self.assertEqual((kod, nowa), (409, None))
            self.assertEqual(plik.read_bytes(), przed)

    def test_awaria_podmiany(self):
        _, _, wersja = kurs.zapisz(self.folder, "kurs", {}, "")
        with patch.object(os, "replace", side_effect=OSError), self.assertRaises(OSError):
            kurs.zapisz(self.folder, "kurs", {"cele": [CEL]}, wersja)
        self.assertEqual(kurs.wczytaj(self.folder)["wersja"]["kurs"], wersja)
        self.assertFalse(list(self.katalog.glob(".tmp-*")))

    def test_bledy(self):
        przypadki = [
            ("kurs", {"cele": [dict(CEL, cel="abc")]}, "cele[0].cel"),
            ("kurs", {"cele": [CEL, dict(CEL, kierunek="wiecej")]}, "cele[1].kierunek"),
            ("kurs", {"budzet": {"dzienny_limit": -1}}, "budzet.dzienny_limit"),
            ("kurs", {"kamienie": [dict(KAMIEN, stan="inne")]}, "kamienie[0].stan"),
            ("kurs", {"okres": {"od": "2026-13-01"}}, "okres.od"),
            ("kurs", {"okres": {"od": "2026-02-02", "do": "2026-02-01"}}, "okres.od"),
            ("kurs", {"plan": [{"co": "Start", "termin": "2026-02-30"}]}, "plan[0].termin"),
            ("kurs", {"plan": [{"co": "Start", "nr": 1.5}]}, "plan[0].nr"),
            ("kurs", {"progi": {"abc": 1}}, "progi: nieznany próg abc"),
            ("kurs", {"cele": [dict(CEL, id="a")] * 2}, "cele[1].id"),
            ("kurs", {"cele": [dict(CEL, id=" ")]}, "cele[0].id"),
            ("profil", {"opis": "x" * 501}, "opis"),
            ("profil", {"limit_budzetu_mies": True}, "limit_budzetu_mies"),
            ("profil", {"wiedza": ["../plik"]}, "wiedza[0]"),
            ("profil", [], "profil"), ("kurs", [], "kurs"), ("inne", {}, "Nieznany plik"),
        ]
        for co, dane, pole in przypadki:
            with self.subTest(dane=dane):
                kod, blad, wersja = kurs.zapisz(self.folder, co, dane, None)
                self.assertEqual((kod, wersja), (400, None))
                self.assertIn(pole, blad)
        self.assertFalse(self.katalog.exists())

    def test_teksty_i_liczby(self):
        for co, waliduj in (("profil", kurs.waliduj_profil), ("kurs", kurs.waliduj_kurs)):
            dane = {"inne": [{"tekst": "a–b—c"}]}
            wynik, blad = waliduj(dane)
            self.assertIsNone(blad)
            self.assertEqual(wynik["inne"][0]["tekst"], "a-b-c")
            self.assertEqual(kurs.zapisz(self.folder, co, dane, "")[0], 200)
            self.assertIn("a-b-c", (self.katalog / (co + ".json")).read_text(encoding="utf-8"))
        profil, blad = kurs.waliduj_profil({"cennik": [{"usluga": "A", "cena_od": "12,5"}]})
        self.assertIsNone(blad)
        self.assertEqual(profil["cennik"][0]["cena_od"], 12.5)

    def test_id_i_domyslne_pola(self):
        dane, blad = kurs.waliduj_kurs({
            "cele": [CEL, dict(CEL, id="c1"), CEL], "kamienie": [KAMIEN],
            "plan": [{"co": "Start", "koszt": "12.5"}]})
        self.assertIsNone(blad)
        self.assertEqual([x["id"] for x in dane["cele"]], ["c2", "c1", "c3"])
        self.assertEqual(dane["kamienie"][0], dict(KAMIEN, id="k1", termin=None, stan="otwarty"))
        self.assertEqual(dane["plan"][0], {"co": "Start", "koszt": 12.5, "nr": 1,
                         "kto": "", "efekt": "", "miernik": "", "stan": "", "termin": None})
        self.assertEqual(dane["progi"], {})

    def test_limit(self):
        profil = {"limit_budzetu_mies": 100}
        budzet = {"miesieczny_limit": 600}
        dane = {"budzet": budzet}
        self.assertIsNone(kurs.limit_dzienny(None, None))
        self.assertEqual(kurs.limit_dzienny(profil, {"budzet": None}), 3.33)
        self.assertEqual(kurs.limit_dzienny(profil, dane), 20)
        for x in (0, 7):
            budzet["dzienny_limit"] = x
            self.assertEqual(kurs.limit_dzienny(profil, dane), x)

    def test_progi(self):
        dane = {"progi": {"koszt_klienta": 1, "koszt_kontaktu": True, "koszt_rozmowy": "abc"}}
        self.assertEqual(kurs.progi(dane), dict(kurs.DOMYSLNE_PROGI, koszt_klienta=1))
        self.assertEqual(kurs.DOMYSLNE_PROGI["koszt_klienta"], 250)

    def test_postep(self):
        for kierunek, wartosci in (("min", (10, 5, 4.99)), ("max", (10, 15, 15.01))):
            cel = dict(CEL, id="a", kierunek=kierunek, jednostka="szt.")
            for x, kolor in zip(wartosci, ("zielone", "zolte", "czerwone")):
                wynik = kurs.postep_celow({"cele": [cel]}, {"kontakty": x})
                self.assertEqual(wynik, [dict(cel, wartosc=x, oczekiwane=10, swiatlo=kolor)])
        for fakty in ({}, {"kontakty": None}, {"kontakty": "10"}, {"kontakty": False}):
            wpis = kurs.postep_celow({"cele": [CEL]}, fakty)[0]
            self.assertEqual((wpis["wartosc"], wpis["swiatlo"]), (None, "brak_danych"))

    def test_postep_w_okresie(self):
        dane = {"okres": {"od": "2026-12-16", "do": "2027-01-14"},
                "cele": [dict(CEL, id="a", cel=30, jednostka="szt."), dict(CEL, id="b", cel=100, jednostka="%"),
                         dict(CEL, id="c", kierunek="max", cel=15, jednostka="min")]}
        przed = kurs.postep_celow(dane, {"kontakty": 5}, "2026-12-15T20:15")
        self.assertEqual({(x["swiatlo"], x["uwagi"]) for x in przed}, {("brak_danych", "Okres zaczyna się 16.12.2026.")})
        # 10 z 30 dni: oczekiwane 10 z 30 sztuk; procent i max bez skalowania
        a, b, c = kurs.postep_celow(dane, {"kontakty": 6}, "2026-12-26")
        self.assertEqual((a["oczekiwane"], a["swiatlo"]), (10, "zolte"))
        self.assertEqual((b["oczekiwane"], b["swiatlo"]), (100, "czerwone"))
        self.assertEqual((c["oczekiwane"], c["swiatlo"]), (15, "zielone"))
        self.assertEqual(kurs.postep_celow(dane, {"kontakty": 10, "teraz": "2026-12-26T00:00"})[0]["swiatlo"],
                         "zielone")
        self.assertEqual(kurs.postep_celow(dane, {"kontakty": 30}, "2027-02-01")[0]["oczekiwane"], 30)

    def test_martwe_okresy_i_etap_spotkania(self):
        dane, blad = kurs.waliduj_kurs({"martwe_okresy": [{"od": "2026-12-24", "do": "2026-12-27", "nazwa": "święta"}],
                                        "etap_spotkania": " pomiar "})
        self.assertIsNone(blad)
        self.assertEqual(dane["etap_spotkania"], "pomiar")
        self.assertEqual(kurs.waliduj_kurs({})[0]["etap_spotkania"], "oględziny")
        for zle, pole in (({"martwe_okresy": [{"od": "2026-12-27", "do": "2026-12-24"}]}, "martwe_okresy[0].od"),
                          ({"martwe_okresy": [{"od": "2026-12-24"}]}, "martwe_okresy[0].do"),
                          ({"martwe_okresy": [{"od": "2026-12-24", "do": "2026-12-27", "nazwa": " "}]},
                           "martwe_okresy[0].nazwa"),
                          ({"martwe_okresy": {}}, "martwe_okresy"), ({"etap_spotkania": ""}, "etap_spotkania"),
                          ({"etap_spotkania": 5}, "etap_spotkania")):
            with self.subTest(zle=zle):
                self.assertIn(pole, kurs.waliduj_kurs(zle)[1] or "")

    def test_kurs_shield_silent(self):
        sciezka = Path(__file__).resolve().parents[2] / "szkice" / "shield-silent" / "marketing" / "kurs.json"
        dane, blad = kurs.waliduj_kurs(json.loads(sciezka.read_text(encoding="utf-8")))
        self.assertIsNone(blad)
        self.assertEqual(dane["martwe_okresy"], [{"od": "2026-12-24", "do": "2026-12-27", "nazwa": "święta"}])

    def test_zly_json(self):
        self.katalog.mkdir()
        for tekst in ("{", "[]"):
            (self.katalog / "kurs.json").write_text(tekst, encoding="utf-8")
            wynik = kurs.wczytaj(self.folder)
            self.assertTrue(wynik["bledy"][0].startswith("kurs.json: zły JSON ("))
            self.assertEqual(wynik["kurs"]["progi"], {})
            self.assertEqual(kurs.progi(wynik["kurs"]), kurs.DOMYSLNE_PROGI)
            self.assertEqual(wynik["wersja"]["kurs"], hashlib.sha1(tekst.encode()).hexdigest()[:12])

    def test_poprawki_odpornosc(self):
        # Klucze z długim myślnikiem, kamień bez kryterium, cele i budżet w złej postaci, plik nie w UTF-8.
        profil, blad = kurs.waliduj_profil({"rejestr_zrodla": {"Meta \u2013 historia": "plik"}})
        self.assertIsNone(blad)
        self.assertEqual(profil["rejestr_zrodla"], {"Meta - historia": "plik"})
        dane, blad = kurs.waliduj_kurs({"kamienie": [{"nazwa": "Start"}]})
        self.assertIsNone(blad)
        self.assertEqual(dane["kamienie"][0]["kryterium"], "")
        self.assertEqual(kurs.postep_celow({"cele": ["x", CEL]}, {"kontakty": 10})[0]["swiatlo"], "zielone")
        self.assertEqual(kurs.postep_celow({"cele": None}, None), [])
        self.assertIsNone(kurs.limit_dzienny([], {"budzet": [1]}))
        self.katalog.mkdir()
        surowe = b'{"firma": "\xff"}'
        (self.katalog / "profil.json").write_bytes(surowe)
        wynik = kurs.wczytaj(self.folder)
        self.assertIn("profil.json: zły JSON (kodowanie inne niż UTF-8)", wynik["bledy"])
        self.assertEqual(wynik["wersja"]["profil"], hashlib.sha1(surowe).hexdigest()[:12])
