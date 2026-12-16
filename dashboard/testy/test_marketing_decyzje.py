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

TESTY = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.dirname(TESTY)
REPO = os.path.dirname(PANEL)
if PANEL not in sys.path:
    sys.path.insert(0, PANEL)

from marketing import decyzje, kontrola, kurs as KURS, rejestr, wspolne  # noqa: E402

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
            return {"kiedy": w.get("kiedy"), "firma": w["firma"], "kanal": w.get("kanal") or "inne",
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
    def test_propozycje_15_12_12_00(self):
        wynik = self.zapisz_propozycje(T12)
        nowe = {p["regula"]: p for p in wynik["nowe"]}
        self.assertEqual(wynik["zmienione"], [])
        self.assertEqual(wynik["wygasle"], [])
        for r in ("koszt_kontaktu", "suma_budzetow", "follow_up", "kanal_wylaczony", "brak_kontaktow"):
            self.assertIn(r, nowe)
        self.assertEqual(nowe["koszt_kontaktu"]["obiekt"], "Formularz - Cisza")
        self.assertEqual(nowe["koszt_kontaktu"]["miernik"], "koszt_kontaktu")
        self.assertEqual(nowe["kanal_wylaczony"]["obiekt"], "Wiadomości - Cisza")
        self.assertEqual(nowe["kanal_wylaczony"]["miernik"], "kontakty")
        self.assertEqual(nowe["suma_budzetow"]["miernik"], "wydane")
        self.assertEqual(nowe["follow_up"]["miernik"], "ogledziny")
        self.assertIn("51 zł", nowe["suma_budzetow"]["dlaczego_rynek"])
        self.assertIn("54,75 zł", nowe["koszt_kontaktu"]["dlaczego_rynek"])
        # follow_up: jedna propozycja, nie po jednej na leada
        self.assertEqual(sum(1 for p in wynik["nowe"] if p["regula"] == "follow_up"), 1)
        self.assertIsNone(nowe["follow_up"]["obiekt"])
        self.assertTrue(nowe["follow_up"]["co"].startswith("Wyślij szkice"))
        # Ruch - bon (B1) ma otwartą decyzję d4 do 19.12: bez propozycji
        self.assertNotIn("strona_docelowa", nowe)
        # obserwuj / bez zmian / brak danych / zielone nie dają propozycji
        swiatla = {w["id"]: w["swiatlo"] for w in self.kontrola(T12)["wyniki"]}
        for r in nowe:
            self.assertIn(swiatla[r], ("czerwone", "zolte"))
        self.assertNotIn("czas_odpowiedzi", nowe)            # brak_danych
        for p in wynik["nowe"]:
            self.assertTrue(p["id"].startswith("p"))
            self.assertEqual(p["stan"], "czeka")
            self.assertEqual(p["zrodlo_prop"], "kontrola")
            self.assertRegex(p["dlaczego_teoria"], r"^(wiedza/|próg z kursu)")
            self.assertTrue(p["co"] and p["dlaczego_rynek"] and p["oczekiwany_efekt"])
            self.assertEqual(p["klucz"], rejestr.klucz_propozycji(p["regula"], p["obiekt"]))
        self.bez_myslnikow(self.dane()["propozycje"])

    def test_powtorne_uruchomienie_nie_dubluje(self):
        n = len(self.zapisz_propozycje(T12)["nowe"])
        wynik = self.zapisz_propozycje(T12)
        self.assertEqual((wynik["nowe"], wynik["zmienione"], wynik["wygasle"]), ([], [], []))
        self.assertEqual(len(self.dane()["propozycje"]), n)
        # funkcja czysta: na świeżych danych też bez nowych
        dane = self.dane()
        nowe, zm, wyg = decyzje.propozycje_z_kontroli(dane, self.kontrola(T12), T12)
        self.assertEqual((nowe, zm, wyg), ([], [], []))

    def test_wygasanie_15_12_20_15(self):
        self.zapisz_propozycje(T12)
        przed = {p["regula"]: p["id"] for p in self.dane()["propozycje"]}
        wynik = self.zapisz_propozycje(T20)
        # Wiadomości - Cisza włączona 16:19 (decyzja d8 do 22.12), Formularz - Cisza zmieniony 16:26 (d9 do 21.12)
        self.assertIn(przed["kanal_wylaczony"], wynik["wygasle"])
        self.assertIn(przed["koszt_kontaktu"], wynik["wygasle"])
        self.assertNotIn(przed["follow_up"], wynik["wygasle"])
        self.assertIn(przed["suma_budzetow"], wynik["zmienione"])       # suma 51 → 66 zł: nowe liczby
        dane = self.dane()
        kw = [p for p in dane["propozycje"] if p["id"] == przed["kanal_wylaczony"]][0]
        self.assertEqual(kw["stan"], "wygasla")
        self.assertIn("d8", kw["uwagi"])
        suma = [p for p in dane["propozycje"] if p["id"] == przed["suma_budzetow"]][0]
        self.assertIn("66 zł", suma["dlaczego_rynek"])
        self.assertEqual(suma["kiedy"], "2026-12-15T20:15")
        self.assertEqual(sum(1 for p in dane["propozycje"] if p["regula"] == "suma_budzetow"), 1)

    def test_zielona_regula_wygasza(self):
        self.zapisz_propozycje(T12)
        dane = self.dane()
        p = self.propozycja("suma_budzetow", dane)
        wynik = self.kontrola(T12)
        for w in wynik["wyniki"]:
            if w["id"] == "suma_budzetow":
                w["swiatlo"] = "zielone"
        nowe, zm, wyg = decyzje.propozycje_z_kontroli(dane, wynik, T12)
        self.assertEqual(wyg, [p["id"]])
        self.assertEqual(p["stan"], "wygasla")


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
        z8 = decyzje.zgodnosc(self.decyzja("d8", dane), self.ctx(T20, dane))
        self.assertTrue(any("93 zł" in z["uwaga"] and "limit 50 zł" in z["uwaga"] for z in z8), z8)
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

    def test_zapisz_oceny(self):
        kod, blad, oceny = decyzje.zapisz_oceny(self.r, PID, T22)
        self.assertEqual(kod, 200, blad)
        ids = {x["id"] for x in oceny}
        self.assertIn("d8", ids)
        self.assertIn("d9", ids)
        self.assertNotIn("d5", ids)            # ma wynik: zamknięta
        self.assertEqual(self.decyzja("d8")["ocena"]["swiatlo"], "brak_danych")
        self.assertEqual(decyzje.zapisz_oceny(self.r, PID, T22)[2], [])     # ta sama ocena: bez zmian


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

    def test_zadzialala(self):
        dane = self.dane()
        d = {"kiedy": "2026-12-16T10:00", "co": "Nowy przekaz w Wiadomości - Test.", "obiekt": "Wiadomości - Test",
             "miernik": "kontakty", "sprawdzic_po": "2026-12-23"}
        o = decyzje.ocena_decyzji(dane, d, datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(o["swiatlo"], "zielone")
        self.assertEqual(o["zdanie"], "Kontakty (Wiadomości - Test): 0 w 7 dni przed, 3 w 7 dni po. Zadziałała.")
        k = decyzje.ocena_decyzji(dane, dict(d, miernik="koszt_kontaktu"), datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(k["swiatlo"], "zielone")
        self.assertIn("brak kontaktów w 7 dni przed, 16,67 zł w 7 dni po", k["zdanie"])
        w = decyzje.ocena_decyzji(dane, dict(d, miernik="wydane"), datetime.datetime(2026, 12, 23, 12, 0))
        self.assertEqual(w["swiatlo"], "zolte")
        self.assertTrue(w["zdanie"].endswith("Bez zmiany."))

    def test_bez_zmiany_i_gorzej(self):
        dane = self.dane(po_rozmowy=0)
        d = {"kiedy": "2026-12-16T10:00", "co": "x", "obiekt": "Wiadomości - Test", "miernik": "kontakty"}
        self.assertEqual(decyzje.ocena_decyzji(dane, d, datetime.datetime(2026, 12, 23, 12, 0))["swiatlo"], "zolte")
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
        self.assertEqual(k["zdanie"], "Lepiej niż 8.12 7:00: czerwone 7 → 5, żółte 5 → 5. Poprawa: koszt kontaktu na "
                                      "tle celu. Pogorszenie: suma budżetów dziennych na tle limitu.")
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
        self.assertEqual((bz["trend"], bz["zdanie"]), ("bez_zmian", "Bez zmian od 14.12 7:00: czerwone 2, żółte 1."))
        # wpisy z przyszłości (po teraz) pomijane
        przed = decyzje.kierunek(h, datetime.datetime(2026, 12, 9))
        self.assertEqual(przed["trend"], "lepiej")          # 8.12 7:00 wobec 8.12 15:00: żółte 5 → 4
        self.assertIn("czerwone 7 → 7, żółte 5 → 4", przed["zdanie"])
        self.assertEqual(len(przed["punkty"]), 1)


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
