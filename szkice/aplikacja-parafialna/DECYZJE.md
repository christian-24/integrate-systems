# Decyzje: Aplikacja parafialna

Każda decyzja to osobny wpis, najnowsze na górze. Nagłówek wpisu: `## RRRR-MM-DD: krótki tytuł`.
Decyzje otwarte są pytaniami w `KARTA.md` („Pytania do właściciela”); po odpowiedzi trafiają tutaj. Decyzje techniczne kodu: `docs/02-architektura.md` w repozytorium `christian-24/parafia-app`.

## 2026-12-17: Plakat i instrukcja dla księdza na adresie testowym
- Kontekst: plakat ma mieć kod QR do subdomeny parafii, ale subdomeny jeszcze nie ma (D1 czeka na dane od księdza); nazwy parafii i kontaktu do pomocy też nie ma w dokumentach.
- Decyzja: plakat i instrukcja powstały w `docs/oddanie/` z adresem testowym i czerwonym paskiem „WZÓR, nie drukować”, a adres i kontakt wpisuje się w jednym pliku `adres.js`; kod na plakacie prowadzi na start aplikacji (nie na ekran instalacji), kod w instrukcji na panel księdza; na plakacie bez nazwy parafii („Aplikacja naszej parafii”), a w instrukcji pomoc to „Krystian” bez numeru.
- Skutki: po podaniu subdomeny wystarczy zmienić `adres.js` i wygenerować PDF jeszcze raz; numer do pomocy można dopisać w `POMOC`; drugie możliwości są w `docs/07-do-potwierdzenia.md` repozytorium.
- Kto: agent

## 2026-12-07: Zasady ochrony danych w aplikacji (R1)
- Kontekst: `docs/01-produkt.md` wymaga klauzuli, usunięcia konta i eksportu danych, ale nie podaje treści, okresów przechowywania ani tego, co zapisuje historia dostępu.
- Decyzja: klauzula opiera się na zgodzie i Dekrecie ogólnym KEP, bez numerów artykułów; pełną nazwę i adres parafii wpisuje ksiądz w panelu; historia dostępu trwa 12 miesięcy i nie zawiera imion, numerów ani treści; numer bez zaznaczonej zgody znika po 30 dniach (osoby dodane do grupy zostają); kopie zapasowe najwyżej 30 dni.
- Skutki: treść powinien przed startem przeczytać prawnik albo inspektor z kurii; kopia poza serwerem (D3) musi usuwać pliki starsze niż 30 dni; drugie możliwości i miejsca zmiany są w `docs/07-do-potwierdzenia.md` repozytorium.
- Kto: agent

## 2026-12-07: Zasady grup parafialnych (G1)
- Kontekst: `docs/01-produkt.md` mówi, że ksiądz dodaje osoby po numerze telefonu, ale nie mówi, co z numerem bez konta i czy ksiądz widzi numery.
- Decyzja: ksiądz może dodać także numer bez konta (z imieniem, nazwisko nieobowiązkowe), zgodę ta osoba zaznacza przy pierwszym logowaniu; w grupie ksiądz widzi numery, a ekran logowania mówi, że po numerze można zostać dodanym do grupy; opiekun dotyczy jednej grupy i może ich być kilku.
- Skutki: aplikacja nie wysyła SMS-a do dodanej osoby; numer bez konta znika po usunięciu z ostatniej grupy; klauzula w zadaniu R1 powinna opisać osoby dodane przez księdza; drugie możliwości i miejsca zmiany są w `docs/07-do-potwierdzenia.md` repozytorium.
- Kto: agent

## 2026-12-07: Zasady planu kolędy (K1)
- Kontekst: `docs/01-produkt.md` mówi tylko o dniach i ulicach, bez szczegółów wpisywania i publikacji.
- Decyzja: zapisany dzień od razu widzą wszyscy (bez wersji roboczej); jeden dzień jest w planie raz, z listą ulic i nieobowiązkowym dopiskiem; ulice wpisuje się z ręki, kilka naraz po przecinku.
- Skutki: miniony dzień znika z planu sam; drugie możliwości i miejsca zmiany są w `docs/07-do-potwierdzenia.md` repozytorium.
- Kto: agent

