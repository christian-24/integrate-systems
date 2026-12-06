# Zadania: Aplikacja parafialna

> Jedyna lista zadań projektu. Czyta ją panel i agenci.
> Wiersz: `- [ ] Tytuł | kto: claude | gdzie: pc | kiedy: RRRR-MM-DD | pora: noc | czas: 30 | wymaga: zgoda | po: fragment tytułu`
> Stany: `[ ]` do zrobienia, `[~]` w toku, `[!]` zablokowane (dodaj `blokada: powód`), `[x]` zrobione.
> Pola są opcjonalne. kto: agent, claude, codex, ty. gdzie: pc, mac, chmura. pora: dzień, noc. czas: minuty Twojej pracy. wymaga: zgoda, odbiór.
> Etap to nagłówek `## Etap: nazwa` i wiersz `termin: RRRR-MM-DD` pod nim. Etap bez otwartych zadań jest zamknięty.
> Tytuł zaczyna się od czasownika w trybie rozkazującym („Wyślij”, „Przygotuj”), najwyżej 120 znaków.
> Szczegóły: wiersze wcięte o 2 spacje pod zadaniem: `cel:`, `gotowe gdy:`, `materiał:` (ścieżka, opcjonalnie `#5`),
> kroki `- [ ] krok`, notatka `trwa: N dni` (zadanie trwa dłużej niż jeden dzień). Agent dopisuje `wynik:`, `decyzja:`, `zostało:`.
> Twoje zadanie (`kto: ty`) ma `czas:`, a na najbliższe 7 dni także kroki albo materiał. Zadanie agenta ma `kiedy:`.
> Pola dodatkowe: `sprawdza: kopia` (kontrola serwera) albo `sprawdza: plik <ścieżka>` potwierdza wykonanie;
> `licznik: zaproszenia` (liczba podawana przy zamknięciu, trafia do „Wyniki i wnioski” kampanii), `kampania: nazwa.md`.

## Etap: Start
termin: 2026-12-04

- [x] Załóż repozytorium na GitHubie, CI i build lokalnie (S1) | kto: ty | kiedy: 2026-12-03 | czas: 60
- [x] Połącz projekt w panelu z repozytorium christian-24/parafia-app | kto: ty | kiedy: 2026-12-06 | czas: 5
  cel: Agenci uruchamiani z panelu piszą kod w repozytorium parafia-app, a nie w pustym folderze na serwerze.
  gotowe gdy: karta ma pole github: christian-24/parafia-app i panel pokazuje kopię repozytorium
  - [x] Zgoda w rozmowie z Claude na połączenie
  - [x] Claude przenosi kartę i zadania do IntegrateSystems i ustawia pole github: w karcie
  wynik: karta, zadania i decyzje w szkice/aplikacja-parafialna; folder projektu z dowiązaniami; klon robi panel przed pierwszym zadaniem agenta
- [ ] Zaprojektuj ekrany 1–7 i 9–11 w Figmie według design briefu (S2) | kto: ty | kiedy: 2026-12-06 | czas: 240
  gotowe gdy: ekrany 1–7 i 9–11 są w Figmie i link jest w wyniku
  materiał: docs/04-design-brief.md
  pyta: Link do pliku Figma z ekranami 1–7 i 9–11 [link]
- [ ] Załóż konto SMSAPI, wygeneruj token i zgłoś nadawcę „Parafia” (S4) | kto: ty | kiedy: 2026-12-06 | czas: 30
  gotowe gdy: konto SMSAPI ma token, a nazwa nadawcy „Parafia” jest zgłoszona
  cel: Akceptacja nazwy nadawcy trwa, więc konto ma być założone od razu.
  - [ ] Konto i token w SMSAPI.pl
  - [ ] Zgłoszenie nazwy nadawcy „Parafia”
