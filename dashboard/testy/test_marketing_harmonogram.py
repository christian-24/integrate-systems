"""Silnik „Marketing”, harmonogram (marketing/harmonogram.py, umowa: Runda 4 „harmonogram.py i api.py”).

tick() bez wątku: kontrola o 7:00 i 15:00 raz w każdym terminie, restart w ciągu dnia nadrabia raz (nigdy dwa razy),
zaległe z poprzedniego dnia nie ruszają, projekt wstrzymany i przykładowy pominięty, powiadomienie tylko przy zmianie
i bez danych osób, błąd jednego projektu nie zatrzymuje pozostałych ani wątku. Moduł decyzji to atrapa (pisze go
osobny agent); kontrola reguł podstawiona stałym wynikiem. Wszystko w katalogu tymczasowym.
"""
import datetime
import json
import os
import shutil
import stat
import sys
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

TESTY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTY))
from marketing import harmonogram as H  # noqa: E402
from marketing import kontrola, rejestr  # noqa: E402

DZIEN = datetime.date(2026, 12, 16)          # środa
NAZWY = {"koszt_kontaktu": "Koszt kontaktu", "brak_kontaktow": "Brak kontaktów", "lejek": "Lejek",
         "rozproszenie": "Rozproszenie"}
MYSLNIKI = ("–", "—")


def o(godz, minuty=0, dzien=DZIEN):
    return datetime.datetime(dzien.year, dzien.month, dzien.day, godz, minuty)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M")


def wynik_kontroli(teraz, czerwone=("koszt_kontaktu",)):
    """Stały wynik kontroli: podane reguły czerwone, lejek zielony."""
    wyniki = [{"id": r, "nazwa": NAZWY[r], "swiatlo": "czerwone", "wniosek": "Wniosek %s." % r, "dowody": [],
               "nastepny_krok": "Krok dla reguły %s." % r, "zrodlo": "wiedza/zasady-meta.md, reguła 19", "liczby": {}}
              for r in czerwone]
    wyniki.append({"id": "lejek", "nazwa": "Lejek", "swiatlo": "zielone", "wniosek": "Dobrze.", "dowody": [],
                   "nastepny_krok": "", "zrodlo": "wiedza/zasady-sprzedaz.md", "liczby": {}})
    return {"teraz": iso(teraz), "dane_do": None, "swiatlo": "czerwone" if czerwone else "zielone",
            "nastepny_krok": "Krok.", "wyniki": wyniki, "liczby": {}}


def atrapa_decyzje():
    """Atrapa marketing.decyzje według sygnatur z umowy (Runda 4)."""
    m = types.ModuleType("marketing.decyzje")
    m.wywolania = {"propozycje": 0, "historia": 0, "ocena": 0, "zgodnosc": 0}

    def propozycje_z_kontroli(dane, wynik, teraz):
        m.wywolania["propozycje"] += 1
        czeka = {x.get("klucz"): x for x in dane.get("propozycje") or [] if x.get("stan") == "czeka"}
        nowe, zmienione, wygasle, aktywne = [], [], [], set()
        for w in wynik.get("wyniki") or []:
            if w.get("swiatlo") not in ("czerwone", "zolte"):
                continue
            k = w["id"] + "|"
            aktywne.add(k)
            if k in czeka:
                czeka[k]["dlaczego_rynek"] = "Stan z %s." % iso(teraz)
                zmienione.append(czeka[k]["id"])
                continue
            nowe.append({"kiedy": iso(teraz), "zrodlo_prop": "kontrola", "regula": w["id"], "obiekt": None,
                         "klucz": k, "co": w["nastepny_krok"], "dlaczego_teoria": "wiedza/zasady-meta.md, reguła 19: test",
                         "dlaczego_rynek": "Stan z %s." % iso(teraz), "oczekiwany_efekt": "Niższy koszt.",
                         "miernik": "koszt_kontaktu", "stan": "czeka"})
        wygasle = [x["id"] for k, x in czeka.items() if k not in aktywne]
        return nowe, zmienione, wygasle

    def historia_wpis(wynik, postep_celow, teraz):
        m.wywolania["historia"] += 1
        licz = {s: sum(1 for w in wynik["wyniki"] if w["swiatlo"] == s)
                for s in ("czerwone", "zolte", "zielone", "brak_danych")}
        return {"kiedy": iso(teraz), "swiatlo": wynik["swiatlo"], "licz": licz,
                "reguly": {w["id"]: w["swiatlo"] for w in wynik["wyniki"]}, "cele": {}}

    def kierunek(historia, teraz, dni=7):
        if len(historia) < 2:
            return {"trend": "za_malo_danych", "zdanie": "Za mało.", "zmiany": [], "punkty": []}
        a, b = historia[-2]["licz"]["czerwone"], historia[-1]["licz"]["czerwone"]
        trend = "gorzej" if b > a else "lepiej" if b < a else "bez_zmian"
        return {"trend": trend, "zdanie": "Kierunek %s." % trend, "zmiany": [], "punkty": []}

    def ocena_decyzji(dane, decyzja, teraz, okno_dni=7):
        m.wywolania["ocena"] += 1
        return {"kiedy": iso(teraz), "swiatlo": "zielone", "zdanie": "Kontaktów więcej.", "przed": {"kontakty": 1},
                "po": {"kontakty": 3}}

    def zgodnosc(decyzja, ctx):
        m.wywolania["zgodnosc"] += 1
        assert "teraz" in ctx and "progi" in ctx
        return [{"zasada": "Zmiana budżetu do 20%", "zrodlo": "wiedza/zasady-meta.md, reguła 7", "uwaga": "Zgodna."}]

    def _znajdz(dane, id_):
        p = next((x for x in dane.get("propozycje") or [] if x.get("id") == id_), None)
        if p is None:
            raise KeyError(id_)
        return p

    def przyjmij(dane, id_, teraz, zmiana_co=None, sprawdzic_po=None):
        p = _znajdz(dane, id_)
        d = {"kiedy": iso(teraz), "kto": "właściciel", "co": zmiana_co or p["co"], "dlaczego": p["dlaczego_teoria"],
             "oczekiwany_efekt": p.get("oczekiwany_efekt"), "sprawdzic_po": sprawdzic_po, "propozycja": id_,
             "miernik": p.get("miernik"), "zrodlo": "propozycja %s" % id_}
        return d, dict(p, stan="przyjeta", odpowiedz_kiedy=iso(teraz))

    def odrzuc(dane, id_, teraz, powod):
        p = _znajdz(dane, id_)
        d = {"kiedy": iso(teraz), "kto": "właściciel", "co": "Nie robić: %s" % p["co"], "dlaczego": powod,
             "propozycja": id_, "zrodlo": "propozycja %s" % id_}
        return d, dict(p, stan="odrzucona", odpowiedz_kiedy=iso(teraz), powod_odrzucenia=powod)

    for f in (propozycje_z_kontroli, historia_wpis, kierunek, ocena_decyzji, zgodnosc, przyjmij, odrzuc):
        setattr(m, f.__name__, f)
    return m