## 2026-12-06: Zasady intencji w aplikacji (M2)
- Kontekst: `docs/01-produkt.md` nie mówi, od kiedy termin jest zajęty, kto widzi treść intencji i jakie dane osoby widzi ksiądz.
- Decyzja: jedna intencja na mszę, termin zajęty od zgłoszenia; zaakceptowaną treść widzi w kalendarzu każdy (formularz o tym uprzedza); ksiądz widzi imię bez telefonu, bo logowanie obiecuje, że numer służy tylko do logowania; odrzucenie bez powodu, możliwe także po akceptacji; usunięcie konta usuwa intencje tej osoby.
- Skutki: odrzucenie zwalnia termin od razu; drugie możliwości i miejsca zmiany są w `docs/07-do-potwierdzenia.md` repozytorium.
- Kto: agent

## 2026-12-06: Ekran instalacji jako osobna strona /instalacja (F1)
- Kontekst: kopia repozytorium na serwerze nie ma commita 993b5b1 z nowym układem ani skryptu `npm run zrzuty`; brief w tej kopii opisuje starszy układ.
- Decyzja: instrukcja jest osobną stroną `/instalacja` z wejściem z ekranu Więcej, zbudowaną z istniejących kart i przycisków; bez własnego zamiennika skryptu zrzutów, żeby nie dublować tego z nowego układu.
- Skutki: po pobraniu nowego układu trzeba dopasować wygląd strony i wejście do niej, potem uruchomić buildy i zrzuty; adres `/instalacja` można dać na plakat z kodem QR.
- Kto: agent

## 2026-12-06: Agenci pracują bez czekania na potwierdzenie
- Kontekst: właściciel wyłącza laptop; agenci mają budować aplikację przez noc i sami oglądać ją w Chromium.
- Decyzja: potwierdzenie właściciela nie blokuje kolejnych zadań; zadania agentów nie czekają na siebie ani na zadania właściciela. Zadanie Figma (S2) anulowane, bo układ jest wybrany i wdrożony. Dodane dwa przeglądy wyglądu (UI1, UI2). Próby na telefonie zostają w D2.
- Skutki: F1 i W1 nie czekają na S2 i S3; F1, P1, M1, M2 ruszają 2026-12-06, pozostałe 2026-12-07; lista do potwierdzenia w docs/07-do-potwierdzenia.md repozytorium.
- Kto: właściciel

## 2026-12-06: Układ aplikacji i szybsze moduły
- Kontekst: właściciel obejrzał trzy warianty wyglądu; poprzedni układ był zbity, a „dzisiaj” i „jutro” nieczytelne.
- Decyzja: start z kaflami sekcji, każda sekcja na osobnym ekranie w swoim kolorze, zwykły kalendarz miesięczny z panelem dnia; najpierw telefon, potem komputer. Zadania P1, M1, M2, K1, K2, N1, C1 przesunięte na 2026-12-07, a G1, O2, T1, R1 na 2026-12-08.
- Skutki: układ jest w repozytorium parafia-app (commit 993b5b1), zasady w docs/04-design-brief.md; kolejne moduły trzymają się tego układu.
- Kto: właściciel

## 2026-12-06: Migracje bazy uruchamiane przy starcie API (B1)
- Kontekst: zadanie B1 zastępuje EnsureCreated migracjami EF Core; trzeba wybrać, kiedy migracje trafiają do bazy, i co z lokalnymi bazami założonymi wcześniej.
- Decyzja: API przy starcie wywołuje `Database.MigrateAsync()` (jeden kontener, jedna instancja, więc bez osobnego kroku wdrożenia); pierwsza migracja `InitialCreate` odtwarza obecny model 1:1; lokalne bazy z EnsureCreated kasujemy (są w nich tylko dane startowe), bez kodu przejściowego. Na produkcji bazy jeszcze nie ma.
- Skutki: każda zmiana modelu wymaga nowej migracji w tym samym commicie; opis w `docs/03-baza-danych.md`, sekcja Migracje.
- Kto: agent

