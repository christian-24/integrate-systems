"""Moduł „rynek” silnika Marketing: konkurencja.py (obserwacje, zbieranie) i virale.py (wykrywanie, skutek).

Bez prawdziwych wywołań claude: zbieranie dostaje atrapę `uruchom`, która zwraca tekst JSON.
Numer telefonu w testach składany z części (to nie jest niczyj numer)."""
import datetime
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from marketing import konkurencja as K  # noqa: E402
from marketing import kurs as kurs_mod  # noqa: E402
from marketing import rejestr as R  # noqa: E402
from marketing import virale as V  # noqa: E402
from marketing import wspolne as W  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOLDER_SS = os.path.join(REPO, "szkice", "shield-silent", "marketing")
TERAZ = datetime.datetime(2026, 12, 16, 12, 0)
NUMER = " ".join(["123", "456", "789"])
PROFIL = {"firma": "Studio testowe", "branza": "wygłuszanie", "miasto": "Piława",
          "konkurenci": [{"nazwa": "Alfa Detailing", "strona": "https://alfa.example.pl", "facebook": None,
                          "instagram": "https://www.instagram.com/alfa_test/", "tiktok": None, "youtube": None,
                          "google": None, "uslugi": "D K C", "uwagi": None},
                         {"nazwa": "Wrocław Beta / Król Testu", "strona": None, "facebook": None,
                          "instagram": None, "tiktok": None, "youtube": None, "google": None, "uslugi": "S",
                          "uwagi": None}]}
WYBOR = {"model": "claude-opus-5-5", "nazwa": "Opus", "effort": "high", "zapas": None,
         "claude": "/opt/atrapa/claude", "uzytkownik": "", "dlaczego": "test"}


def obs(**kw):
    w = {"kiedy": "2026-12-10", "firma": "Alfa Detailing", "kanal": "instagram", "co": "post",
         "opis": "Nowy film o ceramice", "zbieranie": "2026-12-15"}
    w.update(kw)
    return w


def odpowiedz(obserwacje):
    """Wynik `claude -p --output-format json` z obiektem obserwacji w bloku kodu."""
    return json.dumps({"type": "result", "is_error": False,
                       "result": "Oto wynik:\n```json\n%s\n```" % json.dumps({"obserwacje": obserwacje})})


class AtrapaRejestru:
    """Rejestr w pamięci: wczytaj i dodaj bez własnego wykrywania duplikatów."""

    def __init__(self, konkurencja=None):
        self.dane = {"konkurencja": [dict(o) for o in konkurencja or []]}
        self.dodane = []

    def wczytaj(self, pid):
        return json.loads(json.dumps(self.dane))

    def dodaj(self, pid, rodzaj, wpis):
        w, blad = K.waliduj_wpis(wpis)
        if blad:
            return 400, blad, None
        w["id"] = "o%d" % (len(self.dane["konkurencja"]) + 1)
        self.dane["konkurencja"].append(w)
        self.dodane.append((rodzaj, w))
        return 200, None, w


# ---------- konkurencja ----------

