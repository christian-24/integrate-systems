"""Dokumenty marketingu (dashboard/marketing/dokumenty.py): lista z datą stanu, wiedza ogólna, pliki prywatne,
oraz kontrola kopii dokumentów Shield & Silent w repozytorium (bez danych osób, bez telefonów, do 200 KB)."""
import hashlib
import os
import re
import shutil
import sys
import tempfile
import unittest

TU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TU, ".."))
from marketing import dokumenty  # noqa: E402

REPO = os.path.abspath(os.path.join(TU, "..", ".."))
DOKUMENTY_SS = os.path.join(REPO, "szkice", "shield-silent", "marketing", "dokumenty")
WIEDZA = os.path.join(REPO, "dashboard", "marketing", "wiedza")
LIMIT_PLIKU = 200 * 1024  # /api/plik czyta pliki do 200 KB

# Osoby z leady.md (kolumna „Osoba + auto” i „Nie leady”) oraz lead-firma, jako sha256 znormalizowanego tekstu
# (małe litery, słowa rozdzielone spacją; imię albo imię + inicjał), żeby dane osób nie trafiły do gita.
ZAKAZANE_OSOBY = {
    "02fe041924941bcec5cc3664fc4285ab4451f4c5aff9bfe560b2fbb738395d76",
    "39302d87ee2b2b6d214d8d487ff926030476b33518ec8444227bcebc95aea13b",
    "3c49f39f878e6399efa50d4b25edb13c15442c7715dfd17b62d4be7e4de06fbf",
    "3f86f984cbaa1c5559fbb4df5ec19c62e5164603c06bb7dc8517cec40a6381b3",
    "56a17f2ad6a1aad9a8707a8c712772d1ceb4e491012148d2a0de0f8b764a7130",
    "5c52672affadb358cd920214d4f4dcf3c8825cb8682d7b4bef5be14a0be659c3",
    "5d0f50a9f577a88642881be37d5f346ef8512c5c1ed13fecb1ff63061ffa24e9",
    "9c7911cff8b432fd8441cfbce996c41c1b679d4248240c3210945dc1863eb8f0",
    "a6bbc4b66450dd5910cbdf7f914792e63ba52418817765095952bfea7b751d70",
    "acddffe91327ba531ec4675619a2d0ee42f3e0cca6060edb0030ff8c11628ad7",
    "ae7961e06113c505ffe6a567589248e1a9f62ca86ca4a2cae55d808ed76ee3c2",
    "b0380654645422d5c069083d19ae0dcc3004aa2f1f7f91c54dcc4769b5678c86",
    "b0d711d90c6490cc5ba68d6fe6577aac91d2fae34b36e4acf0a4902f11676d20",
    "b29a4344d5ff519684e82870951c770b828afbf5e9eb9367c5706c1062f66aea",
    "b513770b131e29095f4ce372e7f1966facc1d54d6d8079e64629256325bd57af",
    "dc814a25c3ae905ad4ba942072b101599f8e7c3617c79e3b10e9c20ca8952339",
    "ec124f90471bd3826f29dddc104122ca552500421766202e4df9cf0fc9be3eae",
    "f67234c0520b719863ea85693d9e69ba98e62b44e849f33f9e600fe094bcf13c",
    "ffc0f75eab4c4d95a9094e0ef4a8f3a13f0e2eaa96f055fe84840b161dbe3b25",
}
# Nazwiska klientów z oryginału Plan-pierwszy-klient.md, zapisane jako sha256 małych liter (żeby nie trafiły do gita).
ZAKAZANE_SHA = {
    "98a27de3d54cdfa34cf4460d2c793385aa98a76311063f8db2f4e8f2e6fe088a",
    "76a6aac219cd72f34cdd0e867cafc1e60becbe812721c41fa49a23a564091f11",
    "193189cf35440a5ffb710066e784382cffabb8941307f805b755a962b1eb857d",
    "7e2c8361f8eb1635b9bcde3a7d1fbcd4e8ec37e2d64f7522506d6dcc36589568",
    "42ef369124b78eadb5af6fca97a2ed2ff55e13e38d934be6b414ddb9bc12d9f9",
}
TELEFON = re.compile(r"(?<![\d,.])(?<!\d )(?:\+48[ -]?)?\d{3}([ -]?)\d{3}\1\d{3}(?!\d)(?! \d)")
REJESTRY = ("REGON ", "NIP ", "KRS ")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
MYSLNIKI = ("–", "—")


