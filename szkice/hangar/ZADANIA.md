# Zadania: Hangar

> Jedyna lista zadań projektu. Czyta ją panel i agenci.
> Wiersz: `- [ ] Tytuł | kto: claude | gdzie: pc | kiedy: RRRR-MM-DD | pora: noc | czas: 30 | wymaga: zgoda | po: fragment tytułu`
> Stany: `[ ]` do zrobienia, `[~]` w toku, `[!]` zablokowane (dodaj `blokada: powód`), `[x]` zrobione.
> Pola są opcjonalne. kto: agent, claude, codex, ty. gdzie: pc, mac, chmura. pora: dzień, noc. czas: minuty Twojej pracy. wymaga: zgoda, odbiór.
> Etap to nagłówek `## Etap: nazwa` i wiersz `termin: RRRR-MM-DD` pod nim. Etap bez otwartych zadań jest zamknięty.
> Tytuł zaczyna się od czasownika w trybie rozkazującym („Wyślij”, „Przygotuj”), najwyżej 120 znaków.
> Szczegóły: wiersze wcięte o 2 spacje pod zadaniem: `cel:`, `gotowe gdy:`, `materiał:` (ścieżka, opcjonalnie `#5`),
> kroki `- [ ] krok`, notatka `trwa: N dni` (zadanie trwa dłużej niż jeden dzień). Agent dopisuje `wynik:`, `decyzja:`, `zostało:`.

## Etap: Budowa MVP
termin: 2026-12-17

- [x] Zbuduj MVP zespołem agentów (orkiestrator, PM, PO, 5 zespołów, przeglądy) | kto: claude | gdzie: mac | kiedy: 2026-12-16
  wynik: 14 agentów, 371 testów, nazwa zmieniona z Zerva Flow na Hangar; dokumenty w docs/
- [x] Przenieś projekt na serwer jako osobny projekt i osobną aplikację | kto: claude | kiedy: 2026-12-17
  wynik: repozytorium /home/panel/projekty/hangar, usługa użytkownika agent (hangar.service), przebudowa po commicie na main, zadania okresowe co 5 minut

## Etap: Test na telefonie
termin: 2026-12-20

- [ ] Uruchom jednorazowo instalację adresu Hangara na serwerze | kto: ty | kiedy: 2026-12-17 | czas: 5
  cel: Hangar dostaje własny adres HTTPS i działa także po wylogowaniu i restarcie serwera. Panel zostaje bez zmian.
  gotowe gdy: https://hangar.2-29-181-133.sslip.io otwiera stronę logowania
  - [ ] Zaloguj się na serwer i uruchom: sudo bash /home/panel/projekty/hangar/deploy/serwer/zainstaluj-root.sh
  - [ ] Otwórz adres na telefonie
  materiał: deploy/serwer/zainstaluj-root.sh
- [ ] Scal z main poprawki z Maca (Postgres, Docker, reset hasła, RODO, układ) | kto: claude | gdzie: mac | kiedy: 2026-12-17
  cel: Poprawki zespołu agentów z Maca trafiają do repozytorium na serwerze, a wersja testowa przebudowuje się sama.
  gotowe gdy: git log na main w /home/panel/projekty/hangar zawiera commit z poprawkami, a przebuduj.log kończy się „gotowe”
- [ ] Przetestuj Hangar na telefonie i zapisz uwagi | kto: ty | kiedy: 2026-12-18 | czas: 30 | po: instalację adresu
  cel: Właściciel widzi, jak aplikacja wygląda i działa w hali, i zbiera listę zmian dla agentów.
  gotowe gdy: uwagi są dopisane pod tym zadaniem jako kroki albo jako nowe zadania
  - [ ] Zaloguj się kontem demo właściciela (README.md, sekcja dev)
  - [ ] Przejdź: lead, Zadzwoń i zapis rozmowy, Czy bierzemy to auto?, utwórz zlecenie, Skanuj, Braki, Kalendarz
  - [ ] Sprawdź skaner kamerą na kodzie EAN dowolnego produktu
  - [ ] Zapisz, co zmienić

## Do rozplanowania

- [ ] Podmień normy materiału i czasu w katalogu usług na prawdziwe ze studia | kto: ty | czas: 60
- [ ] Wybierz hosting produkcyjny i adres (docs/wdrozenie.md) | kto: ty | czas: 15 | wymaga: zgoda
- [ ] Podepnij formularz strony i Meta Lead Ads do wersji produkcyjnej | kto: claude | wymaga: zgoda | po: hosting produkcyjny