class Walidacja(unittest.TestCase):
    def test_poprawny_wpis(self):
        w, blad = K.waliduj_wpis(obs(kanal="IG", co="rolka", link="https://www.instagram.com/p/abc/",
                                     liczby={"reakcje": "12", "wyswietlenia": 1500, "ocena": "4,8"}))
        self.assertIsNone(blad)
        self.assertEqual((w["kanal"], w["co"]), ("instagram", "film"))
        self.assertEqual(w["liczby"], {"reakcje": 12, "komentarze": None, "udostepnienia": None,
                                       "wyswietlenia": 1500, "opinie": None, "ocena": 4.8})
        self.assertEqual(w["zbieranie"], "2026-12-15")
        self.assertIsNone(w["surowe"])

    def test_bledy(self):
        self.assertIn("Firma", K.waliduj_wpis(obs(firma=""))[1])
        self.assertIn("Opis", K.waliduj_wpis(obs(opis=None))[1])
        self.assertIn("Kiedy", K.waliduj_wpis(obs(kiedy="wczoraj"))[1])
        self.assertIn("Kanał", K.waliduj_wpis(obs(kanal="poczta"))[1])
        self.assertIn("Link", K.waliduj_wpis(obs(link="javascript:alert(1)"))[1])
        self.assertIn("Opis", K.waliduj_wpis(obs(opis="x" * 301))[1])
        self.assertIn("ocena", K.waliduj_wpis(obs(liczby={"ocena": 7}))[1])
        self.assertIn("danych osób", K.waliduj_wpis(obs(osoba="ktoś"))[1])
        self.assertIn("danych osób", K.waliduj_wpis(obs(liczby={"telefon": 1}))[1])

    def test_telefony_zamieniane(self):
        w, blad = K.waliduj_wpis(obs(opis="Zadzwoń %s, drzwi od 1 590 zł, termin 15.12.2026 10:30" % NUMER,
                                     surowe="Kontakt: +48 %s\nPromocja do 2026-12-31" % NUMER.replace(" ", "-")))
        self.assertIsNone(blad)
        self.assertEqual(w["opis"], "Zadzwoń [telefon], drzwi od 1 590 zł, termin 15.12.2026 10:30")
        self.assertEqual(w["surowe"], "Kontakt: [telefon]\nPromocja do 2026-12-31")
        for t in (w["opis"], w["surowe"]):
            self.assertFalse(W.ma_telefon(t))
        self.assertIn("telefon", K.waliduj_wpis(obs(firma="Firma %s" % NUMER))[1])

    def test_firma_spoza_listy(self):
        _, blad = K.waliduj_wpis(obs(firma="Gamma Auto"), PROFIL["konkurenci"])
        self.assertIn("nie jest na liście", blad)
        # wpis ręczny (zbieranie null) może dotyczyć firmy spoza listy
        self.assertIsNone(K.waliduj_wpis(obs(firma="Gamma Auto", zbieranie=None), PROFIL["konkurenci"])[1])
        self.assertEqual(K.dopasuj_firme("krol testu", PROFIL["konkurenci"]), "Wrocław Beta / Król Testu")
        self.assertEqual(K.dopasuj_firme("ALFA detailing", PROFIL["konkurenci"]), "Alfa Detailing")
        self.assertIsNone(K.dopasuj_firme("Alfa", PROFIL["konkurenci"]))

    def test_przez_rejestr(self):
        if "konkurencja" not in getattr(R, "WSZYSTKIE_RODZAJE", R.RODZAJE):
            self.skipTest("rejestr jeszcze bez rodzaju konkurencja")
        w, blad = R.waliduj("konkurencja", obs(opis="Tel. %s" % NUMER))
        self.assertIsNone(blad)
        self.assertEqual(w["opis"], "Tel. [telefon]")


class Parsowanie(unittest.TestCase):
    def test_wynik_modelu(self):
        lista = K.parsuj_wynik(odpowiedz([
            {"firma": "Alfa Detailing", "kanal": "meta", "co": "reklama", "kiedy": "2026-12-14",
             "opis": "Reklama: ceramika -20%, dzwoń " + NUMER, "surowe": "y" * 5000,
             "link": "https://www.facebook.com/ads/library/?id=1", "liczby": {"reakcje": 3, "nieznane": 9}},
            {"firma": "Król Testu", "kanal": "kanał nieznany", "co": "post", "kiedy": "2027-05-01",
             "opis": "o" * 400, "link": "nie-link"},
            {"firma": "Gamma Auto", "kanal": "strona", "co": "cena", "opis": "Cennik"},
            "to nie obiekt",
        ]), PROFIL, TERAZ)
        self.assertIsNone(lista.blad)
        self.assertEqual(lista.odrzucone, 2)
        self.assertEqual(len(lista), 2)
        a, b = lista
        self.assertEqual((a["firma"], a["kanal"], a["co"], a["kiedy"]), ("Alfa Detailing", "meta_reklamy",
                                                                         "reklama", "2026-12-14"))
        self.assertIn("[telefon]", a["opis"])
        self.assertLessEqual(len(a["surowe"]), K.LIMIT_SUROWE)
        self.assertEqual(a["liczby"]["reakcje"], 3)
        self.assertEqual(a["zbieranie"], "2026-12-16")
        self.assertEqual(b["firma"], "Wrocław Beta / Król Testu")
        self.assertEqual((b["kanal"], b["kiedy"], b["link"]), ("inne", "2026-12-16", None))
        self.assertLessEqual(len(b["opis"]), K.LIMIT_OPIS)

    def test_zepsuty_json(self):
        for tekst in ("", "{obserwacje: [", '{"type":"result","result":"Nie znalazłem nic ciekawego."}',
                      '{"type":"result","is_error":true,"result":"usage limit reached"}', "[1, 2"):
            lista = K.parsuj_wynik(tekst, PROFIL, TERAZ)
            self.assertEqual(list(lista), [], tekst)
            self.assertTrue(lista.blad, tekst)

    def test_sam_obiekt_i_pusta_lista(self):
        lista = K.parsuj_wynik('{"obserwacje": []}', PROFIL, TERAZ)
        self.assertEqual((list(lista), lista.blad), ([], None))


