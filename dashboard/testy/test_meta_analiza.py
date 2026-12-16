"""Analiza Meta w panelu (meta_analiza.py, zlecenie 15.12): maskowanie telefonów i e-maili, wydatek i kontakty
dziennie z wskazniki.csv, tabela leadów, skrzynka wysyłek z Maca (pakiet do magazynu 0600, usunięcie ze skrzynki,
odrzucenie złego pakietu, dowiązania), widok i raport przez API, wysyłka z Maca bez sieci (atrapa ssh)."""
import datetime as dt
import io
import json
import os
import shutil
import stat
import tarfile
import tempfile
import unittest

import wspolne  # noqa: F401  (dashboard/ na ścieżce)
import meta_analiza as m

CSV = """data;pora;kanal;nazwa;wydane_zl;wyswietlenia;zasieg;klikniecia;rozmowy;zgloszenia_formularz;koszt_kontaktu_zl;uwagi
2026-12-14;poludnie;reklama_7d;F4;27,63;2089;1652;9;;1;27,63;okres 7-13.12
2026-12-14;poludnie;reklama_dzis;F1;1,00;10;10;1;;0;;
2026-12-14;wieczor;reklama_dzis;F1;4,66;452;452;6;;1;;
2026-12-14;wieczor;reklama_dzis;S1;8,01;944;855;19;2;;;
2026-12-14;wieczor;kampania_dzis;Formularz (F1);4,66;452;;7;;1;;
2026-12-15;rano;reklama_wczoraj;F1;5,00;500;;;;1;;
2026-12-15;rano;reklama_wczoraj;S1;9,50;1000;;;3;;;
2026-12-15;wieczor;kampania_dzis;Wiadomosci;5,15;537;468;2;1;;;
2026-12-15;wieczor;kampania_dzis;Formularz;1 026,77;2058;1801;17;;0;;
"""

LEADY = """# Leady

Opis.

| # | Osoba + auto | Ocena | Następny krok |
|---|---|---|---|
| 1 | Jan W., Toyota Auris | 🔥 gorący | zadzwonić \\| dziś |
| 2 | Ewa, Kia | ❄ zimny |

## Czeka na odpowiedź studia
Nikt.
"""

RAPORT = "# Meta: raport 15.12.2026, wieczór\nTel. klienta 601 222 333, studio 793 189 230.\n"


def folder_zrodlowy(root, raporty=("2026-12-14-wieczor.md", "2026-12-15-wieczor.md")):
    os.makedirs(os.path.join(root, "raporty"), exist_ok=True)
    for n in raporty:
        with open(os.path.join(root, "raporty", n), "w", encoding="utf-8") as f:
            f.write(RAPORT.replace("15.12", n[8:10] + ".12"))
    for n, t in (("NAJNOWSZY.md", RAPORT), ("wskazniki.csv", CSV), ("leady.md", LEADY)):
        with open(os.path.join(root, n), "w", encoding="utf-8") as f:
            f.write(t)
    with open(os.path.join(root, "raporty", "notatka.txt"), "w") as f:     # obcy plik: pomijany
        f.write("x")
    return root


