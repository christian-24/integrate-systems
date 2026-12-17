"""Analiza Meta na serwerze (meta_odczyt.py, wariant B): klient tylko GET, maskowanie tokenu, brak telefonów i nazwisk
w wyniku, wiersze wskazniki.csv, harmonogram (bez tokenu nic, raz na porę), odmowa przy złych prawach pliku tokenu.
Bez sieci: nagrane odpowiedzi Graph API w meta-odczyt-nagrania.json."""
import datetime
import json
import os
import re
import shutil
import stat
import sys
import tempfile
import unittest
import urllib.parse

TESTY = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTY))
import meta_odczyt as mo  # noqa: E402

with open(os.path.join(TESTY, "meta-odczyt-nagrania.json"), encoding="utf-8") as f:
    NAGRANIA = json.load(f)
TOKEN = "SYSTEM-TOKEN-SEKRET-" + "q" * 40
PAGE_TOKEN = "PAGE-TOKEN-SEKRET-0123456789abcdefghij"
ACT = "act_1384744111805763"
W = mo.STREFA


def czytaj(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def chwila(h, m=0, d=15):
    return datetime.datetime(2026, 12, d, h, m, tzinfo=W)


class Atrapa:
    """Odpowiedzi Graph API z nagrań; zapisuje każde wywołanie (metoda, adres)."""

    def __init__(self):
        self.calls = []

    def __call__(self, method, url, headers=None, body=None, timeout=60):
        self.calls.append((method, url))
        mo.sprawdz_adres(url)
        u = urllib.parse.urlsplit(url)
        path = u.path.split("/v26.0/", 1)[1]
        q = urllib.parse.parse_qs(u.query)
        key = path
        if "level" in q:
            key += "|%s|%s" % (q["level"][0], json.loads(q["time_range"][0])["since"])
        if "platform" in q:
            key += "|" + q["platform"][0]
        resp = NAGRANIA.get(key, {"data": []})
        return (400 if "error" in resp else 200), {}, json.dumps(resp).encode("utf-8")


class Agenci:
    """Atrapa agents.Manager: kolejka bez procesów."""
    agent_user = ""
    model = ""

    def __init__(self, free=True):
        self.free, self.runs, self.priv, self.n = free, {}, {}, 0

    def tool_path(self, tool):
        return "/usr/bin/claude"

    def claude_free(self):
        return self.free

    def _claude_args(self, path, model="", extra=()):
        return [path, "-p", "--output-format", "stream-json"] + list(extra)

    def _new(self, kind, tool, title, auto=False, project="", project_name="", task_id="", file=""):
        self.n += 1
        return {"id": "r%d" % self.n, "kind": kind, "tool": tool, "title": title, "project": project, "state": "queued"}

    def _enqueue(self, rec, priv):
        self.runs[rec["id"]], self.priv[rec["id"]] = rec, priv

    def get(self, rid):
        r = self.runs.get(rid)
        return dict(r) if r else None


class Baza(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test-meta-odczyt-")
        self.pub = os.path.join(self.tmp, "publikacja")
        self.meta = os.path.join(self.tmp, "meta")
        os.makedirs(self.pub, mode=0o700)
        self.old = os.environ.get("PANEL_META_PRACA_DIR")
        os.environ["PANEL_META_PRACA_DIR"] = os.path.join(self.tmp, "praca")
        with open(os.path.join(self.pub, "polaczenia.json"), "w") as f:
            json.dump({"shield-silent": {"metaAct": ACT}}, f)
        with open(os.path.join(self.pub, "facebook.json"), "w") as f:
            json.dump({"pages": [{"id": "111", "name": "Shield & Silent", "token": "INNY", "project": "shield-silent"}]}, f)
        self.http = Atrapa()

    def tearDown(self):
        if self.old is None:
            os.environ.pop("PANEL_META_PRACA_DIR", None)
        else:
            os.environ["PANEL_META_PRACA_DIR"] = self.old
        shutil.rmtree(self.tmp, ignore_errors=True)

    def token(self, mode=0o600):
        path = os.path.join(self.pub, "meta-reklamy.json")
        with open(path, "w") as f:
            json.dump({"token": TOKEN, "rodzaj": "system", "accounts": [{"id": ACT}]}, f)
        os.chmod(path, mode)
        return path

    def cykl(self, teraz, agenci=None):
        return mo.cykl(teraz, "shield-silent", manager=agenci, http=self.http, pub_dir=self.pub, meta_dir=self.meta)


class TylkoGet(Baza):
    def test_inna_metoda_rzuca_wyjatek(self):
        url = mo.FB + "/me/accounts?fields=id"
        for metoda in ("POST", "DELETE", "PUT", "PATCH", "get", "HEAD"):
            with self.assertRaises(mo.TylkoOdczyt, msg=metoda):
                mo.pobierz(metoda, url)
        with self.assertRaises(mo.TylkoOdczyt):
            mo.pobierz("GET", url, body=b"message=x")

    def test_adres_spoza_listy(self):
        for url in ("https://example.com/v26.0/me/accounts", "http://graph.facebook.com/v26.0/me/accounts",
                    mo.FB + "/111/messages?recipient=1", mo.FB + "/act_1/ads", mo.FB + "/111/feed",
                    mo.FB + "/111/subscribed_apps", mo.FB + "/111/conversations/extra", mo.FB + "/../x"):
            with self.assertRaises(mo.TylkoOdczyt, msg=url):
                mo.pobierz("GET", url)

    def test_plik_modulu_bez_zapisu(self):
        with open(mo.__file__, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("POST", text)
        self.assertNotIn("DELETE", text)
        for m in re.findall(r"method\s*=\s*([^\s,)]+)", text):
            self.assertEqual(m, '"GET"')
        self.assertNotRegex(text, r"(?m)^\s*(import publikacja|from publikacja import)")
        self.assertNotIn("urlopen(", text.replace("_OTWIERACZ.open(", ""))

    def test_zbierz_tylko_get(self):
        mo.zbierz("shield-silent", chwila(14, 5), http=self.http, token=TOKEN, pub_dir=self.pub)
        self.assertTrue(self.http.calls)
        self.assertEqual({m for m, _ in self.http.calls}, {"GET"})
        self.assertFalse(any("/messages" in urllib.parse.urlsplit(u).path for _, u in self.http.calls))


class Maskowanie(Baza):
    def test_token_nie_w_bledzie(self):
        def zla(method, url, headers=None, body=None, timeout=60):
            msg = "Invalid request %s access_token=%s" % (url, TOKEN)
            return 400, {}, json.dumps({"error": {"code": 100, "message": msg}}).encode()
        with self.assertRaises(mo.BladMeta) as e:
            mo.graph("111/insights", {"metric": "reach"}, TOKEN, zla)
        self.assertNotIn(TOKEN, str(e.exception))
        self.assertIn("access_token=***", str(e.exception))

    def test_brak_polaczenia_bez_tokenu(self):
        def pada(method, url, headers=None, body=None, timeout=60):
            raise mo.BladMeta("brak połączenia (%s)" % url)
        with self.assertRaises(mo.BladMeta) as e:
            mo.graph("me/accounts", {}, TOKEN, pada)
        self.assertNotIn(TOKEN, str(e.exception))

    def test_maskuj(self):
        self.assertEqual(mo.maskuj("x?access_token=abc&y=1"), "x?access_token=***&y=1")
        self.assertNotIn("SEKRET", mo.maskuj("a SEKRET b", "SEKRET"))


class Dane(Baza):
    def setUp(self):
        super().setUp()
        self.dane = mo.zbierz("shield-silent", chwila(14, 5), http=self.http, token=TOKEN, pub_dir=self.pub)
        self.text = json.dumps(self.dane, ensure_ascii=False)

    def test_bez_tokenow_telefonow_nazwisk(self):
        for bad in (TOKEN, PAGE_TOKEN, "601 602 60", "602 604", "600 700 800", "Kowalski", "Nowak", "Zielińska",
                    "example.com", "DW 12345", "Jan Właściciel", "INNY"):
            self.assertNotIn(bad, self.text, bad)

    def test_leady_imie_i_auto(self):
        self.assertEqual(len(self.dane["leady"]), 1)
        lead = self.dane["leady"][0]
        self.assertEqual((lead["imie"], lead["auto"], lead["kod"]), ("Marek", "Skoda Octavia 2018", "F1"))
        self.assertEqual(set(lead), {"id", "data", "kod", "kampania", "imie", "auto", "formularz"})

    def test_skrzynka(self):
        sk = self.dane["skrzynka"]
        self.assertEqual((sk["rozmowy_dzis"], sk["rozmowy_3_dni"], sk["rozmowy_7_dni"], sk["czeka_na_studio"]),
                         (1, 2, 2, 1))
        klient = next(r for r in sk["rozmowy"] if r["ostatnia_od"] == "klient")
        self.assertEqual(klient["imie"], "Jan")
        self.assertLessEqual(len(klient["tekst"]), mo.MAX_TEKST)
        self.assertIn("[tel]", klient["tekst"])
        self.assertIn("[mail]", klient["tekst"])
        studio = next(r for r in sk["rozmowy"] if r["ostatnia_od"] == "studio")
        self.assertNotIn("tekst", studio)
        self.assertTrue(any("Instagram" in b for b in self.dane["braki"]))

    def test_kampanie_i_budzety(self):
        k = {c["id"]: c for c in self.dane["kampanie"]}
        self.assertEqual((k["501"]["budzet_dzienny_zl"], k["502"]["budzet_dzienny_zl"]), (12.0, 15.0))
        self.assertFalse(k["503"]["wlaczona"])
        self.assertEqual(self.dane["zmiany"][0]["obiekt"], "Formularz - Cisza")

    def test_wiersze_csv(self):
        rows = mo.wiersze_csv(self.dane, mo.NAGLOWEK + "\n2026-12-14;wieczor;obserwujacy;FB i IG lacznie;;;;;;;;FB 8, IG 41\n")
        for r in rows:
            self.assertEqual(len(r.split(";")), 12, r)
            self.assertTrue(r.startswith("2026-12-15;poludnie;"), r)
        kanaly = [r.split(";")[2] for r in rows]
        self.assertEqual(kanaly.count("reklama_dzis"), 2)
        self.assertEqual(kanaly.count("reklama_wczoraj"), 1)
        self.assertEqual(kanaly.count("kampania_dzis"), 2)          # wyłączona bez wydatków pominięta
        self.assertEqual(kanaly.count("post_fb"), 2)
        self.assertEqual(kanaly.count("post_ig"), 1)                # post sprzed 14 dni pominięty
        self.assertEqual(kanaly.count("obserwujacy"), 1)
        s1 = next(r for r in rows if r.split(";")[2] == "reklama_dzis" and r.split(";")[3].startswith("S1"))
        self.assertEqual(s1.split(";")[4:11], ["12,34", "800", "610", "7", "2", "0", "6,17"])
        f1 = next(r for r in rows if r.split(";")[3].startswith("F1"))
        self.assertEqual(f1.split(";")[8:11], ["0", "1", "9,50"])
        obs = next(r for r in rows if ";obserwujacy;" in r)
        self.assertTrue(obs.endswith("FB 9 (+1), IG 42 (+1)"), obs)
        self.assertFalse(any("600 700 800" in r for r in rows))


class Harmonogram(Baza):
    def test_bez_tokenu_nic(self):
        for h in (8, 14, 20):
            self.assertEqual(self.cykl(chwila(h, 1), Agenci())["stan"], "brak tokenu")
        self.assertEqual(self.http.calls, [])
        self.assertFalse(os.path.exists(self.meta))
        self.assertFalse(os.path.exists(os.environ["PANEL_META_PRACA_DIR"]))

    def test_zle_prawa_pliku_tokenu(self):
        for mode in (0o644, 0o640, 0o604, 0o660):
            self.token(mode)
            with self.assertRaises(mo.ZlyPlikTokenu):
                mo.czytaj_token(self.pub)
            out = self.cykl(chwila(14, 1), Agenci())
            self.assertEqual(out["stan"], "odmowa")
            self.assertNotIn(TOKEN, json.dumps(out))
        self.assertEqual(self.http.calls, [])
        self.assertFalse(os.path.exists(os.path.join(self.meta, "shield-silent")))

    def test_dowiazanie_tokenu(self):
        real = self.token()
        os.rename(real, real + ".x")
        os.symlink(real + ".x", real)
        with self.assertRaises(mo.ZlyPlikTokenu):
            mo.czytaj_token(self.pub)

    def test_pory(self):
        self.assertEqual(mo.pora_dla(chwila(7, 59))[0], None)
        self.assertEqual(mo.pora_dla(chwila(8, 0))[0], "rano")
        self.assertEqual(mo.pora_dla(chwila(13, 59))[0], "rano")
        self.assertEqual(mo.pora_dla(chwila(14, 0))[0], "poludnie")
        self.assertEqual(mo.pora_dla(chwila(20, 0))[0], "wieczor")
        self.assertEqual(mo.pora_dla(chwila(23, 59))[0], "wieczor")

    def test_cykl_raz_na_pore_i_magazyn(self):
        self.token()
        ag = Agenci()
        self.assertEqual(self.cykl(chwila(7, 59), ag)["stan"], "przed 8:00")
        self.assertEqual(self.http.calls, [])
        out = self.cykl(chwila(14, 5), ag)
        self.assertEqual(out["stan"], "agent", out)
        priv = ag.priv[out["rid"]]
        praca = priv["cwd"]
        args = priv["args"]
        self.assertEqual(args[args.index("--allowedTools") + 1], "Read,Write,Edit")
        self.assertIn("Bash", args[args.index("--disallowedTools") + 1].split(","))
        self.assertIn("--strict-mcp-config", args)
        self.assertNotIn(TOKEN, json.dumps(priv))
        self.assertIn("2026-12-15-poludnie.md", priv["prompt"])
        self.assertNotIn("{{", priv["prompt"])
        wej = czytaj(os.path.join(praca, "wejscie.json"))
        for bad in (TOKEN, PAGE_TOKEN, "Kowalski", "602 604"):
            self.assertNotIn(bad, wej)
        csv_text = czytaj(os.path.join(self.meta, "shield-silent", "wskazniki.csv"))
        self.assertTrue(csv_text.startswith(mo.NAGLOWEK + "\n"))
        self.assertIn("2026-12-15;poludnie;reklama_dzis;S1", csv_text)
        n = len(self.http.calls)
        self.assertEqual(self.cykl(chwila(14, 30), ag)["stan"], "trwa")
        self.assertEqual(len(self.http.calls), n)
        # agent pisze pliki i kończy
        with open(os.path.join(praca, "2026-12-15-poludnie.md"), "w") as f:
            f.write("# Raport\nJan, Golf VII, zadzwoń 601 602 603, studio 793 189 230\n")
        with open(os.path.join(praca, "NAJNOWSZY.md"), "w") as f:
            f.write("# Raport\n")
        with open(os.path.join(praca, "leady.md"), "w") as f:
            f.write("| 2026-12-15 | S1 | Jan, Golf VII | numer 601602603 |\n")
        ag.runs[out["rid"]]["state"] = "done"
        self.assertEqual(self.cykl(chwila(14, 40), ag)["stan"], "zakończono")
        self.assertFalse(os.path.exists(praca))
        folder = os.path.join(self.meta, "shield-silent")
        rap = czytaj(os.path.join(folder, "raporty", "2026-12-15-poludnie.md"))
        self.assertNotIn("601 602 603", rap)
        self.assertIn("793 189 230", rap)
        self.assertNotIn("601602603", czytaj(os.path.join(folder, "leady.md")))
        st = json.loads(czytaj(os.path.join(folder, "stan.json")))
        self.assertEqual(st["zrodlo"], "serwer")
        for name in ("NAJNOWSZY.md", "leady.md", "wskazniki.csv", "stan.json", "raporty/2026-12-15-poludnie.md"):
            self.assertEqual(stat.S_IMODE(os.stat(os.path.join(folder, name)).st_mode), 0o600, name)
        self.assertEqual(stat.S_IMODE(os.stat(folder).st_mode), 0o700)
        self.assertEqual(self.cykl(chwila(15, 0), ag)["stan"], "zrobione")
        self.assertEqual(self.cykl(chwila(19, 59), ag)["stan"], "zrobione")
        out2 = self.cykl(chwila(20, 1), ag)
        self.assertEqual(out2["stan"], "agent")
        csv_text = czytaj(os.path.join(folder, "wskazniki.csv"))
        self.assertEqual(csv_text.count(mo.NAGLOWEK), 1)
        self.assertEqual(csv_text.count(";reklama_wczoraj;"), 1)       # wczoraj tylko raz na dzień
        for line in csv_text.splitlines():
            self.assertEqual(len(line.split(";")), 12, line)
        for root, _, files in os.walk(self.meta):
            for name in files:
                self.assertNotIn(TOKEN, czytaj(os.path.join(root, name)), name)

    def test_zawieszone_uruchomienie(self):
        self.token()
        ag = Agenci()
        out = self.cykl(chwila(8, 5), ag)
        self.assertEqual(self.cykl(chwila(10, 0), ag)["stan"], "trwa")
        self.assertEqual(self.cykl(chwila(11, 10), ag)["stan"], "zakończono")      # ponad 3 h w kolejce
        rap = czytaj(os.path.join(self.meta, "shield-silent", "NAJNOWSZY.md"))
        self.assertIn("agent nie zapisał raportu (stan: queued)", rap)
        self.assertIsNotNone(out["rid"])
        st = mo.stan("shield-silent", self.meta)
        self.assertEqual(st["odczyt"][:16], "2026-12-15T08:05")
        self.assertIsNotNone(mo._iso(st["odczyt"]))

    def test_bez_agenta_raport_z_liczb(self):
        self.token()
        out = self.cykl(chwila(8, 2), Agenci(free=False))
        self.assertEqual(out["stan"], "bez agenta")
        folder = os.path.join(self.meta, "shield-silent")
        rap = czytaj(os.path.join(folder, "NAJNOWSZY.md"))
        self.assertIn("bez analizy agenta", rap)
        self.assertIn("Claude niedostępny", rap)
        self.assertTrue(os.path.isfile(os.path.join(folder, "raporty", "2026-12-15-rano.md")))
        self.assertEqual(os.listdir(os.environ["PANEL_META_PRACA_DIR"]), [])

    def test_raport_z_maca_w_tej_porze(self):
        self.token()
        folder = os.path.join(self.meta, "shield-silent")
        os.makedirs(folder)
        with open(os.path.join(folder, "stan.json"), "w") as f:
            json.dump({"zrodlo": "mac", "wyslano": "2026-12-15T14:03:00"}, f)
        self.assertEqual(self.cykl(chwila(14, 10), Agenci())["stan"], "z maca")
        self.assertEqual(self.http.calls, [])

    def test_token_odrzucony(self):
        self.token()

        def wygasly(method, url, headers=None, body=None, timeout=60):
            return 400, {}, json.dumps({"error": {"code": 190, "message": "Error validating access token"}}).encode()
        out = mo.cykl(chwila(14, 5), "shield-silent", manager=Agenci(), http=wygasly, pub_dir=self.pub,
                      meta_dir=self.meta)
        self.assertEqual(out["stan"], "błąd")
        self.assertIn("token", out["blad"])
        self.assertFalse(os.path.exists(os.path.join(self.meta, "shield-silent")))

    def test_magazyn_meta_analiza(self):
        """Zapis przez meta_analiza.MetaAnaliza.zapisz_pliki (wariant A), gdy moduł jest dostępny."""
        try:
            import meta_analiza
        except ImportError:
            self.skipTest("brak meta_analiza.py")
        if not hasattr(getattr(meta_analiza, "MetaAnaliza", None), "zapisz_pliki"):
            self.skipTest("MetaAnaliza bez zapisz_pliki")
        self.token()
        mag = meta_analiza.MetaAnaliza(lambda **kw: ({"projectsSource": "registry"}, {"shield-silent": self.tmp}),
                                       data_dir=self.meta, inbox="")
        out = mo.cykl(chwila(8, 5), "shield-silent", manager=Agenci(free=False), http=self.http, pub_dir=self.pub,
                      meta_dir=self.meta, magazyn=mag)
        self.assertEqual(out["stan"], "bez agenta")
        st = mag.stan("shield-silent")
        self.assertEqual(st.get("zrodlo"), "serwer")
        self.assertIn("2026-12-15;rano;reklama_wczoraj;S1", czytaj(os.path.join(self.meta, "shield-silent", "wskazniki.csv")))


if __name__ == "__main__":
    unittest.main()


class StanIOdczytTeraz(Baza):
    """Stan odczytu dla panelu (bez tokenu) i wymuszony odczyt („Odczytaj teraz”)."""

    def test_stan_bez_tokenu(self):
        st = mo.stan_odczytu("shield-silent", pub_dir=self.pub, meta_dir=self.meta, teraz=chwila(15, 5))
        self.assertTrue(st["dotyczy"])
        self.assertEqual(st["token"], "brak")
        self.assertTrue(st["konto"] and st["strona"])
        self.assertTrue(st["nastepna"].startswith("2026-12-15T20:00"), st)
        self.assertFalse(mo.stan_odczytu("inny-projekt", pub_dir=self.pub, meta_dir=self.meta)["dotyczy"])

    def test_stan_zly_plik_i_bez_tokenu_w_odpowiedzi(self):
        self.token(0o644)
        st = mo.stan_odczytu("shield-silent", pub_dir=self.pub, meta_dir=self.meta)
        self.assertEqual(st["token"], "zły plik")
        self.assertIn("0600", st["token_blad"])
        self.token()
        st = mo.stan_odczytu("shield-silent", pub_dir=self.pub, meta_dir=self.meta)
        self.assertEqual(st["token"], "jest")
        self.assertNotIn(TOKEN, json.dumps(st))

    def test_po_odczycie_proba_wiersze_i_wymus(self):
        self.token()
        self.assertEqual(self.cykl(chwila(14, 5))["stan"], "bez agenta")
        self.assertEqual(self.cykl(chwila(14, 30))["stan"], "zrobione")
        st = mo.stan_odczytu("shield-silent", pub_dir=self.pub, meta_dir=self.meta)
        self.assertEqual(st["proba"][:16], "2026-12-15T14:05")
        self.assertGreater(st["wierszy"], 0)
        self.assertNotIn(TOKEN, json.dumps(st))
        out = mo.cykl(chwila(14, 30), "shield-silent", http=self.http, pub_dir=self.pub, meta_dir=self.meta,
                      wymus=True)
        self.assertEqual(out["stan"], "bez agenta", out)
        st = mo.stan_odczytu("shield-silent", pub_dir=self.pub, meta_dir=self.meta)
        self.assertEqual(st["proba"][:16], "2026-12-15T14:30")

    def test_wymus_przed_8_i_po_raporcie_z_maca(self):
        self.token()
        out = mo.cykl(chwila(7, 0), "shield-silent", http=self.http, pub_dir=self.pub, meta_dir=self.meta, wymus=True)
        self.assertEqual(out["stan"], "bez agenta", out)
        folder = os.path.join(self.meta, "shield-silent")
        with open(os.path.join(folder, "stan.json"), "w") as f:
            json.dump({"zrodlo": "mac", "wyslano": "2026-12-15T14:03:00"}, f)
        out = mo.cykl(chwila(14, 10), "shield-silent", http=self.http, pub_dir=self.pub, meta_dir=self.meta,
                      wymus=True)
        self.assertEqual(out["stan"], "bez agenta", out)

    def test_blad_odczytu_w_stanie(self):
        self.token()

        def wygasly(method, url, headers=None, body=None, timeout=60):
            return 400, {}, json.dumps({"error": {"code": 190, "message": "Error validating access token"}}).encode()
        mo.cykl(chwila(14, 5), "shield-silent", http=wygasly, pub_dir=self.pub, meta_dir=self.meta)
        st = mo.stan_odczytu("shield-silent", pub_dir=self.pub, meta_dir=self.meta)
        self.assertIn("token", st["blad"])
        self.assertEqual(st["wynik"], "błąd odczytu")

    def test_odczytaj_teraz_wylaczony(self):
        stare = dict(mo._BIEG)
        try:
            mo._BIEG.update(wlaczony=False)
            self.assertEqual(mo.odczytaj_teraz("shield-silent")[0], 409)
            mo._BIEG.update(wlaczony=True, projekty=("shield-silent",))
            self.assertEqual(mo.odczytaj_teraz("inny")[0], 404)
        finally:
            mo._BIEG.clear()
            mo._BIEG.update(stare)
