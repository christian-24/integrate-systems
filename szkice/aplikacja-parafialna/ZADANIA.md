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
- [-] Zaprojektuj ekrany 1–7 i 9–11 w Figmie według design briefu (S2) | kto: ty | anulowano: 2026-12-06 | powód: układ wybrany z trzech wariantów i wdrożony w kodzie, zasady w docs/04-design-brief.md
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
- [x] Zastąp EnsureCreated migracjami EF Core (B1) | kto: agent | gdzie: chmura | kiedy: 2026-12-06 | czas: 10 | po: Połącz projekt w panelu
  poprawka: projekt połączony z repozytorium (karta ma github: christian-24/parafia-app); panel klonuje repozytorium przed startem, pracujesz w klonie na własnej gałęzi
  gotowe gdy: baza powstaje z migracji EF Core, EnsureCreated nie występuje w kodzie, dotnet build bez błędów
  materiał: docs/05-plan.md
  wynik: migracja początkowa backend/Parafia.Api/Migrations/20261206120000_InitialCreate.cs i snapshot backend/Parafia.Api/Migrations/AppDbModelSnapshot.cs (napisane ręcznie według modelu); backend/Parafia.Api/Program.cs uruchamia migracje przy starcie zamiast EnsureCreated; opis w docs/03-baza-danych.md (sekcja Migracje), status w docs/05-plan.md; sprawdzone 2026-12-06 na Macu: dotnet build bez błędów i ostrzeżeń, SQL z migracji identyczny z modelem (12 tabel, 8 indeksów)
  zostało: start API na działającej bazie PostgreSQL nie był jeszcze uruchomiony
  zmiany: praca w klonie repozytorium na gałęzi agenta: zrobione; EnsureCreated usunięte z kodu: zrobione
- [x] Zrób ekran instalacji na Androidzie i iPhonie (F1) | kto: agent | gdzie: chmura | kiedy: 2026-12-06 | czas: 20 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  poprawka: panel od 22:50 przepuszcza dotnet build, npm ci, npm run build, npm run lint i npm run zrzuty (Chromium działa na tym serwerze). Kod z poprzedniego uruchomienia jest napisany: zbuduj go, zrób i obejrzyj zrzuty, popraw błędy i wygląd, zakończ stanem [x].
  wynik: ekran „Dodaj do telefonu” prowadzi w 3 krokach osobno przez Androida i iPhone'a, a gdy Chrome na to pozwala, pokazuje przycisk „Zainstaluj aplikację”: frontend/src/pages/Instalacja.tsx, wejście ze Startu w frontend/src/pages/Start.tsx. Budowanie i zrzuty wszystkich ekranów bez błędów, zrzuty ekranu instalacji obejrzane (telefon, mały telefon z dużą czcionką, komputer)
  zostało: nazwy pozycji w menu telefonów są wpisane z pamięci, a sama instalacja nie była próbowana na prawdziwym Androidzie i iPhonie (zadanie D2)
  zmiany: budowanie i zrzuty: zrobione; instrukcja mówi, żeby otworzyć stronę w telefonie, a kroki pod przyciskiem mają tytuł „Jeśli przycisk nie zadziała”; stary ekran „Więcej” wyłączony, a zgoda przy logowaniu wskazuje „Moje konto”
  gotowe gdy: ekran instalacji prowadzi przez Android i iPhone w układzie z docs/04-design-brief.md; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/04-design-brief.md

## Etap: Moduły główne
termin: 2026-12-10