class Baza(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="harmonogram-")
        self.rej = rejestr.Rejestr(os.path.join(self.tmp, "dane"))
        self.dec = atrapa_decyzje()
        self.czerwone = ("koszt_kontaktu",)
        self.kontrole = []
        self.powiadomienia = []
        self.projekty = [self.projekt("projekt-a", "Projekt A")]
        p1 = mock.patch.dict(sys.modules, {"marketing.decyzje": self.dec})
        p2 = mock.patch.object(kontrola, "uruchom", side_effect=self._kontrola)
        for p in (p1, p2):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _kontrola(self, dane, profil, kurs, teraz):
        self.kontrole.append(teraz)
        return wynik_kontroli(teraz, self.czerwone)

    def projekt(self, pid, nazwa, kurs=None, profil=None, **pola):
        folder = os.path.join(self.tmp, pid)
        os.makedirs(os.path.join(folder, "marketing"))
        for plik, d in (("profil.json", profil or {"firma": nazwa}), ("kurs.json", kurs or {})):
            with open(os.path.join(folder, "marketing", plik), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
        return dict({"pid": pid, "folder": folder, "nazwa": nazwa, "aktywny": True, "sample": False}, **pola)

    def harm(self, **kw):
        kw.setdefault("cli_dostepne", lambda: False)
        return H.Harmonogram(lambda: self.projekty, lambda tekst, link: self.powiadomienia.append((tekst, link)),
                             rejestr=self.rej, **kw)

    def kontrole_o(self):
        return [t.strftime("%H:%M") for t in self.kontrole]


class Terminy(Baza):
    def test_siodma_i_pietnasta_raz(self):
        h = self.harm()
        for t in (o(6, 59), o(7, 0), o(7, 1), o(7, 30), o(14, 59), o(15, 0), o(15, 1), o(23, 59)):
            h.tick(t)
        self.assertEqual(self.kontrole_o(), ["07:00", "15:00"])
        kat = H.katalog(self.rej, "projekt-a")
        st = H.stan_czytaj(kat)
        self.assertEqual(st["sloty"]["kontrola"], "2026-12-16T15:00")
        self.assertEqual(st["ostatnie"]["kontrola"]["stan"], "ok")
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(kat, H.PLIK)).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(kat, H.HISTORIA)).st_mode), 0o600)
        self.assertEqual(len(H.historia_czytaj(kat)), 2)
        self.assertTrue(os.path.isfile(os.path.join(self.projekty[0]["folder"], "marketing", "raporty",
                                                    "kontrola-2026-12-16.md")))
        # analiza bez CLI i zbieranie bez konkurentów: pominięte, ale termin zaznaczony
        self.assertEqual(st["ostatnie"]["analiza"]["stan"], "pominiete")
        h.tick(o(7, 0, DZIEN + datetime.timedelta(days=1)))
        self.assertEqual(len(self.kontrole), 3)

    def test_restart_nadrabia_raz(self):
        self.harm().tick(o(7, 5))
        self.assertEqual(self.kontrole_o(), ["07:05"])
        # panel nie działał od 8:00 do 16:30: nowy obiekt (restart) nadrabia 15:00 raz
        for t in (o(16, 30), o(16, 31)):
            self.harm().tick(t)
        self.assertEqual(self.kontrole_o(), ["07:05", "16:30"])
        # dwa zaległe terminy tego samego dnia: jedna kontrola
        self.kontrole.clear()
        self.projekty = [self.projekt("projekt-b", "Projekt B")]
        self.harm().tick(o(18, 0))
        self.harm().tick(o(18, 1))
        self.assertEqual(self.kontrole_o(), ["18:00"])

    def test_zalegle_z_wczoraj_nie_rusza(self):
        h = self.harm()
        h.tick(o(6, 0))
        self.assertEqual(self.kontrole, [])
        self.assertIsNone(H.nalezny(H.ustawienia({}), "kontrola", o(6, 0), "2026-12-15T15:00"))

    def test_blad_kontroli_nie_powtarza_terminu(self):
        licz = []

        def zla(p, teraz):
            licz.append(teraz)
            raise RuntimeError("awaria")
        h = self.harm(uruchom_kontrole=zla)
        h.tick(o(7, 0))
        h.tick(o(7, 1))
        self.assertEqual(len(licz), 1)
        st = H.stan_czytaj(H.katalog(self.rej, "projekt-a"))
        self.assertEqual(st["ostatnie"]["kontrola"]["stan"], "blad")
        self.assertEqual(self.powiadomienia, [])

    def test_godziny_z_kursu_i_wylaczone_zadania(self):
        self.projekty = [self.projekt("projekt-c", "Projekt C", kurs={"harmonogram": {
            "kontrola": ["9:30"], "analiza": None, "konkurencja": {"dzien": "sr", "godzina": "06:00"}}},
            profil={"firma": "C", "konkurenci": [{"nazwa": "Konkurent 1"}]})]
        analizy, zbierania = [], []
        h = self.harm(cli_dostepne=lambda: True, uruchom_analize=lambda p, t: analizy.append(t),
                      uruchom_zbieranie=lambda p, t: zbierania.append(t) or (202, "", {}))
        for t in (o(7, 0), o(9, 30), o(15, 0)):
            h.tick(t)
        self.assertEqual(self.kontrole_o(), ["09:30"])
        self.assertEqual(analizy, [])                     # analiza: null = wyłączona
        self.assertEqual([t.strftime("%H:%M") for t in zbierania], ["07:00"])   # środa 6:00, nadrobione raz
        st = H.stan_czytaj(H.katalog(self.rej, "projekt-c"))
        self.assertEqual(st["ostatnie"]["konkurencja"]["stan"], "uruchomione")

    def test_analiza_bez_cli_pominieta(self):
        analizy = []
        h = self.harm(cli_dostepne=lambda: False, uruchom_analize=lambda p, t: analizy.append(t))
        h.tick(o(8, 0))
        self.assertEqual(analizy, [])
        st = H.stan_czytaj(H.katalog(self.rej, "projekt-a"))
        self.assertEqual(st["ostatnie"]["analiza"]["stan"], "pominiete")
        self.assertIn("claude", st["ostatnie"]["analiza"]["powod"])
        h2 = self.harm(cli_dostepne=lambda: True, uruchom_analize=lambda p, t: analizy.append(t))
        h2.tick(o(8, 1))                                  # termin 7:15 już zaznaczony: nie dwa razy
        self.assertEqual(analizy, [])

    def test_cli_z_panel_claude_nieistniejacym(self):
        with mock.patch.dict(os.environ, {"PANEL_CLAUDE": os.path.join(self.tmp, "nie-ma-claude")}):
            self.assertFalse(H._cli_dostepne())

    def test_ustawienia_i_walidacja(self):
        u = H.ustawienia({})
        self.assertEqual(u, H.DOMYSLNY)
        self.assertEqual(H.nastepny(u, "konkurencja", o(7, 0), None), "2026-12-21T06:00")    # poniedziałek
        self.assertEqual(H.nastepny(u, "kontrola", o(16, 0), "2026-12-16T15:00"), "2026-12-17T07:00")
        w = H.widok(u, {"sloty": {"kontrola": "2026-12-16T07:00"}, "ostatnie": {"kontrola": {
            "termin": "2026-12-16T07:00", "od": "2026-12-16T07:00", "do": "2026-12-16T07:01", "stan": "ok"}}},
            o(16, 0))
        self.assertEqual(w["ostatnie"]["kontrola"]["kiedy"], "2026-12-16T07:01")
        self.assertEqual(w["nastepne"]["kontrola"], {"kiedy": "2026-12-16T15:00", "stan": "zalegle"})
        self.assertEqual(w["nastepne"]["konkurencja"], {"kiedy": "2026-12-21T06:00", "stan": "zaplanowane"})
        self.assertIsNone(w["ostatnie"]["analiza"])
        self.assertEqual(H.widok(dict(u, analiza=None), {}, o(16, 0))["nastepne"]["analiza"],
                         {"kiedy": None, "stan": "wylaczone"})
        self.assertEqual(H.waliduj({"kontrola": ["25:00"]})[0], None)
        self.assertEqual(H.waliduj({"konkurencja": {"dzien": "xx"}})[0], None)
        ust, blad = H.waliduj({"kontrola": "8:00, 16:30", "analiza": "", "konkurencja": {"dzien": "Środa"},
                               "powiadomienia": False})
        self.assertIsNone(blad)
        self.assertEqual(ust, {"kontrola": ["08:00", "16:30"], "analiza": None,
                               "konkurencja": {"dzien": "sr", "godzina": "06:00"}, "powiadomienia": False})


