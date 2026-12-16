"""Silnik „Marketing”: reguły kontroli kierunku i kontrola (marketing/reguly.py, marketing/kontrola.py).

Małe dane syntetyczne (firma bez nazwy), każda reguła: czerwone albo żółte, zielone i brak danych.
"""
import copy
import datetime
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from marketing import kontrola, reguly  # noqa: E402

TERAZ = "2026-12-12T12:00"
KURS = {"budzet": {"dzienny_limit": 50}}
DLUGIE = ("–", "—")
# źródło reguły: plik wiedzy albo (gdy wiedza ogólna nie podaje progu) sam próg z kursu
ZRODLA_POCZATEK = ("wiedza/", "próg z kursu")
DOZWOLONE_KROKI = ("Zdecyduj", "Sprawdź", "Obserwuj", "Uzupełnij", "Zaplanuj", "Włącz z powrotem", "Bez zmian",
                   "Nic pilnego", "Wyślij", "Odpowiedz", "Umów", "Oceń", "Poczekaj", "Decyzja z", "Kamień kursu")


def kampania(nazwa, cel="rozmowy", stan="wl", budzet=10, start="2026-11-20", przekaz="oferta", reklamy=(),
             koniec=None):
    return {"id": "k-" + nazwa, "nazwa": nazwa, "kanal": "meta", "cel": cel, "przekaz": przekaz, "typ": "kampania",
            "start": start, "koniec": koniec, "budzet_dzienny": budzet, "stan": stan,
            "daje_kontakty": cel in ("rozmowy", "zgloszenia", "polaczenia"), "reklamy": list(reklamy)}


def migawka(obiekt, od, do, wydane=None, poziom="kampania", narastajaco=False, **pola):
    m = {"od": od, "do": do, "kanal": "meta", "poziom": poziom, "obiekt": obiekt, "wydane": wydane,
         "wyswietlenia": None, "zasieg": None, "klikniecia": None, "wyswietlenia_strony": None, "rozmowy": None,
         "zgloszenia": None, "narastajaco": narastajaco}
    m.update(pola)
    return m


def zdarzenie(kiedy, obiekt, pole, z, na, kto="właściciel"):
    return {"kiedy": kiedy, "kanal": "meta", "obiekt": obiekt, "pole": pole, "z": z, "na": na, "kto": kto}


def lead(nr, kiedy, kampania=None, zrodlo="wiadomosci", odp=None, termin=None, etap="zapytanie", etapy=()):
    return {"id": "#%d" % nr, "kanal": "meta", "zrodlo": zrodlo, "kampania": kampania, "kod": None,
            "pierwszy_kontakt": kiedy, "pierwsza_odpowiedz": odp, "odpowiedz_cena": None,
            "odpowiedz_termin": termin, "etap": etap, "etapy": [{"etap": e, "kiedy": kiedy} for e in etapy],
            "powod_utraty": None, "wartosc": None}


def rejestr(**czesci):
    d = {"wersja": 1, "kampanie": [], "zdarzenia": [], "wskazniki": [], "leady": [], "decyzje": [], "tresci": []}
    d.update(czesci)
    return d


def ocen(regula, dane, teraz=TERAZ, kurs=None, profil=None):
    return regula(kontrola.kontekst(dane, profil or {}, KURS if kurs is None else kurs, teraz))


class Pomoc(unittest.TestCase):
    def swiatlo(self, w, oczekiwane):
        self.assertIsNotNone(w)
        self.assertEqual(w["swiatlo"], oczekiwane, w)
        for pole in ("id", "nazwa", "wniosek", "dowody", "nastepny_krok", "zrodlo", "liczby"):
            self.assertIn(pole, w)
        self.assertTrue(w["zrodlo"].startswith(ZRODLA_POCZATEK), w["zrodlo"])
        if oczekiwane == "brak_danych":
            self.assertTrue(w["wniosek"].strip())
        return w


# ---------------------------------------------------------------- 1. kanal_wylaczony

def wylaczony_czat(ponownie=None):
    zd = [zdarzenie("2026-12-08T20:15", "Czat - Oferta", "stan", "wl", "wyl")]
    if ponownie:
        zd.append(zdarzenie(ponownie, "Czat - Oferta", "stan", "wyl", "wl"))
    return rejestr(
        kampanie=[kampania("Czat - Oferta", "rozmowy", budzet=12, reklamy=["A1"]),
                  kampania("Formularz - Oferta", "zgloszenia", budzet=20, start="2026-12-01")],
        zdarzenia=zd,
        leady=[lead(1, "2026-12-05T10:00", "Czat - Oferta"), lead(2, "2026-12-07T18:00", "Czat - Oferta")],
        wskazniki=[migawka("Formularz - Oferta", "2026-12-08", "2026-12-11", 80, zgloszenia=0)])


class KanalWylaczony(Pomoc):
    def test_nadal_wylaczony_czerwone(self):
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, wylaczony_czat()), "czerwone")
        self.assertIn("Czat - Oferta wyłączona 8.12 20:15", w["wniosek"])
        self.assertIn("0 nowych kontaktów", w["wniosek"])
        self.assertIn("3,7 dnia", w["wniosek"])
        self.assertIn("przyczyna braku kontaktów", w["wniosek"])
        self.assertTrue(any("Formularz - Oferta" in d for d in w["dowody"]))
        self.assertTrue(w["nastepny_krok"].startswith("Włącz z powrotem Czat - Oferta"))
        self.assertIn("(decyzja właściciela)", w["nastepny_krok"])
        self.assertEqual(w["liczby"]["nowe_kontakty"], 0)

    def test_wlaczony_ponownie_zolte(self):
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, wylaczony_czat("2026-12-11T10:00")), "zolte")
        self.assertIn("Czat - Oferta wyłączona 8.12 20:15", w["wniosek"])
        self.assertIn("włączona ponownie 11.12 10:00", w["wniosek"])
        self.assertIn("2,6 dnia", w["wniosek"])
        self.assertTrue(w["nastepny_krok"].startswith("Obserwuj"))

    def test_kontakty_tylko_z_migawek_i_inna_kampania_wlaczona(self):
        d = wylaczony_czat()
        d["leady"] = []
        d["wskazniki"] = [migawka("Czat - Oferta", "2026-11-26", "2026-12-08", 150, rozmowy=13)]
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, d), "czerwone")
        self.assertTrue(any("13 rozmów" in x for x in w["dowody"]))
        self.assertTrue(any("Formularz - Oferta (włączona z budżetem)" in x for x in w["dowody"]))

    def test_wydatki_innych_bez_dublowania_i_bez_przyszlych_migawek(self):
        d = wylaczony_czat()
        d["wskazniki"] = [
            migawka("Formularz - Oferta", "2026-12-01", "2026-12-11", 112, narastajaco=True, zgloszenia=1),
            migawka("Formularz - Oferta", "2026-12-10", "2026-12-10", 20, zgloszenia=0),   # zawiera się w narastającej
            migawka("Formularz - Oferta", "2026-12-11", "2026-12-11", 12, zgloszenia=0),
            migawka("Formularz - Oferta", "2026-12-12", "2026-12-12T20:10", 30, zgloszenia=0)]  # po chwili kontroli
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, d), "czerwone")
        linia = [x for x in w["dowody"] if x.startswith("W tym czasie wydawały")][0]
        # przycięte do przerwy 8.12 20:15-12.12 12:00: dni 10 i 11.12 (32 zł) + reszta narastającej
        # (80 zł na 9 dni bez dziennych migawek) za 8.12 20:15-10.12 (27,75 h): 10,28 zł
        self.assertIn("Formularz - Oferta (ok. 42,28 zł w migawkach)", linia)

    def test_nazwa_z_innym_myslnikiem_w_zdarzeniu(self):
        d = wylaczony_czat()
        d["zdarzenia"][0]["obiekt"] = "Czat – Oferta"
        self.swiatlo(ocen(reguly.kanal_wylaczony, d), "czerwone")

    def test_wylaczenie_dawno_temu_wlaczone_nie_dotyczy(self):
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, wylaczony_czat("2026-12-09T08:00"), "2026-12-20T12:00"),
                         "zielone")
        self.assertEqual(w["liczby"]["wylaczone"], 0)

    def test_bez_kontaktow_przed_wylaczeniem_zielone(self):
        d = wylaczony_czat()
        d["leady"] = []
        self.swiatlo(ocen(reguly.kanal_wylaczony, d), "zielone")

    def test_nowe_kontakty_w_przerwie_zielone(self):
        d = wylaczony_czat()
        d["leady"].append(lead(3, "2026-12-10T09:00", "Formularz - Oferta", zrodlo="formularz"))
        self.swiatlo(ocen(reguly.kanal_wylaczony, d), "zielone")

    def test_przerwa_krotsza_niz_prog_zielone(self):
        self.swiatlo(ocen(reguly.kanal_wylaczony, wylaczony_czat(), "2026-12-09T20:00"), "zielone")

    def test_inne_nie_wydawaly_zielone(self):
        d = wylaczony_czat()
        d["kampanie"][1]["stan"] = "wyl"
        d["wskazniki"] = []
        self.swiatlo(ocen(reguly.kanal_wylaczony, d), "zielone")

    def test_brak_danych(self):
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, rejestr()), "brak_danych")
        self.assertIn("kampanii", w["wniosek"])
        d = wylaczony_czat()
        d["zdarzenia"] = []
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, d), "brak_danych")
        self.assertIn("zdarzeń", w["wniosek"])

    def test_bez_kampanii_kontaktowych_nie_dotyczy(self):
        self.assertIsNone(ocen(reguly.kanal_wylaczony, rejestr(kampanie=[kampania("Ruch", "klikniecia")])))


# ---------------------------------------------------------------- 2. koszt_kontaktu