## 2026-12-06: Projekt w panelu połączony z repozytorium parafia-app
- Kontekst: zadania agentów z panelu muszą trafiać do kodu w `christian-24/parafia-app`, a nie do osobnego folderu na serwerze.
- Decyzja: karta, zadania i decyzje są w `szkice/aplikacja-parafialna/` w IntegrateSystems; karta ma pole `github: christian-24/parafia-app`; folder projektu na serwerze ma tylko dowiązania karty, a panel klonuje repozytorium przed pierwszym zadaniem agenta. Poprzedni folder z dokumentami z 4–6.12 jest w `/home/panel/projekty/.kosz/aplikacja-parafialna-2026-12-06`.
- Skutki: zadania agentów (B1 i dalej) mogą ruszyć; agent pracuje na swojej gałęzi w klonie, na GitHub wysyła panel na przycisk; błąd klonu (np. brak dostępu klucza SSH panelu do prywatnego repozytorium) zatrzymuje start z powodem w panelu.
- Kto: właściciel

## 2026-12-06: Ustalenia z repozytorium parafia-app zastępują plan z panelu
- Kontekst: projekt w panelu założono 2026-12-04 z jednego zdania, bez repozytorium `christian-24/parafia-app` (od 2026-12-03: kod, `docs/01-produkt.md`, `docs/05-plan.md`; od 2026-12-06 `docs/00-kontekst.md` z ustaleniami z księdzem). Agenci wymyślili moduły, pytania, analizę rynku i stos Django.
- Decyzja: źródłem prawdy są dokumenty repozytorium. Zakres: 9 modułów z `docs/01-produkt.md`, PWA bez sklepów, logowanie numerem telefonu i kodem SMS, treści publiczne bez logowania; stos ASP.NET Core 10, PostgreSQL, React z Vite jako PWA, Hetzner, SMSAPI, Web Push; klient parafia w gminie Konopnica, wariant B abonamentu; 18.12 aplikacja do testów, 19–23.12 testy z księdzem. Zadania w ZADANIA.md odpowiadają ID z `docs/05-plan.md`. Wpisy z 2026-12-04 do 2026-12-06 poniżej są wycofane.
- Skutki: zadania agentów czekają na połączenie projektu w panelu z repozytorium (`po: Połącz projekt w panelu`), żeby nikt nie budował drugiej aplikacji w folderze na serwerze; dokumenty agentów z 4–6.12 przeniesione do `docs/wycofane/`.
- Kto: właściciel

## 2026-12-06: Stos aplikacji: Django, PostgreSQL, panel w szablonach, API JSON (wycofane 2026-12-06)
- Kontekst: zadanie „Rozpisz model danych i architekturę” wymaga jednego opisu dla backendu, panelu księdza i aplikacji parafian; termin 2026-12-18 jest krótki, a platforma aplikacji parafian (pytanie 1) jest jeszcze otwarta.
- Decyzja: Python 3.12 i Django 5.2 LTS z Django REST Framework; PostgreSQL 16 na serwerze, SQLite lokalnie i w testach; panel księdza jako szablony Django z własnym CSS, bez budowania JS; API publiczne `/api/v1/` w JSON, z którego korzysta aplikacja parafian na dowolnej platformie z pytania 1; e-mail przez SMTP z kolejką w bazie; Gunicorn za Caddy; testy `python manage.py test`. Szczegóły w `docs/ARCHITEKTURA.md`.
- Skutki: backend, panel i moduły M1–M5, M9 powstają przed odpowiedzią na pytanie 1; klient parafian dochodzi później bez zmian w API. Gotowe konta, sesje, CSRF, migracje i testy z Django skracają budowę. Zmiana stosu jest odwracalna do zadania „Załóż szkielet aplikacji”.
- Kto: agent

