"""Test akceptacyjny silnika „Marketing” na danych Shield & Silent 26.11-15.12.2026.

Silnik ma SAM wskazać to, co ustaliła ręczna analiza 15.12 (Meta-jak-to-dziala.md, raport wieczorny 15.12):
wyłączone reklamy na wiadomości jako przyczynę braku kontaktów, drogi formularz, sumę budżetów ponad limit,
słabe dojście z B1 na stronę, brak terminu w odpowiedziach i 0 nowych kontaktów od 10.12.
Dane: dashboard/testy/dane/marketing-shield-2026-12.json (bez danych osób), profil i kurs z
szkice/shield-silent/marketing/. Źródło każdej liczby: dashboard/marketing/dane_zrodla.md.
"""
import datetime
import hashlib
import json
import os
import re
import sys
import tempfile
import unittest

TESTY = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.dirname(TESTY)
REPO = os.path.dirname(PANEL)
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from marketing import kontrola, rejestr, wspolne  # noqa: E402
from test_marketing_dokumenty import zakazane_w  # noqa: E402

DANE = os.path.join(TESTY, "dane", "marketing-shield-2026-12.json")
FOLDER = os.path.join(REPO, "szkice", "shield-silent", "marketing")
START = os.path.join(FOLDER, "rejestr-start.json")
ZRODLA = os.path.join(PANEL, "marketing", "dane_zrodla.md")

TERAZ = datetime.datetime(2026, 12, 15, 20, 15)
PRZED_WLACZENIEM = datetime.datetime(2026, 12, 15, 12, 0)

# Modele aut i firma klienta z leady.md jako skróty sha256 znormalizowanych nazw (małe litery, słowa przez spację);
# jawnych nazw nie trzymamy w gicie. Osoby sprawdza zakazane_w z test_marketing_dokumenty.
ZAKAZANE_MODELE = {
    "268373d8ec44ecef72a299ca1b88e6fafd88600b483581b1f4c7d6c5ba7f52fd",
    "f081f7b8d4310e67a7572f60b6070a3034d5f1ae1465b3fe4f8dafca9213a0e3",
    "613bcee5ec761d59757a01e63d8bc1be5293e6f05225dcddbaf825f86173318d",
    "573abb3ca06e6abb11e0db4e8f70ec85f9901b632282de35479388017f6b41de",
    "e0d7680971095e5adc1f7617b583df4d5b36e61e6f8f84b478c6966ddf14eb54",
    "6c3c91153a312ee1d25e668241c259c67041919526e824ae3dd0d131d914bf09",
    "337b8d2c1e132acd75171f1acf0e73b20bc9541720d5003813f59ef0ad51f86f",
    "6f87dd2014d7930674b15718cd5255108fc92c8230b12765a4c173a6b5e735f4",
    "9c0c2a78300d97b718aaba071b3fa96edf98e0101fb77514094964d7e8c69fd3",
    "2b1bd14605410cf418b97dcd2d5adbb6fbc333820cdda38c6364718ab54868ef",
    "29f2394eb92d0ded9247b8d7188ebddae3e13c71ebcf939302619b29604486b0",
    "797491951ee0448fed99aca42bfff9e5901b39b4172009cd6f3b15501cc40d4a",
    "11c8986dc2ff05235c73e33459f87aca83ae899442c58d68081ffa8742edbade",
    "2f5da6e9921baa794759ee9f4b362555bcb3c1646eb51f671253b5d7d710b75e",
    "3f86f984cbaa1c5559fbb4df5ec19c62e5164603c06bb7dc8517cec40a6381b3",
}


def modele_w(tekst):
    """Skróty zakazanych modeli i firm znalezione w tekście (pojedyncze słowa i pary słów)."""
    slowa = re.findall(r"[^\W_]+", tekst.lower())
    kandydaci = set(slowa) | {a + " " + b for a, b in zip(slowa, slowa[1:])}
    return sorted(h for h in (hashlib.sha256(k.encode()).hexdigest() for k in kandydaci) if h in ZAKAZANE_MODELE)


