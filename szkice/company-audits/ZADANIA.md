# Zadania: Oprogramowani (integracje ERP ↔ sprzedaż)

> Jedyna lista zadań projektu. Czyta ją panel i agenci.
> Wiersz: `- [ ] Tytuł | kto: claude | gdzie: pc | kiedy: RRRR-MM-DD | pora: noc | czas: 30 | wymaga: zgoda`
> Stany: `[ ]` do zrobienia, `[~]` w toku, `[!]` zablokowane (dodaj `blokada: powód`), `[x]` zrobione.
> Pola są opcjonalne. kto: claude, codex, ty. gdzie: pc, mac, chmura. pora: dzień, noc. czas: minuty Twojej pracy. wymaga: zgoda, odbiór.
> Etap to nagłówek `## Etap: nazwa` i wiersz `termin: RRRR-MM-DD` pod nim. Etap bez otwartych zadań jest zamknięty.
> Szczegóły zadania: wcięte wiersze pod zadaniem (cel:, gotowe gdy:, materiał:, kroki `- [ ]`, wynik:, decyzja:, zostało:).

> Uzupełnione danymi z PC (audyt 2026-11-14). `[x]` tylko dla rzeczy widocznych w plikach lub dokumentach.

## Etap: Narzędzia i wiedza

- [x] Biblioteka wiedzy: research, branża, uzasadnienia, walidacja
- [x] Narzędzie audytu z backendem i raportem PDF
- [x] Lokalny model AI w audycie (propozycje, gotowość, analiza)
- [x] Dokumentacja systemu śledzenia zleceń (scanner/)
- [ ] Znajdź przyczynę błędu 502 w ocenie gotowości AI | kto: claude | gdzie: mac
  cel: ocena gotowości w narzędziu audytu zwraca wynik zamiast błędu 502
  gotowe gdy: ocena gotowości na przykładowym kwestionariuszu kończy się wynikiem, albo w wynik: opisana przyczyna i poprawka
  materiał: KARTA.md#Zasoby i ograniczenia
  Model lokalnie przez Ollamę na Macu (qwen3:14b), backend na localhost:5050; dlatego zadanie zostaje na Macu.

## Etap: Założenie firmy

- [x] Projekty umowy wspólników, NDA z klientem, umowy o dzieło i wdrożeniowej
- [x] Zgoda pracodawcy na działalność (dokument z 2026-10-27)
- [x] Forma działalności: JDG + umowa o dzieło, sp. z o.o. później (D09, 2026-11-14)
- [x] Nazwa marki: Oprogramowani (strategia 2026-08-24)

## Etap: Walidacja rynku
termin: 2026-12-18

- [x] Lista firm z danych publicznych: LeadyV2 ocenił 145 firm meblarskich (2026-09-02)
- [x] Podłącz dysk z kopią PC do Maca (folder Reaserch) | kto: ty | gdzie: mac | kiedy: 2026-11-27 | czas: 2
  cel: lista LeadyV2 trafia na serwer, żeby agent wybrał 10 firm
  gotowe gdy: dysk z folderem Migracja-PC-2026-11 jest podłączony do Maca, a Claude wgrał folder Reaserch na serwer
  Podłącz dysk i napisz w rozmowie z Claude: „dysk podłączony”. Wgranie (bez plików .env i kluczy) i commit robi Claude.
- [-] Wybierz 10 firm z listy LeadyV2 i przygotuj szkice wiadomości | kto: claude | gdzie: chmura | kiedy: 2026-11-21 | anulowano: 2026-12-03 | powód: lista LeadyV2 niedostępna, zastąpiona leady-2026-12-03
  cel: 10 firm z listy LeadyV2 do pierwszego kontaktu, każda z uzasadnieniem wyboru i szkicem wiadomości
  gotowe gdy: w repozytorium projektu plik z 10 firmami (nazwa, powód wyboru, szkic pierwszej wiadomości); nic nie wysłane
  materiał: Reaserch/LeadyV2
  materiał: KARTA.md#Cel
  materiał: kampanie/pozyskanie-klientow.md
  materiał: KARTA.md#Zasady pracy agentów
  Reaserch/LeadyV2: folder powstanie w repozytorium w zadaniu „Podłącz dysk z kopią PC do Maca (folder Reaserch)” (po:); dziś jest tylko na dysku zewnętrznym, Migracja-PC-2026-11/projekty/Reaserch.
  Zaczyna się po wgraniu folderu Reaserch na serwer (20.11). Gdy listy nadal nie ma w Reaserch/, agent oznacza [!] z blokadą „brak listy LeadyV2 na serwerze”.
  Wiadomość bez ceny; kontakt z firmami zatwierdzony 2026-11-14, wysyłka tylko przez właściciela.
  wynik: nic nie powstało: na serwerze nie ma folderu Reaserch/ ani żadnego pliku z listą LeadyV2 (sprawdzone 2026-11-27 w folderze projektu i w folderze karty); jest tylko research/ z analizami rynku, bez listy firm
  zostało: 10 firm i szkice wiadomości: nie zrobione, bo brak listy; zadanie „Podłącz dysk z kopią PC do Maca” jest odhaczone, ale folder Reaserch nie dotarł na serwer. Firm nie wybierałem z pamięci ani z sieci, żeby nie zgadywać nazw spoza listy LeadyV2
  następne: Wgraj folder Reaserch (lista LeadyV2) z dysku Migracja-PC-2026-11 na serwer | kto: ty | kiedy: 2026-11-28
  1.12: folderu Reaserch/LeadyV2 nadal nie ma na serwerze, choć „Podłącz dysk…” jest zamknięte. Decyzja w zadaniu „Oprogramowani: dane do strony i decyzje” (Strona WWW, pole „Lista firm LeadyV2”).
