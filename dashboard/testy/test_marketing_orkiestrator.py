"""Silnik „Marketing”: orkiestrator (lista modeli, wybór według limitów, polecenie claude, analiza, raport).

Bez prawdziwego CLI: `uruchom` wstrzyknięty albo atrapa testy/atrapa_claude.py (PANEL_CLAUDE).
"""
import datetime
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.dirname(HERE)
if DASH not in sys.path:
    sys.path.insert(0, DASH)

from marketing import orkiestrator as ork  # noqa: E402

ATRAPA = os.path.join(HERE, "atrapa_claude.py")
TERAZ = datetime.datetime(2026, 12, 15, 22, 40)

KONTROLA = {
    "swiatlo": "czerwone",
    "nastepny_krok": "Włącz z powrotem kampanię Formularz - Cisza albo zdecyduj o innej kampanii kontaktowej.",
    "wyniki": [
        {"id": "kanal_wylaczony", "nazwa": "Kanał wyłączony", "swiatlo": "czerwone",
         "wniosek": "Formularz – Cisza wyłączona 10.12 21:30, od 5 dni 0 kontaktów.",
         "dowody": ["7 zgłoszeń w 7 dniach przed wyłączeniem", "Kontakt pod numerem 600 700 800"],
         "nastepny_krok": "Zdecyduj o ponownym włączeniu kampanii Formularz - Cisza.",
         "zrodlo": "wiedza/zasady-meta.md, reguła 19", "liczby": {"dni": 5}},
        {"id": "przerwa_tresci", "nazwa": "Przerwa w treściach", "swiatlo": "zolte",
         "wniosek": "Ostatni post 4 dni temu — próg 3 dni.", "dowody": [],
         "nastepny_krok": "Opublikuj post o powłoce.", "zrodlo": "wiedza/zasady-rynku.md"},
        {"id": "czas_odpowiedzi", "nazwa": "Czas odpowiedzi", "swiatlo": "zielone",
         "wniosek": "Mediana 9 min.", "dowody": [], "nastepny_krok": "", "zrodlo": ""},
    ],
}
KURS = {"okres": {"od": "2026-12-16", "do": "2027-01-15"}, "budzet": {"dzienny_limit": 50},
        "progi": {"koszt_zgloszenia": 25},
        "cele": [{"id": "c1", "nazwa": "Zgłoszenia", "kpi": "zgloszenia", "cel": 20, "jednostka": "szt.",
                  "kierunek": "min", "do_dnia": "2027-01-15"}]}
PODSUMOWANIE = {"leady": 12, "klienci": 2, "wydane": 412.5, "imie": "Jan", "telefon": "600700800",
                "kampanie": [{"nazwa": "Formularz - Cisza", "wydane": 112.0, "osoba": "Anna Nowak"}],
                "notatka": "zadzwonić do Pana Jana 600 700 800 jutro rano po dziewiątej, bo wtedy ma czas"}

LIM_OK = {"claude": "/opt/claude", "uzytkownik": "", "logowanie": False, "limit_do": None,
          "piec_godzin": 0.1, "siedem_dni": 0.2, "prog": 0.8}


def odpowiedz_cli(dane):
    """Wyjście `claude -p --output-format json` z odpowiedzią modelu w polu result."""
    return json.dumps({"type": "result", "subtype": "success", "is_error": False, "session_id": "s",
                       "result": "Oto analiza:\n```json\n%s\n```" % json.dumps(dane, ensure_ascii=False)},
                      ensure_ascii=False)