class Projekty(Baza):
    def test_wstrzymany_przykladowy_i_bez_profilu_pominiete(self):
        bez = self.projekt("bez-profilu", "Bez profilu")
        os.remove(os.path.join(bez["folder"], "marketing", "profil.json"))
        self.projekty = [self.projekt("wstrzymany", "Wstrzymany", aktywny=False),
                         self.projekt("przyklad", "Przykład", sample=True), bez,
                         self.projekt("aktywny", "Aktywny")]
        wynik = self.harm().tick(o(7, 0))
        self.assertEqual(len(self.kontrole), 1)
        self.assertEqual({pid for pid, zad, _ in wynik if zad == "kontrola"}, {"aktywny"})
        self.assertFalse(os.path.exists(H.katalog(self.rej, "wstrzymany")))

    def test_blad_projektu_nie_zatrzymuje_innych(self):
        zly = self.projekt("zly", "Zły")
        with open(os.path.join(zly["folder"], "marketing", "kurs.json"), "w", encoding="utf-8") as f:
            f.write("{zły json")
        rzuca = dict(self.projekt("rzuca", "Rzuca"))
        self.projekty = [rzuca, zly, {"pid": None}, self.projekty[0]]
        prawdziwa = H.kontrola_projektu

        def kontrola_p(p, teraz):
            if p["pid"] == "rzuca":
                raise RuntimeError("awaria projektu")
            return prawdziwa(p, self.rej, teraz)
        wynik = self.harm(uruchom_kontrole=kontrola_p).tick(o(7, 0))
        stany = {(pid, zad): s for pid, zad, s in wynik}
        self.assertEqual(stany[("rzuca", "kontrola")], "blad")
        self.assertEqual(stany[("projekt-a", "kontrola")], "ok")
        self.assertEqual(stany[("zly", "kontrola")], "ok")       # zły kurs.json: wartości domyślne

    def test_watek_przezywa_bledy(self):
        wywolania = []

        def projekty():
            wywolania.append(1)
            if len(wywolania) == 1:
                raise RuntimeError("chwilowy błąd")
            return self.projekty
        h = H.Harmonogram(projekty, lambda t, l: None, rejestr=self.rej, cli_dostepne=lambda: False,
                          teraz=lambda: o(7, 0), co=0.02)
        h.start()
        try:
            koniec = time.time() + 5
            while not self.kontrole and time.time() < koniec:
                time.sleep(0.02)
        finally:
            h.zatrzymaj()
        self.assertEqual(len(self.kontrole), 1)
        self.assertGreater(len(wywolania), 1)

    def test_rownolegly_tick_pomijany(self):
        h = self.harm()
        with h._tick_lock:
            self.assertEqual(h.tick(o(7, 0)), [])
        self.assertEqual(self.kontrole, [])


