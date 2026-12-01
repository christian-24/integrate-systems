#!/usr/bin/env python3
"""Zadania „Przerób grafiki posta <dzień>: <tytuł>” dla nieopublikowanych postów projektu (właściciel 1.12.2026:
grafiki od nowa według trzech propozycji: zdjęcie z Drive, zdjęcie zmienione, rysunek; agents.GRAPHIC_RULE).

Użycie:
  python3 dashboard/przerob_grafiki.py <folder projektu> [--od RRRR-MM-DD] [--dni 14] [--zapisz]

Bez --zapisz tylko wypisuje posty i tytuły zadań. Z --zapisz dopisuje zadania (kto: codex, gdzie: chmura,
kiedy: dziś) do „Do rozplanowania” w ZADANIA.md, najbliższe daty najpierw; tytuły, które już są, pomija.
Pomija reklamy, filmy, opublikowane i anulowane publikacje oraz posty z grafiką wybraną ręcznie przez właściciela
(grafika-poprzednia-* w folderze posta albo w stare/; agents.owner_picked)."""
import argparse
import datetime
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(os.path.dirname(HERE), "standard")):
    if p not in sys.path:
        sys.path.insert(0, p)
import agents  # noqa: E402
import projekt  # noqa: E402


def main(argv):
    a = argparse.ArgumentParser(description="Zadania przeróbki grafik postów")
    a.add_argument("folder")
    a.add_argument("--od", default=datetime.date.today().isoformat())
    a.add_argument("--dni", type=int, default=agents.REDO_DAYS)
    a.add_argument("--id", default="")
    a.add_argument("--zapisz", action="store_true")
    o = a.parse_args(argv)
    folder = os.path.abspath(os.path.expanduser(o.folder))
    pid = o.id or os.path.basename(folder.rstrip(os.sep))
    start = datetime.date.fromisoformat(o.od)
    titles = agents.plan_redo(projekt, folder, pid, start, o.dni, today=datetime.date.today(), write=o.zapisz)
    for t in titles:
        print(("dodano: " if o.zapisz else "do dodania: ") + t)
    if not titles:
        print("Brak postów do przeróbki.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