class Wspolne(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store = os.path.join(self.tmp, "magazyn")
        self.inbox = os.path.join(self.tmp, "skrzynka")
        self.source = "registry"
        self.ma = m.MetaAnaliza(lambda resolve=False: ({"projectsSource": self.source}, {"shield-silent": "/x"}),
                                data_dir=self.store, inbox=self.inbox)

    def pakiet(self, name="20261215-201500-mac", src=None):
        d = os.path.join(self.inbox, "shield-silent", name)
        if src:
            shutil.copytree(src, d)
        else:
            folder_zrodlowy(d)
        return d


class Maskowanie(unittest.TestCase):
    def test_telefony_i_maile(self):
        t, n = m.maskuj("601 222 333, 601-222-333, +48 601222333, studio 793 189 230, a.b@gmail.com, "
                        "biuro@shieldnsilent.pl, kwota 1 590 zł, id 120252554159090040, 2026-12-15")
        self.assertEqual(n, 4)
        self.assertNotIn("601", t)
        self.assertIn("793 189 230", t)
        self.assertIn("biuro@shieldnsilent.pl", t)
        self.assertIn("120252554159090040", t)
        self.assertIn("1 590 zł", t)


class Dni(unittest.TestCase):
    def test_wybor_wierszy(self):
        d = {x["data"]: x for x in m.dni(CSV)}
        # 14.12: pełny dzień z raportu rano 15.12 (reklama_wczoraj), nie z wieczoru 14.12
        self.assertEqual(d["2026-12-14"]["wydane"], 14.5)
        self.assertEqual(d["2026-12-14"]["kontakty"], 4)
        self.assertEqual(d["2026-12-14"]["z"], "wczoraj")
        # 15.12: brak wierszy reklam, więc kampanie z ostatniego raportu; liczby z odstępem tysięcy
        self.assertEqual(d["2026-12-15"]["wydane"], 1031.92)
        self.assertEqual(d["2026-12-15"]["rozmowy"], 1)
        self.assertEqual(d["2026-12-15"]["z"], "wieczor")
        self.assertEqual(list(d), ["2026-12-14", "2026-12-15"])

    def test_bez_wczoraj_bierze_reklamy_z_ostatniego_raportu(self):
        csv = "\n".join(CSV.splitlines()[:6])
        d = {x["data"]: x for x in m.dni(csv)}
        self.assertEqual(d["2026-12-14"]["wydane"], 12.67)     # reklamy, bez wiersza kampanii
        self.assertEqual(d["2026-12-14"]["kontakty"], 3)


class Leady(unittest.TestCase):
    def test_tabela(self):
        l = m.parsuj_leady(LEADY)
        self.assertEqual(l["kolumny"], ["#", "Osoba + auto", "Ocena", "Następny krok"])
        self.assertEqual(len(l["wiersze"]), 2)
        self.assertEqual(l["wiersze"][0][3], "zadzwonić | dziś")
        self.assertEqual(l["wiersze"][1][3], "")
        self.assertIn("Czeka na odpowiedź", l["reszta"])
        self.assertIsNone(m.parsuj_leady("bez tabeli"))


class Skrzynka(Wspolne):
    def test_pakiet_trafia_do_magazynu(self):
        d = self.pakiet()
        self.assertEqual(self.ma.wczytaj_skrzynke(), 1)
        self.assertFalse(os.path.exists(d))
        f = os.path.join(self.store, "shield-silent")
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(f, "leady.md")).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(f, "raporty", "2026-12-15-wieczor.md")).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(f).st_mode), 0o700)
        self.assertFalse(os.path.exists(os.path.join(f, "raporty", "notatka.txt")))
        with open(os.path.join(f, "NAJNOWSZY.md"), encoding="utf-8") as fh:
            tekst = fh.read()
        self.assertNotIn("601 222 333", tekst)
        self.assertIn("[tel]", tekst)
        s = self.ma.stan("shield-silent")
        self.assertEqual((s["zrodlo"], s["pakiet"]), ("mac", "20261215-201500-mac"))
        # ten sam pakiet drugi raz (np. panel nie mógł go usunąć): pomijany
        self.pakiet()
        self.assertEqual(self.ma.wczytaj_skrzynke(), 0)

    def test_zly_pakiet_odrzucony(self):
        d = self.pakiet()
        with open(os.path.join(d, "wskazniki.csv"), "w") as f:
            f.write("zly;naglowek\n")
        self.assertEqual(self.ma.wczytaj_skrzynke(), 0)
        self.assertFalse(os.path.exists(d))
        self.assertIn("nagłówek", self.ma.widok("shield-silent")["blad"])

    def test_dowiazanie_nie_jest_czytane(self):
        d = self.pakiet()
        sekret = os.path.join(self.tmp, "sekret")
        with open(sekret, "w") as f:
            f.write("TOKEN")
        os.remove(os.path.join(d, "leady.md"))
        os.symlink(sekret, os.path.join(d, "leady.md"))
        self.ma.wczytaj_skrzynke()
        self.assertFalse(os.path.exists(os.path.join(self.store, "shield-silent", "leady.md")))
        self.assertIn("odczytać leady.md", self.ma.widok("shield-silent")["blad"])

    def test_tymczasowe_i_obce_katalogi_pomijane(self):
        self.pakiet(".tmp-20261215-201500-mac")
        self.pakiet("obcy")
        self.assertEqual(self.ma.wczytaj_skrzynke(), 0)

    def test_dane_przykladowe_nie_czytaja_skrzynki(self):
        self.pakiet()
        self.source = "sample"
        self.assertEqual(self.ma.wczytaj_skrzynke(), 0)

    def test_zapis_z_serwera(self):
        self.ma.zapisz_pliki("shield-silent", {"NAJNOWSZY.md": RAPORT, "raporty/2026-12-15-rano.md": RAPORT})
        w = self.ma.widok("shield-silent")
        self.assertEqual(w["zrodlo"], "serwer")
        self.assertNotIn("601 222 333", w["najnowszy"]["tekst"])
        with self.assertRaises(m.BladPakietu):
            self.ma.zapisz_pliki("shield-silent", {"../x.md": "a"})