class Powiadomienia(Baza):
    def dodaj(self, rodzaj, wpis):
        kod, blad, w = self.rej.dodaj("projekt-a", rodzaj, wpis)
        self.assertEqual(kod, 200, blad)
        return w

    def test_tylko_przy_zmianie_i_bez_danych_osob(self):
        self.dodaj("leady", {"id": "#7", "kanal": "meta", "zrodlo": "wiadomosci", "pierwszy_kontakt": "2026-12-15T10:00",
                             "etap": "klient", "wartosc": 1590, "uwagi": "Znacznik-leada-XYZ"})
        h = self.harm()
        h.tick(o(7, 0))                                   # pierwsza kontrola: nowa propozycja
        self.assertEqual(len(self.powiadomienia), 1)
        tekst, link = self.powiadomienia[0]
        self.assertEqual(link, "#marketing")
        self.assertEqual(tekst, "Marketing Projekt A: Do decyzji: Krok dla reguły koszt_kontaktu.")
        self.assertEqual(len(self.rej.wczytaj("projekt-a")["propozycje"]), 1)

        h.tick(o(15, 0))                                  # bez zmian: bez powiadomienia
        self.assertEqual(len(self.powiadomienia), 1)
        self.assertEqual(len(self.rej.wczytaj("projekt-a")["propozycje"]), 1)

        d = self.dodaj("decyzje", {"kiedy": "2026-12-16T16:00", "kto": "właściciel", "co": "Budżet formularza 20 zł",
                                   "zrodlo": "panel"})
        self.czerwone = ("koszt_kontaktu", "brak_kontaktow")
        h.tick(o(7, 0, DZIEN + datetime.timedelta(days=1)))
        tekst = self.powiadomienia[-1][0]
        self.assertEqual(len(self.powiadomienia), 2)
        self.assertIn("kierunek gorzej (czerwone 1 → 2: brak kontaktów)", tekst)
        self.assertIn("Do decyzji: Krok dla reguły brak_kontaktow. Pozostałe propozycje: 1.", tekst)
        self.assertIn("Nowe decyzje: Budżet formularza 20 zł (właściciel, 16.12).", tekst)
        self.assertNotIn(d["id"], tekst)

        self.dodaj("decyzje", {"kiedy": "2026-12-15T10:00", "kto": "właściciel", "co": "Wyłączam stary post",
                               "sprawdzic_po": "2026-12-17", "zrodlo": "panel"})
        h.tick(o(15, 0, DZIEN + datetime.timedelta(days=1)))
        tekst = self.powiadomienia[-1][0]
        self.assertIn("Decyzja z 15.12 oceniona: zadziałała.", tekst)
        self.assertIn("Nowe decyzje: Wyłączam stary post (właściciel, 15.12).", tekst)
        ocenione = [x for x in self.rej.wczytaj("projekt-a")["decyzje"] if x.get("ocena")]
        self.assertEqual(len(ocenione), 1)
        self.assertEqual(ocenione[0]["ocena"]["swiatlo"], "zielone")

        h.tick(o(7, 0, DZIEN + datetime.timedelta(days=2)))     # ocena zapisana: drugi raz nie
        self.assertEqual(self.dec.wywolania["ocena"], 1)
        for tekst, _ in self.powiadomienia:
            for zakazane in ("#7", "1590", "1 590", "Znacznik", "telefon") + MYSLNIKI:
                self.assertNotIn(zakazane, tekst)

    def test_reczna_kontrola_bez_powiadomienia_ale_z_propozycjami(self):
        info = H.kontrola_projektu(self.projekty[0], self.rej, o(10, 0))
        self.assertEqual(len(info["nowe"]), 1)
        self.assertEqual(info["bledy"], [])
        self.assertEqual(self.powiadomienia, [])
        self.assertEqual(len(H.historia_czytaj(H.katalog(self.rej, "projekt-a"))), 1)
        self.czerwone = ()                                # reguła zielona: propozycja wygasa
        info = H.kontrola_projektu(self.projekty[0], self.rej, o(11, 0))
        self.assertEqual(len(info["wygasle"]), 1)
        self.assertEqual(self.rej.wczytaj("projekt-a")["propozycje"][0]["stan"], "wygasla")

    def test_wylaczone_powiadomienia(self):
        self.projekty = [self.projekt("cichy", "Cichy", kurs={"harmonogram": {"powiadomienia": False}})]
        self.harm().tick(o(7, 0))
        self.assertEqual(len(self.kontrole), 1)
        self.assertEqual(self.powiadomienia, [])

    def test_bez_modulu_decyzji_kontrola_dziala(self):
        with mock.patch.dict(sys.modules, {"marketing.decyzje": None}):
            self.harm().tick(o(7, 0))
        self.assertEqual(len(self.kontrole), 1)
        self.assertEqual(self.powiadomienia, [])

    def test_tekst_bez_telefonu(self):
        info = {"wynik": wynik_kontroli(o(7, 0)), "nowe": [], "oceny": [], "kierunek": {"trend": "bez_zmian"}}
        poprzednie = {"trend": "bez_zmian", "czerwone": 1, "reguly_czerwone": ["koszt_kontaktu"], "decyzje": []}
        tekst, _ = H.tekst_powiadomienia("P", info, poprzednie, [{"id": "d1", "kiedy": "2026-12-16",
                                                                   "co": "Oddzwonić 600 700 800"},
                                                                  {"id": "d2", "kiedy": "2026-12-16",
                                                                   "co": "Wyślij szkice: #4, #7 i 2 inne"}])
        self.assertNotIn("600", tekst)
        self.assertNotIn("#4", tekst)
        self.assertIn("Nowe decyzje: [opis z numerem pominięty] (16.12), Wyślij szkice: leady (16.12).", tekst)

    def test_ocena_raz_przy_tym_samym_swietle(self):
        info = {"wynik": wynik_kontroli(o(7, 0)), "nowe": [], "kierunek": {"trend": "za_malo_danych"},
                "oceny": [{"id": "d1", "kiedy": "2026-12-10", "swiatlo": "brak_danych"}]}
        dane = {"decyzje": [{"id": "d1", "kiedy": "2026-12-10", "kto": "właściciel", "co": "X"}]}
        tekst, stan = H.tekst_powiadomienia("P", info, None, dane)
        self.assertIn("Decyzja z 10.12 oceniona: brak danych do oceny.", tekst)
        tekst, stan = H.tekst_powiadomienia("P", info, stan, dane)       # to samo światło: nic
        self.assertIsNone(tekst)
        info["oceny"][0]["swiatlo"] = "zielone"
        tekst, stan = H.tekst_powiadomienia("P", info, stan, dane)
        self.assertIn("zadziałała", tekst)
        info["oceny"] = [{"id": "d%d" % i, "kiedy": "2026-12-1%d" % i, "swiatlo": "czerwone"} for i in range(5)]
        dane["decyzje"] += [{"id": "d%d" % i, "kiedy": "2026-12-1%d" % i, "co": "Y"} for i in range(5)]
        tekst, _ = H.tekst_powiadomienia("P", info, stan, dane)
        self.assertIn("Oceny decyzji: z 10.12 nie zadziałała, z 11.12 nie zadziałała, z 12.12 nie zadziałała "
                      "i 2 inne.", tekst)

    def test_konkurencja_i_virale_w_powiadomieniu(self):
        info = {"wynik": wynik_kontroli(o(7, 0)), "nowe": [], "oceny": [], "kierunek": {"trend": "bez_zmian"},
                "virale": [{"id": "v1", "zdanie": "Rolka z warsztatu: zasięg 4,4 razy ponad medianę."}]}
        self.assertEqual(rejestr.PREFIKSY["konkurencja"], "o")       # numery obserwacji z rejestru
        dane = {"konkurencja": [{"id": "o1", "firma": "Firma 1"}, {"id": "o2"}, {"id": "o3"}]}
        _, stan = H.tekst_powiadomienia("P", dict(info, virale=[]), None, {})      # punkt odniesienia (k0)
        zm = [{"firma": "Firma 1", "wpisy": ["o1"], "zdanie": "Firma 1: 1 nowa obserwacja (cena strona)."},
              {"firma": "Firma 2", "wpisy": ["o2"], "zdanie": "Firma 2: x."},
              {"firma": "Firma 3", "wpisy": ["o3"], "zdanie": "Firma 3: y."}]
        tekst, stan = H.tekst_powiadomienia("P", info, stan, dane, zm)
        self.assertIn("Konkurencja: Firma 1: 1 nowa obserwacja (cena strona). Firma 2: x. I 1 innych firm z nowościami.",
                      tekst)
        self.assertIn("Virale: Rolka z warsztatu: zasięg 4,4 razy ponad medianę.", tekst)
        tekst, _ = H.tekst_powiadomienia("P", info, stan, dane, zm)                 # te same: nic
        self.assertIsNone(tekst)