class Baza(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dane = os.path.join(self.tmp.name, "dane")
        self.env = mock.patch.dict(os.environ, {"PANEL_MARKETING_DIR": self.dane})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()


class TestModele(Baza):
    def test_domyslna_konfiguracja(self):
        konf = ork.modele()
        self.assertEqual(konf["glowny"], "claude-fable-5-2")
        self.assertEqual(konf["effort"], "high")
        self.assertEqual(konf["zapasowe"], ["claude-opus-5-5", "claude-sonnet-5-5"])
        self.assertEqual(konf["zrodlo"], "domyślna")
        ids = {m["id"]: m for m in konf["modele"]}
        self.assertEqual(ids["claude-opus-5-5"]["nazwa"], "Opus 5.5")
        self.assertIn("high", ids["claude-opus-5-5"]["effort"])
        self.assertFalse(ids["astra"]["dostepny"])
        self.assertEqual(ids["astra"]["dostawca"], "nieznany")

    def test_astra_niewybieralna(self):
        konf = ork.modele()
        konf["zapasowe"] = ["astra", "claude-sonnet-5-5"]
        konf["modele"] = [m for m in konf["modele"] if m["id"] != "claude-fable-5-2"] + [
            {"id": "claude-fable-5-2", "nazwa": "Fable 5.2", "dostawca": "claude", "dostepny": False, "effort": []}]
        w = ork.wybierz_model(konf, LIM_OK)
        self.assertEqual(w["model"], "claude-sonnet-5-5")
        self.assertIn("Astra", w["dlaczego"])
        # Astra jako główny: zapis odrzucony
        kod, blad = ork.zapisz_modele({"glowny": "astra"})
        self.assertEqual(kod, 400)
        self.assertIn("niedostępny", blad)
        # Astra z dostepny true, ale dostawca nieznany: nadal nie wybierana (uruchamia tylko claude)
        konf2 = ork.modele()
        konf2["zapasowe"] = ["astra"]
        konf2["modele"] = [dict(m, dostepny=True) if m["id"] == "astra" else m for m in konf2["modele"]]
        w2 = ork.wybierz_model(konf2, dict(LIM_OK, piec_godzin=0.95))
        self.assertEqual(w2["model"], "claude-fable-5-2")
        self.assertIsNone(w2["zapas"])

    def test_glowny_bez_limitu(self):
        w = ork.wybierz_model(ork.modele(), LIM_OK)
        self.assertEqual((w["model"], w["effort"], w["zapas"]), ("claude-fable-5-2", "high", "claude-opus-5-5"))
        self.assertIn("główny", w["dlaczego"])

    def test_zapasowy_przy_limicie(self):
        konf = ork.modele()
        w = ork.wybierz_model(konf, dict(LIM_OK, piec_godzin=0.85))
        self.assertEqual(w["model"], "claude-opus-5-5")
        self.assertEqual(w["zapas"], "claude-sonnet-5-5")
        self.assertEqual(w["effort"], "high")
        self.assertIn("85%", w["dlaczego"])
        w = ork.wybierz_model(konf, dict(LIM_OK, limit_do="2026-12-15T23:30:00"))
        self.assertEqual(w["model"], "claude-opus-5-5")
        self.assertIn("23:30", w["dlaczego"])
        w = ork.wybierz_model(konf, dict(LIM_OK, siedem_dni=0.9))
        self.assertEqual(w["model"], "claude-opus-5-5")

    def test_bez_cli_i_logowanie(self):
        self.assertIsNone(ork.wybierz_model(ork.modele(), dict(LIM_OK, claude=""))["model"])
        w = ork.wybierz_model(ork.modele(), dict(LIM_OK, logowanie=True))
        self.assertIsNone(w["model"])
        self.assertIn("logowania", w["dlaczego"])

    def test_walidacja_zapisu(self):
        zle = [
            ({"glowny": "nie-ma"}, "nie jest na liście"),
            ({"effort": "turbo"}, "Effort"),
            ({"modele": [{"id": "Zły Model!"}]}, "Identyfikator"),
            ({"modele": [{"id": "x1", "effort": ["ultra"]}]}, "effort"),
            ({"zapasowe": ["claude-fable-5-2"]}, "główny"),
            ({"zapasowe": ["nieznany-model"]}, "nie jest na liście"),
            ("tekst", "obiektem"),
        ]
        for dane, fragment in zle:
            kod, blad = ork.zapisz_modele(dane)
            self.assertEqual(kod, 400, dane)
            self.assertIn(fragment, blad, dane)
        self.assertFalse(os.path.exists(ork.plik_nadpisania()))
        kod, blad = ork.zapisz_modele({"glowny": "claude-opus-5-5", "effort": "xhigh",
                                       "zapasowe": ["claude-sonnet-5-5"],
                                       "modele": [{"id": "astra", "nazwa": "Astra", "dostawca": "inny",
                                                   "dostepny": False, "uwagi": "czeka na potwierdzenie"}]})
        self.assertEqual((kod, blad), (200, None))
        sciezka = ork.plik_nadpisania()
        self.assertEqual(stat.S_IMODE(os.stat(sciezka).st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.dirname(sciezka)).st_mode) & 0o077, 0)
        self.assertEqual([n for n in os.listdir(os.path.dirname(sciezka)) if n.startswith(".tmp")], [])
        konf = ork.modele()
        self.assertEqual((konf["glowny"], konf["effort"], konf["zrodlo"]), ("claude-opus-5-5", "xhigh", "nadpisanie"))
        self.assertIn("claude-fable-5-2", [m["id"] for m in konf["modele"]])       # domyślne zostają
        self.assertEqual([m for m in konf["modele"] if m["id"] == "astra"][0]["dostawca"], "inny")

    def test_zle_nadpisanie_pomijane(self):
        os.makedirs(self.dane)
        with open(ork.plik_nadpisania(), "w", encoding="utf-8") as f:
            json.dump({"glowny": "astra"}, f)
        konf = ork.modele()
        self.assertEqual(konf["glowny"], "claude-fable-5-2")
        self.assertIn("uwaga", konf)


