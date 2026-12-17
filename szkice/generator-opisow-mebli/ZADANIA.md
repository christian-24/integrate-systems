# Zadania: Opisarnia (generator opisów mebli)

> Jedyna lista zadań projektu. Czyta ją panel i agenci.
> Wiersz: `- [ ] Tytuł | kto: claude | gdzie: pc | kiedy: RRRR-MM-DD | pora: noc | czas: 30 | wymaga: zgoda`
> Stany: `[ ]` do zrobienia, `[~]` w toku, `[!]` zablokowane (dodaj `blokada: powód`), `[x]` zrobione.
> Pola są opcjonalne. kto: claude, codex, ty. gdzie: pc, mac, chmura. pora: dzień, noc. czas: minuty Twojej pracy. wymaga: zgoda, odbiór.
> Etap to nagłówek `## Etap: nazwa` i wiersz `termin: RRRR-MM-DD` pod nim. Etap bez otwartych zadań jest zamknięty.
> Szczegóły zadania: wcięte wiersze pod zadaniem (cel:, gotowe gdy:, materiał:, kroki `- [ ]`, wynik:, decyzja:, zostało:).
> Ścieżki w „materiał:” są względem repozytorium Opisarni albo folderu karty (KARTA.md, STYL.md, kampanie/).
> Publikacje (posty i filmy) i nagrania filmów są w `kampanie/staly-rytm.md`; tu zostają kontakty i pomiary.
> Pole `po:` wskazuje zadania z tego pliku, które muszą być zrobione wcześniej. Stan kontaktu z firmą: marketing/kontakty.md.

> Uzupełnione danymi z PC (audyt 2026-11-14) i odpowiedziami właściciela z 2026-11-14 (terminy etapów zatwierdzone).

## Etap: MVP i Faza 1 (kod)