class Runda5(Baza):
    def test_rynek_w_propozycjach_i_oceny_jedna_transakcja(self):
        wywolania = {"scal": [], "oceny": 0}

        def scal(dane, z_kontroli, z_rynku, profil, kurs, teraz):
            wywolania["scal"].append((len(z_kontroli), [x["zrodlo_prop"] for x in z_rynku]))
            return z_kontroli + z_rynku, [], []

        def zapisz_oceny(rej, pid, teraz=None, okno_dni=7):
            wywolania["oceny"] += 1
            return 200, None, [{"id": "d1", "ocena": {"swiatlo": "zielone"}}]
        self.dec.scal_propozycje = scal
        self.dec.zapisz_oceny = zapisz_oceny
        prop = {"kiedy": "2026-12-16T07:00", "regula": None, "obiekt": None, "co": "Pokaż cennik",
                "dlaczego_teoria": "wiedza/zasady-rynku.md, zasada 2: cena", "dlaczego_rynek": "Konkurent obniżył cenę.",
                "oczekiwany_efekt": "", "miernik": "kontakty", "stan": "czeka"}
        konk = types.ModuleType("marketing.konkurencja")
        konk.propozycje_z_rynku = lambda dane, profil, kurs, teraz, od: [dict(prop, zrodlo_prop="konkurencja",
                                                                               klucz="cena|")]
        konk.zmiany = lambda dane, od: []
        vir = types.ModuleType("marketing.virale")
        vir.wykryj = lambda dane, kurs, teraz, folder=None, profil=None: [{"id": "v1", "zdanie": "Rolka."}]
        vir.propozycje_z_viralow = lambda virale, profil, teraz: [dict(prop, zrodlo_prop="viral", co="Powtórz rolkę",
                                                                       klucz="viral|v1")]
        self.dodaj = lambda w: self.rej.dodaj("projekt-a", "decyzje", w)
        self.dodaj({"kiedy": "2026-12-01", "kto": "właściciel", "co": "Stara", "sprawdzic_po": "2026-12-08",
                    "zrodlo": "panel"})
        with mock.patch.dict(sys.modules, {"marketing.konkurencja": konk, "marketing.virale": vir}):
            info = H.kontrola_projektu(self.projekty[0], self.rej, o(7, 0))
        self.assertEqual(info["bledy"], [])
        self.assertEqual(wywolania["scal"], [(1, ["konkurencja", "viral"])])
        self.assertEqual(wywolania["oceny"], 1)
        self.assertEqual(self.dec.wywolania["ocena"], 0)              # ocenę liczy zapisz_oceny (jedna transakcja)
        self.assertEqual(info["oceny"], [{"id": "d1", "kiedy": "2026-12-01", "kto": "właściciel", "swiatlo": "zielone",
                                         "tekst": "zadziałała"}])
        self.assertEqual(sorted(x["zrodlo_prop"] for x in self.rej.wczytaj("projekt-a")["propozycje"]),
                         ["konkurencja", "kontrola", "viral"])
        self.assertEqual(info["virale"][0]["id"], "v1")

    def test_ocena_bez_zmiany_nie_zapisuje(self):
        self.rej.dodaj("projekt-a", "decyzje", {"kiedy": "2026-12-01", "kto": "właściciel", "co": "Stara",
                                                "sprawdzic_po": "2026-12-08", "zrodlo": "panel"})
        self.dec.ocena_decyzji = lambda dane, d, teraz, okno_dni=7: {
            "kiedy": iso(teraz), "swiatlo": "brak_danych", "zdanie": "Za mało danych.", "przed": {}, "po": {}}
        self.assertEqual(len(H.ocen_decyzje(self.rej, "projekt-a", self.dec, o(7, 0))), 1)
        sciezka = self.rej.sciezka("projekt-a")
        przed = os.stat(sciezka).st_mtime_ns
        self.assertEqual(H.ocen_decyzje(self.rej, "projekt-a", self.dec, o(15, 0)), [])
        self.assertEqual(os.stat(sciezka).st_mtime_ns, przed)        # inna chwila, ta sama ocena: bez zapisu

    def test_podsumowanie_tygodnia_w_poniedzialek_raz(self):
        pon = DZIEN + datetime.timedelta(days=5)                     # 21.12.2026, poniedziałek
        self.rej.dodaj("projekt-a", "decyzje", {"kiedy": "2026-12-16T10:00", "kto": "agent", "co": "Budżet 15 zł",
                                                "zrodlo": "panel"})
        h = self.harm()
        h.tick(o(7, 0, pon - datetime.timedelta(days=1)))            # niedziela: bez podsumowania
        self.assertFalse([t for t, _ in self.powiadomienia if "tydzień" in t])
        h.tick(o(7, 0, pon))
        h.tick(o(15, 0, pon))
        tyg = [t for t, _ in self.powiadomienia if "tydzień" in t]
        self.assertEqual(len(tyg), 1)
        self.assertIn("Marketing Projekt A: tydzień 14.12-20.12.", tyg[0])
        self.assertIn("Decyzje tygodnia: 1 (agent 1).", tyg[0])
        self.assertIn("Do decyzji: 1.", tyg[0])
        self.assertNotIn("Cele:", tyg[0])                         # cele bez wartości pominięte
        self.assertIn("Raport: marketing/raporty/tydzien-2026-12-21.md.", tyg[0])
        plik = os.path.join(self.projekty[0]["folder"], "marketing", "raporty", "tydzien-2026-12-21.md")
        with open(plik, encoding="utf-8") as f:
            md = f.read()
        self.assertIn("## Decyzje tygodnia", md)
        self.assertIn("- Budżet 15 zł (agent, 16.12): bez oceny", md)
        for m in MYSLNIKI:
            self.assertNotIn(m, md + tyg[0])

    def test_start_oznacza_przerwane(self):
        kat = H.katalog(self.rej, "projekt-a")

        def fn(s):
            s["ostatnie"].update(analiza={"stan": "w_toku"}, konkurencja={"stan": "uruchomione"},
                                 kontrola={"stan": "ok"})
        H.stan_zmien(kat, fn)
        h = self.harm(w_pamieci=lambda pid, z: z == "konkurencja")
        self.assertEqual(h.oznacz_przerwane(), [("projekt-a", "analiza")])
        st = H.stan_czytaj(kat)["ostatnie"]
        self.assertEqual((st["analiza"]["stan"], st["konkurencja"]["stan"], st["kontrola"]["stan"]),
                         ("przerwane", "uruchomione", "ok"))
        self.assertTrue(os.path.isfile(os.path.join(kat, H.BLOKADA)))

    def test_blokada_pliku_wielowejsciowa(self):
        kat = H.katalog(self.rej, "projekt-a")
        gotowe = []

        def zewn():
            H.stan_zmien(kat, lambda s: H.stan_zmien(kat, lambda s2: s2["ostatnie"].__setitem__("x", {})))
            gotowe.append(1)
        w = threading.Thread(target=zewn, daemon=True)
        w.start()
        w.join(5)
        self.assertEqual(gotowe, [1])


