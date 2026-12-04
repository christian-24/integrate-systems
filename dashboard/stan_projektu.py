"""Projekty zatrzymane (kontrakt „wstrzymywanie i wyłączanie projektów”, 4.12.2026): które pomijać i jak odmówić.

Zbiór stanów podaje wołający: zawsze `projekt.QUIET_STATES` (dziś paused, off, backlog), nigdy własna lista.
Część projektu (pole karty `część projektu:`, w danych `partOf`) dzieli stan projektu głównego: wstrzymany projekt
główny wstrzymuje też swoje części.

- quiet_ids: projekty, których zadań nie bierze Automat, PM, asystent ani marketing (wszystkie stany z QUIET_STATES).
- project_reason: komunikat odmowy ręcznego startu (409) dla projektu wstrzymanego albo wyłączonego:
  „Projekt wstrzymany do 15.01”, „Projekt wstrzymany”, „Projekt wyłączony” (z datą: „Projekt wyłączony do 15.01”).
  Backlog nie blokuje ręcznego startu (jak przed kontraktem); pomijają go tylko działania automatyczne.
Sama biblioteka standardowa.
"""
import re

MANUAL_OK = ("backlog",)        # stany z QUIET_STATES, w których właściciel może uruchomić zadanie ręcznie


def quiet_ids(projects, quiet):
    """{id} projektów w stanie z `quiet` oraz ich części."""
    projects = [p for p in projects or [] if isinstance(p, dict)]
    ids = {p.get("id") for p in projects if p.get("state") in quiet}
    return ids | {p.get("id") for p in projects if p.get("partOf") in ids}


def _until(project):
    m = re.fullmatch(r"\d{4}-(\d\d)-(\d\d)", str(project.get("resumeOn") or ""))
    return " do %s.%s" % (m.group(2), m.group(1)) if m else ""


def reason(project, quiet):
    """Komunikat odmowy dla jednego projektu albo '' (aktywny, zakończony, backlog)."""
    project = project or {}
    state = project.get("state")
    if state not in quiet or state in MANUAL_OK:
        return ""
    if state == "off":
        return "Projekt wyłączony" + _until(project)
    return "Projekt wstrzymany" + _until(project)


def project_reason(projects, pid, quiet):
    """Komunikat odmowy dla projektu `pid` (także części wstrzymanego projektu głównego) albo ''."""
    by_id = {p.get("id"): p for p in projects or [] if isinstance(p, dict)}
    p = by_id.get(pid) or {}
    return reason(p, quiet) or (reason(by_id.get(p.get("partOf")), quiet) if p.get("partOf") else "")