- [x] Wybierz 10 firm z nowej listy leadów i przygotuj szkice wiadomości | kto: claude | gdzie: chmura | kiedy: 2026-12-03
  cel: nowa lista firm z publicznych źródeł w miejsce LeadyV2 i 10 firm priorytetu A ze szkicem pierwszej wiadomości
  gotowe gdy: leady/leady-2026-12-03.md i .csv (20–30 firm, kontakt firmowy, źródło, powód, ból, priorytet) oraz leady/szkice-wiadomosci-2026-12-03.md z 10 szkicami; nic nie wysłane
  materiał: leady/leady-2026-12-03.md
  materiał: leady/leady-2026-12-03.csv
  materiał: leady/szkice-wiadomosci-2026-12-03.md
  materiał: marketing/STRATEGIA.md
  wynik: 27 firm (A 10, B 9, C 8; 23 z Dolnego Śląska) z ogłoszeń o pracę na OLX i Jooble (17.11–01.12.2026), stron firm, historii klientów BaseLinkera i referencji partnerów Comarch; 10 szkiców do firm A (Libra SOFA, FRESH, Cucina Gluten Free, Enotech, Shoplet, COME-ON Tennis, Puro Cosmetics, Meblobud, Perfekt, Lion's Group), każdy z jednym zdaniem ze źródła, bez ceny, z propozycją bezpłatnej 30-minutowej rozmowy i „najpierw demo”
  zostało: ogłoszenia mogą być już zamknięte (sprawdzić przed wysłaniem); FRESH: powiązanie ogłoszenia z fresh.wroclaw.pl do potwierdzenia; Shoplet i Meblobud mają tylko telefon albo formularz; zdanie z przypadku ze STRATEGIA.md nie jest dopisane
  2.12: Medfuture usunięte z listy po uwadze właściciela (ogłoszenie dotyczy osoby do aktualizacji ofert, wniosek o zamówieniach szedł za daleko); w jego miejsce COME-ON Tennis
- [ ] Napisz do 10 wybranych firm z nowej listy leadów | kto: ty | kiedy: 2026-11-25 | czas: 30 | po: Wybierz 10 firm z nowej listy leadów
  cel: pierwsza wiadomość do 10 firm wysłana nowym kanałem właściciela
  gotowe gdy: 10 firm dostało pierwszą wiadomość bez ceny; data i kanał zapisane w notatce pod tym zadaniem
  materiał: leady/dzwon-dzis.md
  materiał: demo/zamowienie-z-maila.html
  materiał: KARTA.md#Zasady pracy agentów
  materiał: kampanie/pozyskanie-klientow.md
  materiał: leady/leady-2026-12-03.md
  materiał: leady/szkice-wiadomosci-2026-12-03.md
  materiał: leady/telefony-2026-12-03.md
  materiał: leady/poszlaki-2026-12-03.md
  materiał: leady/leady-olx-2026-12-03.md
  materiał: leady/leady-2026-12-08.md
  pyta: Data wysłania [data]; Kanał wysyłki [tekst, np. nazwa kanału]
  Szkice: wynik zadania „Wybierz 10 firm z listy LeadyV2 i przygotuj szkice wiadomości” (panel dopisze plik jako materiał). Oferta z ceną wymaga osobnej zgody.
  Termin 25.11: 4 dni po wyborze firm (21.11), zapas na wgranie listy i przegląd szkiców.
  3.12: lista LeadyV2 zastąpiona nową listą (leady/leady-2026-12-03.md); szkice do 10 firm A w materiale. Wysyłasz sam: e-mail na adres firmy albo formularz, telefon przy Shoplet i Meblobud.
- [ ] Przeprowadź rozmowy z firmami, które odpisały | kto: ty | kiedy: 2026-12-01 | czas: 60 | po: Napisz do 10 wybranych firm | licznik: rozmowy
  cel: z każdą firmą, która odpisała, rozmowa o potrzebie integracji ERP ↔ sprzedaż albo jasna odmowa
  gotowe gdy: każda firma, która odpisała, ma rozmowę za sobą albo odmowę; pod zadaniem po jednej notatce na rozmowę (klient N: potrzeba, ERP, kanały sprzedaży), bez nazwisk
  materiał: KARTA.md#Poza zakresem
  Licznik: liczba przeprowadzonych rozmów. Bez podawania cen na pierwszym spotkaniu (KARTA.md, Poza zakresem).
- [ ] Przygotuj szkice ofert dla firm po rozmowie | kto: claude | gdzie: chmura | kiedy: 2026-12-02 | po: Przeprowadź rozmowy z firmami
  cel: dla każdej firmy po rozmowie gotowy szkic oferty: audyt procesów jako pierwszy krok, zakres i cena
  gotowe gdy: w repozytorium projektu plik oferty dla każdej firmy z notatek pod zadaniem „Przeprowadź rozmowy…” (klient N); cena wyliczona wzorem z godzin i stawki z karty; nic nie wysłane
  materiał: KARTA.md#Zasoby i ograniczenia
  materiał: KARTA.md#Zasady pracy agentów
  Kwot nie wymyśla model: godziny × stawka 220 zł/h netto, rabat dla pierwszych firm według karty; zakres bez pozycji z „Poza zakresem”.
- [ ] Wyślij oferty firmom po rozmowie | kto: ty | kiedy: 2026-12-04 | czas: 30 | po: Przygotuj szkice ofert dla firm po rozmowie | licznik: oferty
  cel: każda firma po rozmowie dostała ofertę z ceną
  gotowe gdy: każda firma z notatek rozmów dostała ofertę albo w notatce powód, dlaczego nie
  materiał: kampanie/pozyskanie-klientow.md
  Licznik: liczba wysłanych ofert. Oferta z ceną to Twoja decyzja; wysyłasz sam.
- [x] Oferta na Useme: 2500 zł, 7 dni (bez odpowiedzi do 14.11)
- [x] Asystent Useme na serwerze: usługa, 188 testów, bez automatycznej wysyłki i komentarzy (2026-11-17)
- [x] Hasło do panelu zleceń: `ssh -t ops@2.29.181.133 sudo ustaw-haslo-zlecen` | kto: ty | czas: 2
- [ ] Zapisz przykładowy e-mail Useme o nowym zleceniu w repozytorium asystenta | kto: ty | czas: 5
  cel: agent ma wzór e-maila do napisania odczytu zleceń
  gotowe gdy: plik .eml z jednym e-mailem Useme o nowym zleceniu leży w repozytorium asystent-useme (np. w danych testowych)
  Wystarczy, że wkleisz treść e-maila (albo plik .eml) w rozmowie z Claude. Dane osobowe i linki z tokenami logowania usuwa agent i to on zapisuje plik w repozytorium (porządki 2026-11-21).
- [ ] Napisz odczyt e-maili Useme na serwerze, który przekazuje zlecenia asystentowi | kto: claude | gdzie: chmura | po: Zapisz przykładowy e-mail Useme
  cel: nowe zlecenie z e-maila Useme trafia do asystenta bez ręcznego kopiowania
  gotowe gdy: test na przykładowym e-mailu przechodzi, a zlecenie pojawia się w kolejce asystenta; usługa niewdrożona bez zgody
  materiał: KARTA.md#Zakres
  Czeka na przykładowy e-mail od właściciela. Asystent działa bez automatycznej wysyłki ofert i komentarzy.
- [ ] Dodaj powiadomienie ntfy o nowym zleceniu z Useme | kto: claude | gdzie: chmura | po: Napisz odczyt e-maili Useme
  cel: właściciel dostaje powiadomienie ntfy, gdy odczyt e-maili znajdzie nowe zlecenie
  gotowe gdy: test wysyła jedno powiadomienie na każde nowe zlecenie i żadnego na powtórzone
  materiał: KARTA.md#Zakres
- [ ] Przenieś historię zleceń (data/jobs.db) z kopii PC na serwer | kto: claude | gdzie: chmura
  cel: historia zleceń z PC dostępna asystentowi Useme na serwerze
  gotowe gdy: data/jobs.db na serwerze ma tyle samo zleceń co kopia z PC; asystent czyta ją bez błędów
  materiał: KARTA.md#Zasady pracy agentów
  Migracja danych wymaga zgody właściciela. Jeśli pliku z kopii PC nie ma na serwerze, oznacz [!] z blokadą.
- [ ] Podsumuj skuteczność asystenta Useme | kto: claude | gdzie: chmura
  cel: wiadomo, ile ofert wysłano, ile dostało odpowiedź i dlaczego zlecenia odrzucano
  gotowe gdy: w wynik: liczby dla każdego kroku i jedno zdanie wniosku
  - [ ] wysłane oferty
  - [ ] odpowiedzi na oferty
  - [ ] odrzucone zlecenia i powody
  Liczy z data/jobs.db; bez historii z PC wynik obejmie tylko zlecenia z serwera.

## Etap: Pilotaż u klienta 1

- [x] Narada nad MVP śledzenia zleceń i lista pytań do firmy

## Do rozplanowania
- [x] Oprogramowani: strategia marketingowa na konkretnych przypadkach | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: właściciel 2.12: marketing ma mówić konkretnymi przypadkami z jego doświadczenia (ERP za 300 tys. i więcej pracy, Allegro zamiast pakietu 1000 portali, integracja 30 tys. u dostawcy ERP vs 5 tys. u nas), a nie ogólnikami „masz problem? / też tak masz?”; strategia w marketing/STRATEGIA.md widoczna w panelu (Marketing → Strategia)
  gotowe gdy: marketing/STRATEGIA.md uzupełniona (bez zmiany sekcji „Zasada” i „Przypadki”, tylko dopisane): grupy odbiorców przypisane do przypadków, kanały i rytm do 18.12, dla każdego przypadku 3 formy (post, krótki film albo pokaz, reklama/wiadomość) z haczykiem w pierwszym zdaniu z liczbami z przypadku; zaplanowane posty Oprogramowani od 3.12 w kampanie/pozyskanie-klientow.md i ich post.md przepisane na przypadki (tytuły zostają, gdy pasują, inaczej nowe wiersze publikacji zamiast starych); zgodność z DECYZJE.md (licencja, ceny, „Najpierw demo. Potem płacisz.”); bez nazw firm i programów klientów; teksty w akapitach; w wyniku lista zmienionych postów; nic nie publikowane
  materiał: marketing/STRATEGIA.md
  materiał: kampanie/pozyskanie-klientow.md
  materiał: DECYZJE.md
  materiał: marketing/formy-grudzien.md
  wynik: marketing/STRATEGIA.md uzupełniona (sekcje „Zasada” i „Przypadki” bez zmian): granice tekstów (tylko liczby z przypadków, 5 tys. zł tylko jako cena z przypadku 3, licencja zamiast „kodu na własność”, „Najpierw demo. Potem płacisz.” w każdym wezwaniu), grupy odbiorców dla każdego przypadku, kanały, rytm 3–16.12 z pomiarem 18.12 i dla każdego przypadku post, film na planszach oraz reklama i pierwsze zdanie wiadomości lub oferty na Useme, wszystkie z liczbą w pierwszym zdaniu. Zmienione posty: 3.12 „300 tys. zł za ERP, a pracy przybyło” (posty/2026-12-03-gdzie-ginie-zamowienie-2/, nowy tekst i grafika); 4.12 „Chcesz Allegro, dostajesz ofertę na 1000 portali” (posty/2026-12-04-film-pokaz-integracji/, nowy tekst i plansze filmu); 7.12 „Integracja sklepu: 30 tys. u dostawcy, 5 tys. u nas”; 8.12 „Zanim wydasz 300 tys.: lista tego, co robicie ręcznie” (posty/2026-12-08-gdzie-ginie-zamowienie-3/, nowy tekst i grafika); 9.12 „Płacisz za 1000 portali, sprzedajesz na jednym”; 11.12 „Za co dostawca liczy 30 tys. zł za integrację”; 14.12 „300 tys. zł zapłacone przed zobaczeniem efektu”; 16.12 „300 tys., 1000 portali, 30 tys.: trzy oferty, trzy pytania”. Posty z 7–16.12 to nowe wiersze w kampanie/pozyskanie-klientow.md w miejsce pięciu dawnych (przegląd, strona, 12 sztuk, kartka po przeglądzie, najlepiej sprzedający się mebel), każdy z post.md i grafika.png w posty/2026-12-07-przypadek-3-integracja-sklepu/, posty/2026-12-09-przypadek-2-jeden-kanal/, posty/2026-12-11-przypadek-3-zakres/, posty/2026-12-14-przypadek-1-demo/, posty/2026-12-16-trzy-przypadki/; źródła grafik w posty/przypadki/ w repozytorium. Ustalenia w DECYZJE.md (2026-12-02). Nic nie opublikowane.
  zostało: filmu z 4.12 nie złożyłem ani nie obejrzałem: plansze w scenariuszu są nowe, film składa panel ponownie, a opis A4 dołączany do posta mówi jeszcze o zamówieniu z Allegro bez wątku 1000 portali; filmy na planszach do przypadków 1 i 3 są tylko opisane w strategii, nie powstały; reklamy w Google Ads to same teksty, bo budżet testu czeka na Twoją zgodę; zadanie z 7.12 o wpisach serii „Gdzie ginie zamówienie” (10–17.12) nadal ma stary temat, a strategia zaleca, żeby i te wpisy zaczynały się od przypadku; zdania „widziałem firmę” i opisy przypadków opierają się wyłącznie na Twoich słowach z 2.12; grafiki są złożone krojem zastępczym

- [x] Zebrać nowsze materiały z PC (audyt 2026-11-14)
- [x] Zacommitować nieśledzone pliki w CompanyAudits (commit „wip: migracja z PC”, 2026-11-16)
- [x] Część Useme w osobnym repozytorium asystent-useme (2026-11-16)
- [x] Strona oprogramowani.com, nowa wersja (2026-11-04)
- [x] Zaproponuj formy marketingu Oprogramowani na grudzień (poza Reels) | kto: claude | gdzie: chmura | kiedy: 2026-11-19
  cel: 3–5 form marketingu dopasowanych do grupy docelowej, każda z przykładem i rytmem, gotowe do wpisania na oś czasu
  gotowe gdy: plik marketing/formy-grudzien.md w folderze karty: dla każdej formy kanał, dla kogo, przykład tematu, częstotliwość, nakład pracy i czy film robi studio (pokaz albo objaśnienie); rekomendacja 3 form na start
  materiał: KARTA.md
  wynik: powstał marketing/formy-grudzien.md (folder karty): 5 form (bezpłatny przegląd drogi zamówienia, pokaz integracji z jednostronicowym opisem, seria na LinkedIn „Gdzie ginie zamówienie”, list papierowy, grupy na Facebooku), każda z kanałem, odbiorcą, przykładem tematu, częstotliwością, nakładem pracy i filmem ze studia (pokaz albo objaśnienie); rekomendacja na start: przegląd, pokaz integracji, seria na LinkedIn; 4 warianty z kosztem i oś czasu 24.11–18.12; pytania 6 i 7 w KARTA.md
  decyzja: które formy wchodzą na grudzień (propozycja: A, B, C; pytanie 6 w KARTA.md) i czy jest demo integracji do nagrania (pytanie 7)
  następne: Przygotuj arkusz i wzór notatki bezpłatnego przeglądu drogi zamówienia | kto: claude | kiedy: 2026-11-24
- [x] Przygotuj arkusz i wzór notatki bezpłatnego przeglądu drogi zamówienia | kto: claude | gdzie: chmura | kiedy: 2026-11-24
  z pytania 6, 2026-11-21
  wynik: powstał folder przeglad-zamowienia/: arkusz rozmowy na 30 minut (przeglad-zamowienia/arkusz-rozmowy.pdf, 2 strony A4: 8 pytań z dopytaniami, rysunek sześciu przystanków zamówienia, wzór na godziny przepisywania, zamknięcie i lista „czego nie robię”); notatka dla firmy do wypełnienia w przeglądarce (przeglad-zamowienia/notatka.html: klikasz w tekst, zaznaczasz przystanki z ręcznym przepisywaniem, godziny liczy wzór, przycisk zapisuje PDF); pusty wzór (przeglad-zamowienia/notatka-wzor.pdf) i przykład na zmyślonych danych (przeglad-zamowienia/notatka-przyklad.pdf); teksty (przeglad-zamowienia/teksty.md): zdanie do pierwszej wiadomości w dwóch wersjach, odpowiedź na „o co chodzi?”, wpis na LinkedIn, wiadomość z notatką. Nic nie zostało wysłane ani opublikowane.
  decyzja: czy arkusz, wzór notatki i teksty idą w tej postaci do wiadomości z 25.11 i na rozmowy; do potwierdzenia zwłaszcza zdanie „Co dalej” w notatce (audyt procesów jako następny krok, bez ceny), podpis Krystiana z numerem 663 206 373 i obietnica „notatka w dwa dni”
  zostało: wypełniania notatki w przeglądarce (klikanie w pola, zaznaczanie przystanków, zapamiętywanie treści, przycisk PDF) nie sprawdziłem ręcznie; sprawdzony jest wygląd pustego wzoru i przykładu oraz wynik wzoru w przykładzie (75 × 16 min = 20 godzin); arkusz nie był wypróbowany w rozmowie, więc 8 pytań w 30 minut to założenie; pliki złożone krojem zastępczym, bo krojów strony nie ma na serwerze; w wpisie na LinkedIn „cztery razy” i „dzień pracy” to obraz z biblioteki wiedzy, nie nasz pomiar
- [x] Przygotuj scenariusz filmu i jednostronicowy opis pokazu integracji | kto: claude | gdzie: chmura | kiedy: 2026-11-27
  z pytania 6, 2026-11-21
  wynik: film: posty/2026-12-04-film-pokaz-integracji/scenariusz.json (folder karty; objaśnienie na planszach ze studia, szablon „przed i po”, do 30 s, składa panel bez nagrywania): „Ile razy przepisujesz jedno zamówienie?”, dziś 4 ręczne kroki (Allegro, Excel, magazyn, kartka na halę), po integracji 1 krok zatwierdzenia w biurze, „Biuro odpisuje klientom, zamiast przepisywać”; obok post.md z tabelą plansz i tekstami na LinkedIn i Facebook (publikacja 4.12). Opis A4: pokaz-integracji/opis-pokazu.pdf (podgląd pokaz-integracji/opis-pokazu.png, źródło pokaz-integracji/opis-pokazu.html): schemat przed i po na zmyślonym zamówieniu, dla kogo, z jakimi programami, 4 kroki współpracy i „Najpierw demo. Potem płacisz.”, bez ceny, kontakt jak na wizytówce. Ustalenia w DECYZJE.md (2026-11-27). Nic nie opublikowane ani nie wysłane.
  decyzja: czy film (5 plansz) i opis A4 w tej postaci idą do publikacji 4.12 i do drugiej wiadomości do firm; zwłaszcza obietnica „nie chcesz dalej, nie płacisz” z warunkiem „opisane zlecenie z potwierdzonymi widełkami” i lista programów (Allegro, BaseLinker, Subiekt, Optima, enova, KSeF), z którymi integracji nie pokazaliśmy jeszcze na działającym demo
  zostało: filmu nie złożyłem i nie obejrzałem: składa go panel ze scenariusza; plansza końcowa studia mówi jeszcze „Na początek audyt procesów”, a nie „Najpierw demo”, więc zachęta na końcu filmu różni się od opisu; działającego demo nie ma, więc to objaśnienie, a nie nagranie pokazu; opis złożony krojem zastępczym (krojów strony nie ma na serwerze)
  następne: Zmień planszę końcową studia na obietnicę „Najpierw demo. Potem płacisz.” ze strategii z 26.11 | kto: agent | kiedy: 2026-12-01
- [x] Przygotuj 3 wpisy serii „Gdzie ginie zamówienie” (1–8.12) i scenariusz filmu objaśniającego | kto: claude | gdzie: chmura | kiedy: 2026-11-30
  z pytania 6, 2026-11-21
  wynik: 3 wpisy w folderze karty, każdy z tekstem na LinkedIn i Facebook oraz opisem alternatywnym: posty/2026-12-01-gdzie-ginie-zamowienie-1/ (post.md i scenariusz.json: film na planszach ze studia, szablon „objaśnienie”, do 30 s, składa panel: „Klient zmienił kolor, hala nie wie”, front wycięty w starym kolorze, zmiana od razu na tablicy hali, „Najpierw demo na przykładowych zleceniach”), posty/2026-12-03-gdzie-ginie-zamowienie-2/ (post.md, grafika.png: „Trzy skrzynki zamówień. Jedna hala.”), posty/2026-12-08-gdzie-ginie-zamowienie-3/ (post.md, grafika.png: „Mebel pojechał. Faktura czeka.”); źródła grafik w posty/gdzie-ginie-zamowienie/ w repozytorium. Tematy nie powtarzają postów kampanii z 2–16.12; ustalenia w DECYZJE.md (2026-11-30). Nic nie opublikowane.
  decyzja: czy 3 wpisy i film w tej postaci idą na Twój profil na LinkedIn 1.12, 3.12 i 8.12 (z kopią na Facebooku); zwłaszcza przykłady sytuacji z wpisów (zmiana koloru przez telefon, faktura przepisywana po wysyłce), które są zmyślone, nie z naszych rozmów
  zostało: filmu nie złożyłem ani nie obejrzałem (składa go panel ze scenariusza); plansza marki na końcu filmu mówi jeszcze „Na początek audyt procesów”, a plansza 4 o demie, dopóki nie zmieni jej zadanie z 1.12; grafiki złożone krojem zastępczym (krojów strony nie ma na serwerze)
  następne: Dopisz do posty/SUROWIEC.md obserwacje z pierwszych rozmów przed wpisami 4–6 | kto: ty | kiedy: 2026-12-06
- [x] Przyjmij film i opis pokazu integracji | kto: ty | kiedy: 2026-12-02 | czas: 45
  z pytania 6, 2026-11-21
- [x] Przygotuj 3 wpisy serii „Gdzie ginie zamówienie” (10–17.12) z surowca po rozmowach | kto: claude | gdzie: chmura | kiedy: 2026-12-07
  z pytania 6, 2026-11-21
  wynik: 3 wpisy z grafiką, każdy z tekstem na LinkedIn i Facebook: 10.12 „300 tys. zł za ERP, a zamówienie dalej przepisywane” (posty/2026-12-10-gdzie-ginie-zamowienie-4/), 15.12 „1000 portali w ofercie, a na regale pusto” (posty/2026-12-15-gdzie-ginie-zamowienie-5/), 17.12 „30 tys. zł za integrację. A co z fakturą?” (posty/2026-12-17-gdzie-ginie-zamowienie-6/). Każdy zaczyna się od przypadku ze strategii i pokazuje jedno miejsce, w którym ginie zamówienie: biuro, stany, faktura. Źródła grafik w posty/gdzie-ginie-zamowienie/. Nic nie opublikowane.
  zostało: wpisy nie są z rozmów z firmami, bo notatek z rozmów jeszcze nie ma (posty/SUROWIEC.md jest pusty); oparłem je na Twoich trzech przypadkach i bibliotece wiedzy, a sytuacje w środku (przepisywanie zamówienia, ostatnia sztuka na Allegro, czekająca faktura) to typowe przykłady, nie opisy tamtych firm. Z postami kampanii wychodzi publikacja codziennie 7–11.12 i 14–17.12, a strategia zakłada 2–3 w tygodniu.
- [x] Przygotuj arkusz i wzór notatki bezpłatnego przeglądu drogi zamówienia | kto: claude | kiedy: 2026-11-24
  wynik: zamknięte przy porządkach 2026-11-21 (duplikat: to samo zadanie jest wyżej, z pytania 6, z polem gdzie: chmura)
- [x] Porządki spraw właściciela: pytania w karcie i Twoje zadania | kto: claude | gdzie: chmura | kiedy: 2026-11-21
  cel: zostawić właścicielowi tylko sprawy, których nie rozstrzygnie nikt inny (pieniądze, dane prawne i firmowe, działania nieodwracalne albo na zewnątrz, zakres i terminy, rzeczy fizyczne, fakty znane tylko jemu); w tym zadaniu wolno zmieniać inne wiersze ZADANIA.md (bez terminów i tytułów) i dopisywać odpowiedzi w KARTA.md
  - [x] Pytania w „Pytania do właściciela”: każde, które rozstrzygniesz sam albo sprawdzisz w plikach i repozytorium, opatrz wierszem `   Odpowiedź: … (agent, DECYZJE.md)` i zapisz decyzję w DECYZJE.md z `- Kto: agent`; powtórzone pytanie połącz z pierwszym
  - [x] Zadania kto: ty: te, które może zrobić agent, przepisz na kto: claude; zbędne i zdublowane zamknij `[x]` z `wynik: zamknięte przy porządkach 2026-11-21 (powód)`; podobne połącz w jedno
  - [x] Odbiory prac wewnętrznych bez `decyzja:` i bez kodu do scalenia zamknij `[x]`
  - [x] Zostaw najwyżej jedno pytanie bez odpowiedzi; pozostałe sprawy właściciela muszą być zadaniami kto: ty z czasem w minutach
  gotowe gdy: w KARTA.md najwyżej jedno pytanie bez odpowiedzi, każda decyzja agenta ma wpis w DECYZJE.md, a w wyniku jest lista zmian: ile pytań rozstrzygnięto, ile zadań przekazano agentom, ile zamknięto, co zostało właścicielowi
  - [x] Na koniec stan `[~]`, `wymaga: odbiór` i `decyzja: przyjęcie porządków` z listą zmian w `wynik:`
  materiał: KARTA.md#Pytania do właściciela
  wynik: pytania rozstrzygnięte przez agenta: 0 (wszystkie 7 miało już Twoją odpowiedź, powtórzeń nie było); zadania przekazane agentom: 0 w całości, 1 częściowo (przy „Zapisz przykładowy e-mail Useme…” tylko przekazujesz e-mail, resztę robi agent); zamknięte: 1 (duplikat „Przygotuj arkusz i wzór notatki…”); odbiory prac wewnętrznych do zamknięcia: 0; poprawiona notatka w „Wybierz 10 firm…”. Zostało Tobie 6 zadań, razem 172 min: podłączenie dysku (2), e-mail Useme (5), wiadomości do 10 firm (30), rozmowy (60), wysyłka ofert (30), przyjęcie filmu i opisu pokazu (45) oraz 1 pytanie w karcie (nr 8: założenia robocze w miejsce luk „Do uzupełnienia”). Dwa wpisy w DECYZJE.md (2026-11-21).
  decyzja: przyjęcie porządków: zamknięcie duplikatu, uproszczenie zadania z e-mailem Useme i założenia robocze z pytania 8 w KARTA.md
  zostało: „Podłącz dysk z kopią PC do Maca” miało termin 20.11 i nadal czeka; bez niego nie ruszy wybór 10 firm (21.11) ani wysyłka wiadomości (25.11). Terminów nie zmieniałem.
- [ ] Uzupełnić pliki projektu według standardu | kto: claude
  cel: Uzupełnić według standard/STANDARD.md: Zadania (5 braków), README (4 braki), Architektura (brak pliku), Uruchomienie (brak pliku), Instrukcje agentów (brak pliku). Niczego nie nadpisywać; na końcu python3 standard/projekt.py sprawdz bez braków w tym projekcie.
- [x] Przygotuj projekt wizytówek Oprogramowani do weryfikacji | kto: claude | gdzie: chmura | kiedy: 2026-11-23
  cel: gotowy projekt wizytówek marki Oprogramowani (przód i tył), który właściciel sam zweryfikuje przed drukiem
  gotowe gdy: w repozytorium projektu jest folder wizytowki/ z plikiem do druku (PDF, 90×50 mm, przód i tył) i podglądem do obejrzenia; wygląd spójny ze stroną oprogramowani.com; danych kontaktowych agent nie wymyśla: bierze je z plików projektu, a brakujące wypisuje w wynik:; nic nie zamówione ani nie wysłane do drukarni
  materiał: strona-www/BRIEF_strona_www.md
  materiał: KARTA.md#Cel
  wynik: po czwartej poprawce doszły obrazy wizytówki do wklejenia na stronę, w PNG zamiast JPG: wizytowki/na-strone-przod-i-tyl.png (przód i tył obok siebie na jasnym tle, 2268×850 px), wizytowki/na-strone-przod.png i wizytowki/na-strone-tyl.png (sam przód i sam tył po przycięciu, 963×624 px). Projekt bez zmian: jedna wizytówka, imienna Krystiana Stryjakiewicza, przód i tył. Plik do wgrania w drukarni: wizytowki/wizytowka-krystian-89x59.pdf (89×59 mm, 2 strony); to samo osobno jako przód i tył: wizytowki/wizytowka-krystian-89x59-przod.pdf i wizytowki/wizytowka-krystian-89x59-tyl.pdf oraz obrazy PNG o tych samych nazwach. Podgląd: wizytowki/podglad.png. Wersja 90×50 mm: wizytowki/wizytowka-krystian-90x50.pdf. Opis: wizytowki/README.md. Przód: „Automatyzujemy i integrujemy. Mniej ręcznej pracy w firmie.”, na dole „Automatyzacje i integracje dla firm” i oprogramowani.com. Tył: Krystian Stryjakiewicz, pod nazwiskiem „Łączymy programy i automatyzujemy powtarzalne zadania”, 663 206 373, kontakt@oprogramowani.com, oprogramowani.com, w rogu „8 lat doświadczenia”. Wygląd jak na obecnej stronie (krój Inter, znak O·PRO·GRAMOWANI, czerwień, ciemny przód). Telefon, e-mail i nazwisko z kodu strony; „8 lat” z Twojej poprawki. Brakujące dane: nazwisko, rola i numer Pawła (pytanie 9 w KARTA.md), adres firmy, profile LinkedIn. Nic nie zamówiono ani nie wysłano.
  decyzja: czy wizytówka w tej postaci idzie do druku; w szczególności czy pod nazwiskiem ma zostać „Łączymy programy i automatyzujemy powtarzalne zadania” zamiast roli „Procesy i rozmowa z klientem” i czy 89×59 mm to u Twojej drukarni wizytówka 85×55 mm ze spadem 2 mm (tak ją złożyłem)
  zostało: nie ma pliku JPG, o który prosiłeś: moje narzędzie zapisuje tylko PDF i PNG, a na zamianę PNG na JPG nie mam uprawnień. PNG wklejasz na stronę www tak samo jak JPG; jeśli chodziło o stronę drukarni, która przyjmuje wyłącznie JPG, tych plików nie przyjmie. Nie wiem, w której drukarni wgrywasz plik, więc nie sprawdziłem jej wymagań: przyjąłem, że 89×59 mm to 85×55 mm plus 2 mm spadu z każdej strony; kolory są ekranowe (RGB), nie CMYK; strona w PDF ma 88,9×58,9 mm (0,1 mm mniej przez zaokrąglenie), co drukarnia może odrzucić. Strona oprogramowani.com nadal ma w nagłówku „Ty zajmujesz się firmą” i ERP; strony nie zmieniałem.
  poprawka: no spoko a dasz to jako jpg abym wkleił w stronę ?
  zmiany: obrazy wizytówki na stronę (przód, tył i oba obok siebie): zrobione, ale w PNG; JPG: niezrobione, bo nie mam uprawnień do zamiany PNG na JPG; projekt wizytówki i pliki do druku: bez zmian
  następne: Usuń zwrot „Ty zajmujesz się firmą” z nagłówka strony oprogramowani.com i dopasuj hasło do wizytówki | kto: claude | kiedy: 2026-11-25
- [x] Zaplanuj filmy na grudzień według podziału z karty | kto: claude | gdzie: chmura | kiedy: 2026-11-24
  cel: dopisz do harmonogramu kampanii projektu 4–6 publikacji z filmem na grudzień (tytuł ze słowem „film”, kanał np. reels, linkedin), tematy z kampanii i dokumentów marketingu; podział filmów jak w polu karty „nagrywa: ai 50, ty 30, panel 20” (panel nagrywa ekran strony, AI: film z gotowych poleceń, Ty: nagranie telefonem tam, gdzie trzeba pokazać prawdziwą rzecz)
  gotowe gdy: w kampanii są nowe wiersze publikacji z filmem z datami w grudniu, kto: ty, każda z kanałem; scenariuszy nie zakładasz (panel przygotuje je sam 7 dni przed publikacją według podziału)
  wynik: w harmonogramie kampanii (kampanie/pozyskanie-klientow.md) jest 6 nowych publikacji z filmem, każda kto: ty, z kanałem i czasem 15 min: 2.12 „plan produkcji ułożony rano, nieaktualny przed południem” (reels, AI), 7.12 „jak wygląda 30-minutowy przegląd drogi zamówienia” (linkedin, Ty telefonem: wydrukowany arkusz), 9.12 „droga od ręcznego przepisywania do audytu na oprogramowani.com” (reels, panel nagrywa stronę), 11.12 „program mówi 12 sztuk, na regale jest 9” (reels, AI), 14.12 „jedna kartka po przeglądzie, co zostaje w firmie” (linkedin, Ty telefonem: wydruk przykładu), 16.12 „najlepiej sprzedający się mebel bywa najmniej opłacalny” (reels, AI). Podział: 3 AI, 2 Ty, 1 panel. Scenariuszy nie zakładałem. Uzasadnienie w DECYZJE.md (2026-11-24).
  zostało: trzy filmy (11, 14 i 16.12) wychodzą po dacie końca kampanii 8.12; daty końca nie zmieniałem. Sposób nagrania (AI, Ty, panel) przydziela panel sam; w notatkach pod publikacjami jest kolejność, którą powinien wyliczyć, ale nie mogłem sprawdzić, czy przydzieli tak samo. Te 6 filmów dochodzi do dwóch już zaplanowanych (1.12 i 4.12) i do 6 wpisów serii, więc grudzień ma dla Ciebie więcej pracy niż 1,5 h tygodniowo z wariantu 2.
- [x] Przygotuj scenariusz nagrania na 2026-12-02: Film: plan produkcji ułożony rano, nieaktualny przed południem | kto: claude | gdzie: chmura | kiedy: 2026-11-25
  cel: scenariusz filmu do publikacji „Film: plan produkcji ułożony rano, nieaktualny przed południem” z 2026-12-02 (reels), który właściciel zrobi 2026-12-01 w narzędziu AI do wideo (np. CapCut, Runway, Kling): dla każdej sceny gotowe polecenie do skopiowania (co widać, ruch kamery, styl, długość), tekst lektora i napisy, muzyka; bez prawdziwych ludzi i bez udawania prawdziwego produktu — ujęcia, które muszą pokazać prawdziwy produkt albo ekran, oznacz „nagraj telefonem” albo „zrzut ekranu” (przeczytaj kampanię, plan filmów i dokumenty projektu)
  gotowe gdy: obok KARTA.md jest plik posty/2026-12-02-film-plan-produkcji-ulozony-rano-nieaktu/scenariusz.md w układzie: „# Scenariusz nagrania: <tytuł>”, pola „- stan: propozycja”, „- publikacja: 2026-12-02”, „- nagranie: 2026-12-01”, „- sposób: ai”, sekcje ## Po co (cel, dla kogo), ## Co nagrać (wiersze „- [ ] polecenie dla AI / 5 s”), ## Jak (narzędzie, format pionowy albo poziomy, styl i spójność scen), ## Co powiedzieć (tekst albo punkty), ## Na koniec (wezwanie do działania), ## Gotowe gdy; każda sekcja wypełniona; post.md i zadania nagrania bez zmian
  materiał: kampanie/pozyskanie-klientow.md
  materiał: STYL.md
- [!] Dodaj na stronie miejsca na zdjęcia, LinkedIn, dane firmy i film | kto: agent | gdzie: chmura | kiedy: 2026-11-25 | blokada: nie mogłem zbudować strony ani zrobić zrzutów (brak uprawnień do npm), a produkcyjna wersja z założenia nie zbuduje się bez 23 danych firmy w dane.js
  cel: strona oprogramowani-onepager ma gotowe miejsca na rzeczy, które uwiarygodnią firmę i które właściciel dostarczy sam: (1) zdjęcia Krystiana i Pawła w miejscu inicjałów, przy każdym jedno zdanie roli i link do LinkedIn; (2) NIP, adres i link do wpisu CEIDG w stopce; (3) sekcja z krótkim filmem 60–90 s, w którym obaj mówią, kim są i jak wygląda bezpłatna rozmowa
  gotowe gdy: w wersji roboczej (`npm run build:panel`) każde z trzech miejsc jest widoczne jako żółte [UZUPEŁNIJ] z opisem, co tam wstawić (zdjęcie, link, plik filmu); wartości trzyma site/src/dane.js, więc po wpisaniu danych miejsca same się wypełniają, a puste pola nie pokazują się w wersji produkcyjnej; produkcyjne `npm run build` przechodzi; zrzuty 390 i 1440 px obejrzane; wersja na komputer poza tymi miejscami bez zmian; żadne dane nie są wymyślone
  poprawka: Zrób to
  wynik: wszystkie trzy miejsca są teraz w kodzie strony i biorą wartości z dane.js: (1) zdjęcie zamiast inicjału, rola i LinkedIn, (2) NIP, adres i link CEIDG w stopce, (3) nowy blok filmu pod kartami osób w „Kto to robi”: bez pliku wersja robocza pokazuje żółtą ramkę z opisem (plik MP4, plakat, napisy), a produkcja nic; teksty w czterech językach; opis miejsc w strona-www/miejsca-wiarygodnosci.md; uzasadnienie w DECYZJE.md (2026-11-25)
  zostało: strony nie zbudowałem i nie obejrzałem zrzutów 390 i 1440 px (brak uprawnień), więc nie sprawdziłem, czy film i żółte miejsca wyglądają dobrze ani czy reszta wersji na komputer jest bez zmian; zmiana w kodzie strony czeka na zatwierdzenie. Wersja produkcyjna zbuduje się dopiero, gdy w danych strony będą m.in. VAT, adres z CEIDG, ceny, gwarancja i okresy RODO (23 pola)
  zmiany: dodany blok filmu z polem DANE.film (plik, plakat, napisy); dokładniejszy opis żółtego miejsca na zdjęcie we wszystkich językach; poprawka „Zrób to”: zrobione w kodzie, bez builda i zrzutów
  następne: Zbuduj wersję roboczą strony, obejrzyj zrzuty 390 i 1440 px z filmem i zatwierdź zmianę w repozytorium strony | kto: agent | kiedy: 2026-11-26
  1.12: blokada npm jest nieaktualna (panel instaluje zależności strony od 27.11), ale 26.11 właściciel kazał usunąć sekcję „Dwie osoby” ze zdjęciami, LinkedIn i filmem (Strona WWW, ZADANIA.md: „Strona: scal ofertę… usuń sekcję o osobach”). Przed uruchomieniem potrzebna decyzja właściciela, czy wracać do tych miejsc.
- [ ] Zaudytuj stronę dwoma agentami i poprawiaj do oceny 9/10 | kto: agent | kiedy: 2026-11-25 | po: Dodaj na stronie miejsca na zdjęcia, LinkedIn, dane firmy i film
  cel: strona oprogramowani-onepager w ocenie dwóch audytorów ma co najmniej 9/10: (1) właściciel firmy meblarskiej 10–50 osób (czy rozumie ofertę i chce się umówić na rozmowę), (2) sceptyczny klient (czy wierzy, że firma jest prawdziwa i rzetelna)
  gotowe gdy: obaj audytorzy dają co najmniej 9/10 na zrzutach 390 i 1440 px, a po każdej rundzie poprawki są zbudowane i obejrzane; najwyżej 3 rundy; w wynik: ocena każdego audytora w każdej rundzie z powodami; ocena zakłada, że miejsca [UZUPEŁNIJ] zostaną wypełnione; czego nie da się poprawić bez danych właściciela, trafia do zostało:; nie dopisuje wymyślonych opinii, liczb ani klientów; nic nie publikuje
  materiał: strona-www/miejsca-wiarygodnosci.md
  materiał: DECYZJE.md
- [x] Przygotuj plan marketingowy według strategii z 26.11 | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  cel: gotowy do użycia plan marketingu Oprogramowani na grudzień zgodny ze strategią przyjętą 26.11 (strategia-2026-11-26.md): obietnica „Najpierw demo. Potem płacisz.”, cztery linie oferty, kanały w kolejności Google Ads (test), Useme, telefon i wizyta, LinkedIn/Facebook
  gotowe gdy: jest plik marketing-plan-2026-12.md obok KARTA.md z sekcjami: (1) test Google Ads: 4 frazy („program do planowania produkcji”, „ksef integracja”, „makra excel”, „integracja baselinker”) z grupą reklam każda, 15 nagłówków do 30 znaków i 4 opisy do 90 znaków na grupę, wykluczające słowa, adres podstrony, dzienny budżet przy 300 zł na 14 dni (budżet czeka na decyzję właściciela, nic nie uruchamiasz); (2) Useme: szablon oferty z „demo przed płatnością” dla każdej linii (do 900 znaków) i lista słów, po których szukać zleceń z małą konkurencją; (3) telefon i wizyta: scenariusz rozmowy na 2 minuty i kartka do zostawienia, kryteria wyboru 20 firm z bazy (lista firm jest na dysku właściciela, nie zgaduj nazw); (4) posty: 6 karuzel scenek w miejsce postów z kampanii (temat, 4 plansze z tekstem, linia oferty) bez cen i bez nazw firm; (5) miary na 30 dni: 10 zapytań, 20 kontaktów, 3 dema, 1 płatne zlecenie i jak je liczyć w panelu
  materiał: strategia-2026-11-26.md
  materiał: kampanie/pozyskanie-klientow.md
  materiał: DECYZJE.md
  materiał: research/analiza-rynku-zlecen-2026-08.md
  - [x] Przeczytaj strategię, kampanię i decyzje z 26.11
  - [x] Napisz sekcje 1–5 planu; liczby tylko z materiałów, bez wymyślonych wyników
  - [x] W zostało: wypisz, co wymaga decyzji właściciela (budżet, publikacja, kontakt z firmami)
  poprawka: Poprzednie uruchomienie przerwał restart panelu (2026-11-26 20:12). Twoja dotychczasowa praca jest na gałęzi agent/2026-11-26-przygotuj-plan-marketingowy-wedlug-strat: sprawdź ją (git log, git diff) i dokończ zadanie.
  wynik: marketing-plan-2026-12.md: (1) Google Ads: 4 kampanie z frazami, po 15 nagłówków i 4 opisy, słowa wykluczające, adresy podstron, 5 zł dziennie na kampanię (280 zł w 14 dni, 20 zł zapasu); (2) Useme: 4 szablony z demo przed płatnością (do 900 znaków) i słowa do szukania zleceń; (3) scenariusz rozmowy na 2 min, kartka A5 i 8 kryteriów wyboru 20 firm; (4) 6 karuzel po 4 plansze w datach postów z kampanii; (5) miary na 30 dni z definicjami i licznikami w panelu; ustalenia w DECYZJE.md (2026-11-26)
  decyzja: budżet testu Google Ads 300 zł na 14 dni i dzień startu; czy karuzele zastępują 6 postów z kampanii (2–16.12); czy dzwonić do firm bez ich zgody, czy zacząć od wizyt
  zostało: decyzje właściciela: budżet 300 zł (dziś 0 zł), publikacja karuzel i reklam, oferty na Useme, telefon i wizyty w 20 firmach (wybór z listy LeadyV2 na Twoim dysku); reklamy nie mogą ruszyć, dopóki na stronie nie ma czterech podstron (dziś jest jedna strona); nie sprawdzono prawnie, czy wolno dzwonić z ofertą do firm bez zgody; liczniki zapytania, kontakty, dema, zlecenia nie mają jeszcze zadań w panelu
  zmiany: poprzednia gałąź nie miała żadnej zapisanej pracy, więc plan powstał od początku; wszystkie pięć sekcji gotowe; długości nagłówków, opisów i szablonów policzone ręcznie, jeden za długi nagłówek skrócony
  następne: Załóż zadania z licznikami zapytania, kontakty, dema i zlecenia według sekcji 5 planu marketingu | kto: agent | kiedy: 2026-11-27
- [x] Rozwiąż konflikt scalania agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-2 | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-2 nie scala się automatycznie z master (konflikt w: wizytowki/README.md, wizytowki/podglad.png, wizytowki/wizytowka-firmowa-90x50.pdf, wizytowki/wizytowka-firmowa-spad3mm-96x56.pdf, wizytowki/wizytowka-krystian-90x50.pdf, wizytowki/wizytowka-krystian-spad3mm-96x56.pdf, wizytowki/zrodla/wizytowka.css, wizytowki/zrodla/wizytowka.js). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: na gałęzi jest commit scalenia z master, bez znaczników konfliktu
  gałąź: agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-2
  wymaga: odbiór
  wynik: połączone wizytówki bez znaczników konfliktu: wizytowki/README.md, wizytowki/zrodla/wizytowka.js, wizytowki/zrodla/wizytowka.css; ponownie złożone wizytowki/wizytowka-krystian-90x50.pdf, wizytowki/wizytowka-krystian-spad3mm-96x56.pdf, wizytowki/wizytowka-firmowa-90x50.pdf, wizytowki/wizytowka-firmowa-spad3mm-96x56.pdf, wizytowki/podglad.png; obowiązuje hasło po poprawce z 23.11 („Automatyzujemy i integrujemy”), wcześniejsza wersja z „ERP” zachowana w plikach jako opis i komentarz (DECYZJE.md, 2026-12-02)
  decyzja: czy na wizytówkach zostaje hasło „Automatyzujemy i integrujemy. Ty zajmujesz się firmą.” (wersja po Twojej poprawce), a nie wcześniejsze „Zamówienia same trafiają do ERP”
  zostało: PDF-y obejrzane tylko przez podgląd PNG, nie wydrukowane próbnie
- [x] Rozwiąż konflikt scalania agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-3 | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-3 nie scala się automatycznie z master (konflikt w: wizytowki/README.md, wizytowki/podglad.png, wizytowki/wizytowka-firmowa-90x50.pdf, wizytowki/wizytowka-firmowa-spad3mm-96x56.pdf, wizytowki/wizytowka-krystian-90x50.pdf, wizytowki/wizytowka-krystian-spad3mm-96x56.pdf, wizytowki/zrodla/wizytowka.css, wizytowki/zrodla/wizytowka.js). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-3
  wynik: scalone bez znaczników wizytowki/README.md, wizytowki/zrodla/wizytowka.css, wizytowki/zrodla/wizytowka.js; obowiązują teksty po 2. poprawce („Mniej ręcznej pracy w firmie.”), a wersja z głównej linii (po 1. poprawce i pierwotna) została jako opis w README i komentarze w wizytowka.js; wizytowki/podglad.png i 4 PDF-y są w wersji po 2. poprawce, zgodnej ze źródłami
  zostało: PDF-ów i PNG nie da się połączyć w jednym pliku, więc w drukach jest tylko wersja po 2. poprawce (teksty wersji z głównej linii zostały w README i w komentarzach w wizytowka.js); sprawdziłem podglad.png, PDF-ów nie otwierałem
- [x] Rozwiąż konflikt scalania agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-4 | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-4 nie scala się automatycznie z master (konflikt w: wizytowki/README.md, wizytowki/podglad.png, wizytowki/wizytowka-krystian-90x50.pdf, wizytowki/zrodla/podglad.html, wizytowki/zrodla/wizytowka.css, wizytowki/zrodla/wizytowka.js). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-4
  wymaga: odbiór
  wynik: scalone bez znaczników wizytowki/README.md, wizytowki/zrodla/wizytowka.js, wizytowki/zrodla/wizytowka.css, wizytowki/zrodla/podglad.html; obowiązuje wersja po 3. poprawce (jedna wizytówka imienna, „8 lat doświadczenia”), a wersja z głównej linii (dwa warianty, „Pierwsza godzina rozmowy jest na nas”) została jako komentarze i sekcja „Wcześniejsze opisy” w README; ponownie złożone wizytowki/wizytowka-krystian-90x50.pdf i wizytowki/podglad.png (DECYZJE.md, 2026-12-02)
  zostało: PDF i PNG nie da się połączyć w jednym pliku, więc są tylko w wersji po 3. poprawce (wersja z głównej linii jest w tekstach README i komentarzach); sprawdziłem podglad.png, PDF-u nie otwierałem; PDF-y wersji firmowej i ze spadem 3 mm zostały w folderze w starej wersji
- [x] Rozwiąż konflikt scalania agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-5 | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-5 nie scala się automatycznie z master (konflikt w: wizytowki/wizytowka-krystian-89x59.pdf, wizytowki/wizytowka-krystian-90x50.pdf, wizytowki/zrodla/krystian-89x59-przod.html, wizytowki/zrodla/krystian-89x59-tyl.html, wizytowki/zrodla/krystian-89x59.html, wizytowki/zrodla/krystian-90x50.html, wizytowki/zrodla/podglad.html, wizytowki/zrodla/wizytowka.css). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-5
  wymaga: odbiór
  wynik: scalone bez znaczników wizytowki/zrodla/wizytowka.css, wizytowki/zrodla/wizytowka.js, wizytowki/zrodla/podglad.html, wizytowki/zrodla/krystian-89x59.html, wizytowki/zrodla/krystian-89x59-przod.html, wizytowki/zrodla/krystian-89x59-tyl.html, wizytowki/zrodla/krystian-90x50.html; obowiązuje wersja po 4. poprawce („Samo się nie zrobi.”), a wersja z głównej linii („Automatyzujemy i integrujemy.”) została jako komentarze; ponownie złożone wizytowki/wizytowka-krystian-89x59.pdf i wizytowki/wizytowka-krystian-90x50.pdf (DECYZJE.md, 2026-12-02)
  zostało: PDF-ów nie da się połączyć w jednym pliku, więc są tylko w wersji po 4. poprawce (wersja z głównej linii jest w komentarzach źródeł); obejrzałem obrazy obu wizytówek złożone razem z PDF-ami, samych PDF-ów nie otwierałem
- [x] Rozwiąż konflikt scalania agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-6 | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-6 nie scala się automatycznie z master (konflikt w: wizytowki/README.md, wizytowki/wizytowka-krystian-89x59.pdf, wizytowki/wizytowka-krystian-90x50.pdf, wizytowki/zrodla/krystian-89x59-przod.html, wizytowki/zrodla/krystian-89x59-tyl.html, wizytowki/zrodla/krystian-89x59.html, wizytowki/zrodla/krystian-90x50.html, wizytowki/zrodla/podglad.html). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-23-przygotuj-projekt-wizytowek-oprogramowan-6
  wymaga: odbiór
  wynik: scalone bez znaczników wizytowki/README.md (obie wersje opisu, jedna pod drugą, w tym pliki na stronę www i dawne polecenia), wizytowki/zrodla/podglad.html, wizytowki/zrodla/krystian-89x59.html, wizytowki/zrodla/krystian-89x59-przod.html, wizytowki/zrodla/krystian-89x59-tyl.html, wizytowki/zrodla/krystian-90x50.html, a także wizytowki/zrodla/wizytowka.css i wizytowki/zrodla/wizytowka.js (też miały znaczniki); jak w poprzednim scaleniu obowiązuje wersja po 4. poprawce („Samo się nie zrobi.”), a druga wersja została w komentarzach
  zostało: PDF-ów (wizytowki/wizytowka-krystian-89x59.pdf, wizytowki/wizytowka-krystian-90x50.pdf) nie da się połączyć w jednym pliku: zostały w wersji z katalogu scalania, nie składałem ich ponownie ani nie oglądałem; główny opis w wizytowki/README.md nadal podaje hasło „Automatyzujemy i integrujemy.”, a źródła wizytówki mają „Samo się nie zrobi.”