class Runda6(Baza):
    def test_ocena_z_powodu_i_bez_zasad(self):
        self.assertEqual(H.ocena_tekst({"swiatlo": "zolte", "zdanie": "Nie wiem, czy wykonana: w rejestrze ..."}),
                         "nie wiem, czy wykonana")
        self.assertEqual(H.ocena_tekst({"swiatlo": "zolte", "zdanie": "Kontakty: 1 przed, 1 po. Za mało danych, by ocenić."}),
                         "za mało danych")
        self.assertEqual(H.ocena_tekst({"swiatlo": "zolte", "zdanie": "Niewykonana (oznaczenie właściciela): ..."}),
                         "niewykonana")
        self.assertEqual(H.ocena_tekst({"swiatlo": "zolte", "zdanie": "Kontakty 2 i 2. Bez zmiany."}), "bez zmiany")
        lista = [{"id": "d1", "ocena": {"swiatlo": "nie_dotyczy", "zdanie": "Zasada, nie działanie."}},
                 {"id": "d2", "ocena": {"swiatlo": "zolte", "zdanie": "To zasada właściciela: bez oceny skutku."}},
                 {"id": "d3", "ocena": {"swiatlo": "zolte", "zdanie": "Nie wiem, czy wykonana."}}]
        self.dec.zapisz_oceny = lambda rej, pid, teraz=None, okno_dni=7: (200, None, lista)
        oceny = H.ocen_decyzje(self.rej, "projekt-a", self.dec, o(7, 0),
                               {"decyzje": [{"id": "d3", "kiedy": "2026-12-15", "kto": "agent"}]})
        self.assertEqual([(x["id"], x["tekst"]) for x in oceny], [("d3", "nie wiem, czy wykonana")])
        info = {"wynik": wynik_kontroli(o(7, 0)), "nowe": [], "kierunek": {}, "oceny": oceny}
        tekst, _ = H.tekst_powiadomienia("P", info, None, {"decyzje": [{"id": "d3"}]})
        self.assertIn("Decyzja z 15.12 oceniona: nie wiem, czy wykonana.", tekst)

    def test_ciecie_na_granicy_slowa(self):
        t = H._bez_osob_tekst("Wyślij odpowiedzi z ceną i dwoma terminami oględzin do wszystkich otwartych "
                              "zapytań bez terminu w pierwszej odpowiedzi jeszcze dziś", 60)
        self.assertTrue(t.endswith("..."))
        self.assertLessEqual(len(t), 60)
        self.assertEqual(t, "Wyślij odpowiedzi z ceną i dwoma terminami oględzin do...")
        info = {"wynik": wynik_kontroli(o(7, 0)), "oceny": [], "kierunek": {},
                "nowe": [{"id": "p1"}]}
        dane = {"propozycje": [{"id": "p1", "stan": "czeka", "co": "słowo " * 40}]}
        tekst, _ = H.tekst_powiadomienia("P", info, None, dane)
        self.assertIn("słowo...", tekst)
        self.assertNotIn("słowo.. ", tekst)

    def test_najwazniejsza_z_nowych(self):
        dane = {"propozycje": [{"id": "p1", "stan": "czeka", "priorytet": 1, "co": "Stara ważna"},
                               {"id": "p2", "stan": "czeka", "priorytet": 2, "co": "Nowa"},
                               {"id": "p3", "stan": "kolejka", "priorytet": 4, "co": "Nowa w kolejce"}]}
        info = {"wynik": wynik_kontroli(o(7, 0)), "oceny": [], "kierunek": {}, "nowe": [{"id": "p2"}, {"id": "p3"}]}
        tekst, stan = H.tekst_powiadomienia("P", info, {"top": "p1", "decyzje": []}, dane)
        self.assertIn("Do decyzji: Nowa. Pozostałe propozycje: 2.", tekst)
        self.assertNotIn("Stara ważna", tekst)
        tekst, _ = H.tekst_powiadomienia("P", dict(info, nowe=[{"id": "p3"}]), stan, dane)
        self.assertIn("Nowe propozycje w kolejce: 1.", tekst)

    def test_tydzien_przed_okresem_kursu(self):
        dane = {"decyzje": [{"id": "d1", "kiedy": "2026-12-15T10:00", "kto": "właściciel", "co": "A"},
                            {"id": "d2", "kiedy": "2026-12-16T10:00", "kto": "właściciel", "co": "B"},
                            {"id": "d3", "kiedy": "2026-12-17T10:00", "kto": "agent", "co": "C"}],
                "propozycje": [{"id": "p1", "stan": "czeka", "co": "X"}]}
        tekst, md = H.podsumowanie_tygodnia("P", dane, self.dec, H.katalog(self.rej, "projekt-a"),
                                            o(7, 0, DZIEN + datetime.timedelta(days=5)),
                                            {"okres": {"od": "2026-12-28"}, "cele": []})
        self.assertIn("Okres kursu od 28.12.", tekst)
        self.assertIn("Decyzje tygodnia: 3 (właściciel 2, agent 1).", tekst)
        self.assertIn("Do decyzji: 1.", tekst)
        self.assertIn("- Okres kursu od 28.12.", md)