class KosztKontaktu(Pomoc):
    def formularz(self, *migawki):
        return rejestr(kampanie=[kampania("Formularz - Oferta", "zgloszenia", start="2026-12-01")],
                       wskazniki=list(migawki))

    def test_ponad_trzy_razy_czerwone_mozna_wylaczyc(self):
        d = self.formularz(migawka("Formularz - Oferta", "2026-12-01", "2026-12-11", 112, narastajaco=True,
                                   zgloszenia=1),
                           migawka("Formularz - Oferta", "2026-12-01", "2026-12-07", 50, zgloszenia=1))
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "czerwone")
        self.assertIn("Formularz - Oferta: 112 zł za 1 zgłoszenie, cel 25 zł", w["wniosek"])
        self.assertIn("przed 7 dniami", w["wniosek"])
        self.assertIn("przed 7 dniami", w["nastepny_krok"])
        self.assertTrue(w["nastepny_krok"].startswith("Zdecyduj"))
        self.assertEqual(w["liczby"]["wydane"], 112)

    def test_zero_kontaktow_przy_wydatkach_czerwone(self):
        d = self.formularz(migawka("Formularz - Oferta", "2026-12-01", "2026-12-11", 60, zgloszenia=0))
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "czerwone")
        self.assertIn("0 zgłoszeń", w["wniosek"])

    def test_powyzej_celu_zolte_i_format_liczby(self):
        d = self.formularz(migawka("Formularz - Oferta", "2026-12-01", "2026-12-11", 82.89, zgloszenia=3))
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "zolte")
        self.assertIn("27,63 zł za 3 zgłoszenia", w["wniosek"])

    def test_rozlaczne_migawki_bez_dublowania(self):
        d = self.formularz(
            migawka("Formularz - Oferta", "2026-12-01", "2026-12-07", 70, zgloszenia=2),
            migawka("Formularz - Oferta", "2026-12-05", "2026-12-06", 20, zgloszenia=1),   # nachodzi: krótsza odpada
            migawka("Formularz - Oferta", "2026-12-08", "2026-12-09", 30, zgloszenia=0),
            migawka("F1", "2026-12-01", "2026-12-09", 100, poziom="reklama", zgloszenia=2))  # reklama: nie dubluje
        d["kampanie"][0]["reklamy"] = ["F1"]
        w = ocen(reguly.koszt_kontaktu, d)
        self.assertEqual(w["liczby"]["wydane"], 100)
        self.assertEqual(w["liczby"]["kontakty"], 2)
        self.assertEqual(w["swiatlo"], "zolte")

    def test_rozmowy_z_leadow_gdy_meta_nie_liczy_zielone(self):
        d = rejestr(kampanie=[kampania("Czat - Oferta", "rozmowy")],
                    wskazniki=[migawka("Czat - Oferta", "2026-11-26", "2026-12-10", 158.62, narastajaco=True)],
                    leady=[lead(i, "2026-%s" % ("11-%02dT10:00" % (26 + i) if i < 5 else "12-%02dT10:00" % (i - 4)),
                                 "Czat - Oferta") for i in range(13)])
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "zielone")
        self.assertIn("12,20 zł za 13 rozmów", w["wniosek"])
        self.assertTrue(any("z rejestru leadów" in x for x in w["dowody"]))
        self.assertEqual(w["liczby"]["koszt_rozmowy"], 12.2)

    def test_brak_danych(self):
        self.swiatlo(ocen(reguly.koszt_kontaktu, self.formularz()), "brak_danych")
        d = self.formularz(migawka("Formularz - Oferta", "2026-12-01", "2026-12-03", 30, zgloszenia=0))
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "brak_danych")
        self.assertIn("Za mało wydatków", w["wniosek"])


# ---------------------------------------------------------------- 3. brak_kontaktow

class BrakKontaktow(Pomoc):
    def dane(self, ostatni, wydane):
        return rejestr(kampanie=[kampania("Formularz", "zgloszenia")],
                       leady=[lead(1, "2026-12-01T09:00"), lead(2, ostatni)],
                       wskazniki=[migawka("Formularz", "2026-12-06", "2026-12-11", wydane, zgloszenia=0)])

    def test_dni_bez_kontaktu_przy_wydatkach_czerwone(self):
        w = self.swiatlo(ocen(reguly.brak_kontaktow, self.dane("2026-12-05T15:36", 60)), "czerwone")
        self.assertIn("Od 5.12 15:36", w["wniosek"])
        self.assertIn("0 nowych kontaktów", w["wniosek"])
        self.assertIn("60 zł", w["wniosek"])

    def test_bez_wydatkow_zolte(self):
        self.swiatlo(ocen(reguly.brak_kontaktow, self.dane("2026-12-05T15:36", 0)), "zolte")

    def test_swiezy_kontakt_zielone(self):
        self.swiatlo(ocen(reguly.brak_kontaktow, self.dane("2026-12-11T18:00", 60)), "zielone")

    def test_brak_danych(self):
        self.swiatlo(ocen(reguly.brak_kontaktow, rejestr()), "brak_danych")
        d = self.dane("2026-12-05T15:36", 60)
        d["wskazniki"] = []
        self.swiatlo(ocen(reguly.brak_kontaktow, d), "brak_danych")


# ---------------------------------------------------------------- 4. suma_budzetow

class SumaBudzetow(Pomoc):
    def dane(self, *budzety):
        k = [kampania("K%d" % i, budzet=b) for i, b in enumerate(budzety)]
        k.append(kampania("Wyłączona", stan="wyl", budzet=100))
        return rejestr(kampanie=k)

    def test_ponad_20_proc_czerwone(self):
        w = self.swiatlo(ocen(reguly.suma_budzetow, self.dane(15, 12, 9, 30)), "czerwone")
        self.assertIn("66 zł dziennie", w["wniosek"])
        for n, b in (("K0", "15 zł"), ("K1", "12 zł"), ("K2", "9 zł"), ("K3", "30 zł")):
            self.assertTrue(any(x.startswith("%s: %s dziennie" % (n, b)) for x in w["dowody"]), w["dowody"])
        self.assertFalse(any("Wyłączona" in x for x in w["dowody"]))
        self.assertTrue(any("1980 zł miesięcznie" in x or "1 980 zł miesięcznie" in x for x in w["dowody"]))
        self.assertTrue(any("×30" in x for x in w["dowody"]))
        self.assertEqual(w["liczby"]["miesiecznie"], 1980)

    def test_do_20_proc_zolte(self):
        self.swiatlo(ocen(reguly.suma_budzetow, self.dane(30, 25)), "zolte")

    def test_w_limicie_zielone(self):
        self.swiatlo(ocen(reguly.suma_budzetow, self.dane(20, 20)), "zielone")

    def test_limit_z_miesiecznego_profilu(self):
        w = ocen(reguly.suma_budzetow, self.dane(20, 20), kurs={}, profil={"limit_budzetu_mies": 900})
        self.swiatlo(w, "czerwone")

    def test_brak_limitu_brak_danych(self):
        self.swiatlo(ocen(reguly.suma_budzetow, self.dane(20), kurs={}), "brak_danych")
        self.swiatlo(ocen(reguly.suma_budzetow, rejestr()), "brak_danych")


# ---------------------------------------------------------------- 5. strona_docelowa

class StronaDocelowa(Pomoc):
    def dane(self, *migawki):
        return rejestr(kampanie=[kampania("Ruch - Sklep", "klikniecia")], wskazniki=list(migawki))

    def test_ponizej_progu_zolte_okres_z_najwiecej_klikniec(self):
        d = self.dane(migawka("Ruch - Sklep", "2026-12-07", "2026-12-13", 60, klikniecia=157, wyswietlenia_strony=48),
                      migawka("Ruch - Sklep", "2026-12-11", "2026-12-11", 9, klikniecia=20, wyswietlenia_strony=15))
        w = self.swiatlo(ocen(reguly.strona_docelowa, d, "2026-12-14T08:00"), "zolte")
        self.assertIn("48 ze 157 kliknięć (31%)", w["wniosek"])
        self.assertTrue(any("7-13.12" in x and "48 ze 157 kliknięć (31%)" in x for x in w["dowody"]))
        self.assertTrue(any("największą liczbą kliknięć" in x for x in w["dowody"]))

    def test_ponizej_polowy_progu_czerwone(self):
        d = self.dane(migawka("Ruch - Sklep", "2026-12-07", "2026-12-10", 30, klikniecia=100, wyswietlenia_strony=20))
        self.swiatlo(ocen(reguly.strona_docelowa, d), "czerwone")

    def test_powyzej_progu_zielone(self):
        d = self.dane(migawka("Ruch - Sklep", "2026-12-07", "2026-12-10", 30, klikniecia=100, wyswietlenia_strony=60))
        self.swiatlo(ocen(reguly.strona_docelowa, d), "zielone")

    def test_brak_danych_i_nie_dotyczy(self):
        d = self.dane(migawka("Ruch - Sklep", "2026-12-07", "2026-12-10", 30, klikniecia=100))
        self.swiatlo(ocen(reguly.strona_docelowa, d), "brak_danych")
        self.assertIsNone(ocen(reguly.strona_docelowa, rejestr(kampanie=[kampania("Czat")])))


# ---------------------------------------------------------------- 6. termin_w_odpowiedzi

class TerminWOdpowiedzi(Pomoc):
    def test_zero_z_dwunastu_czerwone(self):
        d = rejestr(leady=[lead(i, "2026-12-0%dT10:00" % (i % 9 + 1), termin=False) for i in range(12)]
                    + [lead(20, "2026-12-03T10:00", zrodlo="formularz", termin=False)])
        w = self.swiatlo(ocen(reguly.termin_w_odpowiedzi, d), "czerwone")
        # wszystkie źródła z oceną (także formularz), nie tylko wiadomości
        self.assertEqual(w["wniosek"], "0 z 13 zapytań z terminem w pierwszej odpowiedzi: problem domknięcia.")
        self.assertTrue(w["nastepny_krok"].startswith("Wyślij odpowiedzi z ceną i dwoma terminami"))
        self.assertIn("wysyła tylko właściciel", w["nastepny_krok"])
        self.assertTrue(any("formularz" in x for x in w["dowody"]))

    def test_ponizej_progu_zolte(self):
        d = rejestr(leady=[lead(1, "2026-12-01", termin=True), lead(2, "2026-12-02", zrodlo="komentarz", termin=True),
                           lead(3, "2026-12-03", termin=True), lead(4, "2026-12-04", termin=False),
                           lead(5, "2026-12-05", termin=None)])
        w = self.swiatlo(ocen(reguly.termin_w_odpowiedzi, d), "zolte")
        self.assertIn("3 z 4 zapytań", w["wniosek"])

    def test_wszystkie_z_terminem_zielone(self):
        d = rejestr(leady=[lead(1, "2026-12-01", termin=True), lead(2, "2026-12-02", termin=True)])
        self.swiatlo(ocen(reguly.termin_w_odpowiedzi, d), "zielone")

    def test_brak_danych(self):
        d = rejestr(leady=[lead(1, "2026-12-01", termin=None), lead(2, "2026-12-02", zrodlo="telefon", termin=None)])
        self.swiatlo(ocen(reguly.termin_w_odpowiedzi, d), "brak_danych")
        d["leady"][1]["odpowiedz_termin"] = False
        self.swiatlo(ocen(reguly.termin_w_odpowiedzi, d), "czerwone")


