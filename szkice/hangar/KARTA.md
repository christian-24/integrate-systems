# Karta projektu: Hangar

- stan: aktywny
- faza: budowa
- priorytet: 2
- klient: nie
- próg: pełna
- maszyna: chmura
- repozytorium: /home/panel/projekty/hangar (lokalne, bez GitHuba), gałąź main
- założono: 2026-12-16

Karta jest umową między właścicielem a agentami pracującymi w tym projekcie. Agent czyta ją na początku każdej sesji.

## Cel
Hangar to CRM i system zarządzania studiem detailingu, wygłuszania, PPF i powłok (SaaS, wiele firm). Pierwsza firma: Shield & Silent Studio. Odpowiada na pytanie „czy bierzemy to auto, kiedy i za ile nam się opłaca”, a potem pilnuje, żeby zlecenie miało ludzi, czas i materiał.
Wersja testowa działa na serwerze jako osobna aplikacja (nie część panelu): https://hangar.2-29-181-133.sslip.io. Właściciel testuje ją na telefonie i zleca zmiany.

## Zakres
- Leady z formularza strony i z Meta Lead Ads, lejek, telefony z zapisem rozmowy, kolejka „do zadzwonienia dziś”.
- „Czy bierzemy to auto?”: silnik czasu ludzi, stanowisk, materiału i marży na roboczogodzinę, 3 terminy, AI tylko tłumaczy wynik.
- Magazyn z kodami kreskowymi (kamera telefonu, czytnik USB, wpis ręczny), braki i listy zakupów, etykiety.
- Auta, klienci, zlecenia, katalog usług z normami materiału i godzin dla klas aut S/M/L/XL/VAN.
- Zespół, grafik, nieobecności, kalendarz, eksport ICS, opcjonalnie Google Calendar.
- Serwer MCP (44 narzędzia) i REST API v1 z kluczami organizacji.
Szczegóły: `docs/00-orkiestrator.md`, `docs/02-backlog.md`, `docs/03-architektura.md`, decyzje techniczne `docs/DECYZJE.md` (D001 i dalej).

## Poza zakresem
- Jakakolwiek wysyłka wiadomości do klientów i leadów (SMS, e-mail, komunikatory). Aplikacja robi tylko szkice do skopiowania.
- Zmiany na stronie shieldnsilent.pl (osobny projekt). Podpięcie formularza i Meta dopiero po decyzji o adresie produkcyjnym.
- Bony, faktury i KSeF, portal klienta, rozliczenia SaaS (po MVP).
- Uruchamianie Hangara jako części panelu: to osobna aplikacja z własną usługą.

## Definicja ukończenia
- Na `main`: `npm run typecheck`, `npx eslint .`, `npm run test` i `npm run build` przechodzą.
- Po scaleniu do `main` wersja testowa przebudowuje się sama (`deploy/serwer/przebuduj.sh`, log `~agent/dane/hangar/przebuduj.log`) i odpowiada pod adresem testowym.
- Zmiana ekranu sprawdzona na szerokości telefonu (375 px) i komputera (1280 px), nic nie nachodzi na siebie.
- Właściciel przetestował na telefonie główne ścieżki: lead, telefon, decyzja, zlecenie, skan, braki.

## Zasady pracy agentów
- Kod w `/home/panel/projekty/hangar`, gałąź bazowa `main`. Panel zakłada gałąź `agent/...` na zadanie; scalenie do `main` na polecenie właściciela uruchamia przebudowę wersji testowej.
- Wersja testowa: usługa użytkownika `agent` (`systemctl --user status hangar`), port 4810 tylko na 127.0.0.1, dane i sekrety w `/home/agent/dane/hangar` (poza repozytorium). Nie uruchamiaj `npm run db:reset` na tej bazie bez polecenia właściciela.
- Node 24: `/home/agent/.local/node24/bin` (systemowy Node 22 jest za stary).
- Każde zapytanie do bazy filtruje po organizationId (`tenantDb`). Teksty UI po polsku w `src/lib/i18n/pl`, bez długich myślników.
- Nie wysyłaj nic do klientów i nie podpinaj prawdziwego konta Meta ani Google bez zgody właściciela.
- Decyzje techniczne w `docs/DECYZJE.md` (kolejny numer D), decyzje projektowe w `DECYZJE.md` karty.

## Pytania do właściciela