def prawdziwy_modul_decyzji():
    try:
        import importlib
        return importlib.import_module("marketing.decyzje")
    except ImportError:
        return None


@unittest.skipUnless(prawdziwy_modul_decyzji(), "moduł decyzji jeszcze niegotowy")
class ZPrawdziwymModulemDecyzji(unittest.TestCase):
    """Ta sama ścieżka z prawdziwymi modułami decyzje i kontrola (pusty rejestr): bez błędów kroków."""

    def test_kontrola_historia_i_kierunek(self):
        tmp = tempfile.mkdtemp(prefix="harmonogram-dec-")
        self.addCleanup(shutil.rmtree, tmp, True)
        folder = os.path.join(tmp, "projekt")
        os.makedirs(os.path.join(folder, "marketing"))
        with open(os.path.join(folder, "marketing", "profil.json"), "w", encoding="utf-8") as f:
            json.dump({"firma": "Firma"}, f)
        rej = rejestr.Rejestr(os.path.join(tmp, "dane"))
        p = {"pid": "projekt", "folder": folder, "nazwa": "Projekt", "aktywny": True, "sample": False}
        for t in (o(7, 0), o(15, 0)):
            info = H.kontrola_projektu(p, rej, t)
            self.assertEqual(info["bledy"], [])
        kat = H.katalog(rej, "projekt")
        self.assertEqual(len(H.historia_czytaj(kat)), 2)
        self.assertIn(info["kierunek"]["trend"], ("lepiej", "gorzej", "bez_zmian", "za_malo_danych"))
        wyslane = []
        h = H.Harmonogram(lambda: [p], lambda t, l: wyslane.append(t), rejestr=rej, cli_dostepne=lambda: False)
        self.assertEqual([x for x in h.tick(o(7, 0, DZIEN + datetime.timedelta(days=1))) if x[1] == "kontrola"],
                         [("projekt", "kontrola", "ok")])
        for t in wyslane:
            for m in MYSLNIKI:
                self.assertNotIn(m, t)


class Historia(unittest.TestCase):
    def test_limit_wierszy(self):
        tmp = tempfile.mkdtemp(prefix="historia-")
        self.addCleanup(shutil.rmtree, tmp, True)
        with mock.patch.object(H, "HISTORIA_MAX", 5):
            for i in range(8):
                H.historia_dopisz(tmp, {"kiedy": "2026-12-%02dT07:00" % (i + 1), "licz": {}})
        lista = H.historia_czytaj(tmp)
        self.assertEqual(len(lista), 5)
        self.assertEqual(lista[0]["kiedy"], "2026-12-04T07:00")

    def test_watki_stanu(self):
        tmp = tempfile.mkdtemp(prefix="stan-")
        self.addCleanup(shutil.rmtree, tmp, True)

        def dopisz(i):
            H.stan_zmien(tmp, lambda s: s["ostatnie"].__setitem__("z%d" % i, {"stan": "ok"}))
        w = [threading.Thread(target=dopisz, args=(i,)) for i in range(10)]
        for x in w:
            x.start()
        for x in w:
            x.join()
        self.assertEqual(len(H.stan_czytaj(tmp)["ostatnie"]), 10)


if __name__ == "__main__":
    unittest.main()