# ---------------------------------------------------------------- 7. przerwa_tresci

def tresci(*dni_):
    return [{"id": "t%d" % i, "kiedy": k, "kanal": "instagram", "tytul": "post", "rodzaj": "post"}
            for i, k in enumerate(dni_)]


class PrzerwaTresci(Pomoc):
    def test_ponad_dwa_progi_czerwone(self):
        w = self.swiatlo(ocen(reguly.przerwa_tresci, rejestr(tresci=tresci("2026-12-01", "2026-12-03")),
                              "2026-12-10T12:00"), "czerwone")
        self.assertIn("6,5 dnia", w["wniosek"])     # 3.12 bez godziny = koniec dnia

    def test_ponad_prog_zolte(self):
        self.swiatlo(ocen(reguly.przerwa_tresci, rejestr(tresci=tresci("2026-12-02", "2026-12-06")),
                          "2026-12-10T12:00"), "zolte")

    def test_regularnie_zielone(self):
        d = rejestr(tresci=tresci(*("2026-12-%02d" % i for i in range(1, 13, 2))))
        self.swiatlo(ocen(reguly.przerwa_tresci, d), "zielone")

    def test_brak_danych(self):
        self.swiatlo(ocen(reguly.przerwa_tresci, rejestr()), "brak_danych")


# ---------------------------------------------------------------- 8. czas_odpowiedzi