class Polecenie(unittest.TestCase):
    def wartosc(self, args, flaga):
        return args[args.index(flaga) + 1]

    def test_tylko_odczyt_stron(self):
        args = K.polecenie_zbierania(WYBOR)
        self.assertEqual(args[:2], ["/opt/atrapa/claude", "-p"])
        self.assertEqual(self.wartosc(args, "-p"), "--output-format")       # prompt idzie na stdin
        for flaga in ("--tools", "--allowedTools"):
            self.assertEqual(set(self.wartosc(args, flaga).split(",")), {"WebFetch", "WebSearch"})
        zakazane = set(self.wartosc(args, "--disallowedTools").split(","))
        self.assertTrue({"Bash", "Edit", "Write", "MultiEdit", "NotebookEdit"} <= zakazane)
        self.assertFalse({"WebFetch", "WebSearch"} & zakazane)
        dozwolone = set(self.wartosc(args, "--tools").split(",")) | set(self.wartosc(args, "--allowedTools").split(","))
        self.assertFalse(dozwolone & {"Bash", "Edit", "Write", "MultiEdit", "NotebookEdit", "Read", "Task"})
        self.assertIn("--strict-mcp-config", args)
        self.assertIn("--no-session-persistence", args)
        self.assertNotIn("--mcp-config", args)
        self.assertNotIn("bypassPermissions", args)
        self.assertNotIn("--dangerously-skip-permissions", args)
        self.assertEqual(self.wartosc(args, "--model"), "claude-opus-5-5")

    def test_uzytkownik_agentow(self):
        args = K.polecenie_zbierania(dict(WYBOR, uzytkownik="agent", zapas="claude-sonnet"))
        if os.name != "nt":
            self.assertEqual(args[:5], ["sudo", "-n", "-u", "agent", "--"])
        self.assertEqual(self.wartosc(args, "--fallback-model"), "claude-sonnet")

    def test_prompt(self):
        ostatnie = [obs(link="https://www.instagram.com/p/stary/", opis="Stary post o PPF")]
        p = K.prompt_zbierania(PROFIL, ostatnie, TERAZ)
        for fragment in ("Alfa Detailing", "Wrocław Beta / Król Testu", "Biblioteka reklam Meta",
                         "facebook.com/ads/library", "https://www.instagram.com/p/stary/", "Stary post o PPF",
                         "Nie logujesz się", "imion", "telefon", '"obserwacje"', "16.12.2026"):
            self.assertIn(fragment, p)
        for m in W.MYSLNIKI:
            self.assertNotIn(m, p)