class TestLimity(Baza):
    def test_stan_z_pliku_panelu(self):
        runs = os.path.join(self.tmp.name, "runs")
        os.makedirs(runs)
        teraz = time.time()
        with open(os.path.join(runs, "stan.json"), "w", encoding="utf-8") as f:
            json.dump({"limitUntil": "2999-01-01T10:00:00", "needsLogin": False,
                       "limits": {"claude": {"five": 0.9, "at": teraz - 60, "resetsAt": teraz + 3600,
                                             "seven": 0.5, "sevenAt": teraz - 60, "sevenReset": teraz - 10}}}, f)
        lim = ork.limity(env={"PANEL_RUNS_DIR": runs, "PANEL_CLAUDE": ATRAPA, "PANEL_AUTOMAT_DO_PROC": "70"})
        self.assertEqual(lim["claude"], ATRAPA)
        self.assertEqual(lim["limit_do"], "2999-01-01T10:00:00")
        self.assertEqual(lim["piec_godzin"], 0.9)
        self.assertEqual(lim["siedem_dni"], 0.0)          # okno odnowione
        self.assertAlmostEqual(lim["prog"], 0.7)

    def test_bez_pliku_i_z_obiektem_panelu(self):
        lim = ork.limity(env={"PANEL_RUNS_DIR": os.path.join(self.tmp.name, "brak"), "PANEL_CLAUDE": "/brak/claude",
                              "PATH": ""})
        self.assertEqual((lim["claude"], lim["limit_do"], lim["piec_godzin"]), ("", None, None))

        class Panel:
            auto_reserve = 0.8
            agent_user = "agent"
            _state = {"needsLogin": True}

            def usage_state(self):
                return {"five": 0.3, "seven": None}

            def limit_until(self):
                return None

            def tool_path(self, tool):
                return "/usr/bin/claude"

        lim = ork.limity(Panel())
        self.assertEqual((lim["claude"], lim["uzytkownik"], lim["logowanie"], lim["piec_godzin"]),
                         ("/usr/bin/claude", "agent", True, 0.3))