class CzasOdpowiedzi(Pomoc):
    def dane(self, *minuty):
        out = []
        for i, m in enumerate(minuty):
            out.append(lead(i, "2026-12-05T10:00", odp="2026-12-05T%02d:%02d" % (10 + m // 60, m % 60)))
        return rejestr(leady=out)

    def test_ponad_godzine_czerwone(self):
        w = self.swiatlo(ocen(reguly.czas_odpowiedzi, self.dane(80, 90, 100)), "czerwone")
        self.assertIn("1 h 30 min", w["wniosek"])

    def test_ponad_prog_zolte(self):
        self.swiatlo(ocen(reguly.czas_odpowiedzi, self.dane(5, 30, 40)), "zolte")

    def test_w_progu_zielone(self):
        w = self.swiatlo(ocen(reguly.czas_odpowiedzi, self.dane(3, 5, 50)), "zielone")
        self.assertEqual(w["liczby"]["mediana_min"], 5)

    def test_brak_danych(self):
        self.swiatlo(ocen(reguly.czas_odpowiedzi, rejestr(leady=[lead(1, "2026-12-05T10:00")])), "brak_danych")


# ---------------------------------------------------------------- 9. lejek

class Lejek(Pomoc):
    def dane(self, ile_ogledzin, razem=10):
        out = []
        for i in range(razem):
            if i < ile_ogledzin:
                out.append(lead(i, "2026-12-01", etap="stracony", etapy=("zapytanie", "ogledziny")) if i == 0
                           else lead(i, "2026-12-01", etap="ogledziny"))
            else:
                out.append(lead(i, "2026-12-01"))
        return rejestr(leady=out)

    def test_ponizej_polowy_progu_czerwone(self):
        w = self.swiatlo(ocen(reguly.lejek, self.dane(1)), "czerwone")
        self.assertIn("1 z 10 zapytań doszło do oględzin (10%)", w["wniosek"])

    def test_ponizej_progu_zolte(self):
        self.swiatlo(ocen(reguly.lejek, self.dane(3)), "zolte")

    def test_w_progu_zielone(self):
        self.swiatlo(ocen(reguly.lejek, self.dane(5)), "zielone")

    def test_za_malo_zapytan_brak_danych(self):
        self.swiatlo(ocen(reguly.lejek, self.dane(0, razem=4)), "brak_danych")


# ---------------------------------------------------------------- 10. rozproszenie

class Rozproszenie(Pomoc):
    def test_dwie_kampanie_kontaktowe_zolte(self):
        d = rejestr(kampanie=[kampania("A", "rozmowy"), kampania("B", "zgloszenia")])
        w = self.swiatlo(ocen(reguly.rozproszenie, d), "zolte")
        self.assertIn("2 kampanie z celem kontaktowym", w["wniosek"])

    def test_trzy_przekazy_zolte(self):
        d = rejestr(kampanie=[kampania("A", "rozmowy", przekaz="cisza"), kampania("B", "klikniecia", przekaz="bony"),
                              kampania("C", "zasieg", przekaz="powloka")])
        self.swiatlo(ocen(reguly.rozproszenie, d), "zolte")

    def test_skupione_zielone(self):
        d = rejestr(kampanie=[kampania("A", "rozmowy", przekaz="cisza"), kampania("B", "klikniecia", przekaz="bony"),
                              kampania("C", "zgloszenia", stan="wyl", przekaz="inne")])
        self.swiatlo(ocen(reguly.rozproszenie, d), "zielone")

    def test_brak_danych_i_nie_dotyczy(self):
        self.swiatlo(ocen(reguly.rozproszenie, rejestr()), "brak_danych")
        self.assertIsNone(ocen(reguly.rozproszenie, rejestr(kampanie=[kampania("A", stan="wyl")])))


# ---------------------------------------------------------------- 11. wlaczona_bez_emisji

class WlaczonaBezEmisji(Pomoc):
    def dane(self, wydane, wlaczona="2026-12-09T15:34"):
        return rejestr(kampanie=[kampania("Post: nowość", "zgloszenia", stan="wyl", budzet=30, start="2026-12-05")],
                       zdarzenia=[zdarzenie(wlaczona, "Post: nowość", "stan", "wyl", "wl")],
                       wskazniki=[migawka("Post: nowość", "2026-12-09", "2026-12-11", wydane)])

    def test_zero_zl_po_wlaczeniu_zolte(self):
        w = self.swiatlo(ocen(reguly.wlaczona_bez_emisji, self.dane(0)), "zolte")
        self.assertIn("Post: nowość włączona 9.12 15:34", w["wniosek"])
        self.assertIn("0 zł", w["wniosek"])
        self.assertTrue(w["nastepny_krok"].startswith("Sprawdź"))

    def test_wydaje_zielone(self):
        self.swiatlo(ocen(reguly.wlaczona_bez_emisji, self.dane(5.5)), "zielone")

    def test_mniej_niz_4_h_zielone(self):
        self.swiatlo(ocen(reguly.wlaczona_bez_emisji, self.dane(0, "2026-12-12T10:00")), "zielone")

    def test_brak_migawek_brak_danych(self):
        d = self.dane(0)
        d["wskazniki"] = []
        self.swiatlo(ocen(reguly.wlaczona_bez_emisji, d), "brak_danych")


# ---------------------------------------------------------------- 12. czeste_zmiany

class CzesteZmiany(Pomoc):
    def test_trzy_zmiany_zolte(self):
        d = rejestr(kampanie=[kampania("Formularz")], zdarzenia=[
            zdarzenie("2026-12-08", "Formularz", "budzet_dzienny", 10, 11),
            zdarzenie("2026-12-09", "Formularz", "stan", "wl", "wyl"),
            zdarzenie("2026-12-10", "Formularz", "stan", "wyl", "wl")])
        w = self.swiatlo(ocen(reguly.czeste_zmiany, d), "zolte")
        self.assertIn("3 zmiany", w["wniosek"])

    def test_duza_zmiana_budzetu_zolte(self):
        d = rejestr(kampanie=[kampania("Formularz")],
                    zdarzenia=[zdarzenie("2026-12-09T08:00", "Formularz", "budzet_dzienny", 12, 42)])
        w = self.swiatlo(ocen(reguly.czeste_zmiany, d), "zolte")
        self.assertIn("z 12 zł na 42 zł", w["wniosek"])
        self.assertIn("20%", w["nastepny_krok"])

    def test_mala_zmiana_zielone(self):
        d = rejestr(kampanie=[kampania("Formularz")], zdarzenia=[
            zdarzenie("2026-12-09", "Formularz", "budzet_dzienny", 10, 11),
            zdarzenie("2026-11-20", "Formularz", "budzet_dzienny", 5, 10)])
        self.swiatlo(ocen(reguly.czeste_zmiany, d), "zielone")

    def test_brak_zmian_zielone(self):
        self.swiatlo(ocen(reguly.czeste_zmiany, rejestr(kampanie=[kampania("A")])), "zielone")
        self.swiatlo(ocen(reguly.czeste_zmiany, rejestr()), "brak_danych")


# ---------------------------------------------------------------- katalog i kontrola

def scenariusz():
    """Kilka problemów naraz: wyłączony czat, drogi formularz, budżety ponad limitem, wolne odpowiedzi."""
    d = wylaczony_czat()
    d["kampanie"][0]["nazwa"] = "Czat – Oferta"          # długi myślnik w danych: wynik bez niego
    d["kampanie"] += [kampania("Ruch — Sklep", "klikniecia", budzet=45, przekaz="bony", start="2026-12-01")]
    d["wskazniki"] += [migawka("Ruch — Sklep", "2026-12-05", "2026-12-11", 60, klikniecia=100,
                               wyswietlenia_strony=20)]
    d["leady"][0]["pierwsza_odpowiedz"] = "2026-12-05T12:00"
    d["leady"][0]["odpowiedz_termin"] = False
    d["tresci"] = tresci("2026-12-01")
    return d


class Kontrola(Pomoc):
    def test_katalog(self):
        ids = [r.id for r in reguly.REGULY]
        self.assertEqual(ids, ["kanal_wylaczony", "koszt_kontaktu", "brak_kontaktow", "suma_budzetow",
                               "strona_docelowa", "termin_w_odpowiedzi", "przerwa_tresci", "czas_odpowiedzi",
                               "lejek", "rozproszenie", "wlaczona_bez_emisji", "czeste_zmiany", "follow_up",
                               "koszt_klienta", "kamienie_decyzje", "martwy_okres", "zmiany_agenta"])
        self.assertEqual(sorted(reguly.PRIORYTET), sorted(ids))
        self.assertEqual(reguly.PRIORYTET[:3], ["follow_up", "termin_w_odpowiedzi", "lejek"])
        for r in reguly.REGULY:
            self.assertTrue(r.nazwa and r.zrodlo.startswith(ZRODLA_POCZATEK))

    def test_uruchom_kolejnosc_swiatlo_krok(self):
        w = kontrola.uruchom(scenariusz(), {}, KURS, TERAZ)
        self.assertEqual(w["teraz"], "2026-12-12T12:00")
        self.assertEqual(w["swiatlo"], "czerwone")
        kolejnosc = ["czerwone", "zolte", "brak_danych", "zielone"]
        idx = [kolejnosc.index(x["swiatlo"]) for x in w["wyniki"]]
        self.assertEqual(idx, sorted(idx))
        czerwone = [x["id"] for x in w["wyniki"] if x["swiatlo"] == "czerwone"]
        # krok według wpływu (PRIORYTET): domknięcie przed dopływem i budżetem, nie kolejność listy
        self.assertEqual(czerwone[0], "termin_w_odpowiedzi")
        self.assertEqual(czerwone, sorted(czerwone, key=reguly.priorytet))
        self.assertIn("kanal_wylaczony", czerwone)
        self.assertIn("suma_budzetow", czerwone)
        tw = [x for x in w["wyniki"] if x["id"] == "termin_w_odpowiedzi"][0]
        self.assertEqual(w["nastepny_krok"], tw["nastepny_krok"])
        kw = [x for x in w["wyniki"] if x["id"] == "kanal_wylaczony"][0]
        self.assertIn("Czat - Oferta wyłączona 8.12 20:15", kw["wniosek"])
        self.assertEqual(w["liczby"]["czerwone"], len(czerwone))
        self.assertEqual(w["liczby"]["rozmowy_zapytania"], 2)
        self.assertIn("czas_odpowiedzi_min", w["liczby"])

    def test_krok_z_zoltej_gdy_brak_czerwonych(self):
        d = rejestr(kampanie=[kampania("A", "rozmowy", budzet=10), kampania("B", "zgloszenia", budzet=10)])
        w = kontrola.uruchom(d, {}, KURS, TERAZ)
        self.assertEqual(w["swiatlo"], "zolte")
        self.assertEqual(w["nastepny_krok"], [x for x in w["wyniki"] if x["swiatlo"] == "zolte"][0]["nastepny_krok"])

    def test_pusty_rejestr_i_brak_kursu(self):
        w = kontrola.uruchom({}, None, None, TERAZ)
        self.assertEqual(w["swiatlo"], "brak_danych")
        self.assertTrue(w["nastepny_krok"])
        self.assertIsNone(w["dane_do"])
        ctx = kontrola.kontekst({}, {}, {}, TERAZ)
        self.assertEqual(ctx["progi"]["koszt_zgloszenia"], 25)
        self.assertIsNone(ctx["limit_dzienny"])

    def test_progi_z_kursu(self):
        ctx = kontrola.kontekst({}, {}, {"progi": {"dni_bez_kontaktu": 5}}, TERAZ)
        self.assertEqual(ctx["progi"]["dni_bez_kontaktu"], 5)
        w = ocen(reguly.kanal_wylaczony, wylaczony_czat(), kurs={"progi": {"dni_bez_kontaktu": 5}})
        self.assertEqual(w["swiatlo"], "zielone")

    def test_bez_dlugich_myslnikow_i_kroki_dla_wlasciciela(self):
        scen = [scenariusz(), wylaczony_czat("2026-12-11T10:00"), rejestr()]
        for d in scen:
            w = kontrola.uruchom(copy.deepcopy(d), {}, KURS, TERAZ)
            teksty = [w["nastepny_krok"], kontrola.raport_md(w, "Firma – test")]
            for x in w["wyniki"]:
                teksty += [x["wniosek"], x["nastepny_krok"], x["nazwa"], x["zrodlo"]] + x["dowody"]
                self.assertTrue(x["nastepny_krok"].startswith(DOZWOLONE_KROKI), x["nastepny_krok"])
                low = x["nastepny_krok"].lower()
                for zakaz in ("automatycznie", "silnik wyłączy", "silnik zmieni", "wyślij do klienta"):
                    self.assertNotIn(zakaz, low)
                if x["swiatlo"] in ("czerwone", "zolte") and x["nastepny_krok"].startswith("Włącz"):
                    self.assertIn("(decyzja właściciela)", x["nastepny_krok"])
            for t in teksty:
                for m in DLUGIE:
                    self.assertNotIn(m, t)

    def test_blad_reguly_nie_zatrzymuje_kontroli(self):
        d = rejestr(kampanie=[kampania("A")], leady=[{"id": "#1", "pierwszy_kontakt": "2026-12-01",
                                                      "pierwsza_odpowiedz": 5}])
        w = kontrola.uruchom(d, {}, KURS, TERAZ)
        self.assertEqual(len({x["id"] for x in w["wyniki"]}), len(w["wyniki"]))

    def test_raport_md_i_zapis(self):
        w = kontrola.uruchom(scenariusz(), {}, KURS, TERAZ)
        md = kontrola.raport_md(w, "Firma testowa")
        linie = md.splitlines()
        self.assertEqual(linie[0], "# Kontrola kierunku: Firma testowa, 12.12.2026")
        self.assertTrue(any(x.startswith("Dane do: ") for x in linie))
        pozycje = [md.index(s) for s in ("## Stan", "## Czerwone", "## Żółte", "## Zielone") if s in md]
        self.assertEqual(pozycje, sorted(pozycje))
        self.assertIn("Następny krok: " + w["nastepny_krok"], md)
        self.assertIn("Źródło: wiedza/zasady-rynku.md", md)
        with tempfile.TemporaryDirectory() as tmp:
            p = kontrola.zapisz_raport(tmp, w, "Firma testowa")
            self.assertEqual(p, os.path.join(os.path.realpath(tmp), "marketing", "raporty", "kontrola-2026-12-12.md"))
            with open(p, encoding="utf-8") as f:
                self.assertEqual(f.read(), md)
            w2 = kontrola.uruchom(rejestr(), {}, KURS, "2026-12-12T18:00")
            self.assertEqual(kontrola.zapisz_raport(tmp, w2, "Firma testowa"), p)
            with open(p, encoding="utf-8") as f:
                self.assertIn("## Brak danych", f.read())
            self.assertEqual(os.listdir(os.path.dirname(p)), ["kontrola-2026-12-12.md"])


# ---------------------------------------------------------------- runda 2 (16.12)

def decyzja(kiedy, co, sprawdzic_po, wynik=None, nr=1):
    return {"id": "d%d" % nr, "kiedy": kiedy, "kto": "właściciel", "co": co, "dlaczego": None,
            "oczekiwany_efekt": None, "sprawdzic_po": sprawdzic_po, "wynik": wynik}


def lead2(nr, kiedy, kolej=None, ostatnia=None, szkic=None, etap="zapytanie", etapy=()):
    x = lead(nr, kiedy, etap=etap)
    x["etapy"] = [{"etap": e, "kiedy": k} for e, k in etapy]
    x.update(kolej=kolej, ostatnia_wiadomosc=ostatnia, szkic=szkic)
    return x


class Priorytet(Pomoc):
    def test_krok_wedlug_wplywu_nie_kolejnosci_listy(self):
        # drogi formularz (koszt, czerwone) i zapytanie bez terminu (domknięcie, czerwone): krok z domknięcia
        d = rejestr(kampanie=[kampania("Formularz - Oferta", "zgloszenia", start="2026-12-01")],
                    wskazniki=[migawka("Formularz - Oferta", "2026-12-01", "2026-12-11", 112, narastajaco=True,
                                       zgloszenia=1)],
                    leady=[lead(1, "2026-12-11T10:00", "Formularz - Oferta", termin=False)])
        w = kontrola.uruchom(d, {}, KURS, TERAZ)
        czerwone = [x["id"] for x in w["wyniki"] if x["swiatlo"] == "czerwone"]
        self.assertIn("koszt_kontaktu", czerwone)
        self.assertEqual(czerwone[0], "termin_w_odpowiedzi")
        self.assertTrue(w["nastepny_krok"].startswith("Wyślij odpowiedzi"), w["nastepny_krok"])


class OtwarteDecyzje(Pomoc):
    def dane(self, wydane=112, zgloszenia=1, decyzje=()):
        return rejestr(kampanie=[kampania("Formularz - Oferta", "zgloszenia", start="2026-12-01")],
                       wskazniki=[migawka("Formularz - Oferta", "2026-12-01", "2026-12-11", wydane, narastajaco=True,
                                          zgloszenia=zgloszenia)],
                       zdarzenia=[zdarzenie("2026-12-11T16:26", "Formularz - Oferta", "budzet_dzienny", 42, 15)],
                       decyzje=list(decyzje))

    def test_koszt_3x_zostaje_czerwony_krok_odsyla_do_daty(self):
        d = self.dane(decyzje=[decyzja("2026-12-11T16:26", "Formularz - Oferta z 42 na 15 zł dziennie.",
                                       "2026-12-17")])
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "czerwone")
        self.assertTrue(w["nastepny_krok"].startswith("Decyzja z 11.12 obowiązuje"), w["nastepny_krok"])
        self.assertIn("ocena 17.12", w["nastepny_krok"])
        self.assertIn("Poczekaj do 17.12", w["nastepny_krok"])
        self.assertNotIn("Zdecyduj o zmianie", w["nastepny_krok"])

    def test_koszt_ponizej_3x_przy_decyzji_najwyzej_zolte(self):
        d = self.dane(wydane=62, decyzje=[decyzja("2026-12-11T16:26", "Formularz - Oferta: budżet 15 zł.",
                                                  "2026-12-17")])
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "zolte")      # 62 zł = 2,5× celu, bez decyzji czerwone
        self.assertIn("Decyzja z 11.12", w["nastepny_krok"])
        self.swiatlo(ocen(reguly.koszt_kontaktu, self.dane(wydane=62)), "czerwone")

    def test_decyzja_po_terminie_albo_z_wynikiem_nie_odracza(self):
        for dec in (decyzja("2026-12-05", "Formularz - Oferta", "2026-12-10"),
                    decyzja("2026-12-11", "Formularz - Oferta", "2026-12-17", wynik="ocenione"),
                    decyzja("2026-12-13", "Formularz - Oferta", "2026-12-17")):   # decyzja po chwili kontroli
            w = ocen(reguly.koszt_kontaktu, self.dane(wydane=62, decyzje=[dec]))
            self.assertEqual(w["swiatlo"], "czerwone", dec)
            self.assertTrue(w["nastepny_krok"].startswith("Zdecyduj"), w["nastepny_krok"])

    def test_kamien_kursu_zmienia_tylko_krok(self):
        kurs = dict(KURS, kamienie=[{"id": "m5", "nazwa": "Formularz: drugie zgłoszenie albo wyłączenie",
                                     "termin": "2026-12-21", "kryterium": "2. zgłoszenie do 21.12", "stan": "otwarty"}])
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, self.dane(wydane=62), kurs=kurs), "czerwone")
        self.assertTrue(w["nastepny_krok"].startswith("Kamień kursu „Formularz: drugie zgłoszenie"), w)
        self.assertIn("21.12", w["nastepny_krok"])

    def test_czeste_zmiany_poczekaj_do_oceny(self):
        d = self.dane(decyzje=[decyzja("2026-12-11T16:26", "Formularz - Oferta z 42 na 15 zł.", "2026-12-17")])
        w = self.swiatlo(ocen(reguly.czeste_zmiany, d), "zolte")
        self.assertIn("Poczekaj do 17.12", w["nastepny_krok"])
        self.assertNotIn("Zdecyduj o zmianach", w["nastepny_krok"])

    def test_kanal_wylaczony_kamien_nie_odracza_wlaczenia(self):
        kurs = dict(KURS, kamienie=[{"id": "m6", "nazwa": "Czat - Oferta bez edycji", "termin": "2026-12-22",
                                     "kryterium": "", "stan": "otwarty"}])
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, wylaczony_czat(), kurs=kurs), "czerwone")
        self.assertTrue(w["nastepny_krok"].startswith("Włącz z powrotem"))


