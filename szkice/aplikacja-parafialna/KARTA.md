# Karta projektu: Aplikacja parafialna

- stan: aktywny
- faza: budowa
- priorytet: 2
- klient: tak
- próg: pełna
- maszyna: chmura
- repozytorium: GitHub `christian-24/parafia-app` (prywatne), źródło prawdy dla kodu i dokumentacji
- github: christian-24/parafia-app
- założono: 2026-12-03

Karta jest umową między właścicielem a agentami pracującymi w tym projekcie. Agent czyta ją na początku każdej sesji.
Źródło ustaleń: `docs/00-kontekst.md`, `docs/01-produkt.md` i `docs/05-plan.md` w repozytorium `christian-24/parafia-app`. Przy rozbieżności rozstrzyga repozytorium.

## Cel
Aplikacja PWA dla parafii w gminie Konopnica (łódzkie, powiat wieluński): ogłoszenia, kolęda, msze i intencje, kontakt, grupy, nekrolog, motto dnia i panel księdza. Zleceniodawcą jest ksiądz proboszcz, parafia płaci abonament. Cała aplikacja gotowa do testów 2026-12-18, testy z księdzem i poprawki 19–23.12, aplikacja działa przed kolędą po świętach.

## Odbiorcy
- Ksiądz (proboszcz, wikary): prowadzi wszystko w panelu `/admin`, także na telefonie.
- Parafianie: treści publiczne czytają bez logowania (seniorzy nie muszą się rejestrować); logują się numerem telefonu, żeby zgłosić intencję i widzieć ogłoszenia grupowe i osobiste.
- Opiekun grupy: parafianin, który pisze ogłoszenia do swojej grupy.
- Admin: Krystian (konfiguracja parafii, wsparcie).

## Zakres
Zakres jest zamknięty i odpowiada kosztorysowi przyjętemu przez parafię; kryteria odbioru w `docs/01-produkt.md`. Nowe pomysły trafiają do „Po wdrożeniu” w `docs/05-plan.md`.
1. Logowanie: numer telefonu i kod SMS (6 cyfr, 5 minut), sesja 180 dni; przy pierwszym logowaniu imię i zgoda.
2. Ogłoszenia i kolęda: ogłoszenia ogólne (publiczne), dla grupy i dla osoby, push przy publikacji; plan kolędy (dni i ulice) z przypomnieniem push dla wybranej ulicy dzień wcześniej o 18:00, bez logowania.
3. Msze i intencje: porządek mszy (szablon tygodniowy i wyjątki); parafianin zgłasza intencję na wolny termin, ksiądz akceptuje albo odrzuca, parafianin widzi status w „Moje intencje”.
4. Kontakt: przycisk „Zadzwoń” i godziny kancelarii z panelu.
5. Grupy parafialne: schola, komunia, bierzmowanie, ministranci; ksiądz tworzy grupy i dodaje osoby po numerze telefonu.
6. Panel administratora: `/admin` po zalogowaniu księdza, szybkie akcje „Dodaj ogłoszenie”, „Intencje do akceptacji (N)”, „Dodaj nekrolog”.
7. Nekrolog: imię i nazwisko, data śmierci, data i godzina pogrzebu, notatka.
8. Wygląd parafii: nazwa, logo, kolor, ikona aplikacji; przycisk i kod QR na stronie parafii.
9. Motto dnia: wpisy z wyprzedzeniem, brak wpisu ukrywa sekcję.

Wymagania wspólne: Android (Chrome) i iPhone (Safari, push po dodaniu do ekranu początkowego, iOS 16.4+); tekst min. 18 px, tryb dużej czcionki, przyciski min. 48 px; offline dla ostatnio pobranych treści; RODO (klauzula, usunięcie konta, eksport danych, dane w UE).
Kolejność cięcia przy obsunięciu: motto dnia, grupy i ogłoszenia grupowe, ogłoszenia osobiste. Nigdy: kolęda, ogłoszenia ogólne, msze i intencje, panel.

