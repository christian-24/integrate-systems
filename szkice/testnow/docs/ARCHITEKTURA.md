# Architektura: Testy zlecone (TestNow)

## Przegląd
Projekt bez kodu i bez systemu do zbudowania. Przebieg jednego testu: wymagania testu z platformy → notatka wymagań
(`test-<numer>-requirements.md`) → przejście funkcji z listy na Macu z nagrywaniem ekranu → zgłoszenia błędów
(wysyła właściciel) → wynik testu i wypłata zapisane w `ZADANIA.md`.

## Komponenty
- Notatka wymagań testu: jeden plik na test; szablon do przygotowania (zadanie w `ZADANIA.md`, „Do rozplanowania”).
- Lista kontrolna przebiegu testu i zgłoszenia błędu: do przygotowania (zadanie w `ZADANIA.md`).
- Nagrywanie ekranu na Macu (Cmd+Shift+5 albo QuickTime): do sprawdzenia przez właściciela; zgłoszenia wymagają zrzutów
  i nagrań z naturalnym ruchem kursora (KARTA.md, odpowiedź na pytanie 2).
- Konto na platformie testerskiej: obsługuje tylko właściciel.

## Dane
- Notatki wymagań i wyniki testów: pliki Markdown w folderze projektu (`ZADANIA.md`, `test-<numer>-requirements.md`).
- Zrzuty i nagrania ekranu: na Macu; stałe miejsce zapisu nieustalone (podpunkt zadania „Sprawdź nagrywanie ekranu
  na Macu…”).
- Kopie zapasowe: brak osobnych; pliki karty idą z repozytorium IntegrateSystems.
- Agent nie zapisuje haseł ani danych kont testowych.

## Integracje
- Platforma testerska: nazwa nieustalona (KARTA.md). Brak integracji programowej; logowanie, rejestracja kont testowych
  i wysyłka zgłoszeń tylko przez właściciela, po jego decyzji.