class DopasowanieReklam(Pomoc):
    def dane(self, **kod):
        k = kampania("Formularz - Oferta", "zgloszenia", start="2026-12-01", reklamy=["F1", "F4"])
        m = [migawka("F1 Drzwi od 1590", "2026-12-10", "2026-12-10T20:00", 10, poziom="reklama", zgloszenia=1),
             migawka("Lepsze audio", "2026-12-10", "2026-12-10T20:00", 5, poziom="reklama", zgloszenia=0, **kod)]
        return rejestr(kampanie=[k], wskazniki=m)

    def test_po_prefiksie_i_kodzie(self):
        w = ocen(reguly.koszt_kontaktu, self.dane(kod="F4"), "2026-12-11T12:00",
                 kurs=dict(KURS, progi={"min_wydatki_oceny": 0}))
        self.assertEqual(w["liczby"]["wydane"], 15)
        self.assertEqual(w["liczby"]["kontakty"], 1)
        w = ocen(reguly.koszt_kontaktu, self.dane(), "2026-12-11T12:00", kurs=dict(KURS, progi={"min_wydatki_oceny": 0}))
        self.assertEqual(w["liczby"]["wydane"], 10)            # bez kodu i z obcym prefiksem: nie ta kampania

    def test_reklamy_nie_dublują_kampanii_w_wydatkach(self):
        d = self.dane(kod="F4")
        d["wskazniki"].append(migawka("Formularz - Oferta", "2026-12-10", "2026-12-10T20:00", 15, zgloszenia=1))
        d["leady"] = [lead(1, "2026-12-08T10:00")]
        w = ocen(reguly.brak_kontaktow, d, "2026-12-11T12:00")
        self.assertEqual(w["liczby"]["wydane"], 15)


class KanalWylaczonyRunda2(Pomoc):
    def test_kwoty_przyciete_do_przerwy_i_bez_zera(self):
        d = wylaczony_czat()
        d["kampanie"].append(kampania("Post: nowość", "zgloszenia", budzet=30, start="2026-12-01"))
        d["wskazniki"] = [migawka("Formularz - Oferta", "2026-12-06", "2026-12-11", 120, zgloszenia=0),
                          migawka("Post: nowość", "2026-12-06", "2026-12-11", 0, zgloszenia=0)]
        w = self.swiatlo(ocen(reguly.kanal_wylaczony, d), "czerwone")
        linia = [x for x in w["dowody"] if x.startswith("W tym czasie wydawały")][0]
        # 6-11.12 (6 dni) po 20 zł; przerwa od 8.12 20:15 do końca migawki: 3 dni 3,75 h = 63,12 zł
        self.assertIn("Formularz - Oferta (ok. 63,12 zł w migawkach)", linia)
        self.assertNotIn("Post: nowość", linia)              # 0 zł i są migawki: ani kwota, ani „z budżetem”


class EtapNaChwile(Pomoc):
    def test_lejek_z_historii_etapow(self):
        leady_ = [lead2(i, "2026-12-01", etap="ogledziny", etapy=(("zapytanie", "2026-12-01"),
                                                                ("ogledziny", "2026-12-10"))) for i in range(3)]
        leady_ += [lead2(i, "2026-12-01") for i in range(3, 6)]
        leady_.append(lead2(9, "2026-12-13"))               # po chwili kontroli: pominięty
        w = ocen(reguly.lejek, rejestr(leady=leady_), "2026-12-09T12:00")
        self.assertEqual(w["liczby"]["ogledziny"], 0)
        self.assertEqual(w["liczby"]["zapytania"], 6)
        w = ocen(reguly.lejek, rejestr(leady=leady_), "2026-12-12T12:00")
        self.assertEqual(w["liczby"]["ogledziny"], 3)
        self.assertEqual(reguly.etap_na(leady_[0], reguly.parse("2026-12-05")), "zapytanie")


class FollowUp(Pomoc):
    def test_czeka_studio_ponad_godzine_czerwone(self):
        d = rejestr(leady=[lead2(1, "2026-12-12T09:00", kolej="wlasciciel", ostatnia="2026-12-12T10:30")])
        w = self.swiatlo(ocen(reguly.follow_up, d), "czerwone")
        self.assertIn("czeka na odpowiedź studia", w["wniosek"])
        self.assertTrue(w["nastepny_krok"].startswith("Odpowiedz #1"))

    def test_kolej_klienta_rytm(self):
        d = rejestr(leady=[lead2(1, "2026-12-08", kolej="klient", ostatnia="2026-12-10T10:00")])
        w = self.swiatlo(ocen(reguly.follow_up, d), "zolte")
        self.assertIn("#1 nigdy nie dostał ceny: jedna wiadomość z ceną", w["nastepny_krok"])   # zimny (runda 6 C)
        d = rejestr(leady=[lead2(1, "2026-12-01", kolej="klient", ostatnia="2026-12-06T10:00")])
        self.swiatlo(ocen(reguly.follow_up, d), "czerwone")
        d = rejestr(leady=[lead2(1, "2026-12-01", kolej="klient", ostatnia="2026-12-12T08:00")])
        self.swiatlo(ocen(reguly.follow_up, d), "zielone")

    def test_szkice_krok_wysyla_tylko_wlasciciel(self):
        d = rejestr(leady=[lead2(1, "2026-12-01", kolej="klient", ostatnia="2026-12-03", szkic=True),
                           lead2(2, "2026-12-01", kolej="klient", ostatnia="2026-12-11T20:00", szkic=True),
                           lead2(3, "2026-12-01", kolej="klient", ostatnia="2026-12-03", etap="stracony")])
        w = self.swiatlo(ocen(reguly.follow_up, d), "czerwone")
        self.assertTrue(w["nastepny_krok"].startswith("Wyślij szkice dziś: #2, #1 (wysyła tylko właściciel)"),
                        w["nastepny_krok"])
        self.assertIn("szkice czekają na wysłanie przez właściciela", w["wniosek"].lower().replace("2 szkice czeka",
                                                                                                   "szkice czekają"))
        self.assertEqual(w["liczby"]["otwarte"], 2)

    def test_szkic_bez_daty_nie_liczy_sie_wstecz(self):
        d = rejestr(leady=[lead2(1, "2026-12-01", kolej="klient", ostatnia="2026-12-11T09:00", szkic=True)],
                    tresci=tresci("2026-12-14T10:00"))      # najnowszy wpis rejestru 14.12
        w = ocen(reguly.follow_up, d, "2026-12-12T08:00")
        self.assertEqual(w["liczby"]["szkice"], 0)
        w = ocen(reguly.follow_up, d, "2026-12-13T12:00")    # dzień przed najnowszym wpisem: liczy się
        self.assertEqual(w["liczby"]["szkice"], 1)

    def test_brak_pol_brak_danych(self):
        w = self.swiatlo(ocen(reguly.follow_up, rejestr(leady=[lead(1, "2026-12-01")])), "brak_danych")
        self.assertIn("kolej", w["wniosek"])
        self.assertTrue(w["nastepny_krok"].startswith("Uzupełnij"))