- [ ] Zbierz od księdza dane parafii i dostęp do DNS strony (S3) | kto: ty | kiedy: 2026-12-07 | czas: 15
  - [x] Rozmowa albo e-mail do księdza z listą danych
  - [x] Wpisanie danych w formularz zadania
  cel: Wygląd, kontakt, faktura i subdomena mają prawdziwe dane parafii.
  gotowe gdy: pola formularza są wypełnione
  pyta: Pełna nazwa parafii [tekst, np. Parafia Rzymskokatolicka pw. … w Konopnicy]; NIP parafii [tekst]; Telefon do kancelarii [tekst]; Godziny kancelarii [tekst]; Kolor główny [tekst, np. #7a1f2b]; Logo [link]; Dostęp do DNS strony parafii [tak/nie]
- [ ] Przygotuj umowę z parafią do podpisu (S5) | kto: ty | kiedy: 2026-12-07 | czas: 60
  gotowe gdy: umowa z umową powierzenia danych jest gotowa do podpisu
  materiał: docs/06-faktura-umowa.md
  - [ ] Licencja na 24 miesiące, dopłata przy wcześniejszym zerwaniu, umowa powierzenia danych
  - [ ] Zapytać księdza, czy umowa wieloletnia wymaga zgody kurii

## Etap: Fundament
termin: 2026-12-06

- [x] Zrób logowanie od początku do końca: imię i zgoda, wylogowanie, /me (B2) | kto: agent | kiedy: 2026-12-03
- [x] Dodaj role i szkielet panelu /admin (B3) | kto: agent | kiedy: 2026-12-03
- [!] Zastąp EnsureCreated migracjami EF Core (B1) | kto: agent | gdzie: chmura | kiedy: 2026-12-06 | czas: 10 | po: Połącz projekt w panelu | blokada: agent nie miał zgody na polecenia w terminalu, więc dotnet build i start API na pustej bazie nie zostały uruchomione
  poprawka: projekt połączony z repozytorium (karta ma github: christian-24/parafia-app); panel klonuje repozytorium przed startem, pracujesz w klonie na własnej gałęzi
  gotowe gdy: baza powstaje z migracji EF Core, EnsureCreated nie występuje w kodzie, dotnet build bez błędów
  materiał: docs/05-plan.md
  wynik: migracja początkowa backend/Parafia.Api/Migrations/20261206120000_InitialCreate.cs i snapshot backend/Parafia.Api/Migrations/AppDbModelSnapshot.cs (napisane ręcznie według modelu); backend/Parafia.Api/Program.cs uruchamia migracje przy starcie zamiast EnsureCreated; opis w docs/03-baza-danych.md (sekcja Migracje), status w docs/05-plan.md
  zostało: nie sprawdzono, czy kod się kompiluje i czy API startuje na pustej bazie (brak zgody na terminal); sprawdzi to kolejne zadanie agenta
  zmiany: praca w klonie repozytorium na gałęzi agenta: zrobione; EnsureCreated usunięte z kodu: zrobione
  następne: Sprawdź build i start API na pustej bazie z migracją B1 | kto: agent | kiedy: 2026-12-07
- [ ] Zrób layout według Figmy i ekran instalacji na Androidzie i iPhonie (F1) | kto: agent | kiedy: 2026-12-07 | czas: 20 | po: Połącz projekt w panelu, Zaprojektuj ekrany
  gotowe gdy: ekrany odpowiadają Figmie, ekran instalacji prowadzi przez Android i iPhone, npm run build bez błędów
  materiał: docs/04-design-brief.md

## Etap: Moduły główne
termin: 2026-12-10

- [x] Zrób ogłoszenia w panelu: dodawanie, edycja, publikacja z datą (O1) | kto: agent | kiedy: 2026-12-03
- [ ] Dodaj Web Push: VAPID, zapis subskrypcji, wysyłka przy publikacji (P1) | kto: agent | kiedy: 2026-12-07 | czas: 15 | po: Połącz projekt w panelu
  gotowe gdy: ksiądz publikuje ogłoszenie, a telefon z subskrypcją dostaje powiadomienie
  materiał: docs/01-produkt.md
- [ ] Zrób porządek mszy: szablon tygodniowy i wyjątki w panelu (M1) | kto: agent | kiedy: 2026-12-08 | czas: 15 | po: Połącz projekt w panelu
  gotowe gdy: ksiądz ustawia szablon tygodnia i wyjątek w panelu, parafianin widzi porządek mszy bez logowania
  materiał: docs/01-produkt.md
- [ ] Zrób intencje: zgłoszenie, akceptacja i odrzucenie, „Moje intencje” (M2) | kto: agent | kiedy: 2026-12-08 | czas: 20 | po: Zrób porządek mszy
  gotowe gdy: dwie osoby nie zajmą tego samego terminu ponad limit, odrzucenie zwalnia termin, ksiądz widzi listę do akceptacji na starcie panelu
  materiał: docs/01-produkt.md
- [ ] Zrób kolędę: dni i ulice w panelu (K1) | kto: agent | kiedy: 2026-12-09 | czas: 10 | po: Połącz projekt w panelu
  gotowe gdy: ksiądz wpisuje dni i ulice kolędy w panelu, parafianin widzi plan bez logowania
  materiał: docs/01-produkt.md
- [ ] Dodaj przypomnienie push o kolędzie dla ulicy o 18:00 dzień wcześniej (K2) | kto: agent | kiedy: 2026-12-10 | czas: 10 | po: Zrób kolędę, Dodaj Web Push
  gotowe gdy: przypomnienie przychodzi tylko dla wybranej ulicy, bez logowania
- [ ] Dodaj nekrolog w panelu (N1) | kto: agent | kiedy: 2026-12-10 | czas: 10 | po: Połącz projekt w panelu
  gotowe gdy: ksiądz dodaje nekrolog (imię i nazwisko, data śmierci, data i godzina pogrzebu, notatka), parafianin go widzi
- [ ] Dodaj kontakt i godziny kancelarii z panelu (C1) | kto: agent | kiedy: 2026-12-10 | czas: 5 | po: Połącz projekt w panelu
  gotowe gdy: przycisk „Zadzwoń” działa, godziny kancelarii pochodzą z panelu

## Etap: Reszta modułów
termin: 2026-12-16

- [ ] Zrób grupy: tworzenie, członkowie po numerze, opiekun (G1) | kto: agent | kiedy: 2026-12-14 | czas: 15 | po: Połącz projekt w panelu
  gotowe gdy: ksiądz tworzy grupę, dodaje osobę po numerze telefonu i nadaje jej rolę opiekuna
- [ ] Dodaj ogłoszenia dla grupy i osoby z push (O2) | kto: agent | kiedy: 2026-12-14 | czas: 10 | po: Zrób grupy, Dodaj Web Push
  gotowe gdy: ogłoszenie grupowe jest niewidoczne poza grupą
- [ ] Dodaj motto dnia: wpisy na tydzień (T1) | kto: agent | kiedy: 2026-12-15 | czas: 5 | po: Połącz projekt w panelu
  gotowe gdy: ksiądz wpisuje motta na tydzień, a dzień bez wpisu nie pokazuje sekcji
- [ ] Dodaj wygląd parafii: logo, kolor, ikona z panelu (W1) | kto: agent | kiedy: 2026-12-15 | czas: 10 | po: Połącz projekt w panelu, Zbierz od księdza dane parafii
  gotowe gdy: nazwa, logo, kolor i ikona aplikacji zmieniają się z panelu
  - [ ] Rozmowa albo e-mail do księdza z listą danych
  - [ ] Wpisanie danych w formularz zadania
- [ ] Dodaj RODO: klauzula, polityka prywatności, eksport danych, AuditLog (R1) | kto: agent | kiedy: 2026-12-15 | czas: 15 | po: Połącz projekt w panelu
  gotowe gdy: jest klauzula informacyjna, polityka prywatności, eksport danych i usunięcie konta, a dostęp do danych trafia do AuditLog
- [ ] Przejrzyj interfejs i zleć poprawki agentowi ui-review (U1) | kto: ty | kiedy: 2026-12-16 | czas: 180 | po: Zrób grupy, Dodaj wygląd parafii
  gotowe gdy: poprawki z przeglądu są zrobione albo mają powód w wyniku
  materiał: docs/04-design-brief.md

## Etap: Wdrożenie
termin: 2026-12-17

- [ ] Uruchom aplikację na Hetznerze: compose prod, Caddy, DNS subdomeny (D1) | kto: ty | kiedy: 2026-12-17 | czas: 120 | po: Zbierz od księdza dane parafii
  gotowe gdy: aplikacja działa pod subdomeną strony parafii przez HTTPS
  - [ ] Rozmowa albo e-mail do księdza z listą danych
  - [ ] Wpisanie danych w formularz zadania
  materiał: docs/02-architektura.md
- [ ] Przetestuj na Androidzie i iPhonie instalację i push (D2) | kto: ty | kiedy: 2026-12-17 | czas: 120 | po: Uruchom aplikację na Hetznerze
  gotowe gdy: instalacja i push działają na Androidzie (Chrome) i iPhonie (Safari, iOS 16.4+)
- [ ] Ustaw codzienny backup i kopię poza serwerem (D3) | kto: ty | kiedy: 2026-12-17 | czas: 60 | po: Uruchom aplikację na Hetznerze
  gotowe gdy: kopia bazy powstaje codziennie, a jej kopia leży poza serwerem

## Etap: Oddanie
termin: 2026-12-18

- [ ] Przygotuj plakat z kodem QR i jednostronicową instrukcję PDF dla księdza | kto: agent | kiedy: 2026-12-17 | czas: 15 | po: Połącz projekt w panelu
  gotowe gdy: plakat z kodem QR do subdomeny i instrukcja PDF na jedną stronę są w repozytorium
- [ ] Przekaż księdzu link, plakat i instrukcję | kto: ty | kiedy: 2026-12-18 | czas: 30 | po: Przetestuj na Androidzie i iPhonie, Przygotuj plakat
  gotowe gdy: plakat z kodem QR do subdomeny i instrukcja PDF na jedną stronę są w repozytorium

## Etap: Testy z księdzem
termin: 2026-12-23

- [ ] Wpisz z księdzem prawdziwe dane i spisz listę poprawek (X1) | kto: ty | kiedy: 2026-12-19 | czas: 120 | po: Przekaż księdzu link
  gotowe gdy: pola formularza są wypełnione
  pyta: Lista poprawek [tekst]
- [ ] Popraw aplikację po testach z księdzem (X2) | kto: agent | kiedy: 2026-12-21 | czas: 20 | po: Wpisz z księdzem prawdziwe dane
  gotowe gdy: każda poprawka z listy X1 jest zrobiona albo ma powód w wyniku

## Etap: Plan z 2026-12-04 (wycofany)
termin: 2026-12-06

- [-] Przygotuj przegląd aplikacji parafialnych w Polsce | kto: claude | anulowano: 2026-12-05 | powód: wycena i konkurencja zamknięte w docs/00-kontekst.md
- [-] Przygotuj notatkę o wymaganiach ochrony danych (dekret KEP, RODO) | kto: claude | anulowano: 2026-12-06 | powód: RODO robi zadanie R1, umowa powierzenia w docs/06-faktura-umowa.md; notatka w docs/wycofane/
- [-] Przygotuj listę pytań do księdza na pierwsze spotkanie | kto: claude | anulowano: 2026-12-06 | powód: ustalenia z księdzem są w docs/00-kontekst.md; lista w docs/wycofane/
- [-] Przygotuj makiety ekranów podstawowych modułów | kto: claude | anulowano: 2026-12-05 | powód: ekrany powstają w Figmie (S2)
- [-] Spotkaj się z księdzem i zapisz ustalenia | kto: ty | anulowano: 2026-12-05 | powód: ksiądz zgodził się 2.12
- [-] Odpowiedz na pytania w karcie: platforma i moduły M6, M7, M8, M10 | kto: ty | anulowano: 2026-12-06 | powód: zakres zamknięty w docs/01-produkt.md
- [-] Rozpisz model danych i architekturę dla modułów M1–M5 i M9 | kto: claude | anulowano: 2026-12-06 | powód: stos Django niezgodny z repozytorium (ASP.NET Core 10); opis w docs/wycofane/
- [-] Załóż szkielet aplikacji: backend, panel księdza, testy | kto: claude | anulowano: 2026-12-06 | powód: szkielet istnieje w christian-24/parafia-app
- [-] Zbuduj moduły M1–M5, M9, aplikację parafian i wersję testową według planu z 2026-12-05 | kto: claude | anulowano: 2026-12-06 | powód: zastąpione zadaniami z docs/05-plan.md

## Do rozplanowania