## Poza zakresem
- Google Play i App Store (po wdrożeniu: Google Play przez TWA).
- Wypominki online, ofiara online, cmentarz parafialny (dodatki po wdrożeniu).
- Kolejne parafie i komunikaty gminy Konopnica: dopiero po oddaniu aplikacji parafii.
- Analiza rynku i konkurencji: wycena i porównanie są zamknięte (`docs/00-kontekst.md`).
- Zmiana ceny: zasada „nie schodzić z ceny, raczej rozłożyć płatność”.

## Definicja ukończenia
- 2026-12-18 aplikacja działa pod subdomeną strony parafii, z kryteriami odbioru z `docs/01-produkt.md` spełnionymi na Androidzie i iPhonie.
- Ksiądz dostaje link, plakat z kodem QR i jednostronicową instrukcję (PDF).
- Do 2026-12-23 testy z księdzem na prawdziwych danych i poprawki zrobione.
- Codzienna kopia bazy i kopia poza serwerem działają.
- Umowa z umową powierzenia danych podpisana przed pierwszą fakturą (styczeń 2027).

## Zasady pracy agentów
- Kod piszą Claude i Codex w repozytorium `christian-24/parafia-app`, według jego `CLAUDE.md` i `docs/`; Krystian decyduje, przegląda i testuje.
- Zadanie z planu ma ID z `docs/05-plan.md` w tytule; commit po każdym zadaniu z tym ID, np. `M2: zgłaszanie intencji`.
- Stos jest ustalony (`docs/02-architektura.md`): ASP.NET Core 10, PostgreSQL, React z Vite i Tailwind jako PWA, Docker, Hetzner, SMSAPI, Web Push. Agent nie proponuje innego.
- Agent z panelu pracuje w klonie `christian-24/parafia-app` na serwerze, na własnej gałęzi; na GitHub wysyła panel na przycisk.
- Wymagają zgody właściciela: wdrożenie, wysyłka wiadomości, kontakt z parafią, migracja danych, `git push --force`, usuwanie danych, wydatki, zakładanie kont (SMSAPI, DNS).
- Nie zmyślasz danych parafii; brakujące (logo, kolor, telefon, godziny kancelarii, NIP, pełna nazwa) przychodzą od księdza.
- Stan pracy agent zapisuje w ZADANIA.md, decyzje w DECYZJE.md.
- Plików `.env*` (także `.env.example`) agent nie zmienia, bo panel nie scala takiej gałęzi. Nowe zmienne środowiska opisuje bez wartości w `docs/02-architektura.md`.
- Potwierdzenie właściciela nie zatrzymuje pracy (ustalenie z 2026-12-06): zadanie z kodem, który się buduje i przeszedł `npm run zrzuty`, kończy się stanem `[x]` bez `wymaga: odbiór`. Sprawy do potwierdzenia i rzeczy do sprawdzenia na żywo trafiają do `docs/07-do-potwierdzenia.md` w repozytorium. Zgody z punktu wyżej (wdrożenie, wiadomości, konta, wydatki, usuwanie danych) obowiązują dalej.

## Zasoby i ograniczenia
- Czas właściciela: dni robocze ok. 3 h po etacie, weekend 5–6.12 ok. 8 h dziennie; 11–13.12 Sewilla, bez pracy. Zapasu nie ma.
- Cena: wariant B, 499 zł miesięcznie przez 24 miesiące, potem 149 zł; faktury od stycznia 2027 (`docs/06-faktura-umowa.md`).
- Hosting: Hetzner (konto jest), serwer w UE; koszt ok. 30–40 zł miesięcznie.
- Kod zostaje przy Krystianie (licencja), żeby sprzedawać kolejnym parafiom; jedna instalacja obsłuży wiele parafii (ParishId w każdej tabeli).

## Pytania do właściciela
1. Pod jakim adresem będzie aplikacja (subdomena strony parafii)? Ten adres trafi do kodu QR na plakacie i do instrukcji dla księdza; teraz jest tam adres testowy z paskiem „WZÓR”.
   termin: 2026-12-18
   propozycja: aplikacja.<domena strony parafii>, np. aplikacja.parafia-konopnica.pl, jeśli tak brzmi domena parafii
   skutek: nowe: - [ ] Wstaw subdomenę parafii do plakatu i instrukcji i wygeneruj PDF | kto: agent | kiedy: 2026-12-18 | czas: 15 | po: Przygotuj plakat z kodem QR
