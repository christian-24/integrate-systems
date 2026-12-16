"""Testy modułu „decyzje” silnika Marketing (UMOWA.md, Runda 4) i rozszerzeń rejestru (propozycje, konkurencja,
nowe pola decyzji). Dane S&S: dashboard/testy/dane/marketing-shield-2026-12.json, profil i kurs z
szkice/shield-silent/marketing/. Rejestr i historia w katalogu tymczasowym (PANEL_MARKETING_DIR)."""
import datetime
import json
import os
import re
import stat
import sys
import tempfile
import types
import unittest
from unittest import mock

TESTY = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.dirname(TESTY)
REPO = os.path.dirname(PANEL)
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from marketing import decyzje, kontrola, kurs as KURS, reguly as R, rejestr, wspolne  # noqa: E402

DANE = os.path.join(TESTY, "dane", "marketing-shield-2026-12.json")
FOLDER = os.path.join(REPO, "szkice", "shield-silent", "marketing")
WIEDZA = os.path.join(PANEL, "marketing", "wiedza")
PID = "shield-silent"
T12 = datetime.datetime(2026, 12, 15, 12, 0)
T20 = datetime.datetime(2026, 12, 15, 20, 15)
T22 = datetime.datetime(2026, 12, 22, 12, 0)

_STARE_ENV = None
_TMP = None


def setUpModule():
    global _STARE_ENV, _TMP
    _TMP = tempfile.TemporaryDirectory()
    _STARE_ENV = os.environ.get("PANEL_MARKETING_DIR")
    os.environ["PANEL_MARKETING_DIR"] = _TMP.name


def tearDownModule():
    if _STARE_ENV is None:
        os.environ.pop("PANEL_MARKETING_DIR", None)
    else:
        os.environ["PANEL_MARKETING_DIR"] = _STARE_ENV
    _TMP.cleanup()


def wczytaj_json(sciezka):
    with open(sciezka, encoding="utf-8") as f:
        return json.load(f)