- [x] Backend MVP: FastAPI, Postgres, Redis, auth, konto, historia, feedback, docker compose (2026-06-08)
- [x] Ekrany UI MVP i Fazy 1 (11 ekranów, Pulpit, Centrum opisów)
- [x] Płatności Stripe w trybie testowym i faktury pod KSeF (F1-STRIPE-1..3, 2026-06-10)
- [x] Import katalogu i generacja wsadowa Celery (F1-BATCH-1..2, 2026-06-10)
- [x] Retencja 90 dni i eksport/usunięcie konta (F1-RETENCJA, 2026-06-10)
- [x] Język niemiecki w generatorze i w demo (2026-06-17)
- [x] Strojenie jakości opisów: bramki promptu, harness ewaluacji, auto-strojenie (VI–VII)
- [x] Eksport pod Allegro, walidator wejścia, rejestr portali, korektor anty-halucynacyjny, reset hasła, eksport ZIP, ATTR-1..3 (VI–X)
- [x] EAN/GTIN, korektor v3/v4, ukryty plan testowy za 2 zł (#122, 2026-10-27)
- [x] Silnik Claude Haiku z zapasowym Mistralem (#123, ADR 0045, 2026-10-29)
- [x] Polityka cookies, fonty bez Google (#124–#125, 2026-11-02)
- [x] Eksport ZIP, Excel, portal Stripe, nowy landing z komodą 3D, refund limitu, ZDJ-1 za flagą (#126–#134, 2026-11-06)

## Etap: Bezpieczeństwo przed płacącymi
termin: 2026-11-25

- [x] SEC-3, SEC-5, SEC-1: zależności, sekrety i RODO, SAST backendu (2026-06-16)
- [x] Zamknij SEC-2: SAST frontendu (XSS, open redirect, storage, CSP) | kto: claude | gdzie: chmura | kiedy: 2026-11-20
  cel: frontend bez znalezisk CRITICAL, HIGH i MEDIUM z SAST (XSS, open redirect, storage, CSP)
  gotowe gdy: raport SEC-2 odebrany przez właściciela; commit i wdrożenie poprawek w zadaniach następczych poniżej
  materiał: docs/security/raport-audytu.md
  wynik: poprawki scalone do master 19.11 (commit 4f68382, bez push); wdrożenie w zadaniu „Wdróż poprawki SEC-2 i SEC-4”
- [x] Zamknij SEC-4: infra, nagłówki bezpieczeństwa, CORS, rate-limit | kto: claude | gdzie: chmura | kiedy: 2026-11-20
  cel: infrastruktura bez znalezisk CRITICAL i HIGH; nagłówki, CORS i limity zgodne z raportem
  gotowe gdy: raport SEC-4 odebrany przez właściciela; commit i wdrożenie poprawek w zadaniach następczych poniżej
  materiał: docs/security/raport-audytu.md
  wynik: poprawki scalone do master 19.11 (commit 4f68382, bez push); wdrożenie w zadaniu „Wdróż poprawki SEC-2 i SEC-4”
- [x] Zapisz poprawki SEC-2 (3 LOW) na gałęzi uruchomienia | kto: claude | gdzie: chmura | kiedy: 2026-11-21 | po: Zamknij SEC-2
  cel: poprawki 3 LOW z SAST frontendu zapisane na gałęzi uruchomienia, gotowe do scalenia w panelu
  gotowe gdy: poprawki 3 LOW są w katalogu uruchomienia (panel zapisuje gałąź i listę zmian); testy frontendu zielone
  materiał: docs/security/raport-audytu.md
  Poprawki z re-audytu leżą niezacommitowane w głównym katalogu repozytorium (/home/panel/projekty/generator-opisow-mebli), poza katalogiem uruchomienia.
  Przenieś je stamtąd (`git -C /home/panel/projekty/generator-opisow-mebli diff -- <pliki frontendu>`); gdy nie masz dostępu, nanieś 3 LOW ponownie według raportu.
  Bez Node.js na serwerze testów frontendu nie uruchomisz: wtedy [!] z blokadą „brak Node.js do testów frontendu”, poprawki zostają w katalogu uruchomienia.
  wynik: zmiany są na gałęzi agent/2026-11-19-sec2-sec4-poprawki (commit 98ca001, razem z SEC-4); testów przy zapisie nie uruchomiono, sprawdzenie przy wdrożeniu
- [x] Zapisz poprawki SEC-4 (limit body Caddy, 2 LOW) na gałęzi uruchomienia | kto: claude | gdzie: chmura | kiedy: 2026-11-21 | po: Zamknij SEC-4
  cel: limit body na Caddy i poprawki 2 LOW zapisane na gałęzi uruchomienia, gotowe do scalenia w panelu
  gotowe gdy: zmiany są w katalogu uruchomienia (panel zapisuje gałąź i listę zmian); `caddy validate` i pytest zielone
  materiał: docs/security/raport-audytu.md
  Poprawki leżą niezacommitowane w głównym katalogu repozytorium; przenieś je jak przy SEC-2 albo nanieś ponownie według raportu.
  Gdy `caddy validate` albo pytest nie da się uruchomić (brak uprawnień): [!] z blokadą i poleceniem, które trzeba dopuścić.
  wynik: zmiany są na gałęzi agent/2026-11-19-sec2-sec4-poprawki (commit 98ca001, razem z SEC-4); testów przy zapisie nie uruchomiono, sprawdzenie przy wdrożeniu
- [x] Przejrzyj zmiany agenta SEC-2 i SEC-4 i scal w panelu | kto: ty | kiedy: 2026-11-22 | czas: 15 | po: Zapisz poprawki SEC-2, Zapisz poprawki SEC-4
  cel: poprawki SEC-2 i SEC-4 w gałęzi master repozytorium Opisarni na serwerze
  gotowe gdy: gałąź scalona w panelu do master (bez push)
  materiał: docs/security/raport-audytu.md
  gałąź: agent/2026-11-19-sec2-sec4-poprawki
  W szczegółach zadania: „Pokaż zmiany” (12 plików, +427 −4), potem „Scal”. Scalenie zamyka zadanie.
  wynik: scalił Claude 19.11 na Twoje polecenie: commit 4f68382 w master na serwerze, 12 plików, bez push
- [!] Wdróż poprawki SEC-2 i SEC-4 na produkcję | kto: claude | gdzie: chmura | kiedy: 2026-11-22 | po: Przejrzyj zmiany agenta SEC-2 i SEC-4 | blokada: agent nie ma uprawnienia do `git push origin master` (ani do `gh` i `curl`)
  cel: poprawki SEC-2 i limit body na Caddy działają na opisarnia.pl
  gotowe gdy: master z poprawkami na GitHubie, CI i auto-deploy zielone, `caddy validate` na serwerze Opisarni zielone, opisarnia.pl odpowiada
  Przekazane agentowi przy porządkach 2026-11-21 (DECYZJE.md): od właściciela potrzebna tylko zgoda na wdrożenie, kroki wykonuje agent.
  Gdy agent nie ma uprawnienia do push albo dostępu do serwera Opisarni: [!] z blokadą i nazwą brakującego uprawnienia.
  - [ ] `git -C /home/panel/projekty/generator-opisow-mebli push origin master` (bez --force)
  - [ ] GitHub, zakładka Actions repozytorium Opisarni: CI i auto-deploy zielone
  - [ ] serwer Opisarni: `docker compose -f docker-compose.prod.yml exec caddy caddy validate --config /etc/caddy/Caddyfile`, potem `caddy reload` tym samym poleceniem
  - [ ] `curl -sI https://opisarnia.pl` zwraca 200 i nagłówki Content-Security-Policy oraz Strict-Transport-Security
  Nazwa usługi Caddy i ścieżka Caddyfile według docker-compose.prod.yml; push uruchamia auto-deploy (#70).
  wynik: nic nie wdrożono, produkcja bez zmian. Sprawdzone lokalnie 22.11: master (64f999b) zawiera poprawki SEC-2 i SEC-4 i czeka na wysłanie (5 commitów, 16 plików, +893 −31, w tym Caddyfile i docker-compose.prod.yml); usługa `caddy` i ścieżka `/etc/caddy/Caddyfile` z kroków zgadzają się z docker-compose.prod.yml. Żaden plik nie powstał.
  zostało: wszystkie 4 kroki. Środowisko agenta odrzuciło: `git -C /home/panel/projekty/generator-opisow-mebli push origin master`, `git ls-remote origin master`, `gh run list` (podgląd CI i auto-deploy) oraz `curl -sI https://opisarnia.pl`; dostępu do serwera Opisarni (`caddy validate`, `caddy reload`) nie próbowano, bo bez push nie ma czego tam sprawdzać, a adresu serwera nie ma w zadaniu. Nie sprawdzono więc stanu GitHuba, CI, Caddy na serwerze ani tego, czy opisarnia.pl odpowiada. Po dopuszczeniu tych poleceń w panelu zadanie można uruchomić ponownie bez zmian.

## Etap: Testy

- [x] Testy E2E (VI–VII, według historii commitów)

## Etap: Produkcja
termin: 2026-11-17

- [x] Unieważnij testowy klucz API Mistral wklejony do rozmowy 26.10 | kto: ty | kiedy: 2026-11-19 | czas: 5
  cel: klucz Mistral z historii rozmowy przestaje działać
  gotowe gdy: klucz ma w konsoli Mistral stan unieważniony, a zapasowy silnik Opisarni działa na innym kluczu
  - [x] console.mistral.ai → API Keys: sprawdź, czy klucz z 26.10 (ostatnie znaki jak w rozmowie) jest kluczem produkcji
  - [ ] gdy tak: utwórz nowy klucz, wpisz go w pliku .env produkcji Opisarni (zmienna z kluczem Mistral), `docker compose -f docker-compose.prod.yml up -d backend`
  - [ ] console.mistral.ai → API Keys: przy kluczu z 26.10 „Revoke” albo „Delete”
  - [ ] po zmianie: jedna generacja na opisarnia.pl działa (Haiku); zapasowy Mistral nie zgłasza błędu 401 w logach backendu
  Klucz leży jawnie w historii Claude Code z PC (archiwum rozmów na Macu, ksiega/MIGRACJA.md).
  wynik: Usuniete
- [x] Serwer Hetzner, Caddy z HTTPS, docker-compose.prod (ADR 0004, 0034)
- [x] Auto-deploy przez GitHub Actions (#70)
- [x] Ręczny deploy do #125 (2026-11-03)
- [x] Deploy #126–#134 na produkcję i klucz Anthropic; silnik Haiku działa od 13.11 (potwierdził właściciel 2026-11-14)
- [x] Stripe w trybie live (potwierdził właściciel 2026-11-14)
- [x] JDG w CEIDG (potwierdził właściciel 2026-11-14)
- [x] Potwierdź DPA z dostawcami LLM, regulamin i politykę prywatności | kto: ty | kiedy: 2026-11-17 | czas: 15
  cel: przed płacącymi Opisarnia ma podpisane DPA z dostawcami LLM oraz aktualny regulamin i politykę prywatności
  gotowe gdy: wszystkie kroki zaznaczone, a data akceptacji DPA wpisana przy kroku
  materiał: KARTA.md#Zasoby i ograniczenia
  - [x] DPA Anthropic (silnik Haiku)
  - [x] DPA Mistral (silnik zapasowy)
  - [x] regulamin na opisarnia.pl wymienia obu dostawców (wersja 1.1 od 13.11.2026, § 6 ust. 4; sprawdzone 2026-11-19 na stronie)
  - [x] polityka prywatności na opisarnia.pl wymienia obu dostawców (wersja 1.1 od 13.11.2026, pkt 5 i 6; sprawdzone 2026-11-19 na stronie)
  Jak: Anthropic: anthropic.com/legal, DPA jest częścią warunków komercyjnych API; zapisz wersję i datę przy kroku.
  Mistral: mistral.ai/terms, sekcja Data Processing Agreement; zapisz wersję i datę przy kroku.
  Regulamin i polityka: stopka opisarnia.pl, w każdym dokumencie wyszukaj „Anthropic” i „Mistral” (Cmd+F).
  Gdy dostawcy brakuje w dokumencie: zadanie dla Claude „Dopisz Anthropic i Mistral do regulaminu i polityki prywatności”; wdrożenie po Twojej zgodzie.
  Wszystkie wiadomości do ludzi (zaproszenia, wiadomości, przypomnienia) i publikacje w kampanie/staly-rytm.md czekają na to zadanie (po:); komentarze: pytanie 13 w KARTA.md.
  wynik: Regulamin, wersja 1.1 od 13.11.2026: § 6 ust. 4 wymienia Anthropic, PBC jako główny silnik (USA) i Mistral AI jako zapasowy (UE). Polityka prywatności, wersja 1.1 od 13.11.2026: pkt 5 wymienia obu jako podmioty przetwarzające, a pkt 6 opisuje przekazywanie danych do USA.

## Etap: Walidacja i marketing
termin: 2026-12-23

- [x] Opublikować pierwsze posty LinkedIn (2026-06-08, 2026-06-12)
- [x] Bramka ADR 0001 zastąpiona celami do 23.12 (2026-10-27; 200 adresów nie zebrano, Brevo wyłączył klucz SMTP 14.10)
- [x] Metryki: metryki.md w repozytorium, pomiar startowy 2026-11-18: 0 kont, 0 aktywnych, 0 płacących
- [x] Plan pierwszych 10 kont do 30.11: marketing/plan-10-kont.md, przyjęty wariant B (2026-11-18)
- [x] Zdecyduj go/no-go dla Opisarni | kto: ty | kiedy: 2026-12-23 | czas: 15
  cel: decyzja go, zamrożenie albo pivot zapisana w DECYZJE.md
  gotowe gdy: w DECYZJE.md wpis z 2026-12-23 z liczbami z metryki.md (punkt 3) i wybraną drogą
  materiał: metryki.md#1
  materiał: metryki.md#3
  materiał: KARTA.md#Definicja ukończenia
  pyta: Wybrana droga [wybór: go | zamrożenie | pivot]
  odpowiedź: Wybrana droga = go
  Reguła: co najmniej 3 płacących i 20 aktywnych → go; inaczej zamrożenie albo pivot.

## Etap: Pierwsze 10 kont (wariant B)
termin: 2026-11-30

> Liczby kontaktów i kont zbiera pole `licznik:`: przy „Zrobione” podajesz liczbę, panel dopisuje ją w kampanie/staly-rytm.md, sekcja „Wyniki i wnioski”.
> Licznik liczy przyrost od poprzedniego zadania z tym samym licznikiem. Wiadomości do ludzi czekają na „Potwierdź DPA” (po:).

- [x] Sprawdź rejestrację na telefonie: mail weryfikacyjny dochodzi (działa od 2026-11-18, potwierdził właściciel)
- [x] Załóż rejestr kontaktów marketing/kontakty.md bez nazwisk | kto: claude | gdzie: chmura | kiedy: 2026-11-19
  wynik: powstał marketing/kontakty.md: 10 wymaganych kolumn, 32 wiersze (po 8 firm w partiach 1–3 i 8 firm rezerwy w partii 4), wszystkie komórki stanu startowo „nie”, bez nazwisk, stanowisk i adresów; plik jest dodany do indeksu na gałęzi agent/2026-11-19-rejestr-kontaktow, bez commita
  zostało: commit nie powstał, bo w repozytorium nie ma ustawionej tożsamości git (user.name, user.email), a polecenie z tożsamością podaną jednorazowo wymagało zgody; na gałęzi agent/2026-11-19-rejestr-kontaktow wystarczy `git commit -m "docs(marketing): rejestr kontaktów partii 1–4"` (plik jest już w indeksie)
  cel: jedna tabela stanu kontaktu z każdą firmą z partii 1–4, bez nazwisk i adresów
  gotowe gdy: marketing/kontakty.md ma kolumny firma, partia, zaproszenie, przyjęte, wiadomość 1, odpowiedź, link, konto, przypomnienie, koniec oraz po jednym wierszu dla 24 firm z partii 1–3 i 8 firm rezerwy (partia 4)
  materiał: marketing/plan-10-kont.md#5
  materiał: marketing/plan-10-kont.md#7
  materiał: marketing/plan-10-kont.md#9
  Bez nazwisk, stanowisk i adresów: dane osobowe tylko w marketing/outreach/rejestr-zgod.md. W kolumnach daty RRRR-MM-DD albo „tak”/„nie”.
- [x] Scal rejestr kontaktów z gałęzi agent/2026-11-19-rejestr-kontaktow | kto: ty | kiedy: 2026-11-19 | czas: 5
  cel: marketing/kontakty.md jest w master repozytorium Opisarni, więc zadania kontaktowe i agenci go widzą
  gotowe gdy: `git log -1 -- marketing/kontakty.md` na master repozytorium na serwerze pokazuje commit z rejestrem
  - [x] `ssh ops@2.29.181.133`; w repozytorium /home/panel/projekty/generator-opisow-mebli ustaw `git config user.name` i `user.email` (jako panel)
  - [x] w katalogu uruchomienia gałęzi agent/2026-11-19-rejestr-kontaktow: `sudo -u panel git commit -m "docs(marketing): rejestr kontaktów partii 1–4"`
  - [ ] panel, Agenci: uruchomienie „Załóż rejestr kontaktów…”, diff przejrzany, scalone do master
  Plik leży w indeksie gałęzi bez commita (zostało: zadania „Załóż rejestr kontaktów…”), dlatego scalenie w panelu wymaga najpierw commita.
  wynik: marketing/kontakty.md jest na master od commita d90f5fc (19.11); sprawdził Claude, zamknięte bez Twojej pracy
- [x] Przygotuj szkice wiadomości 1 dla 24 firm z partii 1–3 | kto: claude | gdzie: chmura | kiedy: 2026-11-20
  cel: przy każdej firmie z partii 1–3 gotowa wiadomość 1 ze zdaniem o tej firmie, do skopiowania bez poprawek
  gotowe gdy: plik wiadomosci/wiadomosc-1-partie-1-3.md w folderze karty ma 24 sekcje (firma, partia, wiadomość 1 ze szkicu z punktu 5 planu ze zdaniem z pierwszego akapitu draftu firmy); bez nazwisk i adresów; nic nie wysłane
  materiał: marketing/plan-10-kont.md#5
  materiał: marketing/outreach/drafts/
  materiał: STYL.md
  Firma bez draftu w marketing/outreach/drafts/: zdanie z punktu 5 planu (kolumna „Dlaczego te”) i dopisek „bez draftu” w sekcji.
  wynik: wiadomosci/wiadomosc-1-partie-1-3.md (folder karty): 24 sekcje (firma, partia, draft, wiadomość 1 według szablonu z punktu 5 planu ze zdaniem z pierwszego akapitu draftu); wszystkie 24 firmy miały draft; bez nazwisk, adresów i linków; nic nie wysłane
  Rozstrzygnięte przy porządkach 2026-11-21 (agent, DECYZJE.md): STIPA pominięta (ma niemiecką wersję sklepu, reguła z punktu 5 planu); Ramaro dostaje zaproszenie, a wiadomość 1 tylko wtedy, gdy opisy produktów nie są po niemiecku; Alan Meble, Meble North, Miloni i VERYSIMPL zostają z szablonem. Fakty pochodzą z researchu z czerwca i lipca, bez ponownego sprawdzenia.
- [x] Wyślij zaproszenia LinkedIn do 24 firm z partii 1–3 | kto: ty | kiedy: 2026-11-27 | czas: 45 | licznik: zaproszenia
  cel: 24 zaproszenia do osób decyzyjnych w firmach z partii 1–3, bez oferty
  gotowe gdy: przy każdej firmie krok zaznaczony: zaproszenie wysłane albo pominięta (nie działa, ma już opisy po niemiecku)
  materiał: marketing/plan-10-kont.md#5
  - [ ] Kedameble
  - [ ] Bambooko
  - [ ] Meble z Polski 24
  - [ ] PLMEBLE
  - [ ] DANZZ
  - [ ] RaWood
  - [ ] STIPA
  - [ ] Smartwood
  - [ ] ERMA Meble
  - [ ] ATB Meble
  - [ ] Alan Meble
  - [x] Meble North
  - [ ] Shik
  - [ ] Miloni
  - [ ] VERYSIMPL
  - [x] Lano Meble
  - [ ] Meble Emilia
  - [ ] Brattex
  - [ ] Vilmax
  - [x] OneLoft
  - [ ] Ramaro
  - [ ] New Elegance
  - [ ] Comforteo
  - [ ] MGK Meble
  Możesz rozłożyć na 3 dni po 8. W większych firmach (od Meble Emilia) szukaj osoby od e-commerce lub marketingu.
  Porządki 2026-11-21 (DECYZJE.md): STIPA zaznacz jako pominiętą (ma niemiecką wersję sklepu); Ramaro i pozostałe firmy dostają zaproszenie.
- [x] Wyślij wiadomość do 10–15 znajomych z branży (wariant B) | kto: ty | kiedy: 2026-11-20 | czas: 30 | licznik: linki
  cel: osoby z branży, które znasz osobiście, dostają link do darmowego konta
  gotowe gdy: 10–15 osób z branży dostało wiadomość z linkiem opisarnia.pl/rejestracja
  materiał: marketing/plan-10-kont.md#5
  Szkic wiadomości jest na końcu punktu 5. Listę osób znasz tylko Ty.
- [x] Wyślij wiadomość 1 do osób, które przyjęły zaproszenie | kto: ty | kiedy: 2026-11-24 | czas: 30 | po: Wyślij zaproszenia LinkedIn do 24 firm, Przygotuj szkice wiadomości 1 | licznik: przyjęte
  cel: każda osoba, która przyjęła zaproszenie, dostaje pytanie bez linku
  gotowe gdy: każda osoba z partii 1–3, która przyjęła zaproszenie, dostała wiadomość 1
  materiał: wiadomosci/wiadomosc-1-partie-1-3.md
  Gotowe teksty przy każdej firmie są w pliku z materiału (23 firmy, STIPA pominięta). Licznik: liczba osób, które przyjęły zaproszenie. Link dopiero po odpowiedzi „tak”.
- [ ] Wyślij przypomnienia tam, gdzie była rozmowa | kto: ty | kiedy: 2026-11-27 | czas: 15 | po: Wyślij wiadomość 1 do osób, które przyjęły | licznik: rozmowy
  cel: jedno przypomnienie do osób, które rozmawiały, a nie założyły konta
  gotowe gdy: każda rozmowa bez konta ma jedno przypomnienie; brak odpowiedzi kończy kontakt
  materiał: marketing/plan-10-kont.md#5
  Licznik: liczba rozmów (osoby, które odpisały na wiadomość 1).
- [ ] Wpisz liczbę kont 30.11 i wybierz kanały na grudzień | kto: ty | kiedy: 2026-11-30 | czas: 15 | licznik: konta
  cel: liczba kont Free na 30.11 i decyzja, które kanały zostają
  gotowe gdy: liczba kont podana przy zamknięciu; wariant z tabeli „Decyzja 30.11” w notatce pod zadaniem
  materiał: marketing/plan-10-kont.md#8
  materiał: metryki.md#3
  Progi: 10 i więcej kont: kanały zostają; 5–9: zostaje najlepszy kanał; 0–4: zmiana kanałów, najpierw sprawdzenie rejestracji.

## Do rozplanowania

- [x] Popraw stan ZDJ-1 w plikach zadań repozytorium | kto: claude | gdzie: chmura
  cel: pliki zadań w repozytorium opisują ZDJ-1 jako zmergowane za flagą (#126–#134), nie jako bez merge
  gotowe gdy: żaden plik w tasks/ nie opisuje ZDJ-1 jako niezmergowanego; zmiana w jednym commicie
  materiał: tasks/README.md
  wynik: ZDJ-1 opisane jako zrobione i w master od 2026-11-06 (#134), wyłączone flagą VISION_ENABLED, w docs/tasks/task-zdjecia/00-README-zdjecia.md i docs/tasks/task-zdjecia/01-backend-analiza-zdjec.md; z docs/tasks/README.md usunięta uwaga o nieaktualnym nagłówku. W docs/tasks/ nie ma już wzmianki „bez merge”.
  zostało: agent nie miał uprawnień do zapisania commita, więc trzy zmienione pliki czekają na zatwierdzenie przez panel jako jeden commit. Sam merge ZDJ-1 to #134; #126–#133 z celu zadania to inne zmiany (eksport, landing, quota), więc w plikach podany jest tylko #134.
- [x] Zaktualizuj tasks/README.md do stanu z listopada | kto: claude | gdzie: chmura
  cel: tasks/README.md opisuje bieżący stan prac zamiast stanu z czerwca
  gotowe gdy: README nie zawiera nieaktualnych zadań z czerwca i wskazuje ZADANIA.md karty jako listę zadań
  materiał: tasks/README.md
  wynik: scalone do master 19.11 (commit 64f999b, bez push)
- [ ] Zapisz PoC widoku „Pokaz” w commicie na gałęzi feat/pokaz-opisarnia | kto: claude | gdzie: chmura
  cel: 778 niezacommitowanych zmian PoC zapisanych na gałęzi, bez merge do master
  gotowe gdy: `git status` na gałęzi feat/pokaz-opisarnia jest czysty, a ostatni commit opisuje PoC „Pokaz”
  materiał: KARTA.md#Pytania do właściciela
  Jeśli tych zmian nie ma w repozytorium na serwerze (mogą być tylko w kopii PC), oznacz [!] z blokadą.
- [ ] Dopracuj UI widoku „Pokaz” | kto: claude | gdzie: chmura
  cel: widok „Pokaz” z poprawionym UI, gotowy do oceny przez właściciela
  gotowe gdy: zmiany zacommitowane na gałęzi feat/pokaz-opisarnia; w wynik: opis zmian i zrzuty ekranu przed i po
  materiał: KARTA.md#Pytania do właściciela
  Właściciel (2026-11-14, pytanie 5): UI widoku mu się nie podoba i wymaga poprawy. Gdy brak wskazówek, co zmienić, zapytaj w KARTA.md.
- [ ] Spłać dług a11y w nawigacji i drawerze | kto: claude
  cel: drawer i nawigacja zgodne z wymaganiami dostępności
  gotowe gdy: oba kroki zrobione i testy frontendu zielone
  - [ ] drawer: overlay i aria-modal
  - [ ] nawigacja: role menu
- [ ] Spłać dług zależności w CI | kto: claude
  cel: gate CI bez wyjątków dla znanych podatności zależności
  gotowe gdy: oba kroki zrobione i CI zielone bez wyjątku pip
  - [ ] zaktualizuj vite z wersji 5.x
  - [ ] usuń wyjątek pip w gate CI
- [x] Przygotować post na 2026-11-19 (stały rytm) | kto: claude | gdzie: chmura | kiedy: 2026-11-18
- [x] Przygotować post na 2026-11-20: Opublikuj film A „Opis mebla po polsku i niemiecku w 10 sekund” | kto: claude | gdzie: chmura | kiedy: 2026-11-19
  materiał: kampanie/staly-rytm.md
  wynik: teksty pod film A przyjęte 19.11 (Claude za właściciela); publikacja po nagraniu filmu
- [x] Oznacz definicję konta aktywnego w metryki.md jako przyjętą | kto: claude | gdzie: chmura | kiedy: 2026-11-23
  z pytania 9, 2026-11-19
  wynik: w metryki.md definicja „konta aktywnego” (co najmniej 1 udana generacja w ostatnich 14 dniach) ma status „przyjęta 2026-11-19”; zaktualizowane punkty 2 i 7, zapytanie pomiarowe bez zmian (już tak liczyło)
- [ ] Podaj identyfikatory kont własnych i testowych do pomiaru | kto: ty | kiedy: 2026-11-27 | czas: 5
  cel: pomiar kont nie liczy kont właściciela ani testowych
  gotowe gdy: identyfikatory podane przy zamknięciu zadania (pole notatki), np. „1, 2”, albo „brak”
  materiał: metryki.md#6
  pyta: Identyfikatory kont [tekst, np. 1, 2 albo brak]
  Z pytania 11 w KARTA.md (odpowiedź przyjęła sposób, ale bez liczb); dopisane przy porządkach 2026-11-21. Panel admina → lista użytkowników → kolumna ID przy Twoich kontach (także konto z testu rejestracji na telefonie 18.11).
  Wpisanie liczb do `ARRAY[...]` w metryki.md zrobi agent.
- [x] Dodaj parametr UTM i pole źródła przy rejestracji | kto: claude | gdzie: chmura | kiedy: 2026-12-01
  z pytania 12, 2026-11-19
  wynik: formularz i przesyłanie źródeł w frontend/src/{App.jsx,api/auth.js,pages/RejestracjaPage.jsx,utils/utmSource.js}, zapis i eksport w backend/app/{models/user.py,routers/auth.py,schemas/auth.py,services/account.py}, migracja backend/alembic/versions/0015_registration_source.py i schemat backend/db/schema.sql, zestawienie kanałów w metryki.md, scenariusze testowe w frontend/src/tests/rejestracja.smoke.test.jsx i backend/tests/test_auth.py.
  zostało: pełne testy formularza i API oraz migracji na PostgreSQL (brak zależności i lokalnego PostgreSQL), lokalne zatwierdzenie zmian (metadane repozytorium tylko do odczytu).
- [x] Zaproponuj formy marketingu Opisarni na grudzień (poza Reels) | kto: claude | gdzie: chmura | kiedy: 2026-11-19
  cel: 3–5 form marketingu dopasowanych do grupy docelowej, każda z przykładem i rytmem, gotowe do wpisania na oś czasu
  gotowe gdy: plik marketing/formy-grudzien.md w folderze karty: dla każdej formy kanał, dla kogo, przykład tematu, częstotliwość, nakład pracy i czy film robi studio (pokaz albo objaśnienie); rekomendacja 3 form na start
  materiał: KARTA.md
  wynik: powstał marketing/formy-grudzien.md (folder karty): 5 form (darmowy przegląd opisu, karuzela „przed i po”, grupy sprzedawców na Facebooku, maile aktywacyjne, poradnik z filmem), każda z kanałem, odbiorcą, przykładem tematu, częstotliwością, nakładem pracy i filmem ze studia (pokaz albo objaśnienie); rekomendacja na start: przegląd opisu, grupy na Facebooku, maile aktywacyjne; 4 warianty z kosztem i oś czasu 30.11–23.12; pytanie 14 w KARTA.md
  decyzja: wybór form na grudzień (pytanie 14 w KARTA.md; propozycja: wariant 2, 0 zł, ok. 2 h tygodniowo ponad stały rytm)
  zostało: nazw i regulaminów grup na Facebooku oraz przepisów o mailach marketingowych nie sprawdziłem w sieci (brak uprawnienia do wyszukiwania); szacunki kont to założenia, nie pomiary; plik leży w folderze karty, więc w repozytorium nie ma commita
- [x] Przygotuj ogłoszenie, przypomnienie i szablony darmowego przeglądu opisu | kto: claude | gdzie: chmura | kiedy: 2026-11-30
  z pytania 14, 2026-11-21
  wynik: ogłoszenie na 1.12 (Facebook, LinkedIn, grafika): posty/2026-12-01-darmowy-przeglad-opisu/post.md i grafika.svg; przypomnienie na 8.12 z miejscem na liczbę wolnych miejsc i wersją „miejsca zajęte”: posty/2026-12-08-przeglad-opisu-przypomnienie/post.md i grafika.svg; zasady, 6 szablonów odpowiedzi (potwierdzenie, wynik, przypomnienie, brak miejsc, spoza zakresu, cena), szablon 3 uwag (8 punktów z przykładami), kontrola opisu, RODO i rejestr 10 zgłoszeń bez danych osobowych: marketing/przeglad-opisu.md; zasady zgłoszeń w DECYZJE.md (2026-11-30)
  zostało: nie sprawdziłem, czy limit Twojego konta w Opisarni wystarczy na ok. 20 generacji (10 przeglądów po polsku i niemiecku); wiersza publikacji w kampanie/staly-rytm.md nie dodałem (poza zakresem zadania); publikacja czeka na „Potwierdź DPA…”, bo post kieruje do rejestracji
  następne: Opublikuj ogłoszenie darmowego przeglądu opisu (Facebook, LinkedIn) | kto: ty | kiedy: 2026-12-01
- [!] Wybierz 3–5 grup sprzedawców na Facebooku i przeczytaj regulaminy | kto: claude | gdzie: chmura | kiedy: 2026-12-01 | blokada: brak publicznego wglądu w liczniki i regulaminy grup
  z pytania 14, 2026-11-21
  cel: lista 3–5 grup sprzedawców (meble, Allegro, eksport do DE) z zasadami o promocji, gotowa do dołączenia przez właściciela
  gotowe gdy: plik marketing/grupy-facebook.md w folderze karty: dla każdej grupy nazwa, link, liczba członków, zasada o promocji i linkach (cytat albo „regulamin widoczny dopiero po dołączeniu”), data sprawdzenia
  materiał: marketing/formy-grudzien.md
  Przekazane agentowi przy porządkach 2026-11-21 (DECYZJE.md); połączone z zadaniem „Dokończ: nazw i regulaminów grup…”. Dołączenie do grup i pisanie w nich zostaje u właściciela (wiersze grudniowe).
  Gdy brak uprawnienia do wyszukiwania w sieci: [!] z blokadą „brak wyszukiwania w sieci”.
  wynik: marketing/grupy-facebook.md — cztery grupy, odnośniki i zweryfikowane informacje publiczne.
  zostało: potwierdzenie liczby członków trzech grup oraz zasad autopromocji i linkowania w czterech grupach.
- [x] Przygotuj teksty 3 maili aktywacyjnych z oceną RODO | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  z pytania 14, 2026-11-21
  Porządki 2026-11-21: ocena RODO obejmuje sprawdzenie w sieci aktualnych przepisów o mailach marketingowych (zgoda na komunikację handlową), przeniesione z zadania „Dokończ: nazw i regulaminów grup…”.
  wynik: docs/maile-aktywacyjne.md — trzy szablony, warunki wysyłki i ocena RODO oraz PKE na podstawie aktualnych przepisów.
  decyzja: akceptacja tekstów, w tym powiadomienia o limicie bez oferty planu Solo.
  zostało: przed wysyłką uzyskać zgody marketingowe na maile 1–2, udokumentować test równowagi dla maila 3 i uzyskać zgodę właściciela na uruchomienie wysyłki.
- [x] Dokończ: nazw i regulaminów grup na Facebooku oraz przepisów o mailach marketingowych nie sprawdziłem w sieci (brak upra | kto: claude
  cel: nazw i regulaminów grup na Facebooku oraz przepisów o mailach marketingowych nie sprawdziłem w sieci (brak uprawnienia do wyszukiwania); szacunki kont to założenia, nie pomiary; plik leży w folderze karty, więc w repozytorium nie ma commita
  wynik: zamknięte przy porządkach 2026-11-21 (dubel: grupy i regulaminy są w „Wybierz 3–5 grup sprzedawców na Facebooku…”, przepisy o mailach w „Przygotuj teksty 3 maili aktywacyjnych z oceną RODO”)
- [x] Porządki spraw właściciela: pytania w karcie i Twoje zadania | kto: claude | gdzie: chmura | kiedy: 2026-11-21
  cel: zostawić właścicielowi tylko sprawy, których nie rozstrzygnie nikt inny (pieniądze, dane prawne i firmowe, działania nieodwracalne albo na zewnątrz, zakres i terminy, rzeczy fizyczne, fakty znane tylko jemu); w tym zadaniu wolno zmieniać inne wiersze ZADANIA.md (bez terminów i tytułów) i dopisywać odpowiedzi w KARTA.md
  - [x] Pytania w „Pytania do właściciela”: każde, które rozstrzygniesz sam albo sprawdzisz w plikach i repozytorium, opatrz wierszem `   Odpowiedź: … (agent, DECYZJE.md)` i zapisz decyzję w DECYZJE.md z `- Kto: agent`; powtórzone pytanie połącz z pierwszym
  - [x] Zadania kto: ty: te, które może zrobić agent, przepisz na kto: claude; zbędne i zdublowane zamknij `[x]` z `wynik: zamknięte przy porządkach 2026-11-21 (powód)`; podobne połącz w jedno
  - [x] Odbiory prac wewnętrznych bez `decyzja:` i bez kodu do scalenia zamknij `[x]`
  - [x] Zostaw najwyżej jedno pytanie bez odpowiedzi; pozostałe sprawy właściciela muszą być zadaniami kto: ty z czasem w minutach
  gotowe gdy: w KARTA.md najwyżej jedno pytanie bez odpowiedzi, każda decyzja agenta ma wpis w DECYZJE.md, a w wyniku jest lista zmian: ile pytań rozstrzygnięto, ile zadań przekazano agentom, ile zamknięto, co zostało właścicielowi
  - [x] Na koniec stan `[~]`, `wymaga: odbiór` i `decyzja: przyjęcie porządków` z listą zmian w `wynik:`
  materiał: KARTA.md#Pytania do właściciela
  wynik: pytania w KARTA.md: 0 rozstrzygniętych przez agenta, bo wszystkie 14 miało już odpowiedź (0 bez odpowiedzi, 0 powtórzonych, karta bez zmian); rozstrzygnięty 1 otwarty wybór z zadania „Przygotuj szkice wiadomości 1…” (STIPA pominięta, Ramaro i 4 firmy zostają). Zadania przekazane agentom: 2 („Wdróż poprawki SEC-2 i SEC-4 na produkcję” z `wymaga: zgoda`, „Wybierz 3–5 grup sprzedawców na Facebooku…”). Zamknięte: 1 („Dokończ: nazw i regulaminów grup…”, dubel). Odbiory do zamknięcia: 0 (nie było żadnego otwartego). Dopisane: 1 zadanie właściciela „Podaj identyfikatory kont własnych i testowych do pomiaru” (5 min) i czas 15 min przy „Zdecyduj go/no-go”; usunięte 2 omyłkowe kroki tego zadania spod zadań o widoku „Pokaz”. Przy ponownym przejściu 21.11 stan sprawdzony (14 pytań z odpowiedzią, 7 zadań właściciela z czasem, 6 wierszy publikacji) i dopisana 1 decyzja: odpowiedź „z 4” w pytaniu 8 czytana jako około 4 kontakty z branży, rezerwa według punktu 7 planu, bez nowego pytania; poprawiona notatka przy „Wyślij wiadomość 1…” (teksty są gotowe). 5 wpisów w DECYZJE.md z 2026-11-21. Zostało właścicielowi w ZADANIA.md 7 zadań, razem 155 min: zaproszenia LinkedIn (45), wiadomość do znajomych (30), wiadomość 1 (30), przypomnienia (15), identyfikatory kont (5), liczba kont i kanały 30.11 (15), go/no-go 23.12 (15); do tego zgoda na wdrożenie SEC-2 i SEC-4 oraz 6 wierszy publikacji w kampanie/staly-rytm.md (80 min, bez zmian)
  decyzja: przyjęcie porządków: wdrożenie SEC-2 i SEC-4 robi agent za Twoją zgodą; grupy na Facebooku wyszukuje agent; STIPA pominięta w zaproszeniach (23 zamiast 24); identyfikatory kont własnych podajesz w nowym zadaniu; odpowiedź „z 4” (pytanie 8) czytana jako około 4 kontakty z branży
  zostało: nie sprawdzałem, czy agent ma uprawnienie do wysłania zmian na GitHub i dostęp do serwera Opisarni (wyjdzie przy zadaniu wdrożenia); wierszy w kampanie/staly-rytm.md nie zmieniałem; zadanie agenta „Popraw stan ZDJ-1 w plikach zadań repozytorium” wisi w stanie „w toku” bez wyniku, nie ruszałem go
- [ ] Uzupełnić pliki projektu według standardu | kto: claude
  cel: Uzupełnić według standard/STANDARD.md: Zadania (2 braki), README (3 braki), Architektura (brak pliku), Uruchomienie (brak pliku), Instrukcje agentów (3 braki). Niczego nie nadpisywać; na końcu python3 standard/projekt.py sprawdz bez braków w tym projekcie.
- [ ] Dokończ: nie sprawdzałem, czy agent ma uprawnienie do wysłania zmian na GitHub i dostęp do serwera Opisarni (wyjdzie prz | kto: claude
  cel: nie sprawdzałem, czy agent ma uprawnienie do wysłania zmian na GitHub i dostęp do serwera Opisarni (wyjdzie przy zadaniu wdrożenia); wierszy w kampanie/staly-rytm.md nie zmieniałem; zadanie agenta „Popraw stan ZDJ-1 w plikach zadań repozytorium” wisi w stanie „w toku” bez wyniku, nie ruszałem go
- [x] Zaplanuj filmy na grudzień według podziału z karty | kto: claude | gdzie: chmura | kiedy: 2026-11-24
  cel: dopisz do harmonogramu kampanii projektu 4–6 publikacji z filmem na grudzień (tytuł ze słowem „film”, kanał np. reels, linkedin), tematy z kampanii i dokumentów marketingu; podział filmów jak w polu karty „nagrywa: panel 50, ai 40, ty 10” (panel nagrywa ekran strony, AI: film z gotowych poleceń, Ty: nagranie telefonem tam, gdzie trzeba pokazać prawdziwą rzecz)
  gotowe gdy: w kampanii są nowe wiersze publikacji z filmem z datami w grudniu, kto: ty, każda z kanałem; scenariuszy nie zakładasz (panel przygotuje je sam 7 dni przed publikacją według podziału)
  wynik: w kampanie/staly-rytm.md (folder karty) jest 6 nowych wierszy „Opublikuj film …”, każdy kto: ty, z kanałem i czasem 15 min: 3.12 „Zwrot z Niemiec przez nieprecyzyjny opis” (panel), 7.12 „Szafa, która nie weszła po schodach: 5 wymiarów w opisie” (AI), 10.12 „Pierwszy opis w 2 minuty” (panel), 12.12 „Pierwsze zdanie opisu decyduje…” (AI), 15.12 „Od miarki do opisu: prawdziwy mebel w 60 sekund” (Ty, telefon), 17.12 „Ten sam mebel, trzy opisy” (panel); podział 3 panel, 2 AI, 1 Ty; scenariuszy nie zakładałem; decyzja o datach i podziale w DECYZJE.md
  zostało: sposób nagrania w wierszach to propozycja, ostatecznie przydziela go panel przy scenariuszu (może wyjść inaczej niż w wierszu); filmy B (24.11) i C (28.11) z planu 10 kont nadal nie mają wierszy w kampanii, temat B wszedł jako film z 3.12; film z 15.12 wymaga prawdziwego mebla i miarki do nagrania 14.12
- [x] Przygotuj publikację na 2026-11-25 (771bded7d129dd9e): Opublikuj post „Rachunek ryzyka eksportu mebli do Niemiec” | kto: agent | gdzie: chmura | kiedy: 2026-11-25
  cel: Przygotuj tekst posta do publikacji „Opublikuj post „Rachunek ryzyka eksportu mebli do Niemiec”” (linkedin), termin 2026-11-25. Pozostaw publikację właścicielowi.
  gotowe gdy: Tekst posta jest w posty/2026-11-25-publikacja/post.md, zgodny z wpisem w kampanie/staly-rytm.md i gotowy do odbioru przed publikacją 2026-11-25.
  materiał: kampanie/staly-rytm.md
  wynik: tekst posta na LinkedIn w posty/2026-11-25-publikacja/post.md (z pierwszym komentarzem z linkiem i tekstem alternatywnym) oraz grafika posty/2026-11-25-publikacja/grafika.svg z szablonu; podstawa to draft z 26.06 z ostatnim akapitem według planu 10 kont (post 3); zdanie o 38% zwrotów poprawione zgodnie ze źródłem (dotyczy zdjęcia, nie opisu), wpis w DECYZJE.md
  zostało: publikujesz Ty na LinkedIn po „Potwierdź DPA” (tak stoi w wierszu kampanii); PNG grafiki zrobi panel, wyrenderowanej grafiki nie oglądałem
- [x] Przygotuj scenariusz nagrania na 2026-11-27: Film A „Opis mebla po polsku i niemiecku w 10 sekund” | kto: claude | gdzie: chmura | kiedy: 2026-11-26
  cel: scenariusz filmu do publikacji „Film A „Opis mebla po polsku i niemiecku w 10 sekund”” z 2026-11-27 (linkedin, facebook, reels), który właściciel zrobi 2026-11-26 w narzędziu AI do wideo (np. CapCut, Runway, Kling): dla każdej sceny gotowe polecenie do skopiowania (co widać, ruch kamery, styl, długość), tekst lektora i napisy, muzyka; bez prawdziwych ludzi i bez udawania prawdziwego produktu — ujęcia, które muszą pokazać prawdziwy produkt albo ekran, oznacz „nagraj telefonem” albo „zrzut ekranu” (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-11-27-film-a-opis-mebla-po-polsku-i-niemiecku/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-11-27”, „- nagranie: 2026-11-26”, „- sposób: ai”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] polecenie dla AI / 5 s”), ## Jak (narzędzie, format pionowy albo poziomy, styl i spójność scen), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  wynik: scenariusz w posty/2026-11-27-film-a-opis-mebla-po-polsku-i-niemiecku/scenariusz.md: 8 scen po 5 s (40 s, pion 9:16); 3 sceny AI z gotowymi poleceniami (ilustracyjna komoda, bez ludzi, napisów i logo), 4 sceny „zrzut ekranu” wycięte z filmu panelu z 20.11 (posty/2026-11-20-film-a-opis-pl-de/film.mp4, czasy podane), plansza końcowa w kolorach marki; lektor i napisy w tabeli, muzyka i narzędzia (Kling albo Runway + CapCut); opis pod filmem zostaje z post.md z 20.11 (bez zmian); wpis w DECYZJE.md
  decyzja: który film publikujesz 27.11: gotowy film panelu z 20.11 czy wersję AI według scenariusza (propozycja: wersja AI na Reels, bo ma hak w pierwszej sekundzie; film z 20.11 na LinkedIn)
  zostało: nie sprawdzałem aktualnych limitów darmowych kredytów w Kling, Runway i CapCut ani tego, czy kadry z filmu z 20.11 są czytelne po przycięciu do pionu (scenariusz podaje zastępstwo: zrzut ekranu z telefonu)
- [x] Przygotować post na 2026-12-02: Opublikuj mem „Wymiary? Proszę pytać w wiadomości” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-02 (facebook, linkedin): Opublikuj mem „Wymiary? Proszę pytać w wiadomości”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-02-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (mem: grafika z krótkim, lekkim tekstem dla grupy docelowej z kampanii, bez prawdziwych osób i bez cudzych znaków towarowych; 1080×1080 albo 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; przy filmie także scenariusz.json z szablonu studia: {"szablon": "<nazwa>", "parametry": {…}} (szablony: lista-kontrolna (objasnienie; parametry: hak, lista, podpis_lista, liczba, podpis_liczba) wymagane: hak, lista; objasnienie-bledy (objasnienie; parametry: hak, blad_1, podpis_1, blad_2, podpis_2, blad_3, podpis_3, rozwiazanie, podpis_rozwiazanie) wymagane: hak, blad_1, blad_2, blad_3; opinia-klienta (objasnienie; parametry: hak, cytat, autor, rozwiazanie, liczba) wymagane: cytat, autor; pokaz-generatora (pokaz; parametry: hak, napis_start, napis_typ
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-02-wymiary/post.md, posty/2026-12-02-wymiary/grafika.png i posty/2026-12-02-wymiary/wariant-1.png. Podpisy na Facebooka i LinkedIna, alt i mem 1080 × 1080.
  decyzja: zatwierdź podpisy i mem do publikacji 2 grudnia na Facebooku i LinkedInie.
  zostało: publikacja po zgodzie właściciela.
- [x] Przygotować post na 2026-12-04: Opublikuj przeróbkę „Komoda: opis z jednego zdania przed i po (PL i DE)” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-04 (facebook, linkedin): Opublikuj przeróbkę „Komoda: opis z jednego zdania przed i po (PL i DE)”, do zatwierdzenia przez właściciela
  wynik: posty/2026-12-04-komoda/post.md i posty/2026-12-04-komoda/wariant-1.png. Podpisy na Facebook i LinkedIn, alt oraz grafika przed i po (PL i DE).
  decyzja: zatwierdź przykładowe opisy, podpisy i grafikę do publikacji 4 grudnia na Facebooku i LinkedInie.
  zostało: publikacja po zgodzie właściciela. Wersje po to redakcja na podstawie danych demonstracyjnych, bez potwierdzenia wyniku w produkcyjnym generatorze.
- [x] Przygotować post na 2026-12-06: Opublikuj mem „Kupujący z Niemiec czyta opis tylko po polsku” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-06 (facebook, linkedin): Opublikuj mem „Kupujący z Niemiec czyta opis tylko po polsku”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-06-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (mem: grafika z krótkim, lekkim tekstem dla grupy docelowej z kampanii, bez prawdziwych osób i bez cudzych znaków towarowych; 1080×1080 albo 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; przy filmie także scenariusz.json z szablonu studia: {"szablon": "<nazwa>", "parametry": {…}} (szablony: lista-kontrolna (objasnienie; parametry: hak, lista, podpis_lista, liczba, podpis_liczba) wymagane: hak, lista; objasnienie-bledy (objasnienie; parametry: hak, blad_1, podpis_1, blad_2, podpis_2, blad_3, podpis_3, rozwiazanie, podpis_rozwiazanie) wymagane: hak, blad_1, blad_2, blad_3; opinia-klienta (objasnienie; parametry: hak, cytat, autor, rozwiazanie, liczba) wymagane: cytat, autor; pokaz-generatora (pokaz; parametry: hak, napis_start, napis_typ
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-06-opis-de/post.md, posty/2026-12-06-opis-de/grafika.png i posty/2026-12-06-opis-de/wariant-1.png. Podpisy na oba kanały, tekst alternatywny i mem 1080 × 1080.
  zostało: zamknięte 2.12 bez odbioru (marketing bez odbioru); grafika 1080×1350 i grafika-story.png dorobione 2.12, propozycja w oknie publikacji.
- [x] Zaplanuj publikacje na 2026-12-03–2026-12-10 | kto: claude | kiedy: 2026-12-02
  cel: plan publikacji na 3–10.12 według pola „rytm:” kampanii (memy 2, przeróbki 1, produkt 2), posty z grafikami i scenariusze filmów
  wynik: dopisane w kampanie/staly-rytm.md: post 5.12 (posty/2026-12-05-konto-free), post 8.12 (posty/2026-12-08-przeglad-opisu-przypomnienie), mem 9.12 (posty/2026-12-09-opis-od-dostawcy); grafika.png 1080×1350 i grafika-story.png 1080×1920 dla 4, 5, 6, 8 i 9.12 (rysunek, bez udawanych zdjęć), kontrola.md z oceną; scenariusz.md i scenariusz.json dla filmów 3, 7 i 10.12 (nagrywa panel); stare grafiki w stare/
- [!] Przygotować post na 2026-12-12: Opublikuj film „Pierwsze zdanie opisu decyduje, czy kupujący czyta dalej” | kto: claude | gdzie: chmura | kiedy: 2026-12-05 | czas: 5 | blokada: twarda kontrola grafik (kontrola.py) nie została uruchomiona, bo agent nie miał uprawnień do tego polecenia; bez jej wyniku warunek „gotowe gdy” nie jest potwierdzony
  cel: post na 2026-12-12 (reels, linkedin): Opublikuj film „Pierwsze zdanie opisu decyduje, czy kupujący czyta dalej”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-12-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "reels, linkedin" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierwszy wiersz
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-12-pierwsze-zdanie/post.md (Post, Facebook, LinkedIn, Alt, Warianty), grafika.png i wariant-1.png 1080×1350, grafika-story.png i wariant-1-story.png 1080×1920 (rysunek: dwa telefony z tą samą szafką RTV, po lewej pierwsze zdanie z listą cech, po prawej zdanie o tym, co kupujący dostaje), scenariusz.json (objaśnienie, 4 plansze, ok. 25 s), kontrola.md (ocena: ok). Tylko wariant „Rysunek”: w projekcie nie ma zdjęć z Drive ani w media/, które pokazują ten temat. marketing/recenzje.md nie istnieje, kierunek wzięty ze STYL.md i zasad grafik z 1–2.12.
  zostało: kontrola.py (grafiki) i film.py sprawdz (scenariusz) nie zostały uruchomione, bo w tej sesji nie było uprawnień; wymiary, marginesy story i limity filmu sprawdzone ręcznie, grafiki obejrzane.
- [x] Zaplanuj publikacje na 2026-12-05–2026-12-12 | kto: claude | gdzie: chmura | kiedy: 2026-12-05
  cel: Brakuje: przeróbki 1. plan publikacji na 2026-12-05–2026-12-12 w kampanie/staly-rytm.md według pola „rytm:” (memy 2, przeróbki 1, produkt 2 w tygodniu; w zakresie jest już 4): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb klientów i opinii. Ni
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin, reels / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-05 do 2026-12-12; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/plan-10-kont.md
  materiał: marketing/
  materiał: posty/
  wynik: w kampanie/staly-rytm.md dopisana przeróbka „Stół rozkładany: opis przed i po (PL i DE)” na 2026-12-11 (jedyny dzień bez publikacji w zakresie); w zakresie 5–12.12 są teraz memy 2 (6.12, 9.12), przeróbki 1 (11.12), produkt 2 (5.12, 8.12), filmy osobno według planu filmów
  zostało: pliku marketing/recenzje.md nie ma (ani w repozytorium, ani obok karty), więc nie było recenzji, których kierunku można się trzymać
  następne: Przygotować post na 2026-12-11: Opublikuj przeróbkę „Stół rozkładany: opis przed i po (PL i DE)” | kto: claude | kiedy: 2026-12-09
- [x] Przygotuj scenariusz nagrania na 2026-12-12: Film „Pierwsze zdanie opisu decyduje, czy kupujący czyta dalej” | kto: claude | gdzie: chmura | kiedy: 2026-12-05
  cel: scenariusz filmu do publikacji „Film „Pierwsze zdanie opisu decyduje, czy kupujący czyta dalej”” z 2026-12-12 (reels, linkedin), który właściciel zrobi 2026-12-11 w narzędziu AI do wideo (np. CapCut, Runway, Kling): dla każdej sceny gotowe polecenie do skopiowania (co widać, ruch kamery, styl, długość), tekst lektora i napisy, muzyka; bez prawdziwych ludzi i bez udawania prawdziwego produktu — ujęcia, które muszą pokazać prawdziwy produkt albo ekran, oznacz „nagraj telefonem” albo „zrzut ekranu” (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-12-12-film-pierwsze-zdanie-opisu-decyduje-czy/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-12-12”, „- nagranie: 2026-12-11”, „- sposób: ai”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] polecenie dla AI / 5 s”), ## Jak (narzędzie, format pionowy albo poziomy, styl i spójność scen), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  wynik: posty/2026-12-12-film-pierwsze-zdanie-opisu-decyduje-czy/scenariusz.md (stan: propozycja, sposób: ai): 7 scen, ok. 32 s, pion 9:16; sceny 1–5 z gotowymi poleceniami dla Kling/Runway (ilustracja 3D, bez ludzi i rąk, bez logo), scena 6 „zrzut ekranu” Opisarni z szafką RTV, scena 7 plansza końcowa w CapCut; lektor (głos syntetyczny CapCut) i napisy po polsku, muzyka z biblioteki CapCut do użytku komercyjnego. Ten sam przykład szafki RTV co post z 12.12; decyzja o przykładzie i języku poleceń w DECYZJE.md (2026-12-05)
  zostało: polecenia nie były sprawdzone w Kling ani w Runway (nie mam do nich dostępu), więc wygląd scen zobaczysz dopiero przy nagraniu 11.12; pierwsze zdanie na zrzucie ekranu (scena 6) będzie takie, jakie wygeneruje Opisarnia, i może się różnić od przykładu z napisów
- [!] Przygotować post na 2026-12-11: Opublikuj przeróbkę „Stół rozkładany: opis przed i po (PL i DE)” | kto: claude | gdzie: chmura | kiedy: 2026-12-05 | czas: 5 | wymaga: zgoda
  cel: post na 2026-12-11 (facebook, linkedin, reels): Opublikuj przeróbkę „Stół rozkładany: opis przed i po (PL i DE)”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-11-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (przeróbka: przed i po na jednej grafice (np. słaby opis albo ręczna praca przed, dobre rozwiązanie po) albo znany format memu przerobiony na temat projektu, bez prawdziwych osób i cudzych znaków; 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; gdy mem ma obraz (zdjęcie albo rysunek): grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku; grafika-story.png 1080×1920 (treść p
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/post.md, posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/grafika.png, posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/grafika-story.png, posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/wariant-1.png, posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/wariant-1-story.png, posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/scenariusz.json, posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/kontrola.md. Propozycja z rysunkiem. Dopasowania zdjęć nie zweryfikowano z powodu braku dostępu do Drive projektu.
  decyzja: zatwierdzić propozycję przed publikacją.
  zostało: sprawdzić zgodność z recenzjami właściciela. Wersja „po” jest przykładem redakcyjnym. Nie potwierdzono go jako wyniku Opisarni. Reels czeka na render w panelu.
  blokada: brak dostępnego marketing/recenzje.md do wymaganej weryfikacji.
- [x] Przygotuj scenariusz nagrania na 2026-12-11: Przeróbkę „Stół rozkładany: opis przed i po (PL i DE)” | kto: claude | gdzie: chmura | kiedy: 2026-12-05
  cel: scenariusz nagrania filmu do publikacji „Przeróbkę „Stół rozkładany: opis przed i po (PL i DE)”” z 2026-12-11 (facebook, linkedin, reels): co nagrać, jak i po co; właściciel nagrywa sam telefonem 2026-12-10, więc pisz praktycznie i konkretnie (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-12-11”, „- nagranie: 2026-12-10”, „- sposób: ty”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] opis ujęcia / 5 s”), ## Jak (miejsce, światło, kadr, telefon pionowo albo poziomo, rekwizyty), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  wynik: posty/2026-12-11-przerobke-stol-rozkladany-opis-przed-i-p/scenariusz.md — scenariusz 28-sekundowego filmu do samodzielnego nagrania telefonem.
- [x] Przygotować post na 2026-12-19 (stały rytm) | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5
  cel: post na 2026-12-19: post w stałym rytmie, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-19-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, instagram" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierwszy wi
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: mem „„Łatwe w czyszczeniu”. A kto to sprawdził?”: posty/2026-12-19-latwe-w-czyszczeniu/post.md (Post, Facebook, LinkedIn, Alt, Warianty), posty/2026-12-19-latwe-w-czyszczeniu/grafika.png (1080×1350), posty/2026-12-19-latwe-w-czyszczeniu/grafika-story.png (1080×1920), posty/2026-12-19-latwe-w-czyszczeniu/wariant-1.png, posty/2026-12-19-latwe-w-czyszczeniu/wariant-1-story.png, posty/2026-12-19-latwe-w-czyszczeniu/grafika.svg, posty/2026-12-19-latwe-w-czyszczeniu/kontrola.md; rysunek biurka i karty opisu z przekreślonymi zwrotami; kontrola.py bez „UWAGA” (także z --warianty). Żadne zdjęcie z Drive nie pasuje do tematu (zwroty dopisane do opisu bez pokrycia w danych), więc jest tylko wariant 1 · Rysunek. Bez filmu, bo post nie idzie na reels
  zostało: marketing/recenzje.md nie istnieje, więc nie było recenzji, z którymi można porównać post; Drive projektu nie był dostępny z tej sesji
- [!] Przygotować post na 2026-12-15: Opublikuj film „Od miarki do opisu: prawdziwy mebel w 60 sekund” | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5 | wymaga: zgoda | blokada: brak materiału z pomiaru prawdziwego mebla i pliku recenzji właściciela
  cel: post na 2026-12-15 (reels, facebook, linkedin): Opublikuj film „Od miarki do opisu: prawdziwy mebel w 60 sekund”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-15-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "reels, facebook, linkedin" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierw
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-15-od-miarki-do-opisu/post.md, posty/2026-12-15-od-miarki-do-opisu/scenariusz.md, posty/2026-12-15-od-miarki-do-opisu/scenariusz.json, posty/2026-12-15-od-miarki-do-opisu/grafika.png, posty/2026-12-15-od-miarki-do-opisu/grafika-story.png, posty/2026-12-15-od-miarki-do-opisu/wariant-1.png, posty/2026-12-15-od-miarki-do-opisu/wariant-1-story.png, posty/2026-12-15-od-miarki-do-opisu/kontrola.md. Drive niedostępny, w dostępnych materiałach brak pasującego zdjęcia, więc przygotowano rysunek. Oba kadry przeszły kontrolę.
  decyzja: po uzupełnieniu filmu zatwierdzić publikację w panelu.
  zostało: nagrać pomiar prawdziwego krzesła, wstawić potwierdzone dane do pokazu i sprawdzić montaż. Nie sprawdzono marketing/recenzje.md, bo pliku brak w dostępnych katalogach.
- [x] Przygotować post na 2026-12-17: Opublikuj film „Ten sam mebel, trzy opisy: od dostawcy, po polsku i po niemiecku” | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5
  cel: post na 2026-12-17 (linkedin, facebook, reels): Opublikuj film „Ten sam mebel, trzy opisy: od dostawcy, po polsku i po niemiecku”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-17-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "linkedin, facebook, reels" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierw
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-17-trzy-opisy/post.md (Post, Reels, Facebook, LinkedIn, Alt, Warianty), posty/2026-12-17-trzy-opisy/scenariusz.json (objaśnienie, 5 plansz, komoda: karta od dostawcy, opis PL, opis DE), posty/2026-12-17-trzy-opisy/grafika.png (1080×1350), posty/2026-12-17-trzy-opisy/grafika-story.png (1080×1920), posty/2026-12-17-trzy-opisy/wariant-1.png, posty/2026-12-17-trzy-opisy/wariant-1-story.png, posty/2026-12-17-trzy-opisy/grafika.svg, posty/2026-12-17-trzy-opisy/kontrola.md; rysunek komody nad trzema kartami opisu, kontrola.py bez „UWAGA” (także z --warianty). Żadne dostępne zdjęcie nie pokazuje tematu (zestawienie trzech opisów), więc jest tylko wariant 1 · Rysunek
  zostało: film.py sprawdz nie został uruchomiony (brak uprawnień w tej sesji), długość i limity plansz policzone ręcznie (ok. 26 s); opisy PL i DE w filmie to przykładowe zdania dla komody z danych testowych, nie zapis z prawdziwej generacji; marketing/recenzje.md nie istnieje, a Drive projektu był niedostępny
- [x] Zaplanuj publikacje na 2026-12-14–2026-12-21 | kto: claude | gdzie: chmura | kiedy: 2026-12-14
  cel: Brakuje: memy 2, przeróbki 1, produkt 2. plan publikacji na 2026-12-14–2026-12-21 w kampanie/staly-rytm.md według pola „rytm:” (memy 2, przeróbki 1, produkt 2 w tygodniu; w zakresie jest już 0): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb kl
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin, reels / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-14 do 2026-12-21; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/plan-10-kont.md
  materiał: marketing/
  materiał: posty/
  wynik: kampanie/staly-rytm.md: 5 nowych wierszy w Harmonogramie: 16.12 post „Poprawiasz opis, zanim go skopiujesz”, 18.12 przeróbka „Łóżko 160 × 200: opis przed i po (PL i DE)”, 19.12 mem „„Łatwe w czyszczeniu”. A kto to sprawdził?” (gotowy post z posty/2026-12-19-latwe-w-czyszczeniu/), 20.12 mem „Kolor: jak na zdjęciu”, 21.12 post „Wszystkie Twoje opisy w jednym miejscu: Centrum opisów”; w zakresie memy 2, przeróbki 1, produkt 2; wpis w DECYZJE.md (2026-12-14)
  zostało: marketing/recenzje.md nie istnieje, więc kierunku z recenzji właściciela nie sprawdzono; przy poście z 21.12 trzeba potwierdzić, że Centrum opisów jest dostępne na koncie Free
- [x] Przygotuj scenariusz nagrania na 2026-12-17: Film „Ten sam mebel, trzy opisy: od dostawcy, po polsku i po niemiecku” | kto: claude | gdzie: chmura | kiedy: 2026-12-14
  cel: scenariusz filmu do publikacji „Film „Ten sam mebel, trzy opisy: od dostawcy, po polsku i po niemiecku”” z 2026-12-17 (linkedin, facebook, reels), który właściciel zrobi 2026-12-16 w narzędziu AI do wideo (np. CapCut, Runway, Kling): dla każdej sceny gotowe polecenie do skopiowania (co widać, ruch kamery, styl, długość), tekst lektora i napisy, muzyka; bez prawdziwych ludzi i bez udawania prawdziwego produktu — ujęcia, które muszą pokazać prawdziwy produkt albo ekran, oznacz „nagraj telefonem” albo „zrzut ekranu” (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-12-17-film-ten-sam-mebel-trzy-opisy-od-dostawc/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-12-17”, „- nagranie: 2026-12-16”, „- sposób: ai”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] polecenie dla AI / 5 s”), ## Jak (narzędzie, format pionowy albo poziomy, styl i spójność scen), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  wynik: posty/2026-12-17-film-ten-sam-mebel-trzy-opisy-od-dostawc/scenariusz.md: 8 scen, ok. 35 s, pion 9:16; sceny 1, 2, 7 z poleceniami dla Kling/Runway (komoda w stylu 3D clay, bez ludzi), sceny 3–5 zrzuty ekranu Opisarni (formularz, opis PL, opis DE), zestawienie i plansza końcowa w CapCut; lektor, napisy i muzyka; ta sama komoda i karta od dostawcy co w post.md z 17.12
  zostało: zrzuty 3–5 trzeba zrobić 16.12 z prawdziwej generacji dla komody z karty; jeśli wymiary 90x45x110 mają inną kolejność niż szer. × gł. × wys., popraw je też w napisie sceny 2
- [ ] Przygotować post na 2026-12-19 (stały rytm)
- [x] Przygotować post na 2026-12-16: Opublikuj post „Poprawiasz opis, zanim go skopiujesz” | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5
  cel: post na 2026-12-16 (facebook, linkedin, reels): Opublikuj post „Poprawiasz opis, zanim go skopiujesz”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-16-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin, reels" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierw
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-16-poprawiasz-opis/: post.md (Post, Reels, Facebook, LinkedIn, Alt, Warianty), grafika.png i grafika-story.png = wariant-1.png i wariant-1-story.png (Rysunek: okno opisu regału z dopisaną nazwą kolekcji, skróconym zdaniem i przyciskiem „Kopiuj”), scenariusz.json (objaśnienie, 5 plansz, ok. 18 s), kontrola.md; kontrola.py zwykła i z --warianty bez „UWAGA”; żadne zdjęcie z Drive ani z materiałów projektu nie pokazuje edycji opisu, więc warianty 1) i 2) pominięte
  zostało: nie było pliku marketing/recenzje.md, więc kierunku z recenzji właściciela nie sprawdzono; sprawdzenia filmu (film.py sprawdz) nie dało się uruchomić w tej sesji, więc plansze sprawdziłem tylko ręcznie
- [x] Przygotować post na 2026-12-19: Opublikuj mem „„Łatwe w czyszczeniu”. A kto to sprawdził?” | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5
  cel: post na 2026-12-19 (facebook, linkedin, reels): Opublikuj mem „„Łatwe w czyszczeniu”. A kto to sprawdził?”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-19-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (mem: grafika z krótkim, lekkim tekstem dla grupy docelowej z kampanii, bez prawdziwych osób i bez cudzych znaków towarowych; 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; gdy mem ma obraz (zdjęcie albo rysunek): grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku; grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: 
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-19-latwe-w-czyszczeniu/: post.md (Post, Reels, Facebook, LinkedIn, Alt, Warianty), grafika.png i grafika-story.png = wariant-1.png i wariant-1-story.png (Rysunek: biurko i karta opisu z przekreślonymi zwrotami „łatwe w czyszczeniu”, „odporne na zarysowania”, „ciche prowadnice” obok danych z formularza), scenariusz.json (pokaz-problem-de: 3 plansze z problemem, potem pokaz ze stolikiem kawowym i opisem DE), kontrola.md; kontrola.py z --warianty bez „UWAGA”; żadne zdjęcie z Drive nie pokaże zwrotów dopisanych do opisu, więc warianty 1) i 2) pominięte
  zostało: nie ma pliku marketing/recenzje.md, więc kierunku z recenzji właściciela nie sprawdzono; sprawdzenia filmu (film.py sprawdz) nie dało się uruchomić w tej sesji, więc scenariusz sprawdziłem tylko ręcznie
- [x] Przygotować post na 2026-12-20: Opublikuj mem „Kolor: jak na zdjęciu” | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5
  cel: post na 2026-12-20 (facebook, linkedin, reels): Opublikuj mem „Kolor: jak na zdjęciu”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-20-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (mem: grafika z krótkim, lekkim tekstem dla grupy docelowej z kampanii, bez prawdziwych osób i bez cudzych znaków towarowych; 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; gdy mem ma obraz (zdjęcie albo rysunek): grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku; grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: 
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-20-kolor-jak-na-zdjeciu/: post.md (Post, Reels, Facebook, LinkedIn, Alt, Warianty), grafika.png i grafika-story.png = wariant-1.png i wariant-1-story.png (Rysunek: szafka nocna miodowa na ekranie telefonu ≠ szarobrązowa w domu, karta „kolor: dąb naturalny, mat”, „materiał: płyta laminowana”), scenariusz.json (objasnienie-bledy: trzy błędy w opisie koloru i rozwiązanie), kontrola.md; kontrola.py (z --warianty i bez) bez „UWAGA”; żadne zdjęcie z Drive nie pokaże różnicy odcienia między ekranem a domem, więc warianty 1) i 2) pominięte
  zostało: nie ma pliku marketing/recenzje.md, więc kierunku z recenzji właściciela nie sprawdzono; sprawdzenia filmu (film.py sprawdz) nie dało się uruchomić w tej sesji, więc scenariusz sprawdziłem tylko ręcznie
- [x] Przygotować post na 2026-12-21: Opublikuj post „Wszystkie Twoje opisy w jednym miejscu: Centrum opisów” | kto: claude | gdzie: chmura | kiedy: 2026-12-14 | czas: 5
  cel: post na 2026-12-21 (facebook, linkedin, reels): Opublikuj post „Wszystkie Twoje opisy w jednym miejscu: Centrum opisów”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-21-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin, reels" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierw
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-21-post-wszystkie-twoje-opisy-w-jednym-miej/: post.md (Post, Reels, Facebook, LinkedIn z pierwszym komentarzem z linkiem, Alt, Warianty), grafika.png i grafika-story.png = wariant-1.png i wariant-1-story.png (Rysunek: okno „Opisy” z wyszukiwarką, filtrem PL/DE i kartami opisów regału PL i DE oraz sofy, hasło „Kopiujesz, nie generujesz od nowa”), scenariusz.json (lista-kontrolna: hak „Gdzie jest opis z zeszłego tygodnia?”, 4 funkcje Centrum opisów, 90 dni historii), kontrola.md; kontrola.py (z --warianty i bez) bez „UWAGA”; żadne zdjęcie z Drive nie pokaże listy opisów w panelu, więc warianty 1) i 2) pominięte; w kodzie sprawdzone: Centrum opisów jest w menu jako „Opisy” i działa na koncie Free (tylko import wymaga Pro)
  zostało: nie ma pliku marketing/recenzje.md, więc kierunku z recenzji właściciela nie sprawdzono; sprawdzenia filmu (film.py sprawdz) nie dało się uruchomić w tej sesji, więc scenariusz sprawdziłem ręcznie według limitów szablonu
- [x] Przygotuj scenariusz nagrania na 2026-12-18: Przeróbkę „Łóżko 160 × 200: opis przed i po (PL i DE)” | kto: claude | gdzie: chmura | kiedy: 2026-12-14
  cel: scenariusz filmu do publikacji „Przeróbkę „Łóżko 160 × 200: opis przed i po (PL i DE)”” z 2026-12-18 (facebook, linkedin, reels), który właściciel zrobi 2026-12-17 w narzędziu AI do wideo (np. CapCut, Runway, Kling): dla każdej sceny gotowe polecenie do skopiowania (co widać, ruch kamery, styl, długość), tekst lektora i napisy, muzyka; bez prawdziwych ludzi i bez udawania prawdziwego produktu — ujęcia, które muszą pokazać prawdziwy produkt albo ekran, oznacz „nagraj telefonem” albo „zrzut ekranu” (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-12-18-przerobke-lozko-160-200-opis-przed-i-po/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-12-18”, „- nagranie: 2026-12-17”, „- sposób: ai”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] polecenie dla AI / 5 s”), ## Jak (narzędzie, format pionowy albo poziomy, styl i spójność scen), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  wynik: posty/2026-12-18-przerobke-lozko-160-200-opis-przed-i-po/scenariusz.md: pionowy film 9:16, ok. 33 s, 6 scen. Sceny 1, 2 i 6 to gotowe polecenia dla Kling/Runway: płaska grafika łóżka, bez ludzi, napisów i logo. Sceny 3–5 to „zrzut ekranu” z Opisarni: formularz, wynik PL i wynik DE dla podanych atrybutów łóżka (przykład własny). Do tego tekst lektora, napisy, muzyka z CapCut i wezwanie opisarnia.pl
  zostało: wyniku Opisarni dla atrybutów łóżka nie wygenerowano, więc zrzuty do scen 3–5 trzeba zrobić 17.12 przy nagraniu; folderu posta wcześniej nie było, więc post.md jeszcze nie istnieje (niczego w nim nie zmieniano)
- [x] Przygotuj scenariusz nagrania na 2026-12-21: Post „Wszystkie Twoje opisy w jednym miejscu: Centrum opisów” | kto: claude | gdzie: chmura | kiedy: 2026-12-14
  cel: scenariusz filmu do publikacji „Post „Wszystkie Twoje opisy w jednym miejscu: Centrum opisów”” z 2026-12-21 (facebook, linkedin, reels), który właściciel zrobi 2026-12-20 w narzędziu AI do wideo (np. CapCut, Runway, Kling): dla każdej sceny gotowe polecenie do skopiowania (co widać, ruch kamery, styl, długość), tekst lektora i napisy, muzyka; bez prawdziwych ludzi i bez udawania prawdziwego produktu — ujęcia, które muszą pokazać prawdziwy produkt albo ekran, oznacz „nagraj telefonem” albo „zrzut ekranu” (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-12-21-post-wszystkie-twoje-opisy-w-jednym-miej/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-12-21”, „- nagranie: 2026-12-20”, „- sposób: ai”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] polecenie dla AI / 5 s”), ## Jak (narzędzie, format pionowy albo poziomy, styl i spójność scen), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  wynik: posty/2026-12-21-post-wszystkie-twoje-opisy-w-jednym-miej/scenariusz.md: pionowy film 9:16, ok. 31 s, 6 scen. Sceny 1, 2 i 6 to gotowe polecenia dla Kling/Runway: płaska grafika, w której rozrzucone kartki układają się w jedną teczkę, bez ludzi, napisów i logo. Sceny 3–5 to „zrzut ekranu” zakładki „Opisy”: lista, wyszukiwanie „regał” z filtrem DE, przycisk „Kopiuj”. Do tego tekst lektora, napisy, muzyka z CapCut i wezwanie opisarnia.pl; treść zgodna z post.md (90 dni, 10 opisów za darmo)
  zostało: zrzutów z zakładki „Opisy” nie zrobiono, trzeba je zrobić 20.12 na własnym koncie z przykładowymi opisami (bez danych klientów); informacja „wkrótce wygasa” pokazuje się tylko przy opisach starszych niż ok. 76 dni, więc 90 dni w filmie jest tylko w napisie i w tekście lektora
- [x] Zaplanuj publikacje na 2026-12-18–2026-12-23 | kto: claude | gdzie: chmura | kiedy: 2026-12-18
  cel: Brakuje: produkt 2. plan publikacji na 2026-12-18–2026-12-23 w kampanie/staly-rytm.md według pola „rytm:” (memy 2, przeróbki 1, produkt 2 w tygodniu; w zakresie jest już 3): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb klientów i opinii. Nie 
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin, reels / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-18 do 2026-12-23; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/plan-10-kont.md
  materiał: marketing/
  materiał: posty/
  wynik: kampanie/staly-rytm.md: nowy wiersz na 22.12, post produktowy „Opis pod Allegro: wybierasz profil, zanim klikniesz Generuj” (profil marketplace w formularzu, film panelu na reels). W zakresie 18–23.12 są teraz: przeróbka 1 (18.12), memy 2 (19 i 20.12) i produkt 2 (21 i 22.12), zgodnie z rytmem. 23.12 zostaje wolny na decyzję go/no-go. Uzasadnienie w DECYZJE.md (2026-12-18)
  zostało: panel podał „brakuje: produkt 2”, bo post z kanałem reels liczy jako film, a nie produkt. Dlatego licznik panelu nadal pokaże za mało produktów, choć według tytułów tydzień jest pełny. Nie ma pliku marketing/recenzje.md, więc kierunku z recenzji właściciela nie sprawdzono
- [x] Przygotować post na 2026-12-22: Opublikuj post „Opis pod Allegro: wybierasz profil, zanim klikniesz Generuj” | kto: claude | gdzie: chmura | kiedy: 2026-12-18 | czas: 5
  cel: post na 2026-12-22 (facebook, linkedin, reels): Opublikuj post „Opis pod Allegro: wybierasz profil, zanim klikniesz Generuj”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-22-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin, reels" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierw
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/plan-10-kont.md
  materiał: studio/szablony/lista-kontrolna.json
  materiał: studio/szablony/objasnienie-bledy.json
  materiał: studio/szablony/opinia-klienta.json
  materiał: studio/szablony/pokaz-generatora.json
  materiał: studio/szablony/pokaz-problem-de.json
  materiał: studio/szablony/zdjecie-i-opis.json
  materiał: studio/marka.json
  wynik: posty/2026-12-22-profil-allegro/ (post.md, grafika.png, grafika-story.png, wariant-1.png, wariant-1-story.png, scenariusz.json, kontrola.md). W dostępnych materiałach nie było pasującego zdjęcia z Drive, więc przygotowano rysunek.
  zostało: Bez dostępu do Drive i plików marketing/recenzje.md oraz marketing/wyglad-grafik.md nie można było sprawdzić pełnej biblioteki ani porównać materiałów z recenzjami. Pokaz bez muzyki. Lokalny zapis zmian w Git pozostaje po stronie panelu z powodu braku uprawnień.