class TestPolecenie(Baza):
    def test_flagi_i_brak_narzedzi_zapisu(self):
        w = ork.wybierz_model(ork.modele(), LIM_OK)
        args = ork.polecenie(w, "PROMPT")
        self.assertEqual(args[:3], ["/opt/claude", "-p", "PROMPT"])
        para = lambda flaga: args[args.index(flaga) + 1]  # noqa: E731
        self.assertEqual(para("--model"), "claude-fable-5-2")
        self.assertEqual(para("--effort"), "high")
        self.assertEqual(para("--fallback-model"), "claude-opus-5-5")
        self.assertEqual(para("--output-format"), "json")
        self.assertEqual(para("--tools"), "")
        for narzedzie in ("Bash", "Edit", "Write", "NotebookEdit", "WebFetch"):
            self.assertIn(narzedzie, para("--disallowedTools").split(","))
        self.assertIn("--strict-mcp-config", args)
        self.assertIn("--no-session-persistence", args)
        self.assertNotIn("acceptEdits", args)
        self.assertNotIn("bypassPermissions", args)
        self.assertNotIn("--allowedTools", args)
        self.assertNotIn("--dangerously-skip-permissions", args)
        bez = ork.polecenie(w)                       # analizuj: prompt na stdin
        self.assertEqual(bez[1:3], ["-p", "--output-format"])
        jako = ork.polecenie(dict(w, uzytkownik="agent"))
        if os.name != "nt":
            self.assertEqual(jako[:5], ["sudo", "-n", "-u", "agent", "--"])
        bez_zapasu = ork.polecenie(dict(w, zapas=None))
        self.assertNotIn("--fallback-model", bez_zapasu)

    def test_prompt_bez_pol_prywatnych(self):
        p = ork.prompt("Shield & Silent", KONTROLA, KURS, PODSUMOWANIE)
        for prywatne in ("Jan", "Anna Nowak", "600 700 800", "600700800", "–", "—"):
            self.assertNotIn(prywatne, p)
        for oczekiwane in ("kierownikiem marketingu", "Nie piszesz do klientów", "budżetów", "nastepny_krok",
                           "Formularz - Cisza", "koszt_zgloszenia", "412.5", "propozycje", "kanal_wylaczony"):
            self.assertIn(oczekiwane, p)
        self.assertNotIn('"imie"', p)
        self.assertNotIn('"telefon"', p)

    def test_prompt_lista_wiedzy(self):
        katalog = os.path.join(self.tmp.name, "wiedza")
        os.makedirs(katalog)
        for n in ("zasady-meta.md", "zasady-rynku.md", "notatka.txt"):
            with open(os.path.join(katalog, n), "w", encoding="utf-8") as f:
                f.write("TREŚĆ PLIKU WIEDZY")
        with mock.patch.object(ork, "WIEDZA", katalog):
            p = ork.prompt({"nazwa": "S&S"}, {}, {}, {})
        self.assertIn("zasady-meta.md, zasady-rynku.md", p)
        self.assertNotIn("notatka.txt", p)
        self.assertNotIn("TREŚĆ PLIKU WIEDZY", p)