def zakazane_w(tekst):
    """Skróty zakazanych osób znalezione w tekście (słowa i pary słów)."""
    slowa = re.findall(r"[^\W_]+", tekst.lower())
    kandydaci = set(slowa) | {a + " " + b for a, b in zip(slowa, slowa[1:])}
    wszystkie = ZAKAZANE_OSOBY | ZAKAZANE_SHA
    return sorted(h for h in (hashlib.sha256(k.encode()).hexdigest() for k in kandydaci) if h in wszystkie)


def zapisz(sciezka, tekst):
    os.makedirs(os.path.dirname(sciezka), exist_ok=True)
    with open(sciezka, "w", encoding="utf-8") as f:
        f.write(tekst)


def pliki(baza):
    for katalog, _, nazwy in os.walk(baza):
        for n in nazwy:
            yield os.path.join(katalog, n)


class StanZTekstu(unittest.TestCase):
    def test_formaty(self):
        s = dokumenty.stan_z_tekstu
        self.assertEqual(s("# Ocena\n\n*Stan na 15.12.2026. Złożone z plików*"), "2026-12-15")
        self.assertEqual(s("# Leady\n\nAktualizacja: 15.12.2026, 20:15 (wieczór). Od 10.12 0 nowych"), "2026-12-15")
        self.assertEqual(s("# Meta: raport 15.12.2026, wieczór (20:15)\nKrótki raport"), "2026-12-15")
        self.assertEqual(s("tytuł\nstan: 2026-12-15\n"), "2026-12-15")
        self.assertEqual(s("Stan wiedzy: 2026-12-15. Źródło: plik"), "2026-12-15")
        self.assertEqual(s("**Shield · stan na 15 lis 2026 · 25 firm**"), "2026-11-15")
        self.assertEqual(s("Stan na 8 grudnia 2026. Pełna lista"), "2026-12-08")
        self.assertEqual(s("# Plan: pierwszy klient (stan na 8.12.2026)"), "2026-12-08")
        self.assertEqual(s("*Odczyt: 15.12.2026 (wieczór).*"), "2026-12-15")

    def test_brak_daty(self):
        s = dokumenty.stan_z_tekstu
        self.assertIsNone(s("Stan wiedzy: grudzień 2026."))
        self.assertIsNone(s("# Tytuł\nZwykły tekst z datą 15.12.2026 bez słowa o stanie."))
        self.assertIsNone(s("Stan na 31.02.2026"))
        self.assertIsNone(s(""))
        self.assertIsNone(s(None))
        self.assertIsNone(s("\n" * 20 + "Stan na 15.12.2026"))

    def test_data_po_slowie(self):
        self.assertEqual(dokumenty.stan_z_tekstu("Stan na 15.12.2026. Punkt wyjścia: audyt (15.11.2026)"), "2026-12-15")