class KosztKlienta(Pomoc):
    def dane(self, wydane, *leady_):
        return rejestr(kampanie=[kampania("Czat", "rozmowy")],
                       wskazniki=[migawka("Czat", "2026-12-01", "2026-12-10", wydane, rozmowy=5)], leady=list(leady_))

    def test_zero_klientow(self):
        w = self.swiatlo(ocen(reguly.koszt_klienta, self.dane(620, lead2(1, "2026-12-02", etap="ogledziny"))),
                         "czerwone")
        self.assertIn("0 klientów", w["wniosek"])
        self.assertIn("620 zł", w["wniosek"])
        self.assertTrue(any("(ok. 620 zł na jedno)" in x for x in w["dowody"]))
        self.assertTrue(any("próg domyślny silnika" in x for x in w["dowody"]))
        self.swiatlo(ocen(reguly.koszt_klienta, self.dane(400)), "zolte")
        self.swiatlo(ocen(reguly.koszt_klienta, self.dane(100)), "brak_danych")

    def test_z_klientem(self):
        w = self.swiatlo(ocen(reguly.koszt_klienta, self.dane(240, lead2(1, "2026-12-02", etap="klient"))), "zielone")
        self.assertEqual(w["liczby"]["koszt_klienta"], 240)
        kurs = dict(KURS, progi={"koszt_klienta": 100})
        w = self.swiatlo(ocen(reguly.koszt_klienta, self.dane(240, lead2(1, "2026-12-02", etap="klient")),
                              kurs=kurs), "czerwone")
        self.assertFalse(any("próg domyślny" in x for x in w["dowody"]))


class KamienieDecyzje(Pomoc):
    def test_po_terminie_i_do_oceny(self):
        kurs = dict(KURS, kamienie=[{"nazwa": "Szkice wysłane", "termin": "2026-12-10", "stan": "otwarty"},
                                    {"nazwa": "Opinie", "termin": "2026-12-20", "stan": "otwarty"}])
        w = self.swiatlo(ocen(reguly.kamienie_decyzje, rejestr(), kurs=kurs), "zolte")
        self.assertTrue(w["nastepny_krok"].startswith("Oceń kamień „Szkice wysłane”"))
        d = rejestr(decyzje=[decyzja("2026-12-05", "Budżet 15 zł", "2026-12-11")])
        w = self.swiatlo(ocen(reguly.kamienie_decyzje, d), "zolte")
        self.assertTrue(w["nastepny_krok"].startswith("Oceń decyzję z 5.12"))

    def test_zielone_i_brak_danych(self):
        kurs = dict(KURS, kamienie=[{"nazwa": "Szkice", "termin": "2026-12-12", "stan": "otwarty"},
                                    {"nazwa": "Stare", "termin": "2026-12-01", "stan": "osiagniety"}])
        self.swiatlo(ocen(reguly.kamienie_decyzje, rejestr(), kurs=kurs), "zielone")   # termin dziś: do końca dnia
        d = rejestr(decyzje=[decyzja("2026-12-05", "Budżet", "2026-12-11", wynik="ok")])
        self.swiatlo(ocen(reguly.kamienie_decyzje, d), "zielone")
        self.swiatlo(ocen(reguly.kamienie_decyzje, rejestr()), "brak_danych")


class MartwyOkres(Pomoc):
    KURS_S = dict(KURS, martwe_okresy=[{"od": "2026-12-24", "do": "2026-12-27", "nazwa": "święta"}])

    def test_przed_swietami_zolte(self):
        d = rejestr(leady=[lead2(1, "2026-12-01", etap="wycena"), lead2(2, "2026-12-01", etap="termin"),
                           lead2(3, "2026-12-01", etap="ogledziny"), lead2(4, "2026-12-01")])
        w = self.swiatlo(ocen(reguly.martwy_okres, d, "2026-12-15T20:15", kurs=self.KURS_S), "zolte")
        self.assertIn("#1, #2", w["wniosek"])
        self.assertTrue(w["nastepny_krok"].startswith("Umów oględziny przed okresem „święta” (najpóźniej 23.12)"))
        kurs = dict(self.KURS_S, etap_spotkania="pomiar")
        w = ocen(reguly.martwy_okres, d, "2026-12-15T20:15", kurs=kurs)
        self.assertTrue(w["nastepny_krok"].startswith("Umów pomiar"))

    def test_daleko_albo_bez_okresow(self):
        d = rejestr(leady=[lead2(1, "2026-12-01", etap="wycena")])
        self.swiatlo(ocen(reguly.martwy_okres, d, "2026-12-01T10:00", kurs=self.KURS_S), "zielone")
        self.assertIsNone(ocen(reguly.martwy_okres, d))


class ZmianyAgenta(Pomoc):
    def test_agent_zolte_wlasciciel_zielone(self):
        d = rejestr(kampanie=[kampania("A")], zdarzenia=[zdarzenie("2026-12-10T17:00", "A", "budzet_dzienny", 12, 42,
                                                                    kto="agent")])
        w = self.swiatlo(ocen(reguly.zmiany_agenta, d), "zolte")
        self.assertIn("tylko odczyt", w["wniosek"])
        d["zdarzenia"][0]["kto"] = "właściciel"
        self.swiatlo(ocen(reguly.zmiany_agenta, d), "zielone")


class RozproszenieStronaPrzerwa(Pomoc):
    def test_rozproszenie_zostaw_te_z_kontaktami(self):
        d = rejestr(kampanie=[kampania("Czat", "rozmowy"), kampania("Formularz", "zgloszenia")],
                    wskazniki=[migawka("Czat", "2026-12-01", "2026-12-10", 120, rozmowy=10),
                               migawka("Formularz", "2026-12-01", "2026-12-10", 100, zgloszenia=1)])
        w = self.swiatlo(ocen(reguly.rozproszenie, d), "zolte")
        self.assertIn("zostaw Czat", w["nastepny_krok"])
        self.assertIn("Czego nie robić 1", w["zrodlo"])

    def test_strona_kampania_na_klikniecia_wynik_przed_koncem(self):
        d = rejestr(kampanie=[kampania("Ruch - Bon", "klikniecia", koniec="2026-12-19T23:59")],
                    wskazniki=[migawka("Ruch - Bon", "2026-12-07", "2026-12-11", 60, klikniecia=157,
                                       wyswietlenia_strony=48)])
        w = self.swiatlo(ocen(reguly.strona_docelowa, d), "zolte")
        self.assertTrue(w["nastepny_krok"].startswith("Sprawdź wynik Ruch - Bon (sprzedaż, kontakty) przed końcem "
                                                      "kampanii 19.12"), w["nastepny_krok"])
        self.assertIn("nie oceniaj jej po kliknięciach", w["nastepny_krok"])

    def test_przerwa_biezaca_i_sam_dzien_koniec_dnia(self):
        # najdłuższa zamknięta przerwa (1-9.12) tylko jako dowód; ocena po bieżącej (9.12 koniec dnia do teraz)
        w = self.swiatlo(ocen(reguly.przerwa_tresci, rejestr(tresci=tresci("2026-12-01", "2026-12-09")),
                              "2026-12-11T12:00"), "zielone")
        self.assertEqual(w["liczby"]["biezaca_przerwa_dni"], 1.5)
        self.assertTrue(any("Najdłuższa zamknięta przerwa" in x and "8 dni" in x for x in w["dowody"]))


class Uniwersalnosc(Pomoc):
    def test_firma_bez_meta_bez_falszywych_czerwonych(self):
        d = rejestr(kampanie=[dict(kampania("Google - Usługa", "polaczenia", budzet=15), kanal="google")],
                    leady=[dict(lead(i, "2026-12-%02dT10:00" % (i + 1), zrodlo="telefon"), kanal="google")
                           for i in range(8)])
        w = kontrola.uruchom(d, {}, {"budzet": {"miesieczny_limit": 600}}, TERAZ)
        self.assertEqual([x["id"] for x in w["wyniki"] if x["swiatlo"] == "czerwone"], ["lejek"])
        cz = [x for x in w["wyniki"] if x["id"] == "czeste_zmiany"][0]
        self.assertEqual(cz["swiatlo"], "zielone")
        lj = [x for x in w["wyniki"] if x["id"] == "lejek"][0]
        self.assertTrue(any("próg domyślny silnika" in x for x in lj["dowody"]))

    def test_etap_spotkania_w_tekstach(self):
        d = rejestr(leady=[lead(i, "2026-12-01") for i in range(6)])
        w = ocen(reguly.lejek, d, kurs=dict(KURS, etap_spotkania="pomiar"))
        self.assertIn("doszło do etapu „pomiar”", w["wniosek"])

    def test_wylaczona_bez_pomiaru_nie_jest_glownym_wnioskiem(self):
        d = rejestr(kampanie=[kampania("Formularz", "zgloszenia", start="2026-12-01"),
                              dict(kampania("Google", "zgloszenia", start="2026-11-20"), kanal="google")],
                    zdarzenia=[dict(zdarzenie("2026-12-02", "Google", "stan", "wl", "wyl"), kanal="google")],
                    wskazniki=[migawka("Formularz", "2026-12-01", "2026-12-11", 112, narastajaco=True, zgloszenia=1),
                               migawka("Google", "2026-11-20", "2026-12-01T23:59", 270, narastajaco=True,
                                       klikniecia=67)])
        w = self.swiatlo(ocen(reguly.koszt_kontaktu, d), "czerwone")
        self.assertTrue(w["wniosek"].startswith("Formularz: 112 zł za 1 zgłoszenie"), w["wniosek"])
        g = [x for x in w["dowody"] if x.startswith("Google")][0]
        self.assertIn("brak pomiaru zgłoszeń", g)
        self.assertIn("wyłączona 2.12", g)
        self.assertNotIn("0 zgłoszeń", g)