class Zbieranie(unittest.TestCase):
    def setUp(self):
        self.wywolania = []

    def atrapa(self, stdout, stderr=""):
        def uruchom(args, wejscie, timeout):
            self.wywolania.append((args, wejscie, timeout))
            return 0, stdout, stderr
        return uruchom

    def test_deduplikacja(self):
        rej = AtrapaRejestru([
            dict(obs(link="https://www.instagram.com/p/abc/", opis="Film o ceramice"), id="o1"),
            dict(obs(kanal="strona", co="cena", opis="Cennik: ceramika od 2 000 zł", link=None), id="o2"),
        ])
        nowe = [
            {"firma": "Alfa Detailing", "kanal": "instagram", "co": "film", "opis": "Inny opis tego samego filmu",
             "link": "https://instagram.com/p/abc?utm_source=x"},                       # ten sam link
            {"firma": "alfa detailing", "kanal": "strona", "co": "cena",
             "opis": "CENNIK - ceramika od 2 000 zł!"},                                   # ten sam opis
            {"firma": "Alfa Detailing", "kanal": "facebook", "co": "promocja", "opis": "Promocja świąteczna -15%"},
            {"firma": "Alfa Detailing", "kanal": "facebook", "co": "promocja", "opis": "Promocja świąteczna -15%"},
            {"firma": "Gamma Auto", "kanal": "strona", "co": "cena", "opis": "Spoza listy"},
        ]
        wynik = K.zbierz("p1", PROFIL, rej, TERAZ, uruchom=self.atrapa(odpowiedz(nowe)), wybor=WYBOR)
        self.assertIsNone(wynik["blad"])
        self.assertEqual((wynik["nowe"], wynik["duplikaty"], wynik["odrzucone"]), (1, 3, 1))
        self.assertEqual(wynik["model"], "claude-opus-5-5")
        self.assertEqual(wynik["wpisy"], ["o3"])
        self.assertEqual([r for r, _ in rej.dodane], ["konkurencja"])
        self.assertIn("model claude-opus-5-5", rej.dodane[0][1]["zrodlo"])
        args, wejscie, timeout = self.wywolania[0]
        self.assertIn("Film o ceramice", wejscie)                   # skrót ostatnich obserwacji w prompcie
        self.assertNotIn(wejscie, args)
        self.assertEqual(timeout, K.TIMEOUT)

    def test_zepsuty_json_bez_wyjatku(self):
        rej = AtrapaRejestru()
        wynik = K.zbierz("p1", PROFIL, rej, TERAZ, uruchom=self.atrapa("{obserwacje: ["), wybor=WYBOR)
        self.assertEqual((wynik["nowe"], wynik["duplikaty"]), (0, 0))
        self.assertIn("JSON", wynik["blad"])
        self.assertEqual(rej.dodane, [])

    def test_limit_i_czas(self):
        wynik = K.zbierz("p1", PROFIL, AtrapaRejestru(), TERAZ, wybor=WYBOR,
                         uruchom=self.atrapa("", "Claude usage limit reached"))
        self.assertIn("Limit", wynik["blad"])

        def za_dlugo(args, wejscie, timeout):
            raise subprocess.TimeoutExpired(args, timeout)
        wynik = K.zbierz("p1", PROFIL, AtrapaRejestru(), TERAZ, uruchom=za_dlugo, wybor=WYBOR, timeout=5)
        self.assertIn("Przekroczony czas", wynik["blad"])

    def test_bez_konkurentow_i_bez_modelu(self):
        wynik = K.zbierz("p1", {"firma": "x"}, AtrapaRejestru(), TERAZ, uruchom=self.atrapa("{}"), wybor=WYBOR)
        self.assertIn("profil.konkurenci", wynik["blad"])
        wynik = K.zbierz("p1", PROFIL, AtrapaRejestru(), TERAZ, uruchom=self.atrapa("{}"),
                         wybor={"model": None, "dlaczego": "Brak polecenia claude."})
        self.assertIn("Brak polecenia claude", wynik["blad"])
        self.assertEqual(self.wywolania, [])

    def test_prawdziwy_rejestr(self):
        if "konkurencja" not in getattr(R, "WSZYSTKIE_RODZAJE", R.RODZAJE):
            self.skipTest("rejestr jeszcze bez rodzaju konkurencja")
        with tempfile.TemporaryDirectory() as tmp:
            rej = R.Rejestr(katalog=tmp)
            nowe = [{"firma": "Alfa Detailing", "kanal": "instagram", "co": "film", "opis": "Film o PPF",
                     "link": "https://www.instagram.com/reel/x1/", "liczby": {"wyswietlenia": 900}}]
            pierwszy = K.zbierz("p1", PROFIL, rej, TERAZ, uruchom=self.atrapa(odpowiedz(nowe)), wybor=WYBOR)
            drugi = K.zbierz("p1", PROFIL, rej, TERAZ, uruchom=self.atrapa(odpowiedz(nowe)), wybor=WYBOR)
            self.assertEqual((pierwszy["nowe"], pierwszy["duplikaty"], pierwszy["blad"]), (1, 0, None))
            self.assertEqual((drugi["nowe"], drugi["duplikaty"]), (0, 1))
            self.assertEqual(len(rej.wczytaj("p1")["konkurencja"]), 1)


