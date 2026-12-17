# Shield & Silent: dlaczego od 10.12 nie ma leadów i co dalej

Stan: 17.12.2026, 13:00. Źródła: kontrola marketingu z panelu (`marketing/raporty/kontrola-2026-12-17.md`), rejestr leadów, historia zmian kampanii, zrzuty z Business Suite z 17.12 9:43, wiedza silnika (`dashboard/marketing/wiedza/`).
Oznaczenia: **[fakt]** z danych, **[hipoteza]** prawdopodobne, niepotwierdzone, **[do sprawdzenia]** wymaga spojrzenia w Menedżer reklam albo skrzynkę.

## 1. Wynik w liczbach

| Co | Ile |
|---|---|
| Zapytania od startu reklam (26.11-10.12) | 14 (13 z wiadomości, 1 z formularza) |
| Koszt rozmowy z kampanii „Wiadomości - Cisza” | 12,20 zł (cel 15 zł) |
| Koszt zgłoszenia z „Formularz - Cisza” | 112 zł (cel 25 zł) |
| Oględziny / zadatki / klienci | 1 / 0 / 0 |
| Stracone leady | 10 z 14 |
| Pierwsze odpowiedzi z konkretnym terminem | 0 z 13 |
| Wydane na reklamy do 17.12 11:00 | ok. 632 zł (suma niepełna) |
| Ostatni nowy kontakt | 10.12, 15:36 (lead #1) |
| Suma dziennych budżetów dziś | 194 zł (limit z planu: 50 zł) |

## 2. Oś zdarzeń

| Kiedy | Co się stało | Skutek |
|---|---|---|
| 25.11-6.12 | Kampania „SNS - Wygłuszanie” | 270 zł, 0 leadów, wyłączona 7.12 |
| 26-29.11 | Start „Wiadomości - Cisza” (reklamy S1, S4, S5) | 13 rozmów do 10.12, po ok. 12 zł |
| 6.12 | „Ruch - bon (B1)”, 9 zł dziennie do 19.12 | dużo tanich kliknięć, tylko 31% dochodzi na stronę |
| 9.12 | „Formularz - Cisza” (F1, F4) | 1 zgłoszenie za 112 zł |
| 10.12 15:36 | Ostatni nowy kontakt | od tej chwili 0 |
| **10.12 21:30** | **Wyłączona „Wiadomości - Cisza”**, czyli jedyny kanał, który dawał kontakty | 4,8 dnia bez żadnego kontaktu, a inne kampanie wydawały (ok. 136 zł) |
| 14.12 | Formularz 12 → 42 zł; post „Elastomer” wyłączony | |
| 15.12 15:34 | Post „Elastomer” włączony, 30 zł dziennie | nie emituje, 0 zł, 0 wyświetleń |
| 15.12 16:19 | „Wiadomości - Cisza” włączona ponownie (12 zł) | nauka od nowa |
| 15.12 16:26 | Formularz 42 → 15 zł | nauka od nowa |
| **16.12 21:54** | **„Wiadomości - Cisza” 12 → 140 zł (+1067%)** | nauka od nowa, Meta szuka szerzej i drożej |
| 17.12 do 13:00 | 0 nowych rozmów w panelu | panel liczył na danych z 15.12 (patrz 3.7) |

## 3. Przyczyny: co z czego wynika

### 3.1 Wyłączenie kanału, który dawał kontakty [fakt]
„Wiadomości - Cisza” dawała 13 z 14 zapytań. Po jej wyłączeniu 10.12 przez 4,8 dnia nie przyszedł ani jeden kontakt. Formularz i bon w tym czasie wydawały, ale kontaktów nie dały.
Zasada: nie wyłączać kanału, który daje kontakty, zanim inny się sprawdzi (`wiedza/meta-jak-to-dziala.md`, sekcja 3 pkt 1; `wiedza/zasady-rynku.md`, Czego nie robić 1).

### 3.2 Za dużo zmian, za duże skoki budżetu [fakt]
„Wiadomości - Cisza”: 3 zmiany w 7 dniach (wyłączenie, włączenie, budżet +1067%). Formularz: 2 zmiany w 2 dni. Każda zmiana budżetu ponad ok. 20% albo wyłączenie i włączenie zaczyna naukę Meta od nowa. W tym czasie Meta pokazuje reklamę szerzej i taniej za wyświetlenie, ale nie osobom, które piszą. Przy 13 rozmowach na dwa tygodnie kampania i tak nigdy nie wychodzi z nauki: Meta potrzebuje ok. 50 zdarzeń tygodniowo.
Zasada: decyzje o kampanii co 7 dni, budżet najwyżej ok. 20% na raz (`wiedza/zasady-meta.md`, reguła 7; `wiedza/zasady-rynku.md`, Czego nie robić 6).

### 3.3 Budżet rozproszony na kilka przekazów [fakt]
Naraz działają 3 kampanie „na kontakt” (Wiadomości, Formularz, Elastomer) i 3 różne przekazy (cisza, bony, elastomer). Przy małym budżecie każda dzieli małą liczbę zdarzeń i żadna się nie uczy.
Zasada: jedna kampania kontaktowa, 1-2 przekazy (`wiedza/zasady-meta.md`, reguła 5).

### 3.4 Te same reklamy od 3 tygodni na tym samym obszarze [hipoteza]
S1, S4, S5 chodzą od 26-29.11 na Wrocław i 40 km. Na zrzutach S1 + S4 + S5 to 19 834 wyświetlenia za 190 zł i 0 rozmów, a przy dawnym koszcie powinno być ok. 20. Ludzie z okolicy, którzy mieli napisać, już napisali albo przewijają reklamę. Częstotliwości nie ma w danych panelu, więc tego nie potwierdzamy [do sprawdzenia: kolumna „Częstotliwość” w Menedżerze, powyżej 3 w tygodniu to zmęczenie].

### 3.5 Możliwe złe ustawienie zestawu [do sprawdzenia]
Jeśli cel skuteczności zestawu „Wiadomości - Cisza” nie jest „Maksymalizuj liczbę rozmów” albo droga do wiadomości jest zepsuta (Messenger, połączenie z Instagramem, powitanie), kampania płaci za wyświetlenia i kliknięcia bez rozmów. Sprawdzenie: Menedżer reklam → zestaw → cel skuteczności; okres 15.12-dziś, kolumna „Kliknięcia w link”: ponad 30 kliknięć i 0 rozmów oznacza zepsutą drogę.

### 3.6 Leady były, ale nie zamieniły się w klientów [fakt]
14 zapytań → 1 oględziny → 0 klientów, 10 straconych. Żadna z 13 pierwszych odpowiedzi nie miała terminu do wyboru. Klient z reklamy pyta o cenę u kilku firm naraz; wygrywa ta, która od razu daje cenę i dwa terminy.
Zasada: każda odpowiedź z ceną i dwoma terminami oględzin; kolejne próby po 1, 3, 7 i 14 dniach (`wiedza/zasady-sprzedaz.md`, reguły 3, 4 i 15).
Wniosek: więcej leadów z reklam nie da klientów, dopóki odpowiedzi nie zmieniają się w terminy.

### 3.7 Panel był ślepy [fakt]
- Kontrola co 2 godziny liczyła na migawkach z 15.12 20:10. Świeże liczby z Meta pobierała tylko po otwarciu widoku Marketing. Naprawione 17.12 (commit 51af455): każda kontrola najpierw wczytuje liczby z Analizy Meta.
- Licznik rozmów w Meta pokazuje „--” także wtedy, gdy ludzie piszą (7-13.12: 6 rozmów, licznik pusty). Rozmowy liczy się w skrzynce Business Suite.
- Token panelu ma tylko odczyt reklam. Skrzynki panel nie czyta, więc nowe wiadomości widzi tylko właściciel.

### 3.8 Tanie kliknięcia to nie klienci [fakt]
B1 (bon): 251 kliknięć po 0,38 zł, ale do strony dochodzi 31% kliknięć (48 ze 157 w tygodniu 7-13.12). Kampania ruchu szuka ludzi, którzy klikają, a nie tych, którzy kupują. Ocenia się ją po sprzedaży bonów, nie po kliknięciach (`wiedza/zasady-rynku.md`, Czego nie robić 2).

## 4. Lekcje na przyszłość

1. Kanału, który daje kontakty, nie wyłączamy, zanim inny da kontakty taniej.
2. Budżet zmieniamy najwyżej o ok. 20% na raz i najwyżej raz na kilka dni. Ocena po 7 dniach, nie po kilku godzinach.
3. Jedna kampania kontaktowa (wiadomości), 1-2 przekazy. Reszta wyłączona albo z jasnym terminem oceny.
4. Kampanie porównujemy kosztem rozmowy i klienta, nie wyświetleniami ani kliknięciami.
5. Każda odpowiedź na zapytanie: cena + dwa terminy oględzin + prośba o wybór. Bez tego reklama płaci za leady, które przepadają.
6. Rozmowy liczymy w skrzynce, nie w liczniku Meta.
7. Reklamy odświeżamy co 2-3 tygodnie albo gdy częstotliwość przekracza 3 w tygodniu: nowa grafika, nowy konkret (termin, cena, promocja).
8. Przed świętami (24-27.12 martwy okres) umawiamy oględziny najpóźniej do 23.12.

## 5. Plan: co teraz i dlaczego

**Dziś, 17.12 (klika właściciel, token panelu nie zmienia reklam):**
1. Menedżer reklam → zestaw „Wiadomości - Cisza” → cel skuteczności = „Maksymalizuj liczbę rozmów”, miejsce konwersji Messenger i Instagram. Jeśli inaczej: popraw, to przyczyna. *Dlaczego: bez tego reszta nie ma sensu.*
2. „Wiadomości - Cisza”: 140 → 50 zł dziennie, nie wyłączać. *Dlaczego: 0 rozmów przy ponad 3× celu wydatku; obniżka ogranicza koszt sprawdzenia, wyłączenie zeruje naukę. Zmienia to decyzję właściciela z 16.12 (do 200 zł dziennie do 20.12).*
3. Post „Elastomer”: wyłączyć. *Dlaczego: od 15.12 nie emituje, a podnosi sumę budżetów i miesza przekaz.*
4. Formularz: F1 wyłączyć (0 leadów za 32,56 zł), F4 zostawić do oceny 21.12 (1 lead za 80,65 zł).
5. B1 (bon): zostawić do 19.12, ocenić po sprzedaży bonów.
6. Skrzynka: sprawdzić też „Prośby o wiadomość” i „Spam”.
7. Obecne leady: telefon do #1 (oględziny, termin montażu, zadatek), szkice z ceną i dwoma terminami do #6 i #2, jedna wiadomość do #4, #5, #7, #9-#14. *Dlaczego: to jedyna droga do klienta przed świętami; nowy lead z reklamy potrzebuje kilku dni do oględzin.*

**Jutro, 18.12, 12:00, jedna decyzja:**
- Jest rozmowa w skrzynce z „Wiadomości - Cisza” → zostaw 50 zł, bez zmian do 21.12.
- Nie ma → wyłącz i uruchom nową reklamę z nowym przekazem (nie kopię starej): konkretne wolne terminy przed świętami, cena od 1 590 zł, −10% z kodem ŚWIĘTA do 31.12. Reklamę przygotowuje agent dziś, właściciel ją wrzuca.

**21.12:** ocena tygodnia: koszt rozmowy, oględziny, klienci; decyzja o budżecie na 28.12-10.01.

## 6. Czego jeszcze nie wiemy

- Czy odczyt Meta na serwerze (8:00, 14:00, 20:00) zapisuje dane. Pierwsza kontrola po poprawce to 15:00; jeśli nadal pokaże „ostatnia migawka 15.12”, odczyt nie działa.
- Cel skuteczności i częstotliwość w zestawie „Wiadomości - Cisza”.
- Czy dziś ktoś napisał (skrzynka).
- Czy ktoś kupił bon z reklamy B1.

## 7. Dokumenty wiedzy na serwerze

Wiedza ogólna silnika (`dashboard/marketing/wiedza/`, stan 15.12.2026):
- `meta-jak-to-dziala.md`: co jest czym w Meta, skąd są liczby, dlaczego kontakty spadają.
- `zasady-meta.md`: 21 reguł Meta Ads (cele, nauka, kreacje, obsługa leada, mały budżet).
- `zasady-sprzedaz.md`: 23 reguły sprzedaży po zapytaniu (oferta, terminy, follow-up).
- `zasady-rynku.md`: zasady rynku, mały budżet kontra duży, czego nie robić.
- `zasady-google-opinie.md`: Google Ads, wizytówka, opinie, strona.

Dokumenty Shield & Silent (`szkice/shield-silent/marketing/dokumenty/`, spis w `INDEKS.md`): ocena rynku Wrocławia i 45 firm (`rynek/`), analiza Meta z 14-15.12 (`meta/`), plany (`plany/`, w tym ten plik), audyt konkurencji (`audyt/`), partnerstwa (`partnerstwa/`).