- [x] Zrób ogłoszenia w panelu: dodawanie, edycja, publikacja z datą (O1) | kto: agent | kiedy: 2026-12-03
- [x] Dodaj Web Push: VAPID, zapis subskrypcji, wysyłka przy publikacji (P1) | kto: agent | gdzie: chmura | kiedy: 2026-12-06 | czas: 15 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  poprawka: panel od 22:50 przepuszcza dotnet build, npm ci, npm run build, npm run lint i npm run zrzuty (Chromium działa na tym serwerze). Kod z poprzedniego uruchomienia jest napisany: zbuduj go, zrób i obejrzyj zrzuty, popraw błędy i wygląd, zakończ stanem [x]. Przywróć plik .env.example dokładnie do wersji z gałęzi main (git diff main -- .env.example ma być pusty), bo panel nie scala zmian w plikach .env*; nazwy nowych zmiennych (VAPID) opisz bez wartości w docs/02-architektura.md.
  gotowe gdy: publikacja ogłoszenia wysyła powiadomienie do zapisanych subskrypcji, parafianin włącza je jednym przyciskiem (próba na prawdziwym telefonie jest w zadaniu D2); dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/01-produkt.md
  wynik: parafianin włącza powiadomienia jednym przyciskiem na ekranie Ogłoszenia, bez logowania: frontend/src/components/AnnouncementNotifications.tsx. Ksiądz ma przy ogłoszeniu pole „Wyślij powiadomienie przy publikacji”: frontend/src/pages/admin/AdminOgloszenia.tsx. Zapis urządzeń i wysyłka, także dla ogłoszeń zaplanowanych: backend/Parafia.Api/Endpoints/PushEndpoints.cs, backend/Parafia.Api/Services/AnnouncementPushWorker.cs, backend/Parafia.Api/Services/WebPush.cs. Opis zmiennych VAPID: docs/02-architektura.md. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: żadne powiadomienie nie zostało jeszcze naprawdę wysłane ani odebrane, bo na serwerze nie ma bazy, kluczy VAPID i telefonu; włączenie, zapis i wysyłka są do sprawdzenia w zadaniu D2
  zmiany: budowanie i zrzuty: zrobione, zrzuty Ogłoszeń i formularza obejrzane; .env.example jak w main, zmienne VAPID opisane w docs/02-architektura.md: zrobione; poprawione błędy: ekran pamięta włączone powiadomienia, zaległe ogłoszenia (ponad dobę) nie są rozsyłane, wyczyszczenie daty zaplanowanego ogłoszenia publikuje je od razu
- [x] Zrób porządek mszy: szablon tygodniowy i wyjątki w panelu (M1) | kto: agent | gdzie: chmura | kiedy: 2026-12-06 | czas: 15 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  gotowe gdy: ksiądz ustawia szablon tygodnia i wyjątek w panelu, parafianin widzi porządek mszy bez logowania; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/01-produkt.md
  poprawka: Poprzednie uruchomienie przerwał restart panelu (2026-12-06 22:50). Twoja dotychczasowa praca jest na gałęzi agent/2026-12-06-zrob-porzadek-mszy-szablon-tygodniowy-i: sprawdź ją (git log, git diff) i dokończ zadanie.
  wynik: ksiądz ustawia w panelu stały tydzień i wyjątki (inne godziny albo dzień bez mszy, z dopiskiem): frontend/src/pages/admin/AdminMsze.tsx, backend/Parafia.Api/Endpoints/AdminMassEndpoints.cs, backend/Parafia.Api/Services/MassSchedule.cs. Parafianin widzi godziny i dopisek w kalendarzu bez logowania: frontend/src/components/DaySheet.tsx. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie nie był sprawdzony (na serwerze jej nie ma, zrzuty działają na przykładowych danych); godziny mszy są przykładowe, prawdziwe wpisze ksiądz w panelu
  zmiany: praca z przerwanego uruchomienia sprawdzona i dokończona: zrobione; dodany ekran w panelu i informacja o wyjątku w kalendarzu; na ekranie instalacji tekst mieści się na małym telefonie z dużą czcionką, bo blokował zrzuty bez błędów
- [x] Zrób intencje: zgłoszenie, akceptacja i odrzucenie, „Moje intencje” (M2) | kto: agent | gdzie: chmura | kiedy: 2026-12-06 | czas: 20 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: parafianin zgłasza intencję na wolny termin z kalendarza i widzi jej status w „Moje intencje” i w panelu dnia: frontend/src/pages/Intencja.tsx, frontend/src/pages/MojeIntencje.tsx, frontend/src/components/DaySheet.tsx. Ksiądz ma listę do akceptacji na starcie panelu i ekran z przyciskami Akceptuj i Odrzuć: frontend/src/pages/admin/AdminHome.tsx, frontend/src/pages/admin/AdminIntencje.tsx. Limit terminu pilnuje serwer, odrzucenie zwalnia termin: backend/Parafia.Api/Endpoints/IntentionEndpoints.cs. Budowanie i zrzuty bez błędów, zrzuty intencji obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie i dwa zgłoszenia na ten sam termin w tej samej chwili nie były sprawdzone na żywo (na serwerze nie ma bazy, zrzuty działają na przykładowych danych); parafianin nie dostaje powiadomienia o decyzji księdza, widzi ją w aplikacji
  gotowe gdy: dwie osoby nie zajmą tego samego terminu ponad limit, odrzucenie zwalnia termin, ksiądz widzi listę do akceptacji na starcie panelu; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/01-produkt.md