class Zmiany(unittest.TestCase):
    def test_od_chwili(self):
        dane = {"konkurencja": [
            dict(obs(opis="Stara obserwacja", zbieranie="2026-12-08"), id="o1"),
            dict(obs(opis="Nowa reklama", kanal="meta_reklamy", co="reklama", kiedy="2026-12-14"), id="o2"),
            dict(obs(opis="Nowy cennik", kanal="strona", co="cena", kiedy="2026-12-13"), id="o3"),
            dict(obs(firma="Wrocław Beta / Król Testu", opis="Ręczny wpis", zbieranie=None,
                     kiedy="2026-12-15T09:00"), id="o4"),
        ]}
        z = K.zmiany(dane, "2026-12-15T06:00")
        self.assertEqual([x["firma"] for x in z], ["Alfa Detailing", "Wrocław Beta / Król Testu"])
        self.assertEqual(z[0]["wpisy"], ["o2", "o3"])
        self.assertIn("2 nowe obserwacje", z[0]["zdanie"])
        self.assertIn("Nowa reklama", z[0]["zdanie"])
        self.assertIn("1 nowa obserwacja", z[1]["zdanie"])
        self.assertEqual(len(K.zmiany(dane, None)[0]["wpisy"]), 3)
        self.assertEqual(K.zmiany({}, TERAZ), [])


# ---------- virale ----------

def migawka(nr, zasieg, dzien, kanal="instagram", poziom="post", **kw):
    m = {"id": "w%d" % nr, "od": "2026-12-%02d" % dzien, "do": "2026-12-%02dT20:00" % dzien, "kanal": kanal,
         "poziom": poziom, "obiekt": "Post %d" % nr, "zasieg": zasieg, "wyswietlenia": None, "wydane": None}
    m.update(kw)
    return m


def lead(nr, kanal, kiedy, etap="zapytanie", wartosc=None, **kw):
    l = {"id": "#%d" % nr, "kanal": kanal, "pierwszy_kontakt": kiedy, "etap": etap, "etapy": [],
         "wartosc": wartosc, "kampania": None, "kod": None}
    l.update(kw)
    return l


# małe liczby w testach: próg wartości bezwzględnej wyłączony
MALE = {"viral": {"min_wartosc": 1}}


