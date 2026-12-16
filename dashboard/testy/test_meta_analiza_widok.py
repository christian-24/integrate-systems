"""Widok „Analiza Meta” w zakładce Marketing projektu (panel.html, prefiks ma): statyczne kontrole kodu.

Render, zrzuty i brak poziomego przewijania sprawdza Playwright (ROZWOJ.md); tu pilnujemy kontraktu z API.
"""
import os
import re
import unittest

PANEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "panel.html")


class MetaAnalizaWidok(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(PANEL, encoding="utf-8") as f:
            cls.s = f.read()

    def test_normalize_przekazuje_liste_projektow(self):
        # bez tego D.metaAnaliza jest puste i przycisk „Analiza Meta” nigdy się nie pokaże
        self.assertIn("metaAnaliza:Array.isArray(raw.metaAnaliza)", self.s)

    def test_czesc_tylko_w_projekcie_z_danymi(self):
        self.assertRegex(self.s, r"const maPids=p=>\(p\.mem\?\[\.\.\.p\.mem\]:\[p\.id\]\)\.filter\(id=>\(D\.metaAnaliza\|\|\[\]\)")
        self.assertIn("mkSub('p:'+p.id,ma.length>0)", self.s)
        self.assertIn("(ma?b('ma','Analiza Meta'):'')", self.s)
        self.assertIn("sb==='ma'&&ma.length?maView(ma)", self.s)
        # zakładka Marketing w menu (klucz all) nie dostaje tej części
        self.assertIn("h+=mkSub(key)+", self.s)

    def test_odczyt_api_bez_pamieci_i_z_logowaniem(self):
        self.assertIn("const maGet=url=>fetch(url,{cache:'no-store'}).then(r=>{if(r.status===401){location.assign('/wejscie')", self.s)
        self.assertIn("'/api/meta-analiza?project='+encodeURIComponent(pid)", self.s)
        self.assertIn("'/api/meta-analiza/raport?project='+encodeURIComponent(pid)+'&plik='+encodeURIComponent(plik)", self.s)

    def test_teksty_bez_dlugich_myslnikow(self):
        a = self.s.index("/* Marketing → Analiza Meta (15.12)")
        b = self.s.index("/* Statystyki: najpierw reklamy")
        kod = self.s[a:b]
        teksty = re.findall(r"'([^'\n]*)'", kod)
        zle = [t for t in teksty if ("–" in t or "—" in t) and not t.startswith("^")]
        self.assertEqual(zle, [])
        for t in ("Ostatnia wysyłka: ", "Brak nowego raportu od ", "Pokaż starsze (", "Odśwież"):
            self.assertIn(t, kod)

    def test_pory_po_polsku(self):
        self.assertIn("MA_PORA={rano:'rano',poludnie:'południe',wieczor:'wieczór'}", self.s)


if __name__ == "__main__":
    unittest.main()
