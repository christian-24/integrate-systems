"""Wersje panelu (wersje.py): numer z commitów wdrożeń, lista zmian bez danych i scaleń, grupy, uzupełnienie historii,
zachowanie bez gita. Repozytorium testowe w katalogu tymczasowym, układ jak na produkcji: main z commitami
„Panel: zmiany z serwera” i scaleniami „Wdrożenie z gałęzi rozwoj (<sha>)”."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wersje  # noqa: E402

ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t",
           GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


class Repo:
    def __init__(self, path):
        self.path = path
        os.makedirs(path, exist_ok=True)
        self.git("init", "-q", "-b", "main")
        self.commit("start", {"dashboard/server.py": "0"})

    def git(self, *args, date=None):
        env = dict(ENV)
        if date:
            env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
        return subprocess.run(["git", "-C", self.path, *args], check=True, capture_output=True, text=True,
                              env=env).stdout.strip()

    def commit(self, subject, files, date=None):
        for name, body in files.items():
            full = os.path.join(self.path, name)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "a", encoding="utf-8") as f:
                f.write(body + "\n")
            self.git("add", name)
        self.git("commit", "-q", "-m", subject, date=date)
        return self.git("rev-parse", "HEAD")

    def deploy(self, commits, date="2026-11-30T19:05:00+01:00"):
        """Gałąź rozwoj od main z podanymi commitami, scalona do main jak wdroz-panel."""
        self.git("checkout", "-q", "-B", "rozwoj", "main")
        for subject, files in commits:
            self.commit(subject, files)
        sha = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "--no-edit", "-m", "Wdrożenie z gałęzi rozwoj (%s)" % sha[:7], sha, date=date)
        return self.git("rev-parse", "HEAD")


class Baza(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Repo(os.path.join(self.tmp.name, "repo"))
        os.makedirs(os.path.join(self.tmp.name, "uruchomienia"))
        self.file = os.path.join(self.tmp.name, "uruchomienia", "wersje.json")


class Numer(Baza):
    def test_numer_z_commitow_wdrozen(self):
        self.repo.deploy([("Panel: pierwsza", {"dashboard/panel.html": "a"})], date="2026-11-29T10:00:00+01:00")
        self.repo.commit("Panel: zmiany z serwera 2026-11-29 11:00", {"szkice/x/ZADANIA.md": "z"})
        self.repo.deploy([("Oś czasu: druga", {"dashboard/panel.html": "b"})], date="2026-11-30T19:05:00+01:00")
        L = wersje.build(self.repo.path, self.file)
        self.assertEqual([x["n"] for x in L], [2, 1])
        self.assertTrue(L[0]["label"].startswith("v2 · "), L[0]["label"])
        self.assertRegex(L[0]["label"], r"^v2 · \d\d\.\d\d \d\d:\d\d$")
        v = wersje.Versions(self.repo.path, self.file)
        self.assertEqual(v.current()["label"], "")          # przed policzeniem
        v.load()
        self.assertEqual((v.current()["n"], v.current()["count"]), (2, 1))

    def test_etykieta(self):
        self.assertEqual(wersje.label(0, ""), "nieznana")
        self.assertEqual(wersje.label(148, "2026-11-30T19:05:00"), "v148 · 30.11 19:05")

    def test_wdrozenie_z_galezi_bocznej_nie_liczy_sie(self):
        # commit wdrożenia, który trafił do main przez scalenie innej gałęzi (nie pierwszy rodzic), nie dostaje numeru
        self.repo.deploy([("Panel: a", {"dashboard/panel.html": "a"})])
        self.repo.git("checkout", "-q", "-b", "boczna", "HEAD~1")
        self.repo.commit("Wdrożenie z gałęzi rozwoj (abcdef0)", {"dashboard/agents.py": "x"})
        self.repo.git("checkout", "-q", "main")
        self.repo.git("merge", "-q", "--no-ff", "--no-edit", "boczna")
        self.assertEqual([x["n"] for x in wersje.deploys(self.repo.path)], [1])


class Pomijanie(Baza):
    def test_bez_danych_i_scalen(self):
        self.repo.git("checkout", "-q", "-B", "rozwoj", "main")
        self.repo.commit("Oś czasu: grafika posta po id publikacji (zgłoszenie właściciela 30.11)", {"dashboard/panel.html": "a"})
        self.repo.commit("Panel: zmiany z serwera 2026-11-30 16:41", {"szkice/p/KARTA.md": "k", "dashboard/x.py": "1"})
        self.repo.commit("Shield & Silent: research kont", {"szkice/p/marketing/r.md": "r"})
        self.repo.commit("WIP przed scaleniem z rozwoj", {"dashboard/server.py": "w"})
        self.repo.git("checkout", "-q", "-b", "boczna")
        self.repo.commit("Agenci: kolejka", {"dashboard/agents.py": "q"})
        self.repo.git("checkout", "-q", "rozwoj")
        self.repo.git("merge", "-q", "--no-ff", "--no-edit", "-m", "Scalenie boczna: kolejka", "boczna")
        sha = self.repo.git("rev-parse", "HEAD")
        self.repo.git("checkout", "-q", "main")
        self.repo.commit("Panel: zmiany z serwera 2026-11-30 17:00", {"szkice/p/ZADANIA.md": "z"})
        self.repo.git("merge", "-q", "--no-ff", "--no-edit", "-m", "Wdrożenie z gałęzi rozwoj (%s)" % sha[:7], sha)
        L = wersje.build(self.repo.path, self.file)
        texts = [t for g in L[0]["groups"] for t in g["items"]]
        self.assertEqual(texts, ["Grafika posta po id publikacji", "Kolejka"])
        self.assertEqual(L[0]["count"], 2)

    def test_wpis(self):
        self.assertIsNone(wersje.entry("Scalenie rozwoj do okno-publikacji", ["dashboard/panel.html"]))
        self.assertIsNone(wersje.entry("Merge branch 'x'", ["dashboard/panel.html"]))
        self.assertIsNone(wersje.entry("Notatka PM", ["raporty/2026-11-30.md"]))
        e = wersje.entry("Marketing bez odbioru: posty dnia czytają odbiór wprost (`pid|day|id`) [dec. 12]", ["dashboard/panel.html"])
        self.assertEqual(e, {"area": "Marketing bez odbioru", "text": "Posty dnia czytają odbiór wprost"})


class Grupy(Baza):
    def test_obszar_z_tematu_i_z_plikow(self):
        cases = [("Oś czasu: wybór wariantu", ["dashboard/panel.html"], "Oś czasu"),
                 ("Posty na tydzień: horyzont 7 dni", ["standard/projekt.py"], "Posty na tydzień"),
                 ("Poprawka układu", ["dashboard/panel.html", "dashboard/server.py"], "Wygląd panelu"),
                 ("Kolejka uruchomień", ["dashboard/agents.py"], "Agenci"),
                 ("Nowy punkt API", ["dashboard/server.py"], "Serwer panelu"),
                 ("Wiersz zadania z czasem", ["standard/STANDARD.md"], "Standard"),
                 ("Opis instalacji", ["INSTALACJA.md"], "Inne"),
                 ("Przebudowa (makieta: nagłówek)", ["dashboard/panel.html"], "Wygląd panelu")]
        for subject, files, area in cases:
            self.assertEqual(wersje.entry(subject, files)["area"], area, subject)

    def test_kolejnosc_grup(self):
        G = wersje.groups([{"area": "Inne", "text": "a"}, {"area": "Oś czasu", "text": "b"},
                           {"area": "Agenci", "text": "c"}, {"area": "Oś czasu", "text": "d"}])
        self.assertEqual(G, [{"area": "Oś czasu", "items": ["b", "d"]}, {"area": "Agenci", "items": ["c"]},
                             {"area": "Inne", "items": ["a"]}])


class Historia(Baza):
    def test_uzupelnienie_wstecz_i_plik(self):
        for i in range(5):
            self.repo.deploy([("Panel: zmiana %d" % i, {"dashboard/panel.html": str(i)})])
        L = wersje.build(self.repo.path, self.file, keep=3)
        self.assertEqual([x["n"] for x in L], [5, 4, 3])
        with open(self.file, encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(len(saved["items"]), 3)
        # drugi start: listy z pliku, git log zmian nie jest wołany
        with mock.patch.object(wersje, "changes", side_effect=AssertionError("liczy od nowa")):
            again = wersje.build(self.repo.path, self.file, keep=3)
        self.assertEqual(again, L)
        # nowe wdrożenie: liczy tylko brakujące, najstarsze wypada z pliku
        self.repo.deploy([("Agenci: nowa", {"dashboard/agents.py": "n"})])
        calls = []
        real = wersje.changes
        with mock.patch.object(wersje, "changes", side_effect=lambda r, d: calls.append(d["n"]) or real(r, d)):
            L = wersje.build(self.repo.path, self.file, keep=3)
        self.assertEqual(calls, [6])
        self.assertEqual([x["n"] for x in L], [6, 5, 4])
        self.assertEqual(L[0]["groups"], [{"area": "Agenci", "items": ["Nowa"]}])
        with open(self.file, encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)["items"]), 3)

    def test_uszkodzony_plik(self):
        self.repo.deploy([("Panel: a", {"dashboard/panel.html": "a"})])
        with open(self.file, "w", encoding="utf-8") as f:
            f.write("{zepsuty")
        self.assertEqual(wersje.build(self.repo.path, self.file)[0]["count"], 1)


class BezGita(unittest.TestCase):
    def test_katalog_bez_repozytorium(self):
        with tempfile.TemporaryDirectory() as d:
            v = wersje.Versions(d, os.path.join(d, "wersje.json"))
            v.load()
            self.assertEqual(v.current(), {"n": 0, "label": "nieznana", "at": "", "count": 0})
            self.assertEqual(v.list(), [])
            self.assertFalse(os.path.exists(os.path.join(d, "wersje.json")))

    def test_brak_programu_git(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(wersje.subprocess, "run", side_effect=FileNotFoundError):
            v = wersje.Versions(d, os.path.join(d, "wersje.json"))
            v.load()
            self.assertEqual(v.current()["label"], "nieznana")

    def test_repozytorium_bez_wdrozen(self):
        with tempfile.TemporaryDirectory() as d:
            Repo(d)
            v = wersje.Versions(d, os.path.join(d, "wersje.json"))
            v.load()
            self.assertEqual(v.current()["label"], "nieznana")


if __name__ == "__main__":
    unittest.main()