- [x] Zrób kolędę: dni i ulice w panelu (K1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 10 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz dodaje, zmienia i usuwa w panelu dni kolędy z listą ulic i dopiskiem (np. godzina): frontend/src/pages/admin/AdminKolenda.tsx, backend/Parafia.Api/Endpoints/AdminKolendaEndpoints.cs. Parafianin widzi plan bez logowania na ekranie Kolęda i w kalendarzu: frontend/src/pages/Kolenda.tsx, frontend/src/components/DaySheet.tsx. Budowanie i zrzuty bez błędów, zrzuty kolędy obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie nie był sprawdzony (na serwerze jej nie ma, zrzuty działają na przykładowych danych); dni i ulice są przykładowe, prawdziwe wpisze ksiądz w panelu
  gotowe gdy: ksiądz wpisuje dni i ulice kolędy w panelu, parafianin widzi plan bez logowania; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/01-produkt.md
- [x] Dodaj przypomnienie push o kolędzie dla ulicy o 18:00 dzień wcześniej (K2) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 10 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: parafianin wybiera ulicę na ekranie Kolęda i włącza, zmienia albo wyłącza przypomnienie, bez logowania: frontend/src/components/KolendaReminder.tsx, frontend/src/pages/Kolenda.tsx. Dzień wcześniej o 18:00 serwer wysyła powiadomienie tylko do telefonów z ulicą z tego dnia: backend/Parafia.Api/Services/KolendaReminderWorker.cs, backend/Parafia.Api/Endpoints/PushEndpoints.cs. Ogłoszenia i kolędę włącza się osobno. Budowanie i zrzuty bez błędów, zrzuty kolędy obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: żadne przypomnienie nie zostało jeszcze naprawdę wysłane ani odebrane, a zapis ulicy w prawdziwej bazie nie był sprawdzony (na serwerze nie ma bazy, kluczy do powiadomień i telefonu); do sprawdzenia w zadaniu D2
  gotowe gdy: przypomnienie wysyła się tylko do subskrypcji z wybraną ulicą, bez logowania (próba na prawdziwym telefonie jest w zadaniu D2); dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Dodaj nekrolog w panelu (N1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 10 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz dodaje, zmienia i usuwa w panelu nekrolog (imię i nazwisko, data śmierci, dzień i godzina pogrzebu, notatka): frontend/src/pages/admin/AdminNekrolog.tsx, backend/Parafia.Api/Endpoints/AdminObituaryEndpoints.cs. Parafianin widzi go od razu bez logowania na ekranie Nekrolog, a pogrzeb także w kalendarzu: frontend/src/pages/Nekrolog.tsx. Budowanie i zrzuty bez błędów, zrzuty nekrologu obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie nie był sprawdzony (na serwerze jej nie ma, zrzuty działają na przykładowych danych)
  gotowe gdy: ksiądz dodaje nekrolog (imię i nazwisko, data śmierci, data i godzina pogrzebu, notatka), parafianin go widzi; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Dodaj kontakt i godziny kancelarii z panelu (C1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 5 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz wpisuje w panelu telefon i godziny kancelarii (kafel „Kontakt i kancelaria”): frontend/src/pages/admin/AdminKontakt.tsx, backend/Parafia.Api/Endpoints/AdminContactEndpoints.cs. Parafianin widzi je od razu bez logowania na ekranie Kontakt, a przycisk „Zadzwoń” ma numer z panelu: frontend/src/pages/Kontakt.tsx. Budowanie i zrzuty bez błędów, zrzuty kontaktu obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie i połączenie z prawdziwego telefonu nie były sprawdzone (na serwerze ich nie ma, zrzuty działają na przykładowych danych); godziny są przykładowe, a prawdziwy numer i godziny wpisze ksiądz w panelu
  gotowe gdy: przycisk „Zadzwoń” działa, godziny kancelarii pochodzą z panelu; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Sprawdź ekrany parafianina w Chromium i popraw wygląd (UI1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 10
  wykonawca: tylko claude
  wynik: ekrany parafianina obejrzane i poprawione w 3 rundach (po zalogowaniu, bez logowania, z pustymi danymi, po kliknięciach). Większe teksty, przyciski w kolorze sekcji, konto i logowanie na fioletowo, strzałki przy ogłoszeniach, dzień tygodnia w kolędzie, „Usuń konto” z dala od „Wyloguj”, stałe miejsce na wczytywane treści: frontend/src/index.css, frontend/src/pages/. Zrzuty wykrywają teraz skakanie treści i mają tryb pustych danych: frontend/scripts/zrzuty.mjs. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: wygląd nie był sprawdzony na prawdziwym telefonie ani z osobą 65+; na Androidzie przycisk „Zainstaluj aplikację” może pojawić się z opóźnieniem i przesunąć instrukcję instalacji
  cel: Ekrany parafianina są czytelne dla osoby 65+, każda sekcja odróżnia się od innych, nic nie skacze.
  gotowe gdy: wszystkie ekrany parafianina obejrzane na zrzutach z npm run zrzuty (także po kliknięciach, bez logowania i z pustymi danymi), poprawione w 2–3 rundach według docs/04-design-brief.md; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/04-design-brief.md

## Etap: Reszta modułów
termin: 2026-12-16

- [x] Zrób grupy: tworzenie, członkowie po numerze, opiekun (G1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 15 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz tworzy w panelu grupę, dodaje osoby po numerze telefonu (także bez konta), wybiera opiekunów, zmienia nazwę i usuwa: frontend/src/pages/admin/AdminGrupy.tsx, frontend/src/pages/admin/AdminGrupa.tsx, backend/Parafia.Api/Endpoints/AdminGroupEndpoints.cs. Parafianin widzi swoje grupy w „Moje konto”: frontend/src/pages/Konto.tsx. Zgoda zapisuje się teraz dopiero po jej zaznaczeniu, a nie przy samym kodzie SMS: backend/Parafia.Api/Endpoints/AuthEndpoints.cs. Budowanie i zrzuty bez błędów, zrzuty grup obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie i pierwsze logowanie osoby dodanej przez księdza nie były sprawdzone (na serwerze nie ma bazy ani SMS, zrzuty działają na przykładowych danych); opiekun jest na razie tylko oznaczony, pisanie ogłoszeń do grupy należy do zadania O2
  gotowe gdy: ksiądz tworzy grupę, dodaje osobę po numerze telefonu i nadaje jej rolę opiekuna; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Dodaj ogłoszenia dla grupy i osoby z push (O2) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 10 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz wybiera w ogłoszeniu, do kogo ono jest: wszyscy, grupa albo jedna osoba po numerze telefonu: frontend/src/components/AnnouncementEditor.tsx, frontend/src/components/RecipientField.tsx. Opiekun pisze do swojej grupy z ekranu Ogłoszenia: frontend/src/pages/GrupaOgloszenia.tsx. Ogłoszenie grupowe widzą tylko zalogowane osoby z grupy, osobiste tylko adresat, i tylko do nich idzie powiadomienie: backend/Parafia.Api/Endpoints/AnnouncementEndpoints.cs, backend/Parafia.Api/Services/AnnouncementPushWorker.cs. Budowanie i zrzuty bez błędów, zrzuty ogłoszeń obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: widoczność ogłoszeń sprawdzona na zrzutach z przykładowymi danymi, a nie w prawdziwej bazie; żadne powiadomienie grupowe ani osobiste nie zostało jeszcze naprawdę wysłane (na serwerze nie ma bazy, kluczy do powiadomień i telefonu); do sprawdzenia w zadaniu D2
  gotowe gdy: ogłoszenie grupowe jest niewidoczne poza grupą; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Dodaj motto dnia: wpisy na tydzień (T1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 5 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz wpisuje w panelu (kafel „Myśl na dziś”) myśli na 7 dni naraz, do 8 tygodni naprzód, z nieobowiązkowym źródłem: frontend/src/pages/admin/AdminMotto.tsx, backend/Parafia.Api/Endpoints/AdminMottoEndpoints.cs. Parafianin widzi na Starcie myśl na dany dzień bez logowania, a w dniu bez wpisu sekcji nie ma: frontend/src/pages/Start.tsx. Budowanie i zrzuty bez błędów, zrzuty motta obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie nie był sprawdzony (na serwerze jej nie ma, zrzuty działają na przykładowych danych)
  gotowe gdy: ksiądz wpisuje motta na tydzień, a dzień bez wpisu nie pokazuje sekcji; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Dodaj wygląd parafii: logo, kolor, ikona z panelu (W1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 10 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: ksiądz zmienia w panelu (kafel „Wygląd”) nazwę parafii, logo, kolor i ikonę aplikacji, z podglądem przed zapisem: frontend/src/pages/admin/AdminWyglad.tsx, frontend/src/lib/brand.ts. Ikona to krzyż w kolorze parafii, logo albo własny obraz, a za jasnego koloru nie da się zapisać. Zapis obrazów oraz nazwa, kolor i ikona przy instalacji w telefonie: backend/Parafia.Api/Endpoints/AppearanceEndpoints.cs. Budowanie i zrzuty bez błędów, zrzuty wyglądu obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: zapis w prawdziwej bazie oraz nowa ikona na prawdziwym Androidzie i iPhonie nie były sprawdzone (na serwerze ich nie ma, zrzuty działają na przykładowych danych), do sprawdzenia w zadaniu D2; obecne logo ma tylko około 180 pikseli, więc jako ikona będzie trochę nieostre, warto poprosić parafię o większy plik
  gotowe gdy: nazwa, logo, kolor i ikona aplikacji zmieniają się z panelu; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Dodaj RODO: klauzula, polityka prywatności, eksport danych, AuditLog (R1) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 15 | po: Połącz projekt w panelu
  wykonawca: tylko claude
  wynik: klauzula informacyjna jest przy logowaniu i na początku polityki prywatności, którą widać bez konta: frontend/src/components/PrivacyClause.tsx, frontend/src/pages/Prywatnosc.tsx. Parafianin widzi w „Moje dane” wszystko, co aplikacja o nim ma, pobiera to w pliku i poprawia imię albo ulicę: frontend/src/pages/MojeDane.tsx. Usunięcie konta kasuje jego dane i wylogowuje też inne telefony: backend/Parafia.Api/Endpoints/PrivacyEndpoints.cs. Ksiądz ma w panelu kafel „Ochrona danych” z danymi administratora i historią, kto otwierał albo zmieniał dane: frontend/src/pages/admin/AdminDane.tsx, backend/Parafia.Api/Services/Audit.cs. Budowanie i zrzuty bez błędów, zrzuty nowych ekranów obejrzane. Wybory do przejrzenia: docs/07-do-potwierdzenia.md
  zostało: treść klauzuli i polityki napisał agent bez prawnika, przed startem powinien ją przeczytać prawnik albo inspektor ochrony danych z kurii; pełną nazwę i adres parafii ksiądz musi wpisać w panelu, zanim zalogują się parafianie; historia dostępu, usunięcie konta i pobranie pliku nie były sprawdzone w prawdziwej bazie ani na telefonie (na serwerze ich nie ma, zrzuty działają na przykładowych danych), do sprawdzenia w zadaniu D2; kopia poza serwerem (D3) ma usuwać pliki starsze niż 30 dni, bo tak obiecuje polityka
  gotowe gdy: jest klauzula informacyjna, polityka prywatności, eksport danych i usunięcie konta, a dostęp do danych trafia do AuditLog; dotnet build, npm run build i npm run zrzuty bez błędów, zrzuty obejrzane; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
- [x] Sprawdź panel księdza i całą aplikację w Chromium, popraw i zbierz listę do potwierdzenia (UI2) | kto: agent | gdzie: chmura | kiedy: 2026-12-07 | czas: 15
  wykonawca: tylko claude
  wynik: lista spraw jest ułożona od najważniejszej, wystarczy przeczytać 12 punktów z części 1: docs/07-do-potwierdzenia.md. Panel i ekrany parafianina sprawdzone na zrzutach w 3 rundach, także formularze, błędy, puste dane i brak internetu. Start panelu ma „Dodaj ogłoszenie” i „Dodaj nekrolog”, które od razu otwierają formularz, oraz kafle z ikonami: frontend/src/pages/admin/AdminHome.tsx. Po publikacji, zmianie i usunięciu ogłoszenia jest potwierdzenie: frontend/src/components/AnnouncementEditor.tsx. Logowanie mówi, co jest nie tak (zły kod, limit SMS, brak połączenia): frontend/src/pages/Logowanie.tsx. Bez internetu widać ostatnio pobrane treści dla wszystkich, a chwilowy brak sieci nie wygląda już jak wylogowanie: frontend/src/lib/useData.ts, frontend/src/sw.ts. Budowanie i zrzuty bez błędów
  zostało: otwarcie zainstalowanej aplikacji w trybie samolotowym nie było sprawdzone na telefonie (do sprawdzenia w zadaniu D2); zapis w prawdziwej bazie, SMS i powiadomienia też nie były sprawdzone, bo na serwerze ich nie ma, a lista prób jest w części 2 dokumentu; przed zalogowaniem pierwszego parafianina prawnik albo kuria powinni przeczytać klauzulę, a ksiądz wpisać prawdziwe dane parafii
  cel: Właściciel dostaje działającą całość i jedną krótką listę spraw do potwierdzenia.
  gotowe gdy: panel księdza i ekrany parafianina obejrzane na zrzutach z npm run zrzuty (także formularze i błędy), poprawione w 2–3 rundach; docs/07-do-potwierdzenia.md uporządkowane od najważniejszej sprawy; kończy się stanem [x] bez odbioru (CLAUDE.md, „Praca bez czekania na właściciela”)
  materiał: docs/04-design-brief.md, docs/01-produkt.md
- [ ] Przejrzyj interfejs i zleć poprawki agentowi ui-review (U1) | kto: ty | kiedy: 2026-12-16 | czas: 180 | po: Zrób grupy, Dodaj wygląd parafii
  gotowe gdy: poprawki z przeglądu są zrobione albo mają powód w wyniku
  materiał: docs/04-design-brief.md
  materiał: docs/07-do-potwierdzenia.md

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

- [!] Przygotuj plakat z kodem QR i jednostronicową instrukcję PDF dla księdza | kto: agent | gdzie: chmura | kiedy: 2026-12-17 | czas: 15 | po: Połącz projekt w panelu | blokada: adres subdomeny parafii nie jest jeszcze znany (czeka na D1), więc kod QR prowadzi na adres testowy
  gotowe gdy: plakat z kodem QR do subdomeny i instrukcja PDF na jedną stronę są w repozytorium
  wynik: plakat A4 z kodem QR i 3 krokami instalacji (docs/oddanie/plakat.pdf) oraz instrukcja dla księdza na jedną stronę A4 z kodem QR do panelu (docs/oddanie/instrukcja.pdf), podglądy PNG obok; adres wpisuje się w jednym miejscu (docs/oddanie/adres.js), opis w docs/oddanie/README.md
  zostało: oba pliki mają adres testowy i czerwony pasek „WZÓR, nie drukować”; po podaniu subdomeny trzeba je wygenerować jeszcze raz; kodów nikt jeszcze nie zeskanował telefonem (na serwerze nie było czym ich odczytać), warto to zrobić na adresie testowym już teraz
  następne: Wstaw subdomenę parafii do plakatu i instrukcji i wygeneruj PDF | kto: agent | kiedy: 2026-12-18
- [ ] Przekaż księdzu link, plakat i instrukcję | kto: ty | kiedy: 2026-12-18 | czas: 30 | po: Przetestuj na Androidzie i iPhonie, Przygotuj plakat
  gotowe gdy: plakat z kodem QR do subdomeny i instrukcja PDF na jedną stronę są w repozytorium
  materiał: docs/oddanie/plakat.pdf
  materiał: docs/oddanie/instrukcja.pdf
  materiał: docs/oddanie/README.md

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
- [x] Rozwiąż konflikt scalania agent/2026-12-06-zrob-ekran-instalacji-na-androidzie-i-ip | kto: claude | gdzie: chmura | kiedy: 2026-12-06
  cel: Gałąź agent/2026-12-06-zrob-ekran-instalacji-na-androidzie-i-ip nie scala się automatycznie z main (konflikt w: frontend/src/App.tsx, frontend/src/components/Icon.tsx, HEAD and modified in agent/2026-12-06-zrob-ekran-instalacji-na-androidzie-i-ip. Version agent/2026-12-06-zrob-ekran-instalacji-na-androidzie-i-ip of frontend/src/pages/Wiecej.tsx left in tree.). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-12-06-zrob-ekran-instalacji-na-androidzie-i-ip
  wynik: Zachowano obie wersje tras i ikon w frontend/src/App.tsx i frontend/src/components/Icon.tsx oraz ekran frontend/src/pages/Wiecej.tsx.
  zostało: Weryfikacja wizualna ekranów Więcej i Instalacja. Środowisko blokuje uruchomienie lokalnego serwera do zrzutów.