class TestOdpowiedz(unittest.TestCase):
    def test_parsowanie_json(self):
        cel = {"nastepny_krok": "Krok", "analiza": ["a"], "propozycje": []}
        self.assertEqual(ork.odczytaj(json.dumps(cel))[0], cel)
        self.assertEqual(ork.odczytaj(odpowiedz_cli(cel))[0], cel)
        self.assertEqual(ork.odczytaj(json.dumps({"type": "result", "result": json.dumps(cel)}))[0], cel)
        lista = [{"type": "system"}, {"type": "result", "result": "tekst {\"x\":1} i " + json.dumps(cel)}]
        self.assertEqual(ork.odczytaj(json.dumps(lista))[0], cel)
        dane, blad = ork.odczytaj(json.dumps({"type": "result", "is_error": True,
                                              "result": "Claude AI usage limit reached|1999999999"}))
        self.assertIsNone(dane)
        self.assertIn("limit", blad)
        self.assertIsNone(ork.odczytaj("Segmentation fault")[0])
        self.assertIsNone(ork.odczytaj("")[0])
        self.assertIsNone(ork.odczytaj(json.dumps({"type": "result", "result": "Bez JSON."}))[0])

    def test_filtr_propozycji(self):
        wej = [
            {"tytul": "Wyślij klientowi #4 ofertę z terminem", "kto": "agent", "dlaczego": "Czeka 2 dni."},
            {"tytul": "Zwiększ budżet kampanii Formularz - Cisza do 40 zł", "kto": "agent", "dlaczego": "Tani kontakt."},
            {"tytul": "Załóż konto Google Ads", "kto": "agent"},
            {"tytul": "Przygotuj szkic odpowiedzi do leada #4", "kto": "agent", "dlaczego": "Do akceptacji."},
            {"tytul": "Porównaj koszt zgłoszenia — formularz i wiadomości", "kto": "agent"},
            {"tytul": "Wyłącz kampanię Zasięg", "kto": "ty", "dlaczego": "Bez kontaktów."},
            {"tytul": "Szósta", "kto": "ty"},
        ]
        out = ork.filtruj_propozycje(wej)
        self.assertEqual(len(out), 5)
        self.assertEqual(out[0]["kto"], "ty")
        self.assertTrue(out[0]["tytul"].startswith("Zdecyduj: wyślij"))
        self.assertIn("kontakt z klientem", out[0]["dlaczego"])
        self.assertEqual((out[1]["kto"], out[1]["tytul"][:20]), ("ty", "Zdecyduj: zwiększ bu"))
        self.assertIn("reklam lub budżetu", out[1]["dlaczego"])
        self.assertEqual(out[2]["kto"], "ty")
        self.assertIn("konta", out[2]["dlaczego"])
        self.assertEqual((out[3]["kto"], out[3]["tytul"]), ("agent", "Przygotuj szkic odpowiedzi do leada #4"))
        self.assertEqual(out[4]["kto"], "agent")
        self.assertNotIn("—", out[4]["tytul"])
        self.assertEqual(ork.filtruj_propozycje([{"tytul": "Wyłącz kampanię Zasięg", "kto": "ty"}])[0]["tytul"],
                         "Wyłącz kampanię Zasięg")              # właściciel decyduje sam: bez zmian
        self.assertEqual(ork.filtruj_propozycje([{"tytul": "X", "kto": "ktoś"}])[0]["kto"], "ty")
        self.assertEqual(ork.filtruj_propozycje("nie lista"), [])