class Runda3(Pomoc):
    """Poprawki rundy 3 (UMOWA.md, sekcja Runda 3)."""

    def test_kolejnosc_leadow_i_termin_wyslania(self):
        d = rejestr(leady=[dict(lead2(1, "2026-12-01", kolej="klient", ostatnia="2026-12-05", szkic=True), wartosc=1590),
                           dict(lead2(2, "2026-12-01", kolej="klient", ostatnia="2026-12-04", szkic=True,
                                      etap="wycena"), wartosc=2790),
                           dict(lead2(3, "2026-12-01", kolej="klient", ostatnia="2026-12-03", szkic=True,
                                      etap="termin"), wartosc=5290),
                           dict(lead2(4, "2026-12-01", kolej="klient", ostatnia="2026-12-08", szkic=True), wartosc=1590),
                           dict(lead2(5, "2026-12-01", kolej="klient", ostatnia="2026-12-02", szkic=True), wartosc=2790)])
        w = ocen(reguly.follow_up, d, "2026-12-12T12:00")
        # wycena/termin przed zapytaniem, potem wartość malejąco, potem najnowsza ostatnia wiadomość
        self.assertTrue(w["nastepny_krok"].startswith("Wyślij szkice dziś: #3, #2, #5, #4, #1 "), w["nastepny_krok"])
        self.assertEqual(w["liczby"]["kolejnosc"], ["#3", "#2", "#5", "#4", "#1"])
        w = ocen(reguly.follow_up, d, "2026-12-12T18:30")
        self.assertTrue(w["nastepny_krok"].startswith("Wyślij szkice jutro do 10:00: #3"), w["nastepny_krok"])
        # bez szkiców: krok z terminem, kolejność ta sama
        for x in d["leady"]:
            x["szkic"] = False
        w = ocen(reguly.follow_up, d, "2026-12-12T12:00")
        self.assertTrue(w["nastepny_krok"].startswith("Wyślij dziś (wysyła tylko właściciel): "), w["nastepny_krok"])
        self.assertIn("#5, #4, #1 nigdy nie dostali ceny: jedna wiadomość z ceną", w["nastepny_krok"])
        self.assertIn("#3, #2: kolejna próba z nową wartością", w["nastepny_krok"])

    def test_nastepny_kontakt_poza_lista_do_zrobienia(self):
        kurs = dict(KURS, martwe_okresy=[{"od": "2026-12-24", "do": "2026-12-27", "nazwa": "święta"}])
        d = rejestr(leady=[dict(lead2(1, "2026-12-05", kolej="klient", ostatnia="2026-12-09", etap="wycena"),
                                termin=False, nastepny_kontakt="2027-01-02"),
                           dict(lead2(2, "2026-12-05", kolej="klient", ostatnia="2026-12-09", etap="wycena"),
                                termin=False)])
        d["leady"][0]["odpowiedz_termin"] = d["leady"][1]["odpowiedz_termin"] = False
        teraz = "2026-12-15T20:15"
        w = ocen(reguly.follow_up, d, teraz, kurs=kurs)
        self.assertEqual(w["liczby"]["czeka_klient"], 1)
        self.assertNotIn("#1,", w["nastepny_krok"])
        self.assertTrue(w["nastepny_krok"].endswith("#1: kontakt 2.01."), w["nastepny_krok"])
        self.assertTrue(any("#1: kontakt 2.01" in x for x in w["dowody"]))
        w = ocen(reguly.termin_w_odpowiedzi, d, teraz, kurs=kurs)
        self.assertRegex(w["wniosek"], r"\b0 z 2\b")                 # licznik: fakt historyczny
        self.assertIn("bez terminu: #2 (", w["nastepny_krok"])
        self.assertIn("#1: kontakt 2.01", w["nastepny_krok"])
        w = ocen(reguly.martwy_okres, d, teraz, kurs=kurs)
        self.assertIn("(najpóźniej 23.12): #2 (", w["nastepny_krok"])
        self.assertIn("#1: kontakt 2.01", w["nastepny_krok"])
        self.assertEqual(w["liczby"]["do_umowienia"], 1)
        # po uzgodnionej dacie lead wraca do listy
        w = ocen(reguly.follow_up, d, "2027-01-02T12:00", kurs=kurs)
        self.assertEqual(w["liczby"]["czeka_klient"], 2)
        self.assertEqual(w["liczby"]["odlozone"], 0)

    def test_prognoza_progu_oceny_przy_otwartej_decyzji(self):
        d = rejestr(kampanie=[kampania("Formularz - Oferta", "zgloszenia", budzet=12, start="2026-12-09")],
                    zdarzenia=[zdarzenie("2026-12-15T16:00", "Formularz - Oferta", "budzet_dzienny", 42, 15)],
                    wskazniki=[migawka("Formularz - Oferta", "2026-12-09", "2026-12-15T16:00", 112,
                                       narastajaco=True, zgloszenia=1),
                               migawka("Formularz - Oferta", "2026-12-15T16:00", "2026-12-15T20:00", 5)],
                    decyzje=[decyzja("2026-12-15T16:00", "Formularz - Oferta z 42 na 15 zł dziennie", "2026-12-21")])
        kurs = dict(KURS, progi={"koszt_zgloszenia": 25, "mnoznik_kosztu": 2, "min_wydatki_oceny": 30})
        w = ocen(reguly.koszt_kontaktu, d, "2026-12-15T20:00", kurs=kurs)
        # próg oceny: większe z 2 × 25 zł i 30 zł = 50 zł; od zmiany 5 zł, zostaje 45 zł przy 15 zł dziennie = 3 dni
        self.assertIn("przy 15 zł dziennie próg oceny 50 zł wypada ok. 18.12", w["nastepny_krok"])
        self.assertIn("decyzja z 15.12, ocena 21.12", w["nastepny_krok"])
        self.assertTrue(any(x.startswith("Prognoza: od zmiany 15.12 16:00 wydane ok. 5 zł") for x in w["dowody"]),
                        w["dowody"])
        self.assertEqual(w["liczby"]["prog_oceny_dnia"], "2026-12-18")
        # bez otwartej decyzji: bez prognozy
        d["decyzje"] = []
        w = ocen(reguly.koszt_kontaktu, d, "2026-12-15T20:00", kurs=kurs)
        self.assertFalse(any("Prognoza" in x for x in w["dowody"]))

    def test_listy_obciete_z_dopiskiem(self):
        self.assertEqual(reguly.lista_tekst(list("abcdefghij"), 8), "a, b, c, d, e, f, g, h i 2 inne")
        self.assertEqual(reguly.lista_tekst(list("abc"), 8), "a, b, c")
        self.assertEqual(reguly.lista_tekst(list("abcdefghi"), 8), "a, b, c, d, e, f, g, h i 1 inny")
        leady_ = [lead2(i, "2026-12-01", kolej="klient", ostatnia="2026-12-03") for i in range(1, 13)]
        w = ocen(reguly.follow_up, rejestr(leady=leady_))
        kolej = [x for x in w["dowody"] if x.startswith("Kolej klienta")][0]
        self.assertIn(" i 4 inne;", kolej)
        studio = [lead2(i, "2026-12-12T08:00", kolej="wlasciciel", ostatnia="2026-12-12T08:00") for i in range(1, 11)]
        w = ocen(reguly.follow_up, rejestr(leady=studio))
        self.assertTrue(any(x.startswith("Czeka na odpowiedź studia") and " i 2 inne;" in x for x in w["dowody"]))
        zd = [zdarzenie("2026-12-%02dT10:00" % (i + 5), "K%d" % i, "budzet_dzienny", 10, 20) for i in range(8)]
        w = ocen(reguly.czeste_zmiany, rejestr(kampanie=[kampania("K%d" % i) for i in range(8)], zdarzenia=zd))
        self.assertIn("Podobnie: K2, K3, K4, K5, K6 i 1 inny.", w["wniosek"])   # 6 obiektów, pokazane 5
        kurs = dict(KURS, kamienie=[{"nazwa": "K%d" % i, "termin": "2026-12-0%d" % (i % 9 + 1), "stan": "otwarty"}
                                    for i in range(10)])
        w = ocen(reguly.kamienie_decyzje, rejestr(), kurs=kurs)
        self.assertTrue(any(x.startswith("I 2 inne kamienie") for x in w["dowody"]), w["dowody"])

    def test_daty_wpisow_z_sama_data(self):
        w = ocen(reguly.przerwa_tresci, rejestr(tresci=tresci("2026-12-06", "2026-12-10", "2026-12-13T17:00")),
                 "2026-12-15T20:15")
        t = " ".join([w["wniosek"]] + w["dowody"])
        self.assertIn("Najdłuższa zamknięta przerwa w 14 dniach: 4 dni (od 6.12 do 10.12)", t)
        self.assertNotIn("11.12", t)                               # nie następna północ
        self.assertNotIn("7.12", t)
        # treść z dziś bez godziny: sam dzień, nie godzina z chwili raportu
        w = ocen(reguly.przerwa_tresci, rejestr(tresci=tresci("2026-12-09")), "2026-12-09T23:00")
        t = " ".join([w["wniosek"]] + w["dowody"])
        self.assertIn("ostatnia 9.12.", t)
        self.assertNotIn("23:00", t)
        # kampania z końcem z samą datą: wyłączona tego dnia, nie następnego
        d = rejestr(kampanie=[kampania("Czat", "rozmowy", koniec="2026-12-08"),
                              kampania("Formularz", "zgloszenia", start="2026-12-01")],
                    leady=[lead(1, "2026-12-05T10:00", "Czat")],
                    wskazniki=[migawka("Formularz", "2026-12-08", "2026-12-11", 80, zgloszenia=0)])
        w = ocen(reguly.kanal_wylaczony, d)
        t = " ".join([w["wniosek"]] + w["dowody"])
        self.assertIn("wyłączona 8.12", t)
        self.assertNotIn("9.12", t)

    def test_stan_rozmow_bez_historii(self):
        d = rejestr(leady=[lead2(1, "2026-12-01", kolej="klient", ostatnia="2026-12-03"),
                           dict(lead2(2, "2026-12-01", etap="stracony", etapy=[("zapytanie", "2026-12-01"),
                                                                                ("stracony", "2026-12-14")]),
                                powod_utraty="brak kontaktu"),
                           lead2(3, "2026-12-01")],
                    tresci=tresci("2026-12-15T10:00"))
        w = ocen(reguly.follow_up, d, "2026-12-12T12:00")
        self.assertIn("Stan rozmów z dnia ostatniego wpisu rejestru (15.12): kolej, ostatnia wiadomość i szkice nie "
                      "mają historii.", w["dowody"])
        bez = [x for x in w["dowody"] if "bez kolei" in x]
        self.assertEqual(bez, ["Otwarte leady bez kolei albo daty ostatniej wiadomości: #3."])
        w = ocen(reguly.follow_up, d, "2026-12-15T12:00")
        self.assertFalse(any("Stan rozmów z dnia" in x for x in w["dowody"]))

    def test_suma_niepelna_bez_migawek(self):
        d = rejestr(kampanie=[kampania("Czat", "rozmowy", start="2026-12-01"),
                              kampania("Bon", "klikniecia", start="2026-12-01")],
                    leady=[lead(1, "2026-12-02T10:00", "Czat")],
                    wskazniki=[migawka("Czat", "2026-12-01", "2026-12-12T11:00", 300, rozmowy=1)])
        w = ocen(reguly.brak_kontaktow, d)
        self.assertTrue(any("suma niepełna: brak migawek dla Bon" in x for x in w["dowody"]), w["dowody"])
        w = ocen(reguly.koszt_klienta, d)
        self.assertTrue(any("suma niepełna: brak migawek dla Bon" in x for x in w["dowody"]), w["dowody"])
        d["wskazniki"].append(migawka("Bon", "2026-12-01", "2026-12-12T11:00", 50, klikniecia=10))
        w = ocen(reguly.koszt_klienta, d)
        self.assertFalse(any("suma niepełna" in x for x in w["dowody"]), w["dowody"])

    def test_zmiany_agenta_na_prosbe(self):
        zd = zdarzenie("2026-12-10T17:00", "A", "budzet_dzienny", 12, 42, kto="agent")
        d = rejestr(kampanie=[kampania("A")], zdarzenia=[dict(zd, na_prosbe=True)])
        w = self.swiatlo(ocen(reguly.zmiany_agenta, d), "zielone")
        self.assertIn("na wyraźną prośbę właściciela", w["wniosek"])
        self.assertTrue(any(x.startswith("Na wyraźną prośbę właściciela (informacja): 10.12 17:00 A") for x in w["dowody"]))
        d["zdarzenia"].append(dict(zd, kiedy="2026-12-11T09:00", na_prosbe=None))
        w = self.swiatlo(ocen(reguly.zmiany_agenta, d), "zolte")
        self.assertEqual((w["liczby"]["bez_prosby_14_dni"], w["liczby"]["na_prosbe_14_dni"]), (1, 1))
        self.assertIn("z 11.12 były na Twoją wyraźną prośbę", w["nastepny_krok"])

    def test_zrodla_przerwy_i_martwego_okresu(self):
        self.assertTrue(reguly.przerwa_tresci.zrodlo.startswith("próg z kursu (przerwa_tresci_dni)"))
        self.assertNotIn("pkt 8", reguly.przerwa_tresci.zrodlo)
        self.assertIn("wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 5", reguly.martwy_okres.zrodlo)
        self.assertNotIn("2.7", reguly.martwy_okres.zrodlo)
        with open(os.path.join(os.path.dirname(reguly.__file__), "wiedza", "meta-jak-to-dziala.md"),
                  encoding="utf-8") as f:
            tekst = f.read()
        sekcja3 = tekst.split("## 3.")[1].split("## 4.")[0]
        self.assertIn("5. **Święta", sekcja3)
        self.assertIn("martwy okres", sekcja3)


