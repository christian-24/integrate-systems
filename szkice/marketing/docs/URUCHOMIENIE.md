# Uruchomienie: Marketing (silnik)

## Wymagania
Python 3 (biblioteka standardowa), panel IntegrateSystems. Do analizy modelem: CLI `claude` zalogowane w panelu.

## Uruchomienie lokalne
`python3 dashboard/server.py`, potem Marketing → Kierunek. Projekt potrzebuje `marketing/profil.json` (przycisk „Załóż profil”).

## Testy
`cd dashboard/testy && python3 -m unittest test_marketing_rejestr test_marketing_kurs test_marketing_reguly test_marketing_dokumenty test_marketing_orkiestrator test_marketing_api test_marketing_akceptacja -q`

## Wdrożenie
Jak cały panel: commit na gałęzi `rozwoj` na serwerze (`ROZWOJ.md`).