class Api(Wspolne):
    def test_widok_i_raport(self):
        self.pakiet()
        code, out = self.ma.api_get("/api/meta-analiza", {"project": ["shield-silent"]})
        self.assertEqual(code, 200)
        self.assertTrue(out["jest"])
        self.assertEqual([r["plik"] for r in out["raporty"]], ["2026-12-15-wieczor.md", "2026-12-14-wieczor.md"])
        self.assertEqual(out["najnowszy"]["plik"], "2026-12-15-wieczor.md")
        self.assertEqual(len(out["leady"]["wiersze"]), 2)
        self.assertEqual(len(out["dni"]), 2)
        code, r = self.ma.api_get("/api/meta-analiza/raport", {"project": ["shield-silent"],
                                                               "plik": ["2026-12-14-wieczor.md"]})
        self.assertEqual((code, r["pora"]), (200, "wieczor"))
        for zly in ("../stan.json", "../../leady.md", "2026-12-14-noc.md"):
            code, _ = self.ma.api_get("/api/meta-analiza/raport", {"project": ["shield-silent"], "plik": [zly]})
            self.assertEqual(code, 404)
        self.assertEqual(self.ma.api_get("/api/meta-analiza", {"project": ["../etc"]})[0], 404)
        self.assertIsNone(self.ma.api_get("/api/inne", {}))
        self.assertEqual(self.ma.projekty_z_danymi(["shield-silent", "inny"]), ["shield-silent"])

    def test_pusty_projekt(self):
        code, out = self.ma.api_get("/api/meta-analiza", {"project": ["shield-silent"]})
        self.assertEqual((code, out["jest"]), (200, False))

    def test_dane_przykladowe_w_skali(self):
        f = m.zbuduj_przyklad(os.path.join(self.tmp, "p", "landing"), dt.date(2026, 12, 15))
        ma = m.MetaAnaliza(lambda resolve=False: ({"projectsSource": "sample"}, {"landing": "/x"}),
                           data_dir=os.path.dirname(f), inbox="")
        w = ma.widok("landing")
        self.assertGreater(len(w["raporty"]), 130)
        self.assertGreaterEqual(len(w["leady"]["wiersze"]), 40)
        self.assertGreaterEqual(len(w["dni"]), 45)


class Wysylka(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.src = folder_zrodlowy(os.path.join(self.tmp, "zrodlo"))
        self.calls = []
        orig = m._ssh
        self.addCleanup(setattr, m, "_ssh", orig)

        class R:
            def __init__(s, code, out, err=b""):
                s.returncode, s.stdout, s.stderr = code, out, err

        def fake(host, script, data=None, timeout=120):
            self.calls.append((host, script, data))
            if data is not None:
                return R(0, b"OK\n")
            return R(0, b"WCZYTANY\n")
        m._ssh = fake
        self.R = R

    def test_wyslij(self):
        out = []
        self.assertEqual(m.wyslij(self.src, czekaj=6, out=out.append), 0)
        self.assertTrue(out[0].startswith("WYSŁANO "))
        self.assertIn("panel wczytał pakiet", out[0])
        host, script, data = self.calls[0]
        self.assertEqual(host, m.HOST)
        self.assertIn("/home/agent/dane/meta-wysylka/shield-silent", script)
        names = tarfile.open(fileobj=io.BytesIO(data)).getnames()
        self.assertEqual(sorted(names), ["NAJNOWSZY.md", "leady.md", "raporty/2026-12-14-wieczor.md",
                                         "raporty/2026-12-15-wieczor.md", "wskazniki.csv"])
        raw = tarfile.open(fileobj=io.BytesIO(data)).extractfile("NAJNOWSZY.md").read().decode()
        self.assertNotIn("601 222 333", raw)

    def test_sprawdz_bez_wysylki_i_bledy(self):
        out = []
        self.assertEqual(m.wyslij(self.src, tylko_sprawdz=True, out=out.append), 0)
        self.assertEqual(self.calls, [])
        self.assertIn("leadów 2", out[0])
        os.remove(os.path.join(self.src, "leady.md"))
        self.assertEqual(m.wyslij(self.src, out=out.append), 1)
        self.assertTrue(out[-1].startswith("BŁĄD: brak pliku leady.md"))

    def test_blad_polaczenia(self):
        m._ssh = lambda *a, **k: self.R(255, b"", b"ssh: connect to host: Connection refused")
        out = []
        self.assertEqual(m.wyslij(self.src, czekaj=0, out=out.append), 2)
        self.assertIn("Connection refused", out[0])


if __name__ == "__main__":
    unittest.main()