class TestAnalizuj(Baza):
    def setUp(self):
        super().setUp()
        self.folder = os.path.join(self.tmp.name, "projekt")
        os.makedirs(self.folder)
        self.wywolania = []

    def uruchom(self, stdout, kod=0):
        def f(args, wejscie, timeout):
            self.wywolania.append((args, wejscie, timeout))
            return kod, stdout, ""
        return f

    def test_analiza_modelem_i_raport(self):
        odp = {"nastepny_krok": "Zdecyduj o włączeniu Formularz – Cisza.",
               "analiza": ["Od 5 dni 0 kontaktów — przyczyną jest wyłączenie."],
               "propozycje": [{"tytul": "Włącz kampanię Formularz - Cisza", "kto": "agent", "dlaczego": "Kontakty."},
                              {"tytul": "Przygotuj zestawienie kosztów", "kto": "agent", "dlaczego": "Porównanie."}]}
        w = ork.analizuj("shield-silent", "Shield & Silent", KONTROLA, KURS, PODSUMOWANIE, folder=self.folder,
                         uruchom=self.uruchom(odpowiedz_cli(odp)), teraz=TERAZ, limity_stan=LIM_OK)
        self.assertEqual(w["model"], "claude-fable-5-2")
        self.assertEqual(w["nastepny_krok"], "Zdecyduj o włączeniu Formularz - Cisza.")
        self.assertEqual(w["propozycje"][0]["kto"], "ty")
        self.assertTrue(w["propozycje"][0]["tytul"].startswith("Zdecyduj:"))
        self.assertEqual(w["propozycje"][1]["kto"], "agent")
        args, wejscie, timeout = self.wywolania[0]
        self.assertEqual(timeout, 600)
        self.assertIn("kierownikiem marketingu", wejscie)
        self.assertNotIn(wejscie, args)
        sciezka = os.path.join(self.folder, "marketing", "raporty", "orkiestrator-2026-12-15.md")
        self.assertEqual(w["raport"], os.path.realpath(sciezka))
        with open(sciezka, encoding="utf-8") as f:
            tekst = f.read()
        self.assertNotIn("–", tekst)
        self.assertNotIn("—", tekst)
        for fragment in ("# Orkiestrator marketingu: Shield & Silent, 15.12.2026 22:40", "## Następny krok",
                         "## Analiza", "## Propozycje", "Fable 5.2"):
            self.assertIn(fragment, tekst)
        self.assertNotIn("–", json.dumps(w, ensure_ascii=False))

    def test_wynik_zastepczy(self):
        przypadki = [
            (dict(LIM_OK, claude=""), None, "Brak polecenia claude"),
            (dict(LIM_OK, logowanie=True), None, "logowania"),
            (LIM_OK, self.uruchom("Segmentation fault", 2), "Błąd modelu"),
            (LIM_OK, self.uruchom(json.dumps({"type": "result", "is_error": True,
                                              "result": "Claude AI usage limit reached|1999999999"}), 1), "Limit"),
            (LIM_OK, self.uruchom(json.dumps({"type": "result", "is_error": True,
                                              "result": "API Error: 401 OAuth token has expired"}), 1), "logowania"),
        ]
        for lim, uruchom, fragment in przypadki:
            w = ork.analizuj("p", "P", KONTROLA, KURS, PODSUMOWANIE, uruchom=uruchom or self.uruchom(""),
                             limity_stan=lim, teraz=TERAZ)
            self.assertEqual(w["model"], "reguły", fragment)
            self.assertIn(fragment, w["dlaczego"])
            self.assertEqual(w["nastepny_krok"], KONTROLA["nastepny_krok"])
            self.assertEqual(w["analiza"][0], "Formularz - Cisza wyłączona 10.12 21:30, od 5 dni 0 kontaktów.")
            self.assertEqual([p["kto"] for p in w["propozycje"]], ["ty", "ty"])
            self.assertIsNone(w["raport"])

        def czas(args, wejscie, timeout):
            raise subprocess.TimeoutExpired(args, timeout)

        w = ork.analizuj("p", "P", KONTROLA, KURS, PODSUMOWANIE, uruchom=czas, limity_stan=LIM_OK, timeout=5)
        self.assertIn("Przekroczony czas", w["dlaczego"])

        def wybuch(args, wejscie, timeout):
            raise RuntimeError("x")

        w = ork.analizuj("p", "P", None, None, None, uruchom=wybuch, limity_stan=LIM_OK, folder=self.folder)
        self.assertEqual(w["model"], "reguły")
        self.assertTrue(os.path.isfile(w["raport"]))
        w = ork.analizuj("p", "P", KONTROLA, KURS, PODSUMOWANIE, konf={"zly": 1}, limity_stan="zle")
        self.assertEqual(w["model"], "reguły")

    def test_wywolanie_z_api_bierze_dane_projektu(self):
        """api.py wywołuje analizuj(pid, folder=…, nazwa=…): dane kontroli, kursu i rejestru bierze orkiestrator."""
        with mock.patch.object(ork, "dane_projektu", return_value=(KONTROLA, KURS, PODSUMOWANIE)) as dp:
            w = ork.analizuj("shield-silent", folder=self.folder, nazwa="Shield & Silent", teraz=TERAZ,
                             uruchom=self.uruchom("smieci", 2), limity_stan=LIM_OK)
        dp.assert_called_once_with("shield-silent", self.folder, TERAZ)
        self.assertEqual(w["nastepny_krok"], KONTROLA["nastepny_krok"])
        self.assertIn("Shield & Silent", self.wywolania[0][1])
        # bez plików projektu (i bez modułów, które jeszcze nie istnieją): trzy części, bez wyjątku
        self.assertEqual(len(ork.dane_projektu("brak", os.path.join(self.tmp.name, "brak"), TERAZ)), 3)

    def test_atrapa_cli(self):
        """Prawdziwy podproces z atrapą: odpowiedź bez JSON → wynik z reguł; argumenty bez narzędzi zapisu."""
        dziennik = os.path.join(self.tmp.name, "dziennik.jsonl")
        with mock.patch.dict(os.environ, {"ATRAPA_DZIENNIK": dziennik, "ATRAPA_TRYB": "ok"}):
            w = ork.analizuj("p", "P", KONTROLA, KURS, PODSUMOWANIE, limity_stan=dict(LIM_OK, claude=ATRAPA),
                             timeout=30, folder=self.folder, teraz=TERAZ)
        self.assertEqual(w["model"], "reguły")
        self.assertIn("nastepny_krok", w["dlaczego"])
        with open(dziennik, encoding="utf-8") as f:
            wpis = json.loads(f.readline())
        self.assertIn("kierownikiem marketingu", wpis["prompt"])
        self.assertEqual(wpis["argv"][wpis["argv"].index("--tools") + 1], "")
        self.assertEqual(wpis["env"], [])                # bez kluczy API i zmiennych sesji nadrzędnej