class Lista(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        d = os.path.join(self.tmp, "marketing", "dokumenty")
        zapisz(os.path.join(d, "INDEKS.md"),
               "# Indeks\n\n| Plik | Co | Stan | Źródło |\n|---|---|---|---|\n"
               "| [meta/wskazniki.csv](meta/wskazniki.csv) | liczby | 2026-12-15 | x |\n"
               "| [plany/bez-daty.md](plany/bez-daty.md) | plan | 2026-11-15 | x |\n")
        zapisz(os.path.join(d, "rynek", "00-OCENA.md"), "# Ocena rynku\n\n*Stan na 15.12.2026.*\n")
        zapisz(os.path.join(d, "meta", "raporty", "r.md"), "# Meta: raport 14.12.2026, wieczór\n")
        zapisz(os.path.join(d, "meta", "leady.md"), "# Leady\nAktualizacja: 15.12.2026, 20:15\n")
        zapisz(os.path.join(d, "meta", "wskazniki.csv"), "data;pora\n2026-12-14;poludnie\n")
        zapisz(os.path.join(d, "plany", "bez-daty.md"), "# Plan bez daty\n\ntekst\n")
        zapisz(os.path.join(d, "plany", "notatka.txt"), "bez nagłówka\n")
        zapisz(os.path.join(d, "plany", ".ukryty.md"), "# ukryty\n")
        zapisz(os.path.join(d, ".git", "x.md"), "# ukryty katalog\n")
        zapisz(os.path.join(d, "plany", "obraz.png"), "x")
        self.d = d

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_lista(self):
        w = dokumenty.lista(self.tmp)
        sciezki = [x["sciezka"] for x in w]
        self.assertEqual(sciezki[0], "marketing/dokumenty/INDEKS.md")
        self.assertEqual(sciezki[1:], [
            "marketing/dokumenty/meta/leady.md",
            "marketing/dokumenty/meta/raporty/r.md",
            "marketing/dokumenty/meta/wskazniki.csv",
            "marketing/dokumenty/plany/bez-daty.md",
            "marketing/dokumenty/plany/notatka.txt",
            "marketing/dokumenty/rynek/00-OCENA.md",
        ])
        po = {x["nazwa"]: x for x in w}
        self.assertEqual(po["rynek/00-OCENA.md"]["tytul"], "Ocena rynku")
        self.assertEqual(po["rynek/00-OCENA.md"]["grupa"], "rynek")
        self.assertEqual(po["rynek/00-OCENA.md"]["stan"], "2026-12-15")
        self.assertEqual(po["meta/raporty/r.md"]["grupa"], "meta")
        self.assertEqual(po["meta/raporty/r.md"]["stan"], "2026-12-14")
        self.assertEqual(po["meta/leady.md"]["stan"], "2026-12-15")
        self.assertEqual(po["meta/wskazniki.csv"]["stan"], "2026-12-15")  # z INDEKS.md
        self.assertEqual(po["plany/bez-daty.md"]["stan"], "2026-11-15")    # z INDEKS.md
        self.assertIsNone(po["plany/notatka.txt"]["stan"])
        self.assertEqual(po["plany/notatka.txt"]["tytul"], "notatka.txt")
        self.assertEqual(po["meta/wskazniki.csv"]["tytul"], "wskazniki.csv")
        for x in w:
            self.assertFalse(x["prywatny"])
            self.assertEqual(x["rozmiar"], os.path.getsize(os.path.join(self.tmp, x["sciezka"])))

    def test_brak_katalogu(self):
        self.assertEqual(dokumenty.lista(os.path.join(self.tmp, "nie-ma")), [])
        self.assertEqual(dokumenty.lista(""), [])

    def test_dowiazanie_poza_katalog_pominiete(self):
        zewn = os.path.join(self.tmp, "sekret.md")
        zapisz(zewn, "# sekret\n")
        os.symlink(zewn, os.path.join(self.d, "plany", "link.md"))
        self.assertNotIn("plany/link.md", [x["nazwa"] for x in dokumenty.lista(self.tmp)])


class Wiedza(unittest.TestCase):
    def test_wiedza_zwraca_pliki(self):
        w = dokumenty.wiedza()
        nazwy = [x["nazwa"] for x in w]
        oczekiwane = {"README.md", "zasady-meta.md", "zasady-google-opinie.md", "zasady-sprzedaz.md",
                      "zasady-rynku.md", "meta-jak-to-dziala.md"}
        self.assertTrue(oczekiwane <= set(nazwy), nazwy)
        self.assertEqual(nazwy[0], "README.md")
        self.assertEqual(set(nazwy), {n for n in os.listdir(WIEDZA) if n.endswith(".md") and not n.startswith(".")})
        for x in w:
            self.assertEqual(x["grupa"], "Wiedza ogólna")
            self.assertEqual(x["sciezka"], "wiedza/" + x["nazwa"])
            self.assertEqual(x["stan"], "2026-12-15", x["nazwa"])
            self.assertFalse(x["prywatny"])

    def test_czytaj_wiedze(self):
        t = dokumenty.czytaj_wiedze("zasady-meta.md")
        self.assertIn("Stan wiedzy: 2026-12-15", t)
        self.assertEqual(dokumenty.czytaj_wiedze("wiedza/zasady-meta.md"), t)

    def test_czytaj_wiedze_odrzuca(self):
        for zla in ("../dokumenty.py", "..", "../../server.py", "/etc/passwd", "wiedza/../dokumenty.py",
                    "sub/zasady-meta.md", ".ukryty.md", "nie-ma.md", "", None, "zasady-meta.md\x00"):
            self.assertIsNone(dokumenty.czytaj_wiedze(zla), zla)

    def test_wiedza_bez_myslnikow_i_danych_firmy(self):
        for x in dokumenty.wiedza():
            t = dokumenty.czytaj_wiedze(x["nazwa"])
            for m in MYSLNIKI:
                self.assertNotIn(m, t, x["nazwa"])
            self.assertIn("Stan wiedzy: 2026-12-15. Źródło:", "\n".join(t.splitlines()[:6]), x["nazwa"])
            for zakaz in ["Shield &", "Wrocław", "lead #"]:
                self.assertNotIn(zakaz, t, (x["nazwa"], zakaz))
            self.assertEqual(zakazane_w(t), [], x["nazwa"])


class Prywatne(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        p = os.path.join(self.tmp, "shield-silent", "prywatne")
        zapisz(os.path.join(p, "meta", "leady.md"), "# Leady\nAktualizacja: 15.12.2026, 20:15\n")
        zapisz(os.path.join(p, "partnerstwa", "firmy.csv"), "nazwa;telefon\n")
        zapisz(os.path.join(self.tmp, "inny", "prywatne", "x.md"), "# inny\n")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_lista_i_odczyt(self):
        w = dokumenty.prywatne("shield-silent", self.tmp)
        self.assertEqual([x["nazwa"] for x in w], ["meta/leady.md", "partnerstwa/firmy.csv"])
        self.assertTrue(all(x["prywatny"] for x in w))
        self.assertEqual(w[0]["stan"], "2026-12-15")
        self.assertEqual(w[0]["tytul"], "Leady")
        self.assertIn("Aktualizacja", dokumenty.czytaj_prywatny("shield-silent", "meta/leady.md", self.tmp))
        self.assertIsNotNone(dokumenty.czytaj_prywatny("shield-silent", "prywatne/meta/leady.md", self.tmp))

    def test_odrzuca(self):
        k = self.tmp
        self.assertIsNone(dokumenty.czytaj_prywatny("shield-silent", "../inny/prywatne/x.md", k))
        self.assertIsNone(dokumenty.czytaj_prywatny("shield-silent", "meta/../meta/leady.md", k))
        self.assertIsNone(dokumenty.czytaj_prywatny("shield-silent", "/etc/passwd", k))
        self.assertIsNone(dokumenty.czytaj_prywatny("shield-silent", "nie-ma.md", k))
        self.assertIsNone(dokumenty.czytaj_prywatny("../inny", "x.md", k))
        self.assertIsNone(dokumenty.czytaj_prywatny("", "x.md", k))
        self.assertEqual(dokumenty.prywatne("../inny", k), [])
        self.assertEqual(dokumenty.prywatne("nie-ma", k), [])

    def test_katalog_z_env(self):
        stary = os.environ.get("PANEL_MARKETING_DIR")
        os.environ["PANEL_MARKETING_DIR"] = self.tmp
        try:
            self.assertEqual(len(dokumenty.prywatne("shield-silent")), 2)
        finally:
            if stary is None:
                os.environ.pop("PANEL_MARKETING_DIR", None)
            else:
                os.environ["PANEL_MARKETING_DIR"] = stary


class DokumentyShieldSilent(unittest.TestCase):
    """Kopie dokumentów S&S w repozytorium: bez danych osób i telefonów, każdy plik do 200 KB."""

    def setUp(self):
        if not os.path.isdir(DOKUMENTY_SS):
            self.skipTest("brak szkice/shield-silent/marketing/dokumenty")

    def test_bez_osob_i_telefonow(self):
        for p in pliki(DOKUMENTY_SS):
            with open(p, encoding="utf-8") as f:
                t = f.read()
            rel = os.path.relpath(p, DOKUMENTY_SS)
            self.assertEqual(zakazane_w(t), [], rel)
            for m in TELEFON.finditer(t):
                przed = t[max(0, m.start() - 6):m.start()]
                self.assertTrue(any(przed.endswith(r) for r in REJESTRY), (rel, m.group(0)))
            self.assertEqual(EMAIL.findall(t), [], rel)

    def test_rozmiar(self):
        for p in pliki(DOKUMENTY_SS):
            self.assertLessEqual(os.path.getsize(p), LIMIT_PLIKU, p)
        for p in pliki(WIEDZA):
            self.assertLessEqual(os.path.getsize(p), LIMIT_PLIKU, p)

    def test_indeks(self):
        w = dokumenty.lista(os.path.dirname(os.path.dirname(DOKUMENTY_SS)))
        self.assertEqual(w[0]["nazwa"], "INDEKS.md")
        self.assertEqual(w[0]["tytul"], "Shield & Silent: dokumenty marketingu")
        with open(os.path.join(DOKUMENTY_SS, "INDEKS.md"), encoding="utf-8") as f:
            indeks = f.read()
        for m in MYSLNIKI:
            self.assertNotIn(m, indeks)
        czytaj_p = os.path.join(DOKUMENTY_SS, "wiedza-silnika", "CZYTAJ.md")
        czytaj = open(czytaj_p, encoding="utf-8").read() if os.path.isfile(czytaj_p) else ""
        for x in w[1:]:
            if x["grupa"] == "wiedza-silnika" and x["nazwa"] != "wiedza-silnika/CZYTAJ.md":
                # kopia wiedzy silnika: w indeksie jest CZYTAJ.md, a on wymienia każdy plik
                self.assertIn("`%s`" % x["nazwa"].split("/", 1)[1], czytaj, x["nazwa"])
                continue
            self.assertIn("](%s)" % x["nazwa"], indeks, x["nazwa"])
            self.assertRegex(x["stan"] or "", r"^\d{4}-\d{2}-\d{2}$", x["nazwa"])
        self.assertLessEqual({x["grupa"] for x in w[1:]} - {"wiedza-silnika"},
                             {"rynek", "meta", "plany", "audyt", "partnerstwa"})
        self.assertGreaterEqual({x["grupa"] for x in w[1:]}, {"rynek", "meta", "plany", "audyt", "partnerstwa"})
        nazwy = {x["nazwa"] for x in w}
        self.assertNotIn("meta/leady.md", nazwy)
        self.assertNotIn("partnerstwa/firmy.csv", nazwy)


if __name__ == "__main__":
    unittest.main()


class Skrzynka(unittest.TestCase):
    """Pliki prywatne wysłane z Maca do skrzynki trafiają do katalogu prywatnego projektu (0600, 0700)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.skrzynka = os.path.join(self.tmp, "skrzynka")
        self.dane = os.path.join(self.tmp, "dane")
        p = os.path.join(self.skrzynka, "shield-silent", "prywatne")
        zapisz(os.path.join(p, "meta", "leady.md"), "# Leady\n")
        zapisz(os.path.join(p, "partnerstwa", "firmy.csv"), "nazwa;miasto\n")
        zapisz(os.path.join(p, "obraz.png"), "x")
        zapisz(os.path.join(p, ".ukryty.md"), "x")
        os.symlink("/etc/hosts", os.path.join(p, "link.md"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_przenosi_tylko_dozwolone(self):
        self.assertEqual(dokumenty.odbierz_prywatne("shield-silent", self.skrzynka, self.dane), 2)
        cel = os.path.join(self.dane, "shield-silent", "prywatne")
        self.assertEqual(sorted(os.path.relpath(os.path.join(k, n), cel) for k, _, ns in os.walk(cel) for n in ns),
                         ["meta/leady.md", "partnerstwa/firmy.csv"])
        self.assertEqual(os.stat(os.path.join(cel, "meta", "leady.md")).st_mode & 0o777, 0o600)
        self.assertEqual(os.stat(os.path.join(cel, "meta")).st_mode & 0o777, 0o700)
        self.assertFalse(os.path.exists(os.path.join(self.skrzynka, "shield-silent", "prywatne", "meta", "leady.md")))
        self.assertEqual(dokumenty.odbierz_prywatne("shield-silent", self.skrzynka, self.dane), 0)

    def test_zly_projekt_i_wylaczona(self):
        self.assertEqual(dokumenty.odbierz_prywatne("../x", self.skrzynka, self.dane), 0)
        self.assertEqual(dokumenty.odbierz_prywatne("shield-silent", "", self.dane), 0)