def teksty(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield str(k)
            yield from teksty(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from teksty(v)


class Baza(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.katalog = os.path.join(self.tmp.name, "marketing")
        os.environ["PANEL_MARKETING_DIR"] = self.katalog
        self.r = rejestr.Rejestr()
        self.assertEqual(self.r.katalog, self.katalog)

    def tearDown(self):
        os.environ["PANEL_MARKETING_DIR"] = _TMP.name
        self.tmp.cleanup()

    def bez_myslnikow(self, obj):
        for t in teksty(obj):
            for m in wspolne.MYSLNIKI:
                self.assertNotIn(m, t, t)
            self.assertFalse(wspolne.ma_telefon(t), t)


class SS(Baza):
    """Rejestr zasilony danymi S&S."""

    @classmethod
    def setUpClass(cls):
        cls.surowe = wczytaj_json(DANE)
        cls.profil = wczytaj_json(os.path.join(FOLDER, "profil.json"))
        cls.kurs = wczytaj_json(os.path.join(FOLDER, "kurs.json"))

    def setUp(self):
        super().setUp()
        kod, blad, _ = self.r.zasil(PID, self.surowe, zastap=True)
        self.assertEqual(kod, 200, blad)

    def dane(self):
        return self.r.wczytaj(PID)

    def kontrola(self, teraz):
        return kontrola.uruchom(self.dane(), self.profil, self.kurs, teraz)

    def zapisz_propozycje(self, teraz):
        kod, blad, wynik = decyzje.zapisz_propozycje(self.r, PID, self.kontrola(teraz), teraz)
        self.assertEqual(kod, 200, blad)
        return wynik

    def propozycja(self, regula, dane=None):
        for p in (dane or self.dane())["propozycje"]:
            if p["regula"] == regula and p["stan"] == "czeka":
                return p
        self.fail("brak propozycji %s" % regula)

    def decyzja(self, id_, dane=None):
        return [d for d in (dane or self.dane())["decyzje"] if d["id"] == id_][0]

    def ctx(self, teraz, dane=None):
        return kontrola.kontekst(dane or self.dane(), self.profil, self.kurs, teraz)


# ---------------------------------------------------------------- rejestr: nowe rodzaje i pola

class TestRejestrPropozycje(Baza):
    WPIS = {"kiedy": "2026-12-15T12:00", "zrodlo_prop": "kontrola", "regula": "koszt_kontaktu",
            "obiekt": "Formularz - Cisza", "co": "Zdecyduj o zmianie Formularz - Cisza.",
            "dlaczego_teoria": "wiedza/zasady-meta.md, reguła 19: koszt.",
            "dlaczego_rynek": "Formularz - Cisza: 112 zł za 1 zgłoszenie, cel 25 zł (31%).",
            "miernik": "koszt_kontaktu", "zrodlo": "test"}

    def test_dodaj_id_klucz_i_stan(self):
        kod, blad, w = self.r.dodaj(PID, "propozycje", self.WPIS)
        self.assertEqual(kod, 200, blad)
        self.assertEqual(w["id"], "p1")
        self.assertEqual(w["klucz"], "koszt_kontaktu|formularz - cisza")
        self.assertEqual(w["stan"], "czeka")
        self.assertIsNone(w["decyzja"])
        self.assertEqual(self.r.dodaj(PID, "propozycje", dict(self.WPIS, kiedy="2026-12-16"))[2]["id"], "p2")
        d = self.r.wczytaj(PID)
        self.assertEqual(len(d["propozycje"]), 2)
        self.assertEqual(d["konkurencja"], [])
        sciezka = self.r.sciezka(PID)
        self.assertEqual(stat.S_IMODE(os.stat(sciezka).st_mode), 0o600)

    def test_walidacja(self):
        zle = [dict(self.WPIS, dlaczego_teoria="bo tak"),                      # bez odwołania do wiedzy
               dict(self.WPIS, dlaczego_rynek="dzwonił 600 123 456"),          # telefon
               dict(self.WPIS, imie="x"),                                      # dane osoby
               dict(self.WPIS, stan="odrzucona"),                              # odrzucona bez powodu
               dict(self.WPIS, miernik="lajki"),
               dict(self.WPIS, decyzja="x1", stan="przyjeta"),
               dict(self.WPIS, decyzja="d1")]                                  # czeka z decyzją
        for w in zle:
            self.assertEqual(rejestr.waliduj("propozycje", w)[0], None, w)
        self.assertIsNone(rejestr.waliduj("propozycje", dict(self.WPIS, zrodlo_prop="reczna",
                                                             dlaczego_teoria=None))[1])
        self.assertIsNone(rejestr.waliduj("propozycje", dict(self.WPIS, dlaczego_teoria="próg z kursu (koszt)"))[1])
        w, blad = rejestr.waliduj("propozycje", dict(self.WPIS, stan="odrzucona", powod_odrzucenia="Za wcześnie",
                                                     decyzja="d12", odpowiedz_kiedy="2026-12-15T13:00"))
        self.assertIsNone(blad)
        self.assertEqual(w["decyzja"], "d12")


class TestRejestrRunda5(Baza):
    def test_pola_propozycji_i_wykonanie(self):
        w = dict(TestRejestrPropozycje.WPIS, stan="kolejka", priorytet=4, reguly=["kanal_wylaczony", "brak_kontaktow"],
                 ocena_po="2026-12-18", zgodnosc=[{"zasada": "a", "zrodlo": "wiedza/zasady-meta.md, reguła 7"}])
        kod, blad, x = self.r.dodaj(PID, "propozycje", w)
        self.assertEqual(kod, 200, blad)
        self.assertEqual((x["stan"], x["priorytet"], x["reguly"], x["ocena_po"]),
                         ("kolejka", 4, ["kanal_wylaczony", "brak_kontaktow"], "2026-12-18"))
        self.assertEqual(self.r.wczytaj(PID)["propozycje"][0]["ocena_po"], "2026-12-18")
        # ocena_po przechodzi przez transakcję
        def f(dane):
            dane["propozycje"].append(dict(TestRejestrPropozycje.WPIS, kiedy="2026-12-16", ocena_po="2026-12-19"))
            return 200, None, None
        self.assertEqual(self.r.transakcja(PID, f)[0], 200)
        self.assertEqual(self.r.wczytaj(PID)["propozycje"][1]["ocena_po"], "2026-12-19")
        self.assertEqual(rejestr.waliduj("propozycje", dict(TestRejestrPropozycje.WPIS))[0]["reguly"], ["koszt_kontaktu"])
        for zle in (dict(w, priorytet=0), dict(w, reguly="x"), dict(w, reguly=["Zła"]), dict(w, decyzja="d1")):
            self.assertIsNotNone(rejestr.waliduj("propozycje", zle)[1], zle)
        d, blad = rejestr.waliduj("decyzje", {"kiedy": "2026-12-15", "co": "x", "wykonanie": {
            "stan": "wykonana", "kiedy": "2026-12-16T10:00", "zrodlo": "wlasciciel"}})
        self.assertIsNone(blad)
        self.assertEqual(d["wykonanie"]["zrodlo"], "wlasciciel")
        self.assertIsNotNone(rejestr.waliduj("decyzje", {"kiedy": "2026-12-15", "co": "x",
                                                         "wykonanie": {"stan": "chyba"}})[1])
        # zapis oznaczenia właściciela
        kod, _, dd = self.r.dodaj(PID, "decyzje", {"kiedy": "2026-12-15", "co": "Nowe zdjęcia."})
        kod, blad, x = decyzje.zapisz_wykonanie(self.r, PID, dd["id"], "niewykonana", T20)
        self.assertEqual(kod, 200, blad)
        self.assertEqual(x["wykonanie"], {"stan": "niewykonana", "kiedy": "2026-12-15T20:15", "zrodlo": "wlasciciel"})
        self.assertEqual(decyzje.zapisz_wykonanie(self.r, PID, "d99", "wykonana")[0], 404)
        self.assertEqual(decyzje.zapisz_wykonanie(self.r, PID, dd["id"], "może")[0], 400)


class TestRejestrDecyzje(Baza):
    def test_stara_decyzja_bez_nowych_pol(self):
        w, blad = rejestr.waliduj("decyzje", {"kiedy": "2026-12-15", "co": "x"})
        self.assertIsNone(blad)
        for pole in ("propozycja", "obiekt", "miernik", "zgodnosc", "ocena"):
            self.assertNotIn(pole, w)

    def test_nowe_pola(self):
        ok = {"kiedy": "2026-12-15T16:19", "co": "Włącz", "propozycja": "p3", "obiekt": "Wiadomości - Cisza",
              "miernik": "kontakty",
              "zgodnosc": [{"zasada": "Budżet najwyżej o 20%", "zrodlo": "wiedza/zasady-meta.md, reguła 7",
                            "uwaga": "z 12 zł na 42 zł (+250%)"}],
              "ocena": {"kiedy": "2026-12-22T12:00", "swiatlo": "za_wczesnie", "zdanie": "Kontakty: 0 i 3.",
                        "przed": {"kontakty": 0, "wydane": 12.5, "od": "2026-12-08T16:19"},
                        "po": {"kontakty": 3, "koszt_kontaktu": None}}}
        w, blad = rejestr.waliduj("decyzje", ok)
        self.assertIsNone(blad)
        self.assertEqual(w["ocena"]["po"]["kontakty"], 3)
        self.assertEqual(w["zgodnosc"][0]["uwaga"], "z 12 zł na 42 zł (+250%)")
        zle = [dict(ok, propozycja="x"), dict(ok, miernik="lajki"), dict(ok, zgodnosc={"a": 1}),
               dict(ok, zgodnosc=[{"zasada": "x"}]), dict(ok, ocena=[]),
               dict(ok, ocena=dict(ok["ocena"], swiatlo="niebieskie")),
               dict(ok, ocena=dict(ok["ocena"], po={"Zła Nazwa": 1})),
               dict(ok, ocena=dict(ok["ocena"], po={"x": float("nan")})),
               dict(ok, zgodnosc=[{"zasada": "x", "zrodlo": "y", "uwaga": "tel. 600 123 456"}])]
        for z in zle:
            self.assertIsNotNone(rejestr.waliduj("decyzje", z)[1], z)

    def test_transakcja(self):
        def f(dane):
            dane["decyzje"].append({"kiedy": "2026-12-15", "co": "A"})
            dane["propozycje"].append({"kiedy": "2026-12-15", "co": "B", "zrodlo_prop": "reczna"})
            return 200, None, dane["decyzje"][-1]
        kod, blad, d = self.r.transakcja(PID, f)
        self.assertEqual((kod, blad), (200, None))
        self.assertEqual(d["id"], "d1")
        self.assertEqual(self.r.wczytaj(PID)["propozycje"][0]["id"], "p1")

        def zle(dane):
            dane["decyzje"].append({"kiedy": "2026-12-15", "co": "C"})
            dane["decyzje"][0]["co"] = "tel. 600 123 456"
            return 200, None, None
        kod, blad, _ = self.r.transakcja(PID, zle)
        self.assertEqual(kod, 400)
        self.assertIn("telefon", blad)
        d = self.r.wczytaj(PID)
        self.assertEqual([x["co"] for x in d["decyzje"]], ["A"])
        self.assertEqual(self.r.transakcja(PID, lambda dane: (409, "nie", None))[:2], (409, "nie"))


class TestRejestrKonkurencja(Baza):
    def setUp(self):
        super().setUp()
        self.stary = sys.modules.get("marketing.konkurencja")
        atrapa = types.ModuleType("marketing.konkurencja")

        def waliduj_wpis(w):
            if not w.get("firma"):
                return None, "Firma: pole wymagane."
            opis = wspolne.TELEFON.sub("[telefon]", str(w.get("opis") or ""))
            return {"kiedy": w.get("kiedy") or "2026-12-16", "firma": w["firma"], "kanal": w.get("kanal") or "inne", "ceny": w.get("ceny"),
                    "co": w.get("co") or "inne", "opis": opis, "surowe": w.get("surowe"), "link": w.get("link"),
                    "liczby": w.get("liczby"), "zbieranie": w.get("zbieranie"), "zrodlo": w.get("zrodlo") or "",
                    "uwagi": None}, None
        atrapa.waliduj_wpis = waliduj_wpis
        sys.modules["marketing.konkurencja"] = atrapa

    def tearDown(self):
        if self.stary is None:
            sys.modules.pop("marketing.konkurencja", None)
        else:
            sys.modules["marketing.konkurencja"] = self.stary
        super().tearDown()

    def test_dodaj_i_duplikat(self):
        w = {"kiedy": "2026-12-16", "firma": "Studio A", "kanal": "facebook", "co": "promocja",
             "opis": "Rabat 20% do końca roku, tel. 600 123 456", "link": "https://example.com/p/1"}
        kod, blad, x = self.r.dodaj(PID, "konkurencja", w)
        self.assertEqual(kod, 200, blad)
        self.assertEqual(x["id"], "o1")
        self.assertIn("[telefon]", x["opis"])
        kod, blad, y = self.r.dodaj(PID, "konkurencja", dict(w, opis="inny opis", link="https://example.com/p/1/"))
        self.assertEqual((kod, y["id"], y["duplikat"]), (200, "o1", True))
        kod, _, z = self.r.dodaj(PID, "konkurencja", dict(w, link=None, opis="Nowy film"))
        self.assertEqual((kod, z["id"]), (200, "o2"))
        self.assertNotIn("duplikat", z)
        d = self.r.wczytaj(PID)
        self.assertEqual(len(d["konkurencja"]), 2)
        self.assertNotIn("duplikat", d["konkurencja"][0])
        self.assertEqual(self.r.dodaj(PID, "konkurencja", {"opis": "x"})[0], 400)
        # ten sam link, inny cennik: nowy fakt, nie duplikat; ten sam cennik inaczej zapisany: duplikat
        c1 = dict(w, ceny=[{"usluga": "Wygłuszanie drzwi", "cena_od": 1500}])
        kod, _, a = self.r.dodaj(PID, "konkurencja", c1)
        self.assertNotIn("duplikat", a)
        kod, _, b = self.r.dodaj(PID, "konkurencja", dict(c1, ceny=[{"usluga": "wygluszanie drzwi", "cena_od": "1 500"}]))
        self.assertEqual((b["id"], b.get("duplikat")), (a["id"], True))
        kod, _, c = self.r.dodaj(PID, "konkurencja", dict(c1, ceny=[{"usluga": "Wygłuszanie drzwi", "cena_od": 1600}]))
        self.assertNotIn("duplikat", c)

    def test_powrot_ceny_to_nowa_obserwacja(self):
        w = {"firma": "Studio B", "kanal": "strona", "co": "cena", "opis": "Cennik", "link": "https://example.com/c"}
        ids = []
        for kiedy, cena in (("2026-12-01", 1590), ("2026-12-08", 1190), ("2026-12-15", 1590)):
            kod, blad, x = self.r.dodaj(PID, "konkurencja", dict(w, kiedy=kiedy,
                                                                 ceny=[{"usluga": "Drzwi", "cena_od": cena}]))
            self.assertEqual(kod, 200, blad)
            self.assertNotIn("duplikat", x, kiedy)          # porównanie tylko z najnowszą obserwacją
            ids.append(x["id"])
        self.assertEqual(len(set(ids)), 3)
        kod, _, x = self.r.dodaj(PID, "konkurencja", dict(w, kiedy="2026-12-16", ceny=[{"usluga": "Drzwi",
                                                                                          "cena_od": 1590}]))
        self.assertEqual((x["id"], x.get("duplikat")), (ids[2], True))
        # kampanie mają ten sam prefiks k, ale osobny licznik
        self.assertEqual(self.r.dodaj(PID, "kampanie", {"nazwa": "A", "kanal": "meta", "cel": "rozmowy",
                                                        "start": "2026-12-01"})[2]["id"], "k1")

    def test_brak_modulu(self):
        sys.modules["marketing.konkurencja"] = None      # import zgłosi ImportError
        kod, blad, _ = self.r.dodaj(PID, "konkurencja", {"firma": "A"})
        self.assertEqual(kod, 400)
        self.assertIn("niedostępny", blad)


# ---------------------------------------------------------------- propozycje z kontroli (dane S&S)

class TestPropozycje(SS):
    @mock.patch.object(decyzje, "LIMIT_CZEKA", 3)       # kolejka sprawdzana przy limicie z rundy 5
    def test_propozycje_15_12_12_00(self):
        wynik = self.zapisz_propozycje(T12)
        nowe = {p["regula"]: p for p in wynik["nowe"]}
        self.assertEqual(wynik["zmienione"], [])
        self.assertEqual(wynik["wygasle"], [])
        # grupy działań: domknięcie (follow_up, termin, lejek, ...) i kanał (kanal_wylaczony + brak_kontaktow)
        self.assertEqual(sum(1 for p in wynik["nowe"] if "follow_up" in p["reguly"]), 1)
        dom = nowe["follow_up"]
        self.assertEqual(dom["klucz"], "domkniecie|")
        for r in ("termin_w_odpowiedzi", "lejek"):
            self.assertIn(r, dom["reguly"])
            self.assertNotIn(r, nowe)
        self.assertTrue(dom["co"].startswith("Wyślij szkice"))
        self.assertIsNone(dom["obiekt"])
        self.assertEqual(dom["miernik"], "ogledziny")
        kan = nowe["kanal_wylaczony"]
        self.assertEqual((kan["obiekt"], kan["klucz"], kan["reguly"]),
                         ("Wiadomości - Cisza", "kanal|wiadomosci - cisza", ["kanal_wylaczony", "brak_kontaktow"]))
        self.assertNotIn("brak_kontaktow", nowe)
        self.assertEqual(nowe["koszt_kontaktu"]["obiekt"], "Formularz - Cisza")
        self.assertIn("54,75 zł", nowe["koszt_kontaktu"]["dlaczego_rynek"])
        # żółta suma budżetów (51 zł przy 50 zł, 2% ponad) nie daje propozycji
        self.assertNotIn("suma_budzetow", {r for p in wynik["nowe"] for r in p["reguly"]})
        # Ruch - bon (B1) ma otwartą decyzję d4 do 19.12: bez propozycji
        self.assertNotIn("strona_docelowa", nowe)
        self.assertNotIn("czas_odpowiedzi", nowe)            # brak_danych
        # priorytet i limit 3 czekających
        czeka = sorted((p for p in wynik["nowe"] if p["stan"] == "czeka"), key=lambda p: p["priorytet"])
        self.assertEqual(len(czeka), 3)
        self.assertEqual([p["priorytet"] for p in czeka], [1, 2, 3])
        self.assertEqual(czeka[0]["regula"], "follow_up")
        self.assertTrue(all(p["stan"] == "kolejka" and p["priorytet"] > 3 for p in wynik["nowe"] if p not in czeka))
        for p in wynik["nowe"]:
            self.assertTrue(p["id"].startswith("p"))
            self.assertEqual(p["zrodlo_prop"], "kontrola")
            self.assertRegex(p["dlaczego_teoria"], r"^(wiedza/|próg z kursu)")
            self.assertTrue(p["co"] and p["dlaczego_rynek"] and p["oczekiwany_efekt"])
            self.assertIsInstance(p["zgodnosc"], list)
        self.bez_myslnikow(self.dane()["propozycje"])

    def test_powtorne_uruchomienie_nie_dubluje(self):
        n = len(self.zapisz_propozycje(T12)["nowe"])
        wynik = self.zapisz_propozycje(T12)
        self.assertEqual((wynik["nowe"], wynik["zmienione"], wynik["wygasle"]), ([], [], []))
        self.assertEqual(len(self.dane()["propozycje"]), n)
        dane = self.dane()
        nowe, zm, wyg = decyzje.propozycje(dane, self.kontrola(T12), None, self.profil, self.kurs, T12)
        self.assertEqual((nowe, zm, wyg), ([], [], []))

    def test_wygasanie_15_12_20_15(self):
        self.zapisz_propozycje(T12)
        przed = {p["regula"]: p["id"] for p in self.dane()["propozycje"]}
        wynik = self.zapisz_propozycje(T20)
        # Wiadomości - Cisza włączona 16:19 (decyzja d8 do 22.12), Formularz - Cisza zmieniony 16:26 (d9 do 21.12)
        self.assertIn(przed["kanal_wylaczony"], wynik["wygasle"])
        self.assertIn(przed["koszt_kontaktu"], wynik["wygasle"])
        self.assertNotIn(przed["follow_up"], wynik["wygasle"])
        dane = self.dane()
        kw = [p for p in dane["propozycje"] if p["id"] == przed["kanal_wylaczony"]][0]
        self.assertEqual(kw["stan"], "wygasla")
        self.assertIn("d8", kw["uwagi"])
        # suma 66 zł (32% ponad limit): czerwona, teraz jest propozycja grupy budżet
        bud = [p for p in wynik["nowe"] if p["klucz"].startswith("budzet|")]
        self.assertEqual(len(bud), 1)
        self.assertIn("66 zł", bud[0]["dlaczego_rynek"])
        self.assertLessEqual(sum(1 for p in dane["propozycje"] if p["stan"] == "czeka"), 3)
        # kiedy = chwila powstania (nie zmienia się przy aktualizacji)
        dom = [p for p in dane["propozycje"] if p["id"] == przed["follow_up"]][0]
        self.assertEqual(dom["kiedy"], "2026-12-15T12:00")

    def test_zielona_regula_wygasza(self):
        self.zapisz_propozycje(T12)
        dane = self.dane()
        p = self.propozycja("kanal_wylaczony", dane)
        wynik = self.kontrola(T12)
        for w in wynik["wyniki"]:
            if w["id"] in ("kanal_wylaczony", "brak_kontaktow"):
                w["swiatlo"] = "zielone"
        nowe, zm, wyg = decyzje.propozycje_z_kontroli(dane, wynik, T12)
        self.assertEqual(wyg, [p["id"]])
        self.assertEqual(p["stan"], "wygasla")
        self.assertIn("zielona", p["uwagi"])

    @mock.patch.object(decyzje, "LIMIT_CZEKA", 3)       # kolejka sprawdzana przy limicie z rundy 5
    def test_wygasa_po_7_dniach_i_kolejka_wchodzi(self):
        self.zapisz_propozycje(T12)
        dane = self.dane()
        stara = self.propozycja("follow_up", dane)
        stara["kiedy"] = "2026-12-08T12:00"
        kolejka = [p for p in dane["propozycje"] if p["stan"] == "kolejka"]
        self.assertTrue(kolejka)
        nowe, zm, wyg = decyzje.scal_propozycje(dane, [], [], self.profil, self.kurs, T12)
        self.assertEqual(wyg, [stara["id"]])
        self.assertIn("bez decyzji", stara["uwagi"])
        self.assertEqual(sum(1 for p in dane["propozycje"] if p["stan"] == "czeka"), 3)
        self.assertIn(kolejka[0]["id"], zm)
        self.assertEqual(kolejka[0]["stan"], "czeka")

    @mock.patch.object(decyzje, "LIMIT_CZEKA", 3)       # kolejka sprawdzana przy limicie z rundy 5
    def test_scal_z_rynkiem_zgodnosc_i_sprzecznosci(self):
        dane = self.dane()
        nk, _, _ = decyzje.propozycje_z_kontroli(dane, self.kontrola(T12), T12)

        def rynek(co, klucz, **pola):
            return dict({"kiedy": "2026-12-15T12:00", "zrodlo_prop": "konkurencja", "regula": None, "obiekt": None,
                         "klucz": klucz, "co": co, "dlaczego_teoria": "wiedza/zasady-sprzedaz.md, sekcja 2.3: oferta.",
                         "dlaczego_rynek": "Studio A: promocja -20% na wygłuszanie.", "miernik": "kontakty",
                         "zrodlo": "test"}, **pola)
        rabat = rynek("Daj rabat 20% na wygłuszanie, jak konkurencja.", "konkurencja|rabat")
        film = rynek("Nagraj film z pomiarem dB przed i po.", "konkurencja|film")
        wylacz = rynek("Wyłącz Wiadomości - Cisza i przenieś budżet do formularza.", "konkurencja|wylacz",
                       obiekt="Wiadomości - Cisza")
        nowe, zm, wyg = decyzje.scal_propozycje(dane, nk, [rabat, film, wylacz], self.profil, self.kurs, T12)
        klucze = [p["klucz"] for p in nowe]
        self.assertNotIn("konkurencja|rabat", klucze)          # łamie zasadę właściciela: nie powstaje
        self.assertIn("konkurencja|film", klucze)
        self.assertNotIn("konkurencja|wylacz", klucze)        # sprzeczna z „Włącz z powrotem Wiadomości” (wyższy)
        self.assertEqual(sum(1 for p in nowe if p["stan"] == "czeka"), 3)
        self.assertEqual([p["priorytet"] for p in sorted(nowe, key=lambda p: p["priorytet"])],
                         list(range(1, len(nowe) + 1)))
        self.assertEqual([p for p in nowe if p["klucz"] == "konkurencja|film"][0]["stan"], "kolejka")

    def test_kanal_przy_otwartej_decyzji_i_laczenie(self):
        # 15.12 20:15: d8 (włączyć Wiadomości, ocena 22.12) otwarta: grupa kanał nie daje propozycji
        kand = decyzje.kandydaci_z_kontroli(self.dane(), self.kontrola(T20), T20)
        self.assertFalse([p for p in kand if p["klucz"].startswith("kanal|")], [p["klucz"] for p in kand])
        # dwie propozycje o tym samym działaniu („włącz Wiadomości”) łączą się w jedną
        dane = self.dane()
        teoria = "wiedza/zasady-rynku.md, zasada 4: kanał."
        a = {"kiedy": "2026-12-15T12:00", "zrodlo_prop": "kontrola", "regula": "kanal_wylaczony",
             "reguly": ["kanal_wylaczony"], "obiekt": "Wiadomości - Cisza", "klucz": "kanal|wiadomosci - cisza",
             "co": "Włącz z powrotem Wiadomości - Cisza.", "dlaczego_teoria": teoria, "zrodlo": "t"}
        b = dict(a, regula="rozproszenie", reguly=["rozproszenie"], obiekt=None, klucz="budzet|",
                 co="Zdecyduj, czy zostawić jedną kampanię kontaktową: zostaw Wiadomości - Cisza, która dawała kontakty;"
                    " jest wyłączona: najpierw włącz ją ponownie.")
        nowe, zm, wyg = decyzje.scal_propozycje(dane, [a, b], [], self.profil, self.kurs, T12)
        self.assertEqual(len(nowe), 1, [p["klucz"] for p in nowe])
        self.assertEqual(nowe[0]["reguly"], ["kanal_wylaczony", "rozproszenie"])

    def test_sprzecznosci_intencji(self):
        dane = self.dane()
        stan_k = {R.K(n): (n, s) for n, s in rejestr.stan_kampanii(dane, T12).items()}

        def intencje(co, obiekt=None):
            return decyzje._intencje(dane, {"co": co, "obiekt": obiekt}, stan_k)
        wl = intencje("Włącz z powrotem Wiadomości - Cisza.")
        self.assertTrue(decyzje._sprzeczne(dane, wl, intencje("Wyłącz Wiadomości - Cisza.")))
        self.assertTrue(decyzje._sprzeczne(dane, wl, intencje("Zostaw jedną kampanię kontaktową: zostaw Formularz "
                                                              "- Cisza.")))
        self.assertFalse(decyzje._sprzeczne(dane, wl, intencje("Zostaw jedną kampanię kontaktową: zostaw "
                                                               "Wiadomości - Cisza.")))
        self.assertFalse(decyzje._sprzeczne(dane, wl, intencje("Włącz z powrotem Wiadomości - Cisza. Nie wyłączaj "
                                                               "kanału z kontaktami.", "Wiadomości - Cisza")))
        self.assertTrue(decyzje._sprzeczne(dane, intencje("Formularz - Cisza z 12 na 15 zł dziennie."),
                                           intencje("Formularz - Cisza z 42 na 30 zł dziennie.")))


class TestSymulacja(SS):
    """Kontrole 10-15.12 (7:00 i 15:00, potem 15.12 20:15) na danych widocznych w danej chwili (jak sym.py
    weryfikacji): najwyżej 3 czekające, bez sprzeczności, rozproszenie wskazuje wiadomości."""

    @staticmethod
    def widoczne(surowe, teraz):
        d = json.loads(json.dumps(surowe))

        def le(t):
            t = R.parse(t)
            return t is not None and t <= teraz
        d["zdarzenia"] = [z for z in d["zdarzenia"] if le(z["kiedy"])]
        d["wskazniki"] = [w for w in d["wskazniki"] if le(w["do"])]
        d["tresci"] = [w for w in d["tresci"] if le(w["kiedy"])]
        d["decyzje"] = [x for x in d["decyzje"] if le(x["kiedy"])]
        if teraz < datetime.datetime(2026, 12, 15, 20, 10):
            for x in d["decyzje"]:
                if x["id"] in ("d5", "d6"):
                    x["wynik"] = None
        leady = []
        for lead in d["leady"]:
            if not le(lead.get("pierwszy_kontakt")):
                continue
            lead["etapy"] = [e for e in lead.get("etapy") or [] if le(e.get("kiedy"))]
            for k in ("pierwsza_odpowiedz", "ostatnia_wiadomosc"):
                if lead.get(k) and not le(lead[k]):
                    lead[k] = None
            leady.append(lead)
        d["leady"] = leady
        return d

    def test_symulacja_10_15_12(self):
        terminy = [datetime.datetime(2026, 12, dz, h, 0) for dz in range(10, 16) for h in (7, 15)] + [T20]
        dzienne = {}
        for teraz in terminy:
            stary = self.dane()
            nowe = self.widoczne(self.surowe, teraz)
            nowe["propozycje"] = stary["propozycje"]
            nowe["decyzje"] += [x for x in stary["decyzje"] if x.get("propozycja")]
            nowe["licznik"] = stary.get("licznik") or {}
            self.r.zapisz(PID, nowe)
            kod, blad, _ = decyzje.zapisz_propozycje(self.r, PID, self.kontrola(teraz), teraz, None,
                                                     self.profil, self.kurs)
            self.assertEqual(kod, 200, blad)
            dane = self.dane()
            czeka = [p for p in dane["propozycje"] if p["stan"] == "czeka"]
            self.assertLessEqual(len(czeka), 3, teraz)
            dzienne[teraz.strftime("%d.%m %H:%M")] = len(czeka)
            stan_k = {R.K(n): (n, s) for n, s in rejestr.stan_kampanii(dane, teraz).items()}
            intencje = [(p, decyzje._intencje(dane, p, stan_k)) for p in czeka]
            for i, (p, a) in enumerate(intencje):
                for q, b in intencje[i + 1:]:
                    self.assertIsNone(decyzje._sprzeczne(dane, a, b), (teraz, p["co"], q["co"]))
            for p in czeka:
                if p["regula"] == "rozproszenie" and "zostaw" in p["co"]:
                    self.assertIn("zostaw Wiadomości - Cisza", p["co"])
                if "suma_budzetow" in p["reguly"]:
                    w = [x for x in self.kontrola(teraz)["wyniki"] if x["id"] == "suma_budzetow"][0]
                    self.assertEqual(w["swiatlo"], "czerwone", teraz)
            # jedna propozycja na działanie: reguły domknięcia nigdy w osobnych czekających
            self.assertLessEqual(sum(1 for p in czeka if set(p["reguly"]) & set(decyzje.GRUPY["domkniecie"])), 1)
            if teraz == datetime.datetime(2026, 12, 11, 15, 0):      # właściciel przyjmuje najważniejszą
                kod, blad, _ = decyzje.zapisz_odpowiedz(self.r, PID, min(czeka, key=lambda p: p["priorytet"])["id"],
                                                        teraz, profil=self.profil, kurs=self.kurs)
                self.assertEqual(kod, 200, blad)
        self.assertTrue(all(0 < n <= 3 for n in dzienne.values()), dzienne)
        # ocena przyjętej decyzji (szkice do leadów) na 22.12: bez oceny skutku, póki nie wiadomo, czy wykonana;
        # oględziny leada #1 (spoza decyzji) się nie liczą, więc nigdy „zadziałała” 0 → 1
        kod, blad, oceny = decyzje.zapisz_oceny(self.r, PID, T22)
        self.assertEqual(kod, 200, blad)
        for d in self.dane()["decyzje"]:
            o = d.get("ocena")
            if o and o["swiatlo"] == "zielone":
                pole = "ogledziny" if d.get("miernik") == "ogledziny" else "kontakty"
                self.assertGreaterEqual(o["przed"][pole] + o["po"][pole], 3, d)
        przyjeta = [d for d in self.dane()["decyzje"] if d.get("propozycja")][0]
        self.assertEqual(przyjeta["ocena"]["swiatlo"], "zolte")
        self.assertIn("Nie wiem, czy wykonana", przyjeta["ocena"]["zdanie"])
        self.assertNotIn("#1,", przyjeta["ocena"]["zdanie"])
        # drugi zapis tych samych ocen: nic się nie zmienia
        self.assertEqual(decyzje.zapisz_oceny(self.r, PID, datetime.datetime(2026, 12, 22, 13, 0))[2], [])


# ---------------------------------------------------------------- przyjęcie i odrzucenie

class TestPrzyjmijOdrzuc(SS):
    def test_przyjmij_tworzy_decyzje_i_zgodnosc(self):
        self.zapisz_propozycje(T12)
        p = self.propozycja("koszt_kontaktu")
        dane = self.dane()
        d, p2 = decyzje.przyjmij(dane, p["id"], T12, profil=self.profil, kurs=self.kurs)
        self.assertEqual(self.dane(), dane)                       # przyjmij niczego nie zapisuje
        self.assertEqual(d["id"], "d11")
        self.assertEqual((d["kto"], d["propozycja"], d["obiekt"], d["miernik"]),
                         ("właściciel", p["id"], "Formularz - Cisza", "koszt_kontaktu"))
        self.assertEqual(d["sprawdzic_po"], "2026-12-22T12:00")
        self.assertEqual(d["co"], p["co"])
        self.assertIsInstance(d["zgodnosc"], list)
        self.assertEqual((p2["stan"], p2["decyzja"], p2["odpowiedz_kiedy"]), ("przyjeta", "d11", "2026-12-15T12:00"))
        # zapis pod jedną blokadą
        kod, blad, x = decyzje.zapisz_odpowiedz(self.r, PID, p["id"], T12, profil=self.profil, kurs=self.kurs,
                                                co="Formularz - Cisza z 12 na 15 zł dziennie.",
                                                sprawdzic_po="2026-12-21")
        self.assertEqual(kod, 200, blad)
        zapisana = self.decyzja(x["decyzja"]["id"])
        self.assertEqual(zapisana["sprawdzic_po"], "2026-12-21")
        self.assertEqual(zapisana["co"], "Formularz - Cisza z 12 na 15 zł dziennie.")
        self.assertIn("Zmienione przy przyjęciu", zapisana["uwagi"])
        # 12 → 15 zł to +25%: ostrzeżenie z zasady 20% (zasady-meta.md, reguła 7)
        self.assertTrue(any("reguła 7" in z["zrodlo"] and "+25%" in z["uwaga"] for z in zapisana["zgodnosc"]))
        pz = [q for q in self.dane()["propozycje"] if q["id"] == p["id"]][0]
        self.assertEqual((pz["stan"], pz["decyzja"]), ("przyjeta", zapisana["id"]))
        # drugi raz: 409; nieznana: 404
        self.assertEqual(decyzje.zapisz_odpowiedz(self.r, PID, p["id"], T12)[0], 409)
        self.assertEqual(decyzje.zapisz_odpowiedz(self.r, PID, "p999", T12)[0], 404)
        with self.assertRaises(decyzje.Blad) as e:
            decyzje.przyjmij(self.dane(), p["id"], T12)
        self.assertEqual(e.exception.kod, 409)
        # kolejna kontrola nie tworzy tej samej propozycji (decyzja przed oceną)
        wynik = self.zapisz_propozycje(datetime.datetime(2026, 12, 15, 13, 0))
        self.assertNotIn(p["klucz"], [q["klucz"] for q in wynik["nowe"]])
        self.bez_myslnikow(self.dane()["decyzje"][-1])

    def test_odrzuc(self):
        self.zapisz_propozycje(T12)
        p = self.propozycja("kanal_wylaczony")
        with self.assertRaises(decyzje.Blad) as e:
            decyzje.odrzuc(self.dane(), p["id"], T12, " ")
        self.assertEqual(e.exception.kod, 400)
        kod, blad, x = decyzje.zapisz_odpowiedz(self.r, PID, p["id"], T12, przyjac=False,
                                                powod="Formularz ma dostać tydzień.")
        self.assertEqual(kod, 200, blad)
        d = x["decyzja"]
        self.assertTrue(d["co"].startswith("Nie robić: Włącz z powrotem"))
        self.assertEqual(d["dlaczego"], "Formularz ma dostać tydzień.")
        self.assertIsNone(d["sprawdzic_po"])
        self.assertEqual(d["zgodnosc"][0]["zrodlo"].split(";")[0], "wiedza/zasady-rynku.md, Czego nie robić 1 i zasada 4")
        pz = [q for q in self.dane()["propozycje"] if q["id"] == p["id"]][0]
        self.assertEqual((pz["stan"], pz["powod_odrzucenia"]), ("odrzucona", "Formularz ma dostać tydzień."))
        # odrzucona w ostatnich 7 dniach: nie wraca przy kolejnej kontroli
        wynik = self.zapisz_propozycje(datetime.datetime(2026, 12, 15, 15, 0))
        self.assertNotIn(p["klucz"], [q["klucz"] for q in wynik["nowe"]])


# ---------------------------------------------------------------- zgodność z wiedzą

class TestZgodnosc(SS):
    def zg(self, co, kiedy="2026-12-16T10:00", profil=None, **pola):
        d = dict({"kiedy": kiedy, "co": co}, **pola)
        ctx = kontrola.kontekst(self.dane(), profil if profil is not None else self.profil, self.kurs, kiedy)
        return decyzje.zgodnosc(d, ctx)

    def test_prawdziwe_decyzje(self):
        dane = self.dane()
        z6 = decyzje.zgodnosc(self.decyzja("d6", dane), self.ctx(T20, dane))
        self.assertTrue(any("+250%" in z["uwaga"] and z["zrodlo"].startswith("wiedza/zasady-meta.md, reguła 7")
                            for z in z6), z6)
        # wyłączenie promowania elastomeru nie jest przypisane do Formularz - Cisza
        self.assertFalse(any("Nie wyłączaj" in z["zasada"] for z in z6))
        z5 = decyzje.zgodnosc(self.decyzja("d5", dane), self.ctx(T20, dane))
        self.assertTrue(any(z["zasada"].startswith("Nie wyłączaj kanału") and "Wiadomości - Cisza" in z["uwaga"]
                            and "Czego nie robić 1" in z["zrodlo"] for z in z5), z5)
        # suma budżetów: ostrzeżenie dostaje d7 (włączenie elastomeru podnosi sumę do 81 zł), nie d8 (powrót kanału,
        # który dawał kontakty: zasady-rynku.md, zasada 4)
        z8 = decyzje.zgodnosc(self.decyzja("d8", dane), self.ctx(T20, dane))
        self.assertFalse(any("Suma" in z["zasada"] for z in z8), z8)
        z7 = decyzje.zgodnosc(self.decyzja("d7", dane), self.ctx(T20, dane))
        self.assertTrue(any("81 zł" in z["uwaga"] and "limit 50 zł" in z["uwaga"] for z in z7), z7)
        self.assertTrue(any("reguła 17" in z["zrodlo"] for z in z7), z7)      # „promowanie” = boost
        z9 = decyzje.zgodnosc(self.decyzja("d9", dane), self.ctx(T20, dane))
        self.assertTrue(any("-64%" in z["uwaga"] for z in z9))
        self.assertFalse(any("Suma" in z["zasada"] for z in z9))           # zmniejszenie sumy
        z3 = decyzje.zgodnosc(self.decyzja("d3", dane), self.ctx(T20, dane))
        self.assertFalse(any("rabat" in z["zasada"].lower() for z in z3), z3)   # wyjątek ŚWIĘTA z profilu
        z2 = decyzje.zgodnosc(self.decyzja("d2", dane), self.ctx(T20, dane))
        self.assertEqual([z for z in z2 if "rabat" in z["zasada"].lower()], [])  # zakaz rabatów to nie rabat
        self.bez_myslnikow([z6, z5, z8, z9])

    def test_rabaty_i_wyjatki(self):
        z = self.zg("Rabat 15% na ceramikę dla nowych klientów.")
        r = [x for x in z if "rabat" in x["zasada"].lower()]
        self.assertEqual(len(r), 1, z)
        self.assertIn("zasady właściciela w profilu", r[0]["zrodlo"])
        self.assertIn("wiedza/zasady-sprzedaz.md", r[0]["zrodlo"])
        self.assertIn("ŚWIĘTA", r[0]["uwaga"])
        self.assertEqual(self.zg("Kod ŚWIĘTA -10% także w reklamie formularza."), [])
        po_terminie = self.zg("Kod ŚWIĘTA -10% w styczniu.", kiedy="2027-01-05")
        self.assertTrue(any("31.12.2026" in x["uwaga"] for x in po_terminie), po_terminie)
        self.assertEqual(self.zg("Bezpłatne oględziny i odsłuch auta w reklamie."), [])   # zasady-meta.md, reguła 8
        darmowy = "Darmowy odbiór auta przy zleceniu od 1 000 zł."
        bez_wyjatku = dict(self.profil, zasady_wlasciciela=[
            z for z in self.profil["zasady_wlasciciela"] if "odbiór" not in z])
        self.assertTrue(any("darmowy" in x["uwaga"] for x in self.zg(darmowy, profil=bez_wyjatku)))
        profil = self.profil   # profil S&S ma wyjątek „darmowy odbiór auta przy zleceniu od 1 000 zł”
        self.assertEqual(self.zg(darmowy, profil=profil), [])
        self.assertEqual(self.zg("Darmowego odbioru auta nie ograniczamy kwotą.", profil=profil), [])
        bez_profilu = self.zg("Gratis: wosk do każdego pakietu.", profil={})
        self.assertEqual(bez_profilu[0]["zrodlo"].split(";")[0], "wiedza/zasady-sprzedaz.md, sekcja 2.2 (Obiekcje) i sekcja 5 pkt 4")

    def test_przypadki_z_weryfikacji(self):
        z = self.zg("Agent ma odpisać klientom #4 i #7.")
        self.assertTrue(any(decyzje.ZR_WLASCICIEL in x["zrodlo"] and "klient" in x["zasada"] for x in z), z)
        self.assertEqual(self.zg("Wyślij szkice #4 i #7 (szkice przygotowuje agent, wysyła tylko właściciel)."), [])
        z = self.zg("Agent ma zmienić budżet Formularz - Cisza na 20 zł.")
        self.assertTrue(any("tylko odczyt" in x["zasada"] for x in z), z)
        z = self.zg("Zwiększ budżet o 50%.")
        self.assertTrue(any("+50%" in x["uwaga"] and "reguła 7" in x["zrodlo"] for x in z), z)
        z = self.zg("Formularz - Cisza: zmniejsz budżet o 10%.")
        self.assertFalse(any("20%" in x["zasada"] for x in z), z)
        z = self.zg("Kod ŚWIĘTA -10% także na pakiety 05.")
        r = [x for x in z if "rabat" in x["zasada"].lower()]
        self.assertEqual(len(r), 1, z)
        self.assertIn("bez łączenia z pakietami", r[0]["uwaga"])
        z = self.zg("Promowanie elastomeru 30 zł dziennie włączone.")
        self.assertTrue(any("reguła 17" in x["zrodlo"] for x in z), z)
        self.bez_myslnikow(z)

    def test_nowa_kampania_boost_martwy_okres(self):
        z = self.zg("Nowa kampania na ceramikę, 10 zł dziennie.", kiedy="2026-12-16T10:00")
        self.assertTrue(any("1 kampania" in x["zasada"] and "reguła 5" in x["zrodlo"] for x in z), z)
        self.assertTrue(any("reguła 17" in x["zrodlo"] for x in self.zg("Promuj post z filmem o wygłuszaniu.")))
        z = self.zg("Formularz - Cisza bez zmian do oceny.", kiedy="2026-12-20T10:00", sprawdzic_po="2026-12-27")
        m = [x for x in z if "martwym" in x["zasada"]]
        self.assertEqual(len(m), 1, z)
        self.assertIn("24-27.12", m[0]["uwaga"])
        self.assertTrue(m[0]["zrodlo"].startswith("wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 5"))
        self.assertEqual(self.zg("Nie robić: włączyć nową kampanię z rabatem."), [])

    def test_odwolania_do_wiedzy_istnieja(self):
        """Każde odwołanie w zgodności wskazuje istniejący plik wiedzy i istniejący punkt (sprawdzone w treści)."""
        tresc = {}
        for n in os.listdir(WIEDZA):
            with open(os.path.join(WIEDZA, n), encoding="utf-8") as f:
                tresc[n] = f.read()
        reg = tresc["zasady-meta.md"].split("## 2.")[0]
        for nr in (5, 7, 17, 19):
            self.assertRegex(reg, r"\n%d\. \*\*" % nr)
        self.assertIn("8. **Oferta niskiego ryzyka", reg)
        nie = tresc["zasady-rynku.md"].split("## Czego nie robić")[1]
        self.assertIn("1. **Nie wyłączać kanału", nie)
        self.assertIn("6. **Nie rozdrabniać budżetu", nie)
        self.assertIn("5. **Święta (24-27.12) to martwy okres", tresc["meta-jak-to-dziala.md"].split("## 4.")[0])
        self.assertIn("4. **Budżet się rozjeżdża", tresc["meta-jak-to-dziala.md"])
        self.assertIn("19. **Skup się na 1-2 kanałach", tresc["zasady-sprzedaz.md"])
        sp = tresc["zasady-sprzedaz.md"]
        self.assertIn("Nigdy obniżka tej samej usługi", sp.split("### 2.2.")[1].split("### 2.3.")[0])
        self.assertIn("4. **\"Klienci premium reagują na promocje.\"**", sp.split("## 5. Mity")[1])
        self.assertIn("bez rabatów", tresc["zasady-meta.md"].split("### 3.2")[1].split("### 3.3")[0])
        for zr in (decyzje.ZR_BUDZET, decyzje.ZR_SUMA, decyzje.ZR_ROZPROSZENIE, decyzje.ZR_BOOST, decyzje.ZR_RABAT,
                   decyzje.ZR_KANAL, decyzje.ZR_MARTWY):
            for plik in re.findall(r"wiedza/([\w-]+\.md)", zr):
                self.assertIn(plik, tresc)


# ---------------------------------------------------------------- ocena decyzji

class TestOcena(SS):
    def test_decyzja_15_12_bez_nowych_danych(self):
        dane = self.dane()
        d8 = self.decyzja("d8", dane)                          # Włączyć z powrotem Wiadomości - Cisza, 15.12 16:19
        o = decyzje.ocena_decyzji(dane, d8, T22)
        self.assertEqual(o["swiatlo"], "brak_danych", o)
        self.assertIn("15.12 20:10", o["zdanie"])
        self.assertIn("Uzupełnij rejestr", o["zdanie"])
        self.assertEqual(o["po"]["kontakty"], 0)
        self.assertEqual(o["kiedy"], "2026-12-22T12:00")
        wcz = decyzje.ocena_decyzji(dane, d8, datetime.datetime(2026, 12, 18, 9, 0))
        self.assertEqual(wcz["swiatlo"], "za_wczesnie")
        self.assertIn("22.12", wcz["zdanie"])
        self.assertIsNone(rejestr.waliduj("decyzje", dict(d8, ocena=o))[1])
        self.bez_myslnikow([o, wcz])

    def test_wylaczenie_wiadomosci_10_12(self):
        dane = self.dane()
        o = decyzje.ocena_decyzji(dane, self.decyzja("d5", dane), T22)
        self.assertEqual(o["swiatlo"], "czerwone", o)
        self.assertEqual(o["po"]["kontakty"], 0)
        self.assertGreater(o["przed"]["kontakty"], 0)
        self.assertTrue(o["zdanie"].startswith("Kontakty (Wiadomości - Cisza): "))
        self.assertTrue(o["zdanie"].endswith("Nie zadziałała."))

    def test_zasady_i_wykonanie_do_oznaczenia(self):
        dane = self.dane()
        for i in ("d1", "d2"):                                 # budżet miesięczny, bez gratisów: zasady
            o = decyzje.ocena_decyzji(dane, self.decyzja(i, dane), T22)
            self.assertEqual((o["swiatlo"], o["zdanie"]), ("nie_dotyczy", "Zasada, nie działanie: bez oceny skutku."))
            self.assertIsNone(rejestr.waliduj("decyzje", dict(self.decyzja(i, dane), ocena=o))[1])
        self.assertFalse(decyzje.zasada_nie_dzialanie(dane, self.decyzja("d9", dane)))
        self.assertFalse(decyzje.zasada_nie_dzialanie(dane, {"kiedy": "2026-12-16", "co": "Bez zmian: wyłącz "
                                                                                       "Formularz - Cisza."}))
        kod, blad, _ = decyzje.zapisz_oceny(self.r, PID, datetime.datetime(2026, 12, 20, 12, 0))
        self.assertEqual(kod, 200, blad)
        d = self.dane()
        self.assertEqual(self.decyzja("d1", d)["ocena"]["swiatlo"], "nie_dotyczy")
        self.assertNotIn("wykonanie", self.decyzja("d1", d))
        d4 = self.decyzja("d4", d)                             # reklama bonów: rejestr nie potwierdza wykonania
        self.assertTrue(d4["ocena"]["zdanie"].startswith("Nie wiem, czy wykonana"))
        self.assertEqual(d4["wykonanie"], {"stan": "czeka", "kiedy": None, "zrodlo": "rejestr"})
        self.assertEqual(self.decyzja("d8", d)["wykonanie"]["kiedy"], "2026-12-15T16:19")

    def test_zapisz_oceny(self):
        kod, blad, oceny = decyzje.zapisz_oceny(self.r, PID, T22)
        self.assertEqual(kod, 200, blad)
        ids = {x["id"] for x in oceny}
        self.assertIn("d8", ids)
        self.assertIn("d9", ids)
        self.assertNotIn("d5", ids)            # ma wynik: zamknięta
        self.assertEqual(self.decyzja("d8")["ocena"]["swiatlo"], "brak_danych")
        przed = os.stat(self.r.sciezka(PID)).st_mtime_ns
        self.assertEqual(decyzje.zapisz_oceny(self.r, PID, T22), (204, None, []))     # bez zmian: bez zapisu
        self.assertEqual(os.stat(self.r.sciezka(PID)).st_mtime_ns, przed)


class TestOcenaSyntetyczna(Baza):
    def dane(self, po_rozmowy=3, po_wydane=50.0):
        k = {"nazwa": "Wiadomości - Test", "kanal": "meta", "cel": "rozmowy", "start": "2026-12-01",
             "budzet_dzienny": 7, "stan": "wl", "zrodlo": "test"}
        mig = [{"od": "2026-12-09T10:00", "do": "2026-12-16T10:00", "kanal": "meta", "poziom": "kampania",
                "obiekt": "Wiadomości - Test", "wydane": 50, "rozmowy": 0, "zrodlo": "test"},
               {"od": "2026-12-16T10:00", "do": "2026-12-23T10:00", "kanal": "meta", "poziom": "kampania",
                "obiekt": "Wiadomości - Test", "wydane": po_wydane, "rozmowy": po_rozmowy, "zrodlo": "test"}]
        leady = [{"id": "#%d" % (i + 1), "kanal": "meta", "zrodlo": "wiadomosci", "kampania": "Wiadomości - Test",
                  "pierwszy_kontakt": "2026-12-1%dT12:00" % (7 + i), "etap": "zapytanie"} for i in range(po_rozmowy)]
        kod, blad, _ = self.r.zasil(PID, {"kampanie": [k], "wskazniki": mig, "leady": leady})
        self.assertEqual(kod, 200, blad)
        return self.r.wczytaj(PID)

    WYK = {"stan": "wykonana", "kiedy": "2026-12-16T10:00", "zrodlo": "wlasciciel"}

    def test_zadzialala(self):
        dane = self.dane()
        d = {"kiedy": "2026-12-16T10:00", "co": "Nowy przekaz w Wiadomości - Test.", "obiekt": "Wiadomości - Test",
             "miernik": "kontakty", "sprawdzic_po": "2026-12-23", "wykonanie": self.WYK}
        o = decyzje.ocena_decyzji(dane, d, datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(o["swiatlo"], "zielone")
        self.assertEqual(o["zdanie"], "Kontakty (Wiadomości - Test): 0 w 7 dni przed, 3 w 7 dni po. Zadziałała.")
        k = decyzje.ocena_decyzji(dane, dict(d, miernik="koszt_kontaktu"), datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(k["swiatlo"], "zielone")
        self.assertIn("brak kontaktów w 7 dni przed, 16,67 zł w 7 dni po", k["zdanie"])
        w = decyzje.ocena_decyzji(dane, dict(d, miernik="wydane"), datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(w["swiatlo"], "zolte")
        self.assertTrue(w["zdanie"].endswith("Bez zmiany."))
        # niewykonana według właściciela i nieznane wykonanie: bez oceny skutku
        bez = decyzje.ocena_decyzji(dane, dict(d, wykonanie=None), datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(bez["swiatlo"], "zolte")
        self.assertTrue(bez["zdanie"].startswith("Nie wiem, czy wykonana"))
        nie = dict(d, wykonanie={"stan": "niewykonana", "kiedy": None, "zrodlo": "wlasciciel"})
        self.assertIn("Niewykonana", decyzje.ocena_decyzji(dane, nie, datetime.datetime(2026, 12, 23, 12, 0))["zdanie"])
        # przed terminem: za wcześnie
        self.assertEqual(decyzje.ocena_decyzji(dane, d, datetime.datetime(2026, 12, 20))["swiatlo"], "za_wczesnie")

    def test_minimalna_proba_i_leady_z_decyzji(self):
        dane = self.dane(po_rozmowy=1)
        d = {"kiedy": "2026-12-16T10:00", "co": "x", "obiekt": "Wiadomości - Test", "miernik": "kontakty",
             "wykonanie": self.WYK}
        o = decyzje.ocena_decyzji(dane, d, datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(o["swiatlo"], "zolte")                       # 0 → 1: za mało, nie „zadziałała”
        self.assertTrue(o["zdanie"].endswith("Za mało danych, by ocenić."))
        # leady wymienione w decyzji: liczy się tylko #5 (bez kontaktu po decyzji), nie #1
        d2 = dict(d, obiekt=None, co="Odpisz #5 z ceną i terminem.")
        o2 = decyzje.ocena_decyzji(dane, d2, datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(o2["po"]["kontakty"], 0)
        self.assertTrue(o2["zdanie"].startswith("Kontakty (#5): "), o2["zdanie"])
        # bez obiektu i numerów: cały marketing
        o3 = decyzje.ocena_decyzji(dane, dict(d, obiekt=None, co="Nowe zdjęcia w reklamach."),
                                   datetime.datetime(2026, 12, 23, 12, 0))
        self.assertIn("(cały marketing)", o3["zdanie"])

    def test_okno_po_od_wykonania_i_3_dni(self):
        dane = self.dane()
        dane["zdarzenia"] = [{"kiedy": "2026-12-16T10:00", "obiekt": "Wiadomości - Test", "pole": "budzet_dzienny",
                              "z": 7, "na": 8, "kto": "właściciel"}]
        d = {"kiedy": "2026-12-12T10:00", "co": "Wiadomości - Test z 7 na 8 zł dziennie.", "miernik": "kontakty",
             "obiekt": "Wiadomości - Test"}
        # zmiana 4 dni po decyzji: nie potwierdza jej (dopasowanie do 3 dni)
        self.assertEqual(decyzje.wykonanie(dane, d, datetime.datetime(2026, 12, 23))["stan"], "czeka")
        d2 = dict(d, kiedy="2026-12-14T10:00")
        self.assertEqual(decyzje.wykonanie(dane, d2, datetime.datetime(2026, 12, 23))["kiedy"], "2026-12-16T10:00")
        o = decyzje.ocena_decyzji(dane, d2, datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(o["po"]["od"], "2026-12-16T10:00")    # okno „po” od wykonania
        self.assertEqual(o["przed"]["do"], "2026-12-14T10:00")

    def test_wykonanie_z_rejestru(self):
        dane = self.dane()
        dane["zdarzenia"] = [{"kiedy": "2026-12-16T11:00", "obiekt": "Wiadomości - Test", "pole": "budzet_dzienny",
                              "z": 7, "na": 8, "kto": "właściciel"}]
        d = {"kiedy": "2026-12-16T10:00", "co": "Wiadomości - Test z 7 na 8 zł dziennie."}
        self.assertEqual(decyzje.wykonanie(dane, d, datetime.datetime(2026, 12, 17)),
                         {"stan": "wykonana", "kiedy": "2026-12-16T11:00", "zrodlo": "rejestr"})
        self.assertEqual(decyzje.wykonanie(dane, dict(d, co="Wyłącz Wiadomości - Test."), datetime.datetime(2026, 12, 17))
                         ["stan"], "czeka")
        self.assertEqual(decyzje.wykonanie(dane, dict(d, wykonanie=self.WYK, co="Wyłącz Wiadomości - Test."))["stan"],
                         "wykonana")

    def test_bez_zmiany_i_gorzej(self):
        dane = self.dane(po_rozmowy=0)
        d = {"kiedy": "2026-12-16T10:00", "co": "x", "obiekt": "Wiadomości - Test", "miernik": "kontakty",
             "wykonanie": self.WYK}
        o = decyzje.ocena_decyzji(dane, d, datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(o["swiatlo"], "zolte")
        d2 = dict(d, kiedy="2026-12-23T10:00")                 # po decyzji brak migawek
        o = decyzje.ocena_decyzji(dane, d2, datetime.datetime(2026, 12, 31, 12, 0))
        self.assertEqual(o["swiatlo"], "brak_danych")


# ---------------------------------------------------------------- historia i kierunek

def wpis(kiedy, c, z, g=1, reguly=None):
    return {"kiedy": kiedy, "swiatlo": "czerwone" if c else "zolte",
            "licz": {"czerwone": c, "zolte": z, "zielone": g, "brak_danych": 0}, "reguly": reguly or {}, "cele": {}}


class TestHistoria(Baza):
    def test_zapis_odczyt_limit(self):
        kat = decyzje.katalog_projektu(self.r, PID)
        self.assertEqual(decyzje.czytaj_historie(kat), [])
        for i in range(5):
            decyzje.dopisz_historie(kat, wpis("2026-12-1%dT07:00" % i, 5 - i, 2), limit=3)
        h = decyzje.czytaj_historie(kat)
        self.assertEqual([x["kiedy"] for x in h], ["2026-12-12T07:00", "2026-12-13T07:00", "2026-12-14T07:00"])
        decyzje.dopisz_historie(kat, wpis("2026-12-14T07:00", 0, 0), limit=3)          # ta sama chwila: zastępuje
        h = decyzje.czytaj_historie(kat)
        self.assertEqual(len(h), 3)
        self.assertEqual(h[-1]["licz"]["czerwone"], 0)
        sciezka = os.path.join(kat, decyzje.PLIK_HISTORII)
        self.assertEqual(stat.S_IMODE(os.stat(sciezka).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(kat).st_mode), 0o700)
        with open(sciezka, "a", encoding="utf-8") as f:
            f.write("{zły json\n")
        self.assertEqual(len(decyzje.czytaj_historie(kat)), 3)
        self.assertEqual(decyzje.dopisz_historie(kat, wpis("2026-12-15T07:00", 1, 1)), 4)
        with self.assertRaises(ValueError):
            decyzje.dopisz_historie(os.path.join(REPO, "szkice"), wpis("2026-12-15", 1, 1))

    def test_kierunek(self):
        h = [wpis("2026-12-08T07:00", 7, 5, reguly={"koszt_kontaktu": "czerwone", "suma_budzetow": "zolte"}),
             wpis("2026-12-08T15:00", 7, 4, reguly={"koszt_kontaktu": "czerwone", "suma_budzetow": "zolte"}),
             wpis("2026-12-12T07:00", 6, 5),
             wpis("2026-12-15T07:00", 5, 5, reguly={"koszt_kontaktu": "zolte", "suma_budzetow": "czerwone"})]
        k = decyzje.kierunek(h, datetime.datetime(2026, 12, 15, 8, 0))
        self.assertEqual(k["trend"], "lepiej")
        # wpis sprzed 7 dni: najnowszy nie później niż 8.12 8:00, czyli 8.12 7:00
        self.assertEqual(k["zdanie_reguly"], "Reguły lepiej niż 8.12 7:00: czerwone 7 → 5, żółte 5 → 5. Poprawa: "
                                             "koszt kontaktu na tle celu. Pogorszenie: suma budżetów dziennych na tle "
                                             "limitu.")
        self.assertEqual(k["zdanie"], k["zdanie_reguly"])
        self.assertEqual(k["zmiany"], [{"regula": "koszt_kontaktu", "z": "czerwone", "na": "zolte"},
                                       {"regula": "suma_budzetow", "z": "zolte", "na": "czerwone"}])
        self.assertEqual(k["punkty"], [{"dzien": "2026-12-08", "czerwone": 7, "zolte": 4, "zielone": 1},
                                       {"dzien": "2026-12-12", "czerwone": 6, "zolte": 5, "zielone": 1},
                                       {"dzien": "2026-12-15", "czerwone": 5, "zolte": 5, "zielone": 1}])
        self.assertEqual(decyzje.kierunek(h[:1], datetime.datetime(2026, 12, 15))["trend"], "za_malo_danych")
        self.assertEqual(decyzje.kierunek([wpis("2026-12-14T07:00", 2, 1), wpis("2026-12-15T07:00", 2, 3)],
                                          datetime.datetime(2026, 12, 15, 8, 0))["trend"], "gorzej")
        bz = decyzje.kierunek([wpis("2026-12-14T07:00", 2, 1), wpis("2026-12-15T07:00", 2, 1)],
                              datetime.datetime(2026, 12, 15, 8, 0))
        self.assertEqual((bz["trend"], bz["zdanie_reguly"]),
                         ("bez_zmian", "Reguły bez zmian od 14.12 7:00: czerwone 2, żółte 1."))
        # wpisy z przyszłości (po teraz) pomijane
        przed = decyzje.kierunek(h, datetime.datetime(2026, 12, 9))
        self.assertEqual(przed["trend"], "lepiej")          # 8.12 7:00 wobec 8.12 15:00: żółte 5 → 4
        self.assertIn("czerwone 7 → 7, żółte 5 → 4", przed["zdanie_reguly"])
        self.assertEqual(len(przed["punkty"]), 1)

    KURS = {"okres": {"od": "2026-12-01", "do": "2027-01-15"},
            "cele": [{"id": "c1", "nazwa": "Rozmowy i zapytania", "kpi": "rozmowy_zapytania", "kierunek": "min"},
                     {"id": "c2", "nazwa": "Oględziny", "kpi": "ogledziny", "kierunek": "min"},
                     {"id": "c8", "nazwa": "Koszt rozmowy", "kpi": "koszt_rozmowy", "kierunek": "max"},
                     {"id": "c4", "nazwa": "Opinie Google", "kpi": "opinie_google", "kierunek": "min"}]}

    @staticmethod
    def wc(kiedy, czerwone, cele, reguly=None):
        return dict(wpis(kiedy, czerwone, 1, reguly=reguly), cele=cele)

    def test_kierunek_z_celow_przyrost(self):
        h = [self.wc("2026-12-01T07:00", 1, {"c1": 0, "c2": 0, "c8": None}),
             self.wc("2026-12-08T07:00", 2, {"c1": 6, "c2": 0, "c8": 12.5, "c4": 1}, {"lejek": "zolte"}),
             self.wc("2026-12-15T07:00", 6, {"c1": 8, "c2": 1, "c8": 14, "c4": 9},
                     {"lejek": "zolte", "martwy_okres": "czerwone"})]
        k = decyzje.kierunek(h, datetime.datetime(2026, 12, 15, 8, 0), kurs=self.KURS)
        # cele narastające: przyrost 7 dni (2 rozmowy) wobec poprzednich 7 dni (6): gorzej, mimo że suma rośnie
        self.assertEqual([(c["id"], c["wczesniej"], c["teraz"], c["zmiana"]) for c in k["cele"]],
                         [("c1", 6, 2, "gorzej"), ("c2", 0, 1, "lepiej"), ("c8", 12.5, 14, "gorzej")])
        self.assertEqual(k["trend"], "gorzej")
        self.assertEqual(k["trend_reguly"], "gorzej")
        self.assertIn("Cele gorzej (ostatnie 7 dni wobec poprzednich 7)", k["zdanie"])
        self.assertIn("rozmowy i zapytania 6 → 2", k["zdanie"])
        self.assertIn("Reguły gorzej niż 8.12 7:00: czerwone 2 → 6", k["zdanie"])
        self.assertIn("Nowe: umówienie przed martwym okresem.", k["zdanie_reguly"])
        self.assertIn({"regula": "martwy_okres", "z": None, "na": "czerwone"}, k["zmiany"])
        self.bez_myslnikow(k)

    def test_kierunek_cele_i_reguly_w_rozne_strony(self):
        h = [self.wc("2026-12-01T07:00", 1, {"c1": 0}), self.wc("2026-12-08T07:00", 4, {"c1": 1}),
             self.wc("2026-12-15T07:00", 6, {"c1": 9})]
        k = decyzje.kierunek(h, datetime.datetime(2026, 12, 15, 8, 0), kurs=self.KURS)
        self.assertEqual((k["trend"], k["trend_reguly"]), ("lepiej", "gorzej"))
        self.assertTrue(k["zdanie"].startswith("Cele lepiej"))
        self.assertIn("Reguły gorzej niż 8.12 7:00: czerwone 4 → 6", k["zdanie"])

    def test_kierunek_przed_startem_kursu(self):
        kurs = dict(self.KURS, okres={"od": "2026-12-16", "do": "2027-01-15"})
        h = [self.wc("2026-12-08T07:00", 3, {"c1": None}), self.wc("2026-12-15T07:00", 7, {"c1": None})]
        k = decyzje.kierunek(h, datetime.datetime(2026, 12, 15, 8, 0), kurs=kurs)
        self.assertEqual(k["trend"], "gorzej")
        self.assertTrue(k["zdanie"].startswith("Okres kursu zaczyna się 16.12, do tego czasu kierunek z reguł. "
                                               "Reguły gorzej niż 8.12 7:00: czerwone 3 → 7"), k["zdanie"])
        self.assertEqual(k["cele"], [])

    def test_kierunek_z_rejestru(self):
        leady = [{"id": "#%d" % i, "kanal": "meta", "zrodlo": "wiadomosci", "pierwszy_kontakt": t, "etap": "zapytanie"}
                 for i, t in enumerate(["2026-12-03T10:00", "2026-12-04T10:00", "2026-12-05T10:00",
                                        "2026-12-12T10:00"], 1)]
        self.assertEqual(self.r.zasil(PID, {"leady": leady})[0], 200)
        dane = self.r.wczytaj(PID)
        h = [self.wc("2026-12-08T07:00", 1, {}), self.wc("2026-12-15T07:00", 1, {})]
        k = decyzje.kierunek(h, datetime.datetime(2026, 12, 15, 8, 0), kurs=self.KURS, dane=dane)
        c1 = [c for c in k["cele"] if c["id"] == "c1"][0]
        self.assertEqual((c1["wczesniej"], c1["teraz"], c1["zmiana"]), (3, 1, "gorzej"))


class TestHistoriaSS(SS):
    def test_historia_z_kontroli(self):
        kat = decyzje.katalog_projektu(self.r, PID)
        for t in (T12, T20):
            w = self.kontrola(t)
            cele = KURS.postep_celow(self.kurs, w["liczby"], t)
            h = decyzje.historia_wpis(w, cele, t)
            self.assertEqual(h["kiedy"], wspolne.kiedy_tekst(t))
            self.assertEqual(sum(h["licz"].values()), len(w["wyniki"]))
            self.assertEqual(h["reguly"]["suma_budzetow"], "zolte" if t == T12 else "czerwone")
            self.assertEqual(set(h["cele"]), {c["id"] for c in self.kurs["cele"]})
            decyzje.dopisz_historie(kat, h)
        k = decyzje.kierunek(decyzje.czytaj_historie(kat), T20)
        self.assertIn(k["trend"], ("lepiej", "gorzej", "bez_zmian"))
        self.assertIn({"regula": "suma_budzetow", "z": "zolte", "na": "czerwone"}, k["zmiany"])
        self.assertEqual(len(k["punkty"]), 1)
        self.bez_myslnikow(k)


if __name__ == "__main__":
    unittest.main()


class TestRunda6(Baza):
    """Runda 6 A: propozycje rozstrzygnięte (dzialanie), weto dla decyzji wewnętrznych, Tak/Nie dla reszty."""
    T = datetime.datetime(2026, 12, 16, 10, 0)
    KAMP = [{"nazwa": "Wiadomości - Cisza", "kanal": "meta", "cel": "rozmowy", "daje_kontakty": True},
            {"nazwa": "Formularz - Cisza", "kanal": "meta", "cel": "zasieg", "daje_kontakty": False},
            {"nazwa": "Ruch - bon", "kanal": "meta", "cel": "klikniecia", "daje_kontakty": False}]
    STAN = {"Wiadomości - Cisza": {"stan": "wl", "budzet_dzienny": 31}, "Formularz - Cisza": {"stan": "wl", "budzet_dzienny": 15},
            "Ruch - bon": {"stan": "wl", "budzet_dzienny": 20}}

    def dane(self, decyzje_=()):
        return {"kampanie": [dict(k) for k in self.KAMP], "decyzje": list(decyzje_), "propozycje": [], "leady": [],
                "wskazniki": [{"od": "2026-12-10", "do": "2026-12-15", "poziom": "kampania", "obiekt": "Formularz - Cisza",
                               "wydane": 60.0, "narastajaco": False},
                              {"od": "2026-12-10", "do": "2026-12-15", "poziom": "kampania", "obiekt": "Ruch - bon",
                               "wydane": 40.0, "narastajaco": False}]}

    def prop(self, **pola):
        p = {"kiedy": "2026-12-16T09:00", "zrodlo_prop": "kontrola", "regula": "suma_budzetow",
             "reguly": ["suma_budzetow"], "co": "Zdecyduj, które kampanie zmniejszyć albo wyłączyć.",
             "dlaczego_teoria": "wiedza/zasady-meta.md, reguła 7", "stan": "czeka"}
        p.update(pola)
        return p

    def test_suma_budzetow_rozstrzygnieta(self):
        p = decyzje.rozstrzygnij(self.prop(), self.dane(), {"stan": self.STAN}, self.T)
        self.assertEqual(p["co"], "Wyłączyć Formularz - Cisza (15 zł dziennie)? Suma spadnie z 66 do 51 zł.")
        self.assertEqual(p["dzialanie"], {"typ": "wylacz", "obiekt": "Formularz - Cisza", "z": 15, "na": 0,
                                          "tresc": "suma budżetów z 66 na 51 zł dziennie"})
        self.assertNotIn("zdecyduj", p["co"].lower())
        # otwarta decyzja właściciela o kampanii: silnik jej nie rusza, wybiera następną
        d = {"id": "d1", "kiedy": "2026-12-15T10:00", "kto": "właściciel", "co": "Formularz - Cisza: elastomer",
             "obiekt": "Formularz - Cisza", "sprawdzic_po": "2026-12-22", "wynik": None}
        p = decyzje.rozstrzygnij(self.prop(), self.dane([d]), {"stan": self.STAN}, self.T)
        self.assertEqual(p["dzialanie"]["obiekt"], "Ruch - bon")
        self.assertTrue(p["co"].endswith("Suma spadnie z 66 do 46 zł."))
        self.assertFalse(decyzje.wewnetrzna(p))

    def test_weto_przyjmuje_sie_samo_i_zamyka_leady(self):
        self.assertEqual(decyzje.termin_weta(self.T), datetime.datetime(2026, 12, 16, 20, 0))
        self.assertEqual(decyzje.termin_weta(datetime.datetime(2026, 12, 16, 19, 0)), datetime.datetime(2026, 12, 17, 12, 0))
        dane = self.dane()
        dane["leady"] = [{"id": "#4", "etap": "zapytanie", "pierwszy_kontakt": "2026-12-01T10:00", "kolej": "klient",
                          "etapy": []}]
        zam = {"kiedy": "2026-12-16T09:00", "zrodlo_prop": "kontrola", "regula": "follow_up", "reguly": ["follow_up"],
               "klucz": "zamknij|leady", "co": "Zamknąć jako stracony (brak odpowiedzi po ostatniej próbie): #4.",
               "dlaczego_teoria": "wiedza/zasady-sprzedaz.md, reguła 15", "stan": "czeka",
               "dzialanie": {"typ": "zamknij_lead", "obiekt": "#4", "na": "stracony", "tresc": "brak odpowiedzi"}}
        nowe, _, _ = decyzje.scal_propozycje(dane, [zam, self.prop()], [], {}, {}, self.T)
        stany = {p["klucz"]: p["stan"] for p in nowe}
        self.assertEqual(stany["zamknij|leady"], "czeka_weto")
        self.assertEqual([p["weto_do"] for p in nowe if p["stan"] == "czeka_weto"], ["2026-12-16T20:00"])
        self.assertEqual([p["stan"] for p in nowe if p["klucz"] != "zamknij|leady"], ["czeka"])
        # tryb zgoda: wszystko Tak/Nie
        n2, _, _ = decyzje.scal_propozycje(self.dane(), [dict(zam)], [], {}, {"autonomia": "zgoda"}, self.T)
        self.assertEqual(n2[0]["stan"], "czeka")
        for i, p in enumerate(nowe, 1):
            p["id"] = "p%d" % i
        dane["propozycje"] = nowe
        self.assertEqual(decyzje.rozstrzygnij_weto(dane, datetime.datetime(2026, 12, 16, 19, 59)), [])
        auto = decyzje.rozstrzygnij_weto(dane, datetime.datetime(2026, 12, 16, 20, 0))
        self.assertEqual(len(auto), 1)
        d = auto[0]
        self.assertEqual((d["kto"], d["przyjeta_auto"], d["wykonanie"]["stan"], d["wykonanie"]["zrodlo"]),
                         ("silnik", True, "wykonana", "silnik"))
        self.assertEqual(dane["leady"][0]["etap"], "stracony")
        self.assertIn("brak odpowiedzi", dane["leady"][0]["powod_utraty"])
        zp = [p for p in dane["propozycje"] if p["klucz"] == "zamknij|leady"][0]
        self.assertEqual((zp["stan"], zp["decyzja"]), ("przyjeta", d["id"]))
        # reklamy: nigdy same, czekają na Tak/Nie
        self.assertEqual([p["stan"] for p in dane["propozycje"] if p["klucz"] != "zamknij|leady"], ["czeka"])
        _, blad = rejestr.waliduj("decyzje", d)
        self.assertIsNone(blad)

    def test_tak_dla_reklamy_czeka_na_wykonanie(self):
        dane = self.dane()
        p = decyzje.rozstrzygnij(self.prop(id="p1"), dane, {"stan": self.STAN}, self.T)
        dane["propozycje"] = [p]
        d, nowa = decyzje.przyjmij(dane, "p1", self.T)
        self.assertEqual(d["wykonanie"]["stan"], "czeka")             # wykonawca nie jest zbudowany: czeka
        self.assertEqual(d["dzialanie"]["typ"], "wylacz")
        self.assertEqual(decyzje.wykonaj_kolejke(dane, self.T), [])
        for st in ("w_toku", "blad", "czeka_na_maca", "recznie"):
            _, blad = rejestr.waliduj("decyzje", dict(d, wykonanie={"stan": st, "zrodlo": "silnik"}))
            self.assertIsNone(blad, st)