# atrapa sudo: dziecko (jak sudo -u agent -- claude) zapisuje swój pid i śpi; rodzic czeka na nie
WRAPPER = """import subprocess, sys
kod = ("import os, signal, sys, time\\n"
       "if sys.argv[2] == 'twarde': signal.signal(signal.SIGTERM, signal.SIG_IGN)\\n"
       "open(sys.argv[1], 'w').write(str(os.getpid()))\\n"
       "time.sleep(60)\\n")
p = subprocess.Popen([sys.executable, "-c", kod, sys.argv[1], sys.argv[2]])
p.wait()
"""


@unittest.skipIf(os.name == "nt", "grupy procesów POSIX")
class TestPrzekroczonyCzas(Baza):
    """Przy timeoucie analizy nie zostaje osierocony proces (dziecko atrapy sudo)."""

    def uruchom_atrape(self, tryb):
        skrypt = os.path.join(self.tmp.name, "wrapper.py")
        with open(skrypt, "w", encoding="utf-8") as f:
            f.write(WRAPPER)
        plik = os.path.join(self.tmp.name, "dziecko-%s.pid" % tryb)
        start = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            ork._uruchom([sys.executable, skrypt, plik, tryb], "prompt", 1.5)
        czas = time.monotonic() - start
        with open(plik, encoding="utf-8") as f:
            pid = int(f.read())
        return pid, czas

    def zyje(self, pid, sekundy=3):
        koniec = time.monotonic() + sekundy
        while time.monotonic() < koniec:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return False
            time.sleep(0.05)
        try:
            os.kill(pid, 9)        # sprzątanie po nieudanym teście
        except OSError:
            pass
        return True

    def test_sigterm_zabija_dziecko(self):
        pid, czas = self.uruchom_atrape("zwykle")
        self.assertFalse(self.zyje(pid), "dziecko atrapy sudo zostało po timeoucie")
        self.assertLess(czas, 5)

    def test_sigkill_po_zwloce(self):
        with mock.patch.object(ork, "ZABIJ_PO", 0.5):
            pid, czas = self.uruchom_atrape("twarde")
        self.assertFalse(self.zyje(pid), "dziecko ignorujące SIGTERM zostało po timeoucie")
        self.assertGreaterEqual(czas, 1.9)

    def test_analizuj_przy_timeoucie_daje_reguly(self):
        def wolne(args, wejscie, timeout):
            raise subprocess.TimeoutExpired(args, timeout)
        w = ork.analizuj("p", "P", KONTROLA, KURS, PODSUMOWANIE, limity_stan=LIM_OK, uruchom=wolne, teraz=TERAZ)
        self.assertEqual(w["model"], "reguły")
        self.assertIn("Przekroczony czas", w["dlaczego"])

    def test_nowa_sesja(self):
        with mock.patch.object(ork.subprocess, "Popen", wraps=subprocess.Popen) as pop:
            kod, out, _ = ork._uruchom([sys.executable, "-c", "import sys; print(sys.stdin.read())"], "ala", 10)
        self.assertEqual((kod, out.strip()), (0, "ala"))
        self.assertTrue(pop.call_args.kwargs["start_new_session"])


if __name__ == "__main__":
    unittest.main()