class Virale(unittest.TestCase):
    def dane(self, wartosci, leady=()):
        return {"wskazniki": [migawka(i + 1, v, 2 + i) for i, v in enumerate(wartosci)], "leady": list(leady),
                "kampanie": []}

    def test_za_malo_punktow(self):
        self.assertEqual(V.wykryj(self.dane([100, 100, 100, 1000]), MALE, TERAZ), [])
        # okno: punkty starsze niż okno_dni się nie liczą
        self.assertEqual(V.wykryj(self.dane([100, 100, 100, 100, 1000]), {"viral": {"okno_dni": 12, "min_wartosc": 1}}, TERAZ), [])

    def test_trzy_razy_mediana(self):
        v = V.wykryj(self.dane([100, 100, 120, 90, 300]), MALE, TERAZ)
        self.assertEqual(len(v), 1)
        v = v[0]
        self.assertEqual((v["kto"], v["gdzie"], v["wartosc"], v["mediana"], v["mnoznik"], v["punkty"]),
                         ("my", "instagram", 300, 100, 3.0, 5))
        self.assertEqual(v["co"], "Post 5")
        self.assertTrue(v["id"].startswith("v"))
        self.assertEqual(v["id"], V.wykryj(self.dane([100, 100, 120, 90, 300]), MALE, TERAZ)[0]["id"])
        self.assertIn("3× mediany 100", v["zdanie"])
        self.assertEqual(V.wykryj(self.dane([100, 100, 120, 90, 290]), MALE, TERAZ), [])
        self.assertEqual(len(V.wykryj(self.dane([100, 100, 120, 90, 290]), {"viral": {"mnoznik": 2, "min_wartosc": 1}}, TERAZ)), 1)
        self.assertEqual(V.wykryj(self.dane([0, 0, 0, 0, 50]), MALE, TERAZ), [])          # mediana 0: bez wykrycia

    def test_skutek_z_leadami_i_przychodem(self):
        leady = [lead(1, "instagram", "2026-12-07T10:00", "klient", 2500,
                      etapy=[{"etap": "ogledziny", "kiedy": "2026-12-08"}]),
                 lead(2, "instagram", "2026-12-09T10:00", "ogledziny"),
                 lead(3, "instagram", "2026-12-05T09:00", "zadatek", 1000),            # przed postem
                 lead(4, "instagram", "2026-12-14T10:00", "klient", 900),              # po oknie 7 dni
                 lead(5, "meta", "2026-12-08T10:00", "klient", 700)]                   # inny kanał
        v = V.wykryj(self.dane([100, 100, 120, 90, 300], leady), MALE, TERAZ)[0]
        s = v["skutek"]
        self.assertEqual((s["kontakty"], s["leady"], s["ogledziny"], s["klienci"]), (2, ["#1", "#2"], 2, 1))
        self.assertEqual((s["przychod"], s["koszt_reklamy"], s["wynik"], s["zysk_szac"]), (2500, 0.0, 2500, None))
        self.assertEqual(s["okno"], "7 dni po")
        self.assertFalse(s["okno_trwa"])
        self.assertIn("przychód minus koszt reklamy (bez kosztów pracy i materiałów)", v["zdanie"])
        self.assertIn("2500 zł", v["zdanie"])
        for m in W.MYSLNIKI:
            self.assertNotIn(m, json.dumps(v, ensure_ascii=False))

    def test_wynik_z_marza_i_bez(self):
        dane = {"wskazniki": [migawka(i + 1, v, 2 + i, kanal="meta", poziom="reklama", obiekt="R%d" % i,
                                      kod="R%d" % i, wydane=40) for i, v in enumerate([500, 400, 450, 500, 2000])],
                "kampanie": [{"nazwa": "Kampania R4", "reklamy": ["R4"], "start": "2026-12-01"}],
                "leady": [lead(1, "meta", "2026-12-07T10:00", "klient", 3000, kampania="Kampania R4"),
                          lead(2, "meta", "2026-12-07T11:00", "zadatek", 1000, kod="R4"),
                          lead(3, "meta", "2026-12-07T12:00", "klient", 5000, kod="R1")]}   # inna reklama
        bez = V.wykryj(dane, MALE, TERAZ, profil={"marza_proc": None})[0]["skutek"]
        self.assertEqual((bez["kontakty"], bez["przychod"], bez["koszt_reklamy"], bez["wynik"], bez["zysk_szac"]),
                         (2, 4000, 40, 3960, None))
        z = V.wykryj(dane, MALE, TERAZ, profil={"marza_proc": 40})[0]
        self.assertEqual(z["skutek"]["zysk_szac"], 1560)                               # 4000 × 40% − 40
        self.assertIn("Zysk szacunkowy: 1560 zł (przy marży 40%)", z["zdanie"])
        self.assertIn("przychód minus koszt reklamy (bez kosztów pracy i materiałów)", z["zdanie"])

    def test_brak_danych(self):
        leady = [lead(1, "instagram", "2026-12-07T10:00", "klient")]                    # klient bez wartości
        v = V.wykryj(self.dane([100, 100, 120, 90, 300], leady), MALE, TERAZ, profil={"marza_proc": 30})[0]
        s = v["skutek"]
        self.assertEqual((s["przychod"], s["wynik"], s["zysk_szac"]), (None, None, None))
        self.assertIn("Wynik: brak danych", v["zdanie"])
        self.assertIn("Przychód brak danych", v["zdanie"])
        # reklama bez wydatków: koszt nieznany, wynik brak danych
        dane = {"wskazniki": [migawka(i + 1, x, 2 + i, kanal="meta", poziom="reklama", obiekt="R%d" % i)
                              for i, x in enumerate([500, 400, 450, 500, 2000])], "leady": [], "kampanie": []}
        s = V.wykryj(dane, MALE, TERAZ)[0]["skutek"]
        self.assertEqual((s["koszt_reklamy"], s["wynik"]), (None, None))

    def test_wyniki_postow_z_folderu(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i, zasieg in enumerate([200, 220, 180, 210, 900, 5000]):
                k = os.path.join(tmp, "posty", "2026-12-%02d-post" % (3 + i))
                os.makedirs(k)
                kanal = {"link": "https://www.instagram.com/p/x%d/" % i, "error": "",
                         "liczby": {"zasieg": zasieg, "wyswietlenia": zasieg * 2, "reakcje": 5}}
                if i == 5:
                    kanal["error"] = "brak uprawnienia"                                 # pominięty
                with open(os.path.join(k, "wyniki.json"), "w", encoding="utf-8") as f:
                    json.dump({"kanaly": {"instagram": kanal}}, f)
                with open(os.path.join(k, "post.md"), "w", encoding="utf-8") as f:
                    f.write("# Post %d\n\nTreść\n" % i)
            with open(os.path.join(tmp, "posty", "2026-12-07-post", "wyslane.json"), "w", encoding="utf-8") as f:
                json.dump({"stan": "opublikowane", "czas": "2026-12-07 18:30"}, f)
            # migawki postów tego samego kanału pomijane, gdy są wyniki postów
            dane = {"wskazniki": [migawka(9, 99999, 5)], "leady": [], "kampanie": []}
            v = V.wykryj(dane, MALE, TERAZ, folder=tmp)
            self.assertEqual(len(v), 1)
            self.assertEqual((v[0]["co"], v[0]["kiedy"], v[0]["wartosc"], v[0]["link"]),
                             ("Post 4", "2026-12-07T18:30", 900, "https://www.instagram.com/p/x4/"))
            self.assertEqual(v[0]["skutek"]["koszt_reklamy"], 0.0)

    def test_konkurencja(self):
        dane = {"konkurencja": [dict(obs(opis="Film %d" % i, kiedy="2026-12-%02d" % (2 + i),
                                         link="https://www.instagram.com/reel/k%d/" % i,
                                         liczby={"wyswietlenia": x}), id="k%d" % i)
                                for i, x in enumerate([1000, 1200, 900, 1100, 5000])]
                + [dict(obs(firma="Wrocław Beta / Król Testu", opis="Opinie", co="opinie",
                            liczby={"opinie": 300, "ocena": 5}), id="o9")]}
        v = V.wykryj(dane, MALE, TERAZ)
        self.assertEqual(len(v), 1)
        self.assertEqual((v[0]["kto"], v[0]["firma"], v[0]["skutek"], v[0]["wartosc"]),
                         ("konkurencja", "Alfa Detailing", None, 5000))
        self.assertIn("Konkurencja Alfa Detailing", v[0]["zdanie"])

    def test_maly_profil_to_nie_viral(self):
        # 26 wyświetleń przy medianie 5 to szum małego profilu, nie viral (domyślne min_wartosc 500)
        self.assertEqual(V.wykryj(self.dane([5, 4, 6, 5, 26]), {}, TERAZ), [])
        self.assertEqual(len(V.wykryj(self.dane([100, 100, 120, 90, 600]), {}, TERAZ)), 1)

    def test_ustawienia(self):
        self.assertEqual(V.ustawienia({}), {"mnoznik": 3, "okno_dni": 30, "min_punktow": 5, "min_wartosc": 500})
        self.assertEqual(V.ustawienia({"viral": {"mnoznik": "2,5", "okno_dni": -1}})["mnoznik"], 2.5)


# ---------- dane S&S ----------

class DaneShield(unittest.TestCase):
    def test_profil_i_kurs(self):
        with open(os.path.join(FOLDER_SS, "profil.json"), encoding="utf-8") as f:
            profil = json.load(f)
        with open(os.path.join(FOLDER_SS, "kurs.json"), encoding="utf-8") as f:
            kurs = json.load(f)
        p, blad = kurs_mod.waliduj_profil(profil)
        self.assertIsNone(blad)
        k, blad = kurs_mod.waliduj_kurs(kurs)
        self.assertIsNone(blad)
        self.assertIsNone(p["marza_proc"])
        nazwy = [x["nazwa"] for x in p["konkurenci"]]
        self.assertEqual(len(nazwy), 23)
        self.assertEqual(len(set(map(W.norm, nazwy))), len(nazwy))
        self.assertIn("4ohmy", nazwy)
        for x in p["konkurenci"]:
            self.assertEqual(set(x), {"nazwa", "strona", "facebook", "instagram", "tiktok", "youtube", "google",
                                      "uslugi", "uwagi"})
            for pole in ("strona", "facebook", "instagram", "tiktok", "youtube", "google"):
                self.assertTrue(x[pole] is None or x[pole].startswith("https://"), (x["nazwa"], pole))
            self.assertFalse(W.ma_telefon(json.dumps(x, ensure_ascii=False)), x["nazwa"])
        self.assertEqual(k["viral"], V.DOMYSLNE)
        self.assertEqual(k["harmonogram"], {"kontrola": ["07:00", "15:00"], "analiza": "07:15",
                                            "konkurencja": {"dzien": "pon", "godzina": "06:00"},
                                            "powiadomienia": True})
        self.assertIn("Konkurenci", K.prompt_zbierania(p, [], TERAZ))


if __name__ == "__main__":
    unittest.main()
