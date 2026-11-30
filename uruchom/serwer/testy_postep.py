#!/usr/bin/env python3
"""Testy panelu z postępem dla wdrożenia (uruchom/serwer/wdroz-panel.sh).

    cd dashboard/testy && python3 testy_postep.py <plik postępu.json>

Działa jak `python3 -m unittest discover -q` w bieżącym katalogu: to samo wyjście (błędy, „Ran N tests”, OK/FAILED)
i kod wyjścia (0: testy przeszły). Dodatkowo przed startem liczy testy (total), a w czasie pracy co POSTEP_CO sekund
zapisuje atomowo plik postępu:
    {"done": N, "total": M, "failed": K, "file": "test_x", "failedNames": ["test_x.Klasa.test_y", …], "at": "…"}
failedNames: najwyżej FAILED_MAX nazw. Skrypt wdrożenia czyta plik i przepisuje oczyszczone pola do stan.json.
Sama biblioteka standardowa.
"""
import datetime
import json
import os
import sys
import time
import unittest

POSTEP_CO = 3           # sekundy między zapisami postępu
FAILED_MAX = 50


def _name(test):
    """Nazwa testu jak w wyniku unittest: moduł.Klasa.metoda (błąd importu: nazwa modułu)."""
    tid = test.id() if hasattr(test, "id") else str(test)
    if tid.startswith("unittest.loader._FailedTest."):
        return tid[len("unittest.loader._FailedTest."):]
    return tid


class Postep:
    def __init__(self, path, total):
        self.path, self.total = path, total
        self.done = self.failed = 0
        self.file, self.names, self.last = "", [], 0.0

    def write(self, force=False):
        now = time.monotonic()
        if not force and now - self.last < POSTEP_CO:
            return
        self.last = now
        data = {"done": self.done, "total": self.total, "failed": self.failed, "file": self.file,
                "failedNames": self.names[:FAILED_MAX],
                "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}
        tmp = "%s.%d.tmp" % (self.path, os.getpid())
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, self.path)
        except OSError:
            pass


def result_class(postep):
    class Wynik(unittest.TextTestResult):
        def startTest(self, test):
            super().startTest(test)
            postep.file = _name(test).split(".")[0]
            postep.write()

        def stopTest(self, test):
            super().stopTest(test)
            postep.done += 1
            postep.write()

        def _bad(self, test):
            postep.failed += 1
            if len(postep.names) < FAILED_MAX:
                postep.names.append(_name(test))

        def addError(self, test, err):
            super().addError(test, err)
            self._bad(test)

        def addFailure(self, test, err):
            super().addFailure(test, err)
            self._bad(test)

        def addUnexpectedSuccess(self, test):
            super().addUnexpectedSuccess(test)
            self._bad(test)

        def addSubTest(self, test, subtest, err):
            super().addSubTest(test, subtest, err)
            if err is not None and _name(test) not in postep.names:
                self._bad(test)
    return Wynik


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("użycie: testy_postep.py <plik postępu.json>\n")
        return 2
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != here]   # moduły testów, nie tego katalogu
    suite = unittest.defaultTestLoader.discover(".")
    postep = Postep(os.path.abspath(argv[1]), suite.countTestCases())
    postep.write(force=True)
    runner = unittest.TextTestRunner(verbosity=0, resultclass=result_class(postep))
    result = runner.run(suite)
    postep.file = ""
    postep.write(force=True)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