def czytaj(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return f.read()


def wczytaj_json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def teksty(obj):
    """Wszystkie teksty (wartości i klucze) z dowolnie zagnieżdżonej struktury."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from teksty(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from teksty(v)


def tekst_wyniku(w):
    return " ".join([w.get("wniosek") or ""] + list(w.get("dowody") or []))


def liczby_procent(tekst):
    return [float(x.replace(",", ".")) for x in re.findall(r"(\d+(?:,\d+)?)\s*%", tekst)]


class Akceptacja(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.surowe = wczytaj_json(DANE)
        cls.profil = wczytaj_json(os.path.join(FOLDER, "profil.json"))
        cls.kurs = wczytaj_json(os.path.join(FOLDER, "kurs.json"))
        # dane przechodzą przez rejestr tak jak w panelu (walidacja, normalizacja, zapis 0600 poza repo)
        cls.tmp = tempfile.TemporaryDirectory()
        rej = rejestr.Rejestr(katalog=cls.tmp.name)
        kod, blad, _ = rej.zasil("shield-silent", cls.surowe, zastap=True)
        assert kod == 200, blad
        cls.dane = rej.wczytaj("shield-silent")
        cls.wynik = kontrola.uruchom(cls.dane, cls.profil, cls.kurs, TERAZ)
        cls.wynik_12 = kontrola.uruchom(cls.dane, cls.profil, cls.kurs, PRZED_WLACZENIEM)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def regula(self, rid, wynik=None):
        wynik = wynik or self.wynik
        for w in wynik["wyniki"]:
            if w.get("id") == rid:
                return w
        self.fail("Brak wyniku reguły %s; są: %s" % (rid, [w.get("id") for w in wynik["wyniki"]]))

    # 1
    def test_kanal_wylaczony(self):
        w = self.regula("kanal_wylaczony")
        self.assertIn(w["swiatlo"], ("czerwone", "zolte"), w)
        self.assertIn("Wiadomości - Cisza", w["wniosek"])
        self.assertIn("10.12 21:30", w["wniosek"])
        self.assertRegex(tekst_wyniku(w), r"(?<![\d,])0 (nowych )?kontakt", "przyczyna: 0 nowych kontaktów")
        w12 = self.regula("kanal_wylaczony", self.wynik_12)
        self.assertEqual(w12["swiatlo"], "czerwone", w12)
        self.assertIn("Wiadomości - Cisza", w12["wniosek"])
        self.assertIn("10.12 21:30", w12["wniosek"])

    # 2
    def test_koszt_kontaktu_formularz(self):
        w = self.regula("koszt_kontaktu")
        self.assertEqual(w["swiatlo"], "czerwone", w)
        t = tekst_wyniku(w)
        self.assertIn("Formularz - Cisza", t)
        self.assertRegex(t, r"Formularz - Cisza: 112 zł za 1 zgłoszenie")
        self.assertIn("25 zł", t)

    # 3
    def test_suma_budzetow(self):
        w = self.regula("suma_budzetow")
        self.assertNotEqual(w["swiatlo"], "zielone", w)
        self.assertIn(w["swiatlo"], ("zolte", "czerwone"))
        t = tekst_wyniku(w)
        self.assertIn("66 zł", t)
        self.assertIn("50 zł", t)

    # 4
    def test_strona_docelowa_b1(self):
        w = self.regula("strona_docelowa")
        self.assertNotEqual(w["swiatlo"], "zielone", w)
        self.assertIn(w["swiatlo"], ("zolte", "czerwone"))
        t = tekst_wyniku(w)
        self.assertIn("B1", t)
        udzialy = [p for p in liczby_procent(t) if 25 <= p <= 40]
        self.assertTrue(udzialy, "udział wejść na stronę ok. 1/3 (25-40%%): %s" % t)

    # 5
    def test_termin_w_odpowiedzi(self):
        w = self.regula("termin_w_odpowiedzi")
        self.assertEqual(w["swiatlo"], "czerwone", w)
        # 12 rozmów sprzed 9.12 (ocena 9.12: 0 z 12) i lead #2 z 10.12, którego odpowiedź też nie miała terminu
        znane = [l for l in self.dane["leady"]
                 if l.get("zrodlo") in ("wiadomosci", "komentarz") and l.get("odpowiedz_termin") is not None]
        self.assertEqual(len(znane), 13)
        self.assertFalse(any(l["odpowiedz_termin"] for l in znane))
        sprzed_9 = [l for l in znane if wspolne.parse_kiedy(l["pierwszy_kontakt"]) < datetime.datetime(2026, 12, 9)]
        self.assertEqual(len(sprzed_9), 12)
        self.assertRegex(tekst_wyniku(w), r"\b0 z 13\b")
        # stan z oceny ręcznej 9.12: silnik liczy tylko leady, które już były („0 z 12”)
        w9 = self.regula("termin_w_odpowiedzi",
                         kontrola.uruchom(self.dane, self.profil, self.kurs, datetime.datetime(2026, 12, 9, 23, 0)))
        self.assertEqual(w9["swiatlo"], "czerwone", w9)
        self.assertRegex(tekst_wyniku(w9), r"\b0 z 12\b")

    # 6
    def test_brak_kontaktow(self):
        w = self.regula("brak_kontaktow")
        self.assertEqual(w["swiatlo"], "czerwone", w)
        self.assertIn("10.12", tekst_wyniku(w))

    # 7
    def test_swiatlo_ogolne_i_teksty(self):
        self.assertEqual(self.wynik["swiatlo"], "czerwone")
        self.assertTrue((self.wynik.get("nastepny_krok") or "").strip())
        for wynik in (self.wynik, self.wynik_12):
            for t in teksty(wynik):
                for m in wspolne.MYSLNIKI:
                    self.assertNotIn(m, t, "długi myślnik w wyniku: %r" % t)
        if hasattr(kontrola, "raport_md"):
            md = kontrola.raport_md(self.wynik, "Shield & Silent")
            for m in wspolne.MYSLNIKI:
                self.assertNotIn(m, md)

    # 8
    def test_bez_danych_osob(self):
        surowy = czytaj(DANE)
        self.assertEqual(zakazane_w(surowy), [], "dane osób w fixture")
        self.assertEqual(modele_w(surowy), [], "model auta albo firma klienta w fixture")
        for t in teksty(self.surowe):
            self.assertFalse(wspolne.ma_telefon(t), "numer telefonu w danych: %r" % t)
        for k in teksty([{}] + [w for r in rejestr.RODZAJE for w in self.surowe[r]]):
            self.assertFalse(wspolne.pole_prywatne(k), "pole z danymi osób: %s" % k)
        self.assertNotIn("793", surowy)
        for nazwa in ("profil.json", "kurs.json"):
            t = czytaj(os.path.join(FOLDER, nazwa))
            self.assertEqual(zakazane_w(t), [], nazwa)
            self.assertEqual(modele_w(t), [], nazwa)
        # opis źródeł i kopia startowa w folderze projektu też bez osób, modeli aut i firm klientów
        for sciezka in (ZRODLA, START):
            t = czytaj(sciezka)
            self.assertEqual(zakazane_w(t), [], sciezka)
            self.assertEqual(modele_w(t), [], sciezka)
        # wynik silnika (reguły, raport) nie wnosi danych osób
        for wynik in (self.wynik, self.wynik_12):
            t = " ".join(teksty(wynik))
            self.assertEqual(zakazane_w(t), [])
            self.assertEqual(modele_w(t), [])
            self.assertFalse(wspolne.ma_telefon(t), "numer telefonu w wyniku kontroli")
        if hasattr(kontrola, "raport_md"):
            md = kontrola.raport_md(self.wynik, "Shield & Silent")
            self.assertEqual((zakazane_w(md), modele_w(md)), ([], []))

    # runda 3
    def test_krok_ogolny_zaczyna_od_szkicow_a_c_i_d(self):
        krok = self.wynik["nastepny_krok"]
        ids = re.findall(r"#\d+", krok)
        self.assertTrue(ids, krok)
        poz = {i: ids.index(i) for i in ids}
        cieple = [poz[i] for i in ("#2", "#6", "#7")]
        zimne = [poz[i] for i in ("#9", "#10", "#11") if i in poz]
        self.assertTrue(zimne, krok)
        self.assertLess(max(cieple), min(zimne), "szkice A-C (#2, #6, #7) przed zimnymi #9-#14: %s" % krok)
        self.assertLess(max(poz["#4"], poz["#5"]), min(zimne), "szkice D (#4, #5) przed zimnymi: %s" % krok)
        self.assertTrue(krok.startswith("Wyślij szkice jutro do 10:00:"), krok)   # kontrola po 18:00
        self.assertNotIn("#3,", krok)
        self.assertIn("#3: kontakt 2.01", krok)

    def test_nastepny_kontakt_3(self):
        po_id = {l["id"]: l for l in self.dane["leady"]}
        self.assertEqual(po_id["#3"]["nastepny_kontakt"], "2027-01-02")
        self.assertEqual([i for i, l in po_id.items() if l.get("nastepny_kontakt")], ["#3"])
        w = self.regula("termin_w_odpowiedzi")
        self.assertRegex(tekst_wyniku(w), r"\b0 z 13\b")
        self.assertNotIn("#3,", w["nastepny_krok"])
        self.assertIn("#3: kontakt 2.01", w["nastepny_krok"])
        w = self.regula("martwy_okres")
        self.assertNotIn("#3", w["wniosek"])
        self.assertIn("#3: kontakt 2.01", w["nastepny_krok"])

    def test_zmiany_z_15_12_na_prosbe_wlasciciela(self):
        po_id = {z["id"]: z for z in self.dane["zdarzenia"]}
        self.assertEqual([(po_id[i]["kto"], po_id[i]["na_prosbe"]) for i in ("z2", "z3", "z5", "z6")],
                         [("agent", None), ("agent", None), ("agent", True), ("agent", True)])
        w = self.regula("zmiany_agenta")
        self.assertEqual(w["swiatlo"], "zolte", w)
        self.assertEqual((w["liczby"]["bez_prosby_14_dni"], w["liczby"]["na_prosbe_14_dni"]), (2, 2))
        self.assertIn("z 14.12 były na Twoją wyraźną prośbę", w["nastepny_krok"])

    def test_prognoza_formularza_i_daty_tresci(self):
        w = self.regula("koszt_kontaktu")
        self.assertRegex(w["nastepny_krok"], r"przy 15 zł dziennie próg oceny 50 zł wypada ok\. 1[78]\.12")
        self.assertIn("ocena 21.12", w["nastepny_krok"])
        w = self.regula("przerwa_tresci")
        self.assertIn("(od 10.12 do 13.12 17:00)", tekst_wyniku(w))
        self.assertNotIn("11.12", tekst_wyniku(w))
        w = self.regula("follow_up", self.wynik_12)
        self.assertIn("Stan rozmów z dnia ostatniego wpisu rejestru (15.12)", " ".join(w["dowody"]))

    def test_rejestr_zachowuje_nowe_pola(self):
        """Pola rundy 2 przechodzą przez rejestr (walidacja, normalizacja, zapis) bez zmian."""
        po_id = {l["id"]: l for l in self.dane["leady"]}
        for l in self.surowe["leady"]:
            for pole in ("ostatnia_wiadomosc", "kolej", "szkic", "etapy"):
                self.assertEqual(po_id[l["id"]][pole], l[pole], (l["id"], pole))
        migawki = {m["id"]: m for m in self.dane["wskazniki"]}
        for m in self.surowe["wskazniki"]:
            self.assertEqual((migawki[m["id"]]["kod"], migawki[m["id"]]["opinie"]), (m.get("kod"), m.get("opinie")))

    def test_bez_dlugich_myslnikow_w_danych(self):
        for sciezka in (DANE, os.path.join(FOLDER, "profil.json"), os.path.join(FOLDER, "kurs.json")):
            t = czytaj(sciezka)
            for m in wspolne.MYSLNIKI:
                self.assertNotIn(m, t, sciezka)


class Zgodnosc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.surowe = wczytaj_json(DANE)

    def test_kazdy_wpis_przechodzi_walidacje(self):
        for r in rejestr.RODZAJE:
            self.assertIn(r, self.surowe)
            for wpis in self.surowe[r]:
                w, blad = rejestr.waliduj(r, wpis)
                self.assertIsNone(blad, "%s %s: %s" % (r, wpis.get("id"), blad))
                self.assertTrue((wpis.get("zrodlo") or "").strip() or r == "leady", "%s %s: brak źródła" % (r, wpis.get("id")))
        self.assertEqual(len(self.surowe["leady"]), 14)
        self.assertEqual([l["id"] for l in self.surowe["leady"]], ["#%d" % i for i in range(1, 15)])

    def test_start_identyczny_z_fixture(self):
        with open(DANE, "rb") as a, open(START, "rb") as b:
            self.assertEqual(a.read(), b.read(), "rejestr-start.json ma być kopią fixture (te same bajty)")

    def test_nowe_pola_leadow(self):
        teraz = datetime.datetime(2026, 12, 15, 20, 15)
        leady = {l["id"]: l for l in self.surowe["leady"]}
        for l in leady.values():
            for pole in ("ostatnia_wiadomosc", "kolej", "szkic"):
                self.assertIn(pole, l, (l["id"], pole))
            self.assertIn(l["kolej"], (None, "wlasciciel", "klient"))
            self.assertIn(l["szkic"], (None, True, False))
            ow = l["ostatnia_wiadomosc"]
            if ow is not None:
                self.assertLessEqual(wspolne.parse_kiedy(ow), teraz, l["id"])
                self.assertGreaterEqual(wspolne.parse_kiedy(ow).date(),
                                        wspolne.parse_kiedy(l["pierwszy_kontakt"]).date(), l["id"])
            # historia etapów: rosnąco w czasie, ostatni = bieżący, żaden po 15.12
            czasy = [wspolne.parse_kiedy(e["kiedy"]) for e in l["etapy"]]
            self.assertEqual(czasy, sorted(czasy), l["id"])
            self.assertEqual(l["etapy"][-1]["etap"], l["etap"], l["id"])
            self.assertLessEqual(max(czasy), teraz, l["id"])
        # „Czeka na odpowiedź studia: nikt”: we wszystkich rozmowach ostatnie słowo ma studio (kolej klienta);
        # #1 ma umówione oględziny, #8 stracony: bez kolei
        self.assertEqual({i for i, l in leady.items() if l["kolej"] is None}, {"#1", "#8"})
        self.assertFalse(any(l["kolej"] == "wlasciciel" for l in leady.values()))
        # szkice A-E niewysłane: A #2, B #6, C #7, D #4 i #5, E #9-#14
        self.assertEqual({i for i, l in leady.items() if l["szkic"]},
                         {"#2", "#4", "#5", "#6", "#7", "#9", "#10", "#11", "#12", "#13", "#14"})
        # na 12.12 historia nie pokazuje przyszłych etapów: #1 i #8 to jeszcze zapytania
        dzien_12 = datetime.datetime(2026, 12, 12, 12, 0)
        for i in ("#1", "#8"):
            przed = [e for e in leady[i]["etapy"] if wspolne.parse_kiedy(e["kiedy"]) <= dzien_12]
            self.assertEqual(przed[-1]["etap"], "zapytanie", i)
        self.assertEqual((leady["#1"]["etap"], leady["#8"]["etap"]), ("ogledziny", "stracony"))

    def test_nowe_pola_migawek(self):
        migawki = self.surowe["wskazniki"]
        for m in migawki:
            self.assertIn("kod", m, m["id"])
            if m["poziom"] == "reklama":
                self.assertEqual(m["kod"], m["obiekt"].split()[0], m["id"])
                self.assertRegex(m["kod"], r"^[A-Z]\d$")
        # 7-13.12, nienarastające: Formularz, Wiadomości i reklamy F1 F4 S1 S4 S5
        tydzien = {(m["obiekt"], m["kod"]): m for m in migawki
                   if (m["od"], m["do"]) == ("2026-12-07", "2026-12-13T23:59") and not m["narastajaco"]}
        self.assertEqual(tydzien[("Formularz - Cisza", None)]["wydane"], 49.43)
        self.assertEqual(tydzien[("Formularz - Cisza", None)]["zgloszenia"], 1)
        self.assertEqual(tydzien[("Formularz - Cisza", None)]["klikniecia"], 26)
        self.assertEqual((tydzien[("Wiadomości - Cisza", None)]["wydane"], tydzien[("Wiadomości - Cisza", None)]["rozmowy"]),
                         (46.71, 6))
        self.assertEqual(sorted(k for _, k in tydzien if k), ["B1", "F1", "F4", "S1", "S4", "S5"])
        # wizytówka Google: 0 opinii (9.12 i 15.12)
        wiz = [m for m in migawki if m["kanal"] == "wizytowka"]
        self.assertEqual([(m["poziom"], m["opinie"]) for m in wiz], [("konto", 0), ("konto", 0)])
        # Google Ads: 270,21 zł do 6.12, wstrzymane 7.12
        g = [m for m in migawki if m["kanal"] == "google"]
        self.assertEqual([(m["wydane"], m["klikniecia"], m["narastajaco"]) for m in g], [(270.21, 67, True)])

    def test_google_ads(self):
        k = [k for k in self.surowe["kampanie"] if k["kanal"] == "google"]
        self.assertEqual(len(k), 1)
        self.assertIn(k[0]["cel"], ("zgloszenia", "polaczenia"))
        self.assertTrue(k[0]["daje_kontakty"])
        nazwa = k[0]["nazwa"]
        self.assertEqual(rejestr.stan_kampanii(self.surowe, "2026-11-26")[nazwa]["budzet_dzienny"], 18)
        self.assertEqual(rejestr.stan_kampanii(self.surowe, "2026-12-06T23:00")[nazwa]["budzet_dzienny"], 25)
        self.assertEqual(rejestr.stan_kampanii(self.surowe, "2026-12-06T23:00")[nazwa]["stan"], "wl")
        self.assertEqual(rejestr.stan_kampanii(self.surowe, "2026-12-07T12:00")[nazwa]["stan"], "wyl")
        self.assertFalse([l for l in self.surowe["leady"] if l.get("kampania") == nazwa], "0 leadów z Google")

    def test_nazwy_kampanii_unikalne(self):
        self.assertEqual(rejestr.powtorzone_nazwy(self.surowe["kampanie"]), [])

    def test_stan_kampanii_wieczorem_15_12(self):
        stan = rejestr.stan_kampanii(self.surowe, "2026-12-15T20:15")
        wl = {n: s["budzet_dzienny"] for n, s in stan.items() if s["stan"] == "wl"}
        self.assertEqual(len(wl), 4, wl)
        self.assertEqual(sorted(wl.values()), [9, 12, 15, 30])
        self.assertEqual(sum(wl.values()), 66)
        self.assertEqual(stan["Wiadomości - Cisza"]["budzet_dzienny"], 12)
        self.assertEqual(stan["Formularz - Cisza"]["budzet_dzienny"], 15)
        self.assertEqual(stan["Post: Chcesz mieć święty spokój na święta?"]["stan"], "wyl")

    def test_stan_kampanii_przed_wlaczeniem(self):
        stan = rejestr.stan_kampanii(self.surowe, "2026-12-15T12:00")
        self.assertEqual(stan["Wiadomości - Cisza"]["stan"], "wyl")
        self.assertEqual(stan["Formularz - Cisza"]["budzet_dzienny"], 42)
        self.assertEqual(stan["Post: Nowość u nas: elastomerowa powłoka"]["stan"], "wyl")
        stan = rejestr.stan_kampanii(self.surowe, "2026-12-10T21:00")
        self.assertEqual(stan["Wiadomości - Cisza"]["stan"], "wl")

    def test_profil_i_kurs(self):
        from marketing import kurs as K
        profil = wczytaj_json(os.path.join(FOLDER, "profil.json"))
        kurs = wczytaj_json(os.path.join(FOLDER, "kurs.json"))
        self.assertIsNone(K.waliduj_profil(profil)[1])
        self.assertIsNone(K.waliduj_kurs(kurs)[1])
        self.assertEqual(K.limit_dzienny(profil, kurs), 50)
        self.assertEqual(profil["limit_budzetu_mies"], 1500)
        self.assertEqual(len(kurs["plan"]), 15)
        self.assertEqual(kurs["okres"], {"od": "2026-12-16", "do": "2027-01-15"})
        p = K.progi(kurs)
        self.assertEqual((p["koszt_zgloszenia"], p["koszt_rozmowy"], p["dni_bez_kontaktu"]), (25, 15, 2))


if __name__ == "__main__":
    unittest.main()