class Wydajnosc(unittest.TestCase):
    def test_rozlaczne_jak_naiwne(self):
        import datetime as dt
        import random
        rnd = random.Random(7)
        t0 = dt.datetime(2026, 1, 1)
        for _ in range(30):
            lista = []
            for i in range(60):
                a = t0 + dt.timedelta(hours=rnd.randint(0, 200))
                b = a + dt.timedelta(hours=rnd.choice([0, 1, 5, 24, 70]))
                lista.append({"m": {"narastajaco": rnd.random() < 0.2}, "od": a, "do": b, "dl": b - a})
            naiwne = []
            for x in sorted(lista, key=lambda x: (bool(x["m"]["narastajaco"]), x["dl"], x["do"]), reverse=True):
                if not any(reguly.zachodzi(x["od"], x["do"], y["od"], y["do"]) for y in naiwne):
                    naiwne.append(x)
            szybkie = reguly.rozlaczne(lista)
            self.assertEqual({id(x) for x in naiwne}, {id(x) for x in szybkie})
            self.assertEqual([x["od"] for x in szybkie], sorted(x["od"] for x in szybkie))

    def test_duzy_rejestr_ponizej_2_s(self):
        import datetime as dt
        import time
        start = dt.datetime(2025, 1, 1)
        t = lambda i: (start + dt.timedelta(minutes=37 * i)).strftime("%Y-%m-%dT%H:%M")
        K, N = 20, 5000
        d = rejestr(kampanie=[kampania("K%d" % i, reklamy=["R%d" % i]) for i in range(K)])
        d["zdarzenia"] = [zdarzenie(t(i), "K%d" % (i % K), "stan", "wl", "wyl" if i % 2 else "wl") for i in range(N)]
        d["wskazniki"] = [migawka("K%d" % (i % K), t(i), t(i + 1), 5, klikniecia=10, wyswietlenia_strony=4,
                                  rozmowy=i % 2) for i in range(N)]
        d["wskazniki"] += [migawka("R%d Reklama" % (i % K), t(i), t(i + 1), 2, poziom="reklama") for i in range(N)]
        d["leady"] = [lead(i, t(i), "K%d" % (i % K), odp=t(i + 1), termin=True) for i in range(N)]
        d["tresci"] = tresci(*(t(i) for i in range(N)))
        a = time.time()
        kontrola.uruchom(d, {}, dict(KURS, okres={"od": "2025-01-05", "do": "2025-12-31"}),
                         start + dt.timedelta(minutes=37 * N + 60))
        self.assertLess(time.time() - a, 2.0)


class FaktyOkresu(Pomoc):
    def test_kpi_tylko_z_okresu_i_przed_startem(self):
        from marketing import kurs as kurs_m
        d = rejestr(leady=[lead(1, "2026-12-01T10:00"), lead(2, "2026-12-10T10:00", etap="ogledziny")])
        kurs = dict(KURS, okres={"od": "2026-12-05", "do": "2026-12-31"},
                    cele=[{"id": "c1", "nazwa": "Zapytania", "kpi": "rozmowy_zapytania", "cel": 26, "jednostka": "szt.",
                           "kierunek": "min"}])
        w = kontrola.uruchom(d, {}, kurs, TERAZ)
        self.assertEqual(w["liczby"]["rozmowy_zapytania"], 1)
        self.assertEqual(w["liczby"]["ogledziny"], 1)
        c = kurs_m.postep_celow(kurs, w["liczby"])[0]
        self.assertEqual(c["oczekiwane"], 7.22)          # 26 × 7,5 z 27 dni (5-31.12 włącznie)
        self.assertEqual(c["swiatlo"], "czerwone")
        w = kontrola.uruchom(d, {}, kurs, "2026-12-04T12:00")
        self.assertNotIn("rozmowy_zapytania", w["liczby"])
        c = kurs_m.postep_celow(kurs, w["liczby"])[0]
        self.assertEqual((c["swiatlo"], c["uwagi"]), ("brak_danych", "Okres zaczyna się 5.12.2026."))


if __name__ == "__main__":
    unittest.main()


class ProbyRunda6(unittest.TestCase):
    """Runda 6 C: kolejne próby według temperatury leada (pole proby)."""
    T = datetime.datetime(2026, 12, 20, 12, 0)

    def lead(self, **pola):
        l = {"id": "#1", "pierwszy_kontakt": "2026-12-01T10:00", "etap": "zapytanie", "kolej": "klient",
             "ostatnia_wiadomosc": "2026-12-02T10:00"}
        l.update(pola)
        return l

    def test_cieply_rytm_i_limit(self):
        np = reguly.nastepna_proba
        self.assertEqual(np(self.lead(auto_i_zakres=True), self.T), "proba")
        self.assertEqual(np(self.lead(auto_i_zakres=True, proby=["2026-12-19T10:00"]), self.T), None)   # 1 dzień < 2
        self.assertEqual(np(self.lead(auto_i_zakres=True, proby=["2026-12-17T10:00"]), self.T), "proba")
        trzy = ["2026-12-03T10:00", "2026-12-05T10:00", "2026-12-09T10:00"]
        self.assertEqual(np(self.lead(auto_i_zakres=True, proby=trzy), self.T), "ostatnia")
        cztery = trzy + ["2026-12-16T10:00"]
        self.assertIsNone(np(self.lead(auto_i_zakres=True, proby=cztery), self.T))
        self.assertEqual(np(self.lead(auto_i_zakres=True, proby=cztery), datetime.datetime(2026, 12, 23, 11)), "zamknij")

    def test_zimny_jedna_wiadomosc_z_cena(self):
        np = reguly.nastepna_proba
        self.assertEqual(np(self.lead(), self.T), "cena")
        self.assertIsNone(np(self.lead(proby=["2026-12-15T10:00"]), self.T))
        self.assertEqual(np(self.lead(proby=["2026-12-12T10:00"]), self.T), "zamknij")
        self.assertEqual(np(self.lead(etap="wycena", proby=["2026-12-12T10:00"]), self.T), "proba")   # dostał cenę

    def test_krok_i_zamkniecie(self):
        d = rejestr(leady=[dict(self.lead(), id="#1", proby=["2026-12-10T10:00"]),
                           dict(self.lead(), id="#2"), dict(self.lead(), id="#3", odpowiedz_cena=True)])
        w = ocen(reguly.follow_up, d, "2026-12-20T12:00")
        self.assertIn("#2 nigdy nie dostał ceny", w["nastepny_krok"])
        self.assertIn("#3: kolejna próba", w["nastepny_krok"])
        self.assertNotIn("1, 3, 7 i 14", w["nastepny_krok"])
        self.assertEqual(w["liczby"]["do_zamkniecia"], ["#1"])
        self.assertFalse(w["liczby"]["tylko_zamkniecie"])
        self.assertNotIn("\u2013", w["nastepny_krok"])