## 2026-12-06: Podział uprawnień proboszcza i wikariusza, jedna parafia w bazie (wycofane 2026-12-06)
- Kontekst: karta nie rozstrzyga, co wolno wikariuszowi poza kontem zakładanym przez proboszcza; model wdrożenia (M10, pytanie 6) jest otwarty.
- Decyzja: wikariusz pisze i publikuje ogłoszenia, wyjątki w porządku mszy i intencje oraz odpowiada na prośby; tylko proboszcz zmienia stały plan tygodnia, zakłada i blokuje konta, usuwa prośby, ogląda dziennik dostępu i zmienia dane parafii. W bazie jest jeden zapis Parafia, encje nie mają pola `parafia_id`.
- Skutki: tabela uprawnień w `docs/ARCHITEKTURA.md` jest podstawą testów M1; zmiana podziału to zmiana jednego dekoratora i testów. Wybór wariantu „dane gotowe na wiele parafii” w pytaniu 6 oznacza migrację dodającą `parafia_id` w zadaniu M10.
- Kto: agent

## 2026-12-05: Klient, zakres i termin aplikacji (wycofane 2026-12-06)
- Kontekst: właściciel poprawił kartę po pierwszym planie; klient jest pozyskany, projekt idzie od razu do budowy.
- Decyzja: klient i płatnik to parafia (Parafia Konopnice), nazwa aplikacji „Parafia Konopnice”; finalna aplikacja do 2026-12-18; hosting na własnym serwerze w UE; parafianie czytają bez konta, sprawy potwierdzają e-mailem z linkiem; role proboszcz, wikariusz, parafianin (bez roli „kancelaria”); M2 ogłoszenia wpisywane albo wklejane w panelu; M3 stały plan tygodnia z wyjątkami; M4 lista intencji wystawiana przez księdza, bez prośby o intencję i bez potwierdzania; M5 jako prośba o termin wizyty do księdza; M9 panel w przeglądarce.
- Skutki: przegląd konkurencji, makiety i spotkanie rozpoznawcze anulowane; etapy „Prototyp modułów” i „MVP” zastąpione etapem „Aplikacja Parafii Konopnice” z terminem 2026-12-18; otwarte pozostają platforma oraz M6, M7, M8 i M10 (pytania w KARTA.md); propozycja „PWA na start, aplikacje w sklepach po pilotażu” wycofana, bo nie zgadza się z ustaleniami właściciela.
- Kto: właściciel

## 2026-12-04: Fakty o parafii tylko od właściciela (wycofane 2026-12-06)
- Kontekst: poza opisem właściciela nie ma materiałów o parafii ani o księdzu.
- Decyzja: nazwa parafii, godziny mszy, osoby i liczby wchodzą do projektu tylko z ustaleń właściciela; makiety i prototyp używają danych oznaczonych jako przykład.
- Skutki: pierwsze spotkanie z księdzem jest warunkiem decyzji o modułach (zadanie „Spotkaj się z księdzem”).
- Kto: agent

## 2026-12-04: Repozytorium lokalne na serwerze (wycofane 2026-12-06)
- Kontekst: hosting, klient i nazwa nie są jeszcze ustalone.
- Decyzja: git w folderze `~/projekty/aplikacja-parafialna`, bez GitHuba; repozytorium na GitHubie po decyzji o hostingu i kliencie.
- Skutki: odwracalne; przeniesienie na GitHub to jedno zadanie.
- Kto: agent

## 2026-12-04: Projekt modułowy z decyzją w każdym module (wycofane 2026-12-06)
- Kontekst: właściciel: projekt związany z księdzem i aplikacją dla użytkowników; budowa modułowa, decyzja w każdej strukturze; część rzeczy tworzona od razu (panel, księga).
- Decyzja: projekt w panelu w fazie „księga”, priorytet 2; dziesięć modułów M1–M10 i siedem spraw przekrojowych, każda z pytaniem w karcie i rekomendacją; agenci od razu robią prace bez decyzji (przegląd konkurencji, ochrona danych, architektura, makiety, pytania do księdza).
- Skutki: moduł wchodzi do budowy dopiero po odpowiedzi na swoje pytanie; etap MVP dostaje termin po pytaniu 7.
- Kto: właściciel
