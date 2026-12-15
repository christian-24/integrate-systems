# Architektura: Marketing (silnik)

## Przegląd
Dane firmy (rejestr, profil, kurs) trafiają do kontroli, która uruchamia reguły z wiedzy ogólnej i daje światła oraz następny krok. Orkiestrator (model z listy) dostaje wynik kontroli i kurs, proponuje kolejny krok. Panel pokazuje to w Marketingu. Pełny opis: `dashboard/marketing/UMOWA.md`.

## Komponenty
- `rejestr.py`: historia (kampanie, zdarzenia, migawki, leady, decyzje, treści), walidacja, stan kampanii na chwilę.
- `importy.py`: import `wskazniki.csv` z analizy Meta i zasilenie z pliku JSON.
- `kurs.py`: profil firmy i kurs (cele, kamienie, budżet, progi, plan), postęp celów.
- `reguly.py`, `kontrola.py`: reguły jako testy na danych, światła, następny krok, raport markdown.
- `dokumenty.py`: dokumenty projektu, wiedza ogólna, pliki prywatne.
- `orkiestrator.py`, `modele.json`: lista modeli, wybór przy limitach, analiza tylko do odczytu.
- `api.py`: endpointy `/api/marketing/*` dla panelu.

## Dane
Profil, kurs, dokumenty i raporty w folderze projektu (`marketing/`, w gicie bez danych osób). Rejestr i pliki prywatne w `~/dane/marketing/<projekt>/` (0600, poza gitem, w nocnej kopii serwera razem z `~/dane`).

## Integracje
Brak połączeń z Meta i Google. Wskaźniki Meta czyta z magazynu analizy Meta w panelu (`meta_analiza`, tylko odczyt). Orkiestrator uruchamia CLI `claude` bez narzędzi; bez modelu wynik pochodzi z reguł.
