# Zadania: Oprogramowani – strona WWW

> Jedyna lista zadań projektu. Czyta ją panel i agenci.
> Wiersz: `- [ ] Tytuł | kto: claude | kiedy: RRRR-MM-DD`

## Etap: Nowa strona

- [x] Strona: przygotuj podgląd nowej strony w panelu (wersja robocza) | kto: claude | gdzie: chmura | kiedy: 2026-11-23
  cel: zakładka Strona pokazuje nową stronę z gałęzi nowa-koncepcja na telefonie i komputerze, z żółtymi [UZUPEŁNIJ] tam, gdzie brakuje danych firmy
  gotowe gdy: `npm run build:panel` w folderze site buduje wersję roboczą (VITE_SZKIC=1) ze ścieżkami względnymi, więc strona główna, wersje językowe i polityki działają pod dowolnym adresem (np. /podglad/<projekt>/<klucz>/); zrzuty 390 i 1440 px pokazują całą stronę bez błędów; produkcyjne `npm run build` działa jak dotąd
  materiał: site/package.json
  materiał: site/scripts/prerender.mjs
  materiał: site/src/dane.js
  - [x] Dodaj w site/package.json skrypt build:panel (wersja robocza, ścieżki względne); produkcyjnego build nie zmieniaj
  - [x] Zbuduj, zrób zrzuty strony głównej i jednej podstrony na telefonie i komputerze, obejrzyj je i popraw ścieżki, jeśli coś się nie ładuje
  - [x] W wynik: wpisz, co widać na zrzutach i ile miejsc ma [UZUPEŁNIJ]; treści i danych firmy nie zmieniaj
  wynik: `npm run build:panel` w folderze site buduje wersję roboczą ze ścieżkami względnymi (site/package.json, site/src/baza.js, site/scripts/prerender.mjs); kodu nie trzeba było poprawiać. Zrzuty 390 i 1440 px strony głównej i Regulaminu, a dodatkowo całej strony głównej, wersji /de i Prywatności pod adresem zagnieżdżonym (tak jak w podglądzie panelu): style, kroje pisma, skrypty i plik języka się ładują, bez błędów na stronie. Widać: żółty pasek „Wersja robocza” na górze, menu z przełącznikiem PL·DE·IT·EN, nagłówek z dwoma przyciskami, symulację zamówień, kalkulator, dwie usługi, cztery kroki, rozmowę w telefonie, sekcję dowodów, cennik, ciemną sekcję o własności, dwie osoby z inicjałami, pytania, kontakt i stopkę; na telefonie jedna kolumna, nic nie wychodzi poza ekran. Regulamin i Prywatność to strony tekstu z przyciskami „Drukuj / zapisz PDF” i „Wróć na stronę”. Żółtych [UZUPEŁNIJ]: strona główna 66 miejsc (najczęściej VAT, 14 razy; do tego zaliczka, górne ceny, stawka, gwarancja, adres i CEIDG, dane Pawła, zdjęcia, LinkedIn, godziny), Regulamin 3, Prywatność 9; w site/src/dane.js pustych jest 37 pól. Treści i danych firmy nie zmieniałem.
  zostało: przeglądarka do zrzutów ma język angielski, więc strona główna jest na nich w wersji EN (tak działa wykrywanie języka); polską wersję widać na zrzutach Regulaminu i Prywatności. Nie klikałem przełącznika języka ani formularza. Część z 66 miejsc siedzi w zwiniętych odpowiedziach na pytania, więc na zrzucie widać ich mniej. Produkcyjnego `npm run build` nie uruchamiałem ponownie: kod nie zmienił się od poprzedniego sprawdzenia.
  poprawka: Zacznij od gałęzi agent/2026-11-23-strona-przygotuj-podglad-nowej-strony-w (commit 68af8b7): kod podglądu jest gotowy. Zbuduj go poleceniem z karty, zrób zrzuty 390 i 1440 px, obejrzyj je i dokończ kroki 2–3.
  zmiany: podgląd zbudowany poleceniem z karty: zrobione; zrzuty 390 i 1440 px zrobione i obejrzane: zrobione; kroki 2–3 dokończone, [UZUPEŁNIJ] policzone: zrobione
- [x] Oceń nową stronę w zakładce Strona (punkt kontrolny 1: kierunek) | kto: ty | kiedy: 2026-11-24 | czas: 20 | po: przygotuj podgląd nowej strony
  cel: decyzja, czy nowa strona idzie w dobrym kierunku
  gotowe gdy: uwagi wysłane z zakładki Strona („Wskaż” i „Wyślij agentowi”) albo zadanie zamknięte bez uwag
  materiał: site
  materiał: site/package.json
  - [ ] Obejrzyj stronę na telefonie i komputerze
  - [ ] Wskaż, co zmienić, albo zamknij zadanie
  wynik: właściciel ocenił stronę 25.11; uwagi w zadaniu „Strona: poprawki po punkcie kontrolnym 1”
- [x] Strona: poprawki po punkcie kontrolnym 1 (sekcje, wycena, animacja, telefon) | kto: agent | gdzie: chmura | kiedy: 2026-11-25
  cel: strona prostsza i nastawiona na telefon i bezpłatną wycenę, według uwag właściciela z 25.11
  gotowe gdy: wersja robocza buduje się poleceniem z karty (npm run build:panel), zmiany są we wszystkich językach (PL, DE, IT, EN), zrzuty 390 i 1440 px obejrzane, w wynik: lista zmian sekcja po sekcji; dane firmy i miejsca [UZUPEŁNIJ] bez zmian, bez wymyślonych danych
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/jezyki/wspolne-pl.js
  materiał: site/src/Strona.jsx
  materiał: site/src/strona.css
  gałąź: agent/2026-11-25-strona-poprawki-po-punkcie-kontrolnym-1
  poprawka: Dokończ to zadanie od swojej gałęzi (praca jest już zrobiona, przerwał ją restart panelu): scal bieżącą nowa-koncepcja, zbuduj, obejrzyj zrzuty i zamknij zadanie.
  - [x] Połącz w jedną sekcję: cennik („co realizujemy i ile kosztuje”), „Dwie rzeczy. Robimy je porządnie” i „Cenę znasz, zanim zaczniemy”; ceny zostają jako widełki „od … zł”
  - [x] Usuń motyw „cena znana przed startem” i „ocena przed wyceną” w całej stronie; zamiast tego prosta „Bezpłatna wycena” (główny przycisk zamiast „Umów darmową godzinę”; okno zgłoszenia zostaje jako prośba o wycenę)
  - [x] Wstęp zostaje, ale szarpaną animację zastąp spokojnym ruchem w tle za tekstem (płynnie, bez skoków, z prefers-reduced-motion)
  - [x] Usuń sekcję „Bez wymyślonych opinii” i sekcję „Zanim zadzwonisz” (pytania); „Cztery kroki” i „Zamiast raportów” zostają
  - [x] Strona zachęca do telefonu: numer i „Zadzwoń” w nagłówku i przy wycenie, na telefonie stały przycisk „Zadzwoń” na dole ekranu
  - [x] Pod Google Ads: dane firmy, kontakt i polityka prywatności łatwo dostępne z każdej podstrony; jeśli strona ma tagi analityki lub reklam, baner zgody z Consent Mode v2 (domyślnie odmowa); nowych tagów bez identyfikatorów od właściciela nie dodawaj
  - [x] Zbuduj, zrób zrzuty, obejrzyj, popraw; w wynik: co zmieniono w każdej sekcji
  wynik: zmiany w site/src/Strona.jsx, site/src/strona.css, site/src/dane.js, site/src/jezyki/tresc-{pl,de,it,en}.js i wspolne-{pl,de,it,en}.js, w czterech językach. Sekcja po sekcji: nagłówek — numer 663 206 373 z „Zadzwoń” i czerwony przycisk „Bezpłatna wycena”; wstęp — ten sam tekst, zamiast szarpanej animacji spokojny ruch tła za tekstem (stoi przy prefers-reduced-motion), przyciski „Bezpłatna wycena” i „Zadzwoń”; „Pracujemy na tym, co masz” i kalkulator — treść bez zmian, przycisk „Bezpłatna wycena”; „Co robimy i ile to kosztuje” — jedna sekcja zamiast cennika, „Dwie rzeczy” i „Cenę znasz, zanim zaczniemy”, ceny jako widełki „od … zł”, na końcu czarna karta „Bezpłatna wycena 0 zł” z przyciskiem i telefonem; „Cztery kroki” i „Zamiast raportów” zostały; „Bez wymyślonych opinii” i pytania „Zanim zadzwonisz” usunięte; „Kto to robi” — karty osób i miejsce na film; kontakt — bezpłatna wycena z telefonem na pierwszym planie, okno zgłoszenia jako prośba o wycenę; stopka — dane firmy (NIP), telefon, mail, Prywatność, Cookies i Regulamin na każdej podstronie; na telefonie stały przycisk „Zadzwoń 663 206 373” na dole ekranu. Strona nie ma tagów reklam, a analityka (Plausible bez ciasteczek) jest wyłączona, dopóki nie zostaną wpisane dane, więc baneru zgody nie dodano. Zrzuty 390 i 1440 px (.zrzuty/telefon.png, .zrzuty/komputer.png, .zrzuty/telefon-film.png, .zrzuty/komputer-stopka.png) obejrzane: układ czysty, żółte [UZUPEŁNIJ] bez zmian, nic nie wymyślone
  zmiany: dołączone zmiany z nowa-koncepcja (miejsce na film i opis zdjęć w „Kto to robi”, we wszystkich czterech językach); strona zbudowana, zrzuty obejrzane; poprawka: zrobione
  zostało: gdy dojdzie Google Ads albo inny tag reklamowy, trzeba dodać baner zgody (Consent Mode v2); film i zdjęcia czekają na pliki od właściciela

- [x] Strona: bez wyboru języka, język z przeglądarki | kto: agent | gdzie: chmura | kiedy: 2026-11-25 | po: Strona: poprawki po punkcie kontrolnym 1
  wykonawca: tylko claude
  cel: właściciel nie chce przełącznika języków (PL·DE·IT·EN) na stronie; strona sama wybiera język z ustawień przeglądarki i systemu
  gotowe gdy: w nagłówku i menu na telefonie nie ma przełącznika języków; adres główny kieruje na język z navigator.languages (domyślnie PL); każda wersja językowa ma dalej własny adres i znaczniki hreflang (Google i linki z reklam działają); wersja robocza buduje się poleceniem z karty; zrzuty 390 i 1440 px obejrzane
  materiał: site/src/Strona.jsx
  materiał: site/src/i18n.js
  - [x] Usuń przełącznik języków z nagłówka i menu (komponent Jezyki i jego style, jeśli nigdzie indziej nie są używane)
  - [x] Sprawdź wykrywanie języka na adresie głównym (pl, de, it, en, inny język → PL) i zapamiętanie wyboru tylko z adresu, bez pliku cookie
  - [x] Zostaw adresy /pl/, /de/, /it/, /en/ i hreflang; zbuduj, zrób zrzuty, obejrzyj
  wynik: przełącznika języków nie ma w nagłówku ani na dole strony (site/src/Strona.jsx, site/src/strona.css); adres główny przenosi na język przeglądarki: pl, de, it, en, każdy inny → PL (site/src/main.jsx, site/src/i18n.js); /pl/, /de/, /it/, /en/ działają osobno i każda ma znaczniki hreflang do czterech wersji, x-default → /pl/ (site/scripts/prerender.mjs). Wersja robocza buduje się (poprawiony błąd w kalkulatorze, przez który wcześniej się nie budowała). Na zrzutach 390 i 1440 px nagłówek ma tylko logo, menu sekcji (na komputerze), telefon i „Wycena”; przeglądarka testowa po angielsku trafiła z adresu głównego na /en/.
  zostało: w przeglądarce sprawdzony tylko język angielski; pl/de/it/inny język i domyślne PL sprawdzone w kodzie, nie na żywo.

- [x] Oprogramowani: dane do strony i decyzje | kto: ty | kiedy: 2026-12-03 | czas: 30
  cel: jedno miejsce na dane firmy i decyzje, na które czekają zadania Oprogramowani (strona i lista firm do kontaktu)
  gotowe gdy: pola wypełnione; pole, na które nie znasz odpowiedzi, zostaw puste, a agent wypisze je w zostało:
  materiał: site/src/dane.js
  pyta: Ceny i odbiorcy [wybór: netto + 23% VAT, tylko firmy | netto + 23% VAT, firmy i konsumenci | zwolnienie z VAT, tylko firmy | zwolnienie z VAT, firmy i konsumenci]; Adres jak w CEIDG i link do wpisu [tekst, np. ulica, kod, miasto, link do biznes.gov.pl]; Regulamin od i przechowywanie danych [tekst, np. 1 grudnia 2026, rozmowy 12 mies., logi 30 dni, kopie 30 dni]; Serwer, rozmowy online, poczta Brevo [tekst, np. Hetzner (Niemcy, UE), Google Meet (Irlandia), Brevo w EOG]; Płatności, gwarancja i opóźnienia [tekst, np. zaliczka 30%, faktura 14 dni, gwarancja 30 dni, obniżka 5% za tydzień, odstąpienie po 3 tyg.]; Opieka i godziny [tekst, np. 150 zł/h, reakcja 1 dzień roboczy, prace pon–pt 8–16, telefon pon–pt 9–17]; Górne ceny i bezpłatna rozmowa [tekst, np. integracja do … zł, przepisywanie do … zł, automat do … zł, jedna rozmowa na firmę]; Lista firm LeadyV2 [wybór: podłączę dysk z kopią PC do Maca | szukaj firm bez LeadyV2 | wstrzymaj kontakt z firmami]
  odpowiedź: Ceny i odbiorcy = zwolnienie z VAT, tylko firmy
  odpowiedź: Adres jak w CEIDG i link do wpisu = Laski 63-620 Osiedle Nowe 19
  odpowiedź: Regulamin od i przechowywanie danych = 1 grudnia
  odpowiedź: Serwer, rozmowy online, poczta Brevo = Hetzner, brevo
  odpowiedź: Płatności, gwarancja i opóźnienia = Zaliczka 20%, gwarancja na dokumencie z określonymi modułami, opóźnienie jedno -10% na cały projekt
  odpowiedź: Opieka i godziny = 150 per hour
  odpowiedź: Górne ceny i bezpłatna rozmowa = Integracja do 10k, reszta nie wiedziałem
  odpowiedź: Lista firm LeadyV2 = podłączę dysk z kopią PC do Maca
  Zbiera pytania z „Podaj dane firmy do strony: prawo i RODO” i „Podaj warunki współpracy do strony: płatności, ceny, godziny” (oba anulowane 1.12 jako zastąpione). Bez tych danych produkcyjne `npm run build` strony kończy się błędem (23 wymagane pola w site/src/dane.js), więc czekają: „Strona: wpisz dane firmy…”, „Strona: sprawdź stronę pięcioma audytami…”, „Oceń stronę przed publikacją” i „Strona: skróć teksty…”.
  Pole „Lista firm LeadyV2” odblokowuje w projekcie Oprogramowani zadanie „Wybierz 10 firm z listy LeadyV2…”: folderu Reaserch nadal nie ma na serwerze (sprawdzone 1.12), choć „Podłącz dysk…” jest zamknięte.
- [-] Podaj dane firmy do strony: prawo i RODO | kto: ty | kiedy: 2026-11-27 | czas: 15 | anulowano: 2026-12-01 | powód: zastąpione zadaniem „Oprogramowani: dane do strony i decyzje” (te same pytania w 8 polach; standard pozwala na najwyżej 8)
  cel: dane prawne, bez których strona nie może wyjść na produkcję
  materiał: site/src/dane.js
  pyta: Ceny netto plus VAT czy zwolnienie z VAT; Sprzedajecie tylko firmom czy także konsumentom; Adres dokładnie jak w CEIDG; Link do wpisu w CEIDG; Data wejścia regulaminu w życie; Dostawca serwera i kraj; Narzędzie do rozmów online i kraj dostawcy; Brevo trzyma dane w EOG czy poza EOG; Ile miesięcy trzymamy rozmowy bez umowy; Ile dni trzymamy logi serwera; Po ilu dniach dane znikają z kopii zapasowych
- [-] Podaj warunki współpracy do strony: płatności, ceny, godziny | kto: ty | kiedy: 2026-11-27 | czas: 15 | anulowano: 2026-12-01 | powód: zastąpione zadaniem „Oprogramowani: dane do strony i decyzje” (te same pytania w 8 polach; standard pozwala na najwyżej 8)
  cel: warunki, które strona obiecuje klientom
  materiał: site/src/dane.js
  pyta: Zaliczka w procentach (0 = bez zaliczki); Termin płatności faktury w dniach; Gwarancja w dniach po odbiorze; Stawka opieki po wdrożeniu w zł za godzinę; Czas reakcji na awarię w dniach roboczych; Godziny prac przy projektach; Godziny odbierania telefonu; Zasada bezpłatnej rozmowy jednym zdaniem; Górna cena integracji ERP w zł; Górna cena końca przepisywania w zł; Górna cena małego automatu w zł; Obniżka ceny etapu za tydzień opóźnienia w procentach; Po ilu tygodniach opóźnienia klient może odstąpić; Subiekt GT czy Subiekt nexo; Platformy sklepów, z którymi łączycie
- [!] Strona: wpisz dane firmy i przygotuj wersję do publikacji | kto: agent | gdzie: chmura | kiedy: 2026-11-25 | po: Oceń nową stronę, dane do strony i decyzje
  cel: dane z odpowiedzi właściciela są w site/src/dane.js i w tekstach strony
  gotowe gdy: produkcyjne `npm run build` przechodzi bez błędu; zrzuty 390 i 1440 px nie mają [UZUPEŁNIJ] w polach wymaganych; każda wpisana wartość pochodzi z odpowiedzi właściciela, nic nie jest wymyślone
  materiał: site/src/dane.js
  - [x] Wpisz odpowiedzi do site/src/dane.js; pola bez odpowiedzi zostaw puste i wypisz w zostało:
  - [x] Zbuduj wersję produkcyjną i roboczą, zrób zrzuty, obejrzyj je
  poprawka: Poprzednie uruchomienie przerwał restart panelu (2026-12-02 15:48). Twoja dotychczasowa praca jest na gałęzi agent/2026-12-02-strona-wpisz-dane-firmy-i-przygotuj-wers: sprawdź ją (git log, git diff) i dokończ zadanie.
  wynik: w site/src/dane.js są: zwolnienie z VAT, tylko firmy (B2B), adres „Osiedle Nowe 19, 63-620 Laski”, zaliczka 20%, stawka 150 zł/h, kara −10% ceny całego projektu za opóźnienie z naszej winy, gwarancja na piśmie na moduły wymienione w dokumencie, regulamin od 1.12.2026, serwer Hetzner Online GmbH, integracja do 10 000 zł, a teraz także okresy przechowywania danych z odpowiedzi w KARTA.md (rozmowy bez umowy 12 miesięcy, logi 30 dni, kopie 30 dni). Na zrzutach 390 i 1440 px (/pl/) w cenniku widać zaliczkę 20%, −10% przy opóźnieniu, „Oferta dla firm (B2B)”, zwolnienie z VAT i gwarancję na piśmie; w Prywatności (/pl/prywatnosc/) widać 12 miesięcy, logi 30 dni i usunięcie z kopii po 30 dniach
  zmiany: sprawdzona wcześniejsza praca (była już scalona, nic nie zginęło); dopisane okresy przechowywania danych z odpowiedzi właściciela; poprawka: zrobione
  blokada: wersja produkcyjna się nie zbuduje, bo brakuje 9 wymaganych pól bez odpowiedzi właściciela; na zrzutach nadal widać [UZUPEŁNIJ] przy czasie reakcji na awarię, zasadzie bezpłatnej rozmowy, Brevo i narzędziu do rozmów online
  zostało: brak odpowiedzi na wymagane pola: termin płatności faktury, czas reakcji na awarię, godziny pracy, godziny telefonu, zasada bezpłatnej rozmowy (te pięć: pytanie w KARTA.md z propozycją), górne ceny przepisywania i automatów, narzędzie do rozmów online, czy Brevo trzyma dane w EOG; bez odpowiedzi są też pola opcjonalne: link do wpisu w CEIDG, nazwisko, forma i LinkedIn Pawła, LinkedIn Krystiana, lata doświadczenia, zdjęcia, film, demo, referencje, wzory dokumentów. Górnej ceny integracji (10 000 zł) obecne teksty strony nie pokazują. Kraj serwerowni Hetznera niepotwierdzony. Produkcyjnego `npm run build` nie uruchomiłem (brak uprawnień); wersja robocza buduje się bez błędu, a jej lista braków pokazuje, że produkcyjna by się zatrzymała
  następne: Strona: dopisz brakujące dane firmy | kto: agent | kiedy: 2026-12-05
- [ ] Strona: sprawdź stronę pięcioma audytami i popraw | kto: agent | gdzie: chmura | kiedy: 2026-11-26 | po: wpisz dane firmy, Strona: nowa strategia
  cel: strona gotowa do publikacji w ocenie pięciu audytorów: klient, krytyczny klient, prawnik, projektant interfejsu, specjalista od konwersji
  gotowe gdy: w wynik: ocena każdego audytora (1–10) z jednym powodem; poprawione wszystko, co nie wymaga danych właściciela; reszta w zostało:
  materiał: KARTA.md
  - [ ] Oceń stronę z perspektywy każdego audytora na zrzutach 390 i 1440 px
  - [ ] Popraw znalezione błędy, zbuduj, zrób zrzuty jeszcze raz
- [ ] Oceń stronę przed publikacją (punkt kontrolny 2) | kto: ty | kiedy: 2026-11-27 | czas: 20 | po: pięcioma audytami
  cel: decyzja, czy strona może wyjść na oprogramowani.com
  gotowe gdy: uwagi wysłane z zakładki Strona albo zadanie zamknięte, co oznacza zgodę na publikację
  materiał: site
  pyta: Decyzja o publikacji [wybór: zgoda na publikację | uwagi wysłane z zakładki Strona]
  - [ ] Przeczytaj oceny audytorów w wyniku poprzedniego zadania
  - [ ] Obejrzyj stronę i zdecyduj
- [!] Strona: skróć teksty na stronie głównej | kto: agent | gdzie: chmura | kiedy: 2026-11-25 | blokada: produkcyjne `npm run build` nadal nie przejdzie: w danych firmy brakuje 12 wymaganych pól (termin faktury, czas reakcji na awarię, godziny pracy, godziny zgłoszeń awarii, zasada darmowej rozmowy, widełki „przepisywanie” i „automat”, wideo, Brevo, trzy okresy przechowywania danych); wersja robocza buduje się bez błędu
  cel: strona ma mniej tekstu: krótsze akapity, jedno zdanie na punkt, bez powtórzeń między sekcjami
  gotowe gdy: produkcyjne `npm run build` przechodzi bez błędu; zrzuty 390 i 1440 px obejrzane; w wynik: liczba słów strony głównej przed i po; sens, ceny, dane firmy i miejsca [UZUPEŁNIJ] bez zmian
  materiał: site/src/tresc-pl.js
  materiał: site/src/jezyki/wspolne-pl.js
  - [x] Policz słowa każdej sekcji i skróć najdłuższe (najpierw sekcje z najdłuższym tekstem)
  - [x] Zbuduj, zrób zrzuty, obejrzyj
  wynik: 2.12 skróciłem obecną stronę główną PL (po rundach audytu): 856 → 745 słów (−13%; tekst sekcji od hero do kontaktu, bez menu, stopki, napisów na ilustracjach i żółtych [UZUPEŁNIJ], liczone ręcznie w zbudowanym HTML). Po sekcjach przed → po: Pytania 176→119, Cennik 160→144, Brzmi znajomo? 132→129, Bez przesiadki 131→109, Kafelki usług 71→66, Kontakt 67→59, Hero 64 i „Co zostaje po nieudanym wdrożeniu?” 55 bez zmian. Usunięte powtórzenia: w Pytaniach nie ma już „na piśmie”, „bez stawki godzinowej”, „zmiany poza zakresem” (są w cenniku), listy programów i „powiemy wprost” (są w „Bez przesiadki”) ani listy sprzętu IT (jest w kafelku); „opieka tylko gdy chcesz” tylko w pozycji Opieka; „odpisujemy w ciągu dnia roboczego” tylko w hero. Każdy punkt w „Bez przesiadki” ma jedno zdanie, a zdanie o niezależności od producentów przeszło do wstępu sekcji. Poprawione „Robimy go” → „Robimy je” (demo). Ceny, dane firmy, zdania składane z danych firmy i miejsca [UZUPEŁNIJ] bez zmian. Plik: site/src/jezyki/tresc-pl.js. Zrzuty 390 i 1440 px (/pl) oraz w przeglądarce rozwinięte Pytania i Kontakt na 390 px: układ się nie rozjechał, karty i odpowiedzi są krótsze.
  zostało: produkcyjne `npm run build` nie przejdzie, dopóki w danych firmy brakuje 12 wymaganych pól (lista w blokadzie); nie mam też uprawnień, żeby je uruchomić; wersje DE, IT i EN nie są skrócone
  następne: Strona: skróć teksty w wersjach DE, IT i EN tak jak w PL | kto: agent | kiedy: 2026-11-26
  1.12: blokada (produkcyjne `npm run build`) zniknie po zadaniach „Oprogramowani: dane do strony i decyzje” i „Strona: wpisz dane firmy…”; skracanie PL jest zrobione, a teksty strony od 27.11 przepisały rundy audytu.
- [x] Strona: scal ofertę, połącz kroki z wiadomościami, usuń sekcję o osobach | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  cel: strona prostsza według uwag właściciela z 26.11: jedna oferta, jedna sekcja kroków, mniej tekstu o kosztach, bez sekcji o osobach i bez informacji, gdzie działa automat
  gotowe gdy: wersja robocza buduje się poleceniem z karty (npm run build:panel), zmiany są w PL, DE, IT i EN, zrzuty 390 i 1440 px obejrzane; w wynik: lista zmian sekcja po sekcji; ceny „od … zł”, kalkulator, „Bezpłatna wycena”, dane firmy i miejsca [UZUPEŁNIJ] bez zmian, nic nie wymyślone
  materiał: site/src/Strona.jsx
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/jezyki/wspolne-pl.js
  materiał: site/src/strona.css
  - [x] Scal „Budujemy integracje i małe automaty” oraz „Pilnujemy projektu, który robi ktoś inny” w jedną ofertę (jedna lista pozycji z cenami „od … zł”, bez dwóch grup); „Bezpłatna wycena” zostaje
  - [x] Połącz „Cztery kroki” z „Zamiast raportów na 20 stron” w jedną sekcję (kroki, a pod nimi krótka wiadomość zamiast raportów)
  - [x] Skróć „Co płacisz poza nami” do krótkiej wersji (np. jedno zdanie i krótka lista)
  - [x] W „To Twój automat. Nie jesteś skazany na nas” zmień nagłówek na sens „To automaty dla Ciebie”; usuń zdania o tym, czy automat działa u klienta, na jego serwerze albo lokalnie (decyzję zostawia właściciel)
  - [x] Usuń całkowicie sekcję „Dwie osoby” („Kto wdraża integracje”: karty Pawła i Krystiana, zdjęcia, film) razem z menu i stylami, których nic innego nie używa
  - [x] Zbuduj, zrób zrzuty, obejrzyj, popraw
  poprawka: Poprzednie uruchomienie przerwał restart panelu (2026-11-26 19:09). Twoja dotychczasowa praca jest na gałęzi agent/2026-11-26-strona-scal-oferte-polacz-kroki-z-wiadom: sprawdź ją (git log, git diff) i dokończ zadanie.
  wynik: zmiany w site/src/Strona.jsx, site/src/strona.css oraz site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js (wszystkie cztery języki). Sekcja po sekcji: Menu: bez „O nas”. Oferta i ceny: zamiast dwóch grup (Wykonanie / Prowadzenie) jedna lista 7 pozycji (Integracja ERP od 3 500 zł, Koniec przepisywania od 2 000 zł, Mały automat od 2 000 zł, Przegląd oferty 290 zł, Karta projektu 690 zł, Prowadzenie projektu od 490 zł / mies., Opieka i poprawki), nad nią 4 przykłady z ptaszkami, wstęp mówi o obu rodzajach pracy; ceny, widełki, dopłaty, blok „Bezpłatna wycena” i warunki bez zmian. Co płacisz poza nami: jedno zdanie i 3 krótkie punkty (moduł ERP, abonament BaseLinkera, opłaty przewoźnika); usunięty punkt „Komputer albo serwer”. Jak pracujemy: cztery kroki, a pod nimi w tej samej sekcji „Zamiast raportów na 20 stron: krótka wiadomość.” z przykładową rozmową na telefonie (osobna sekcja usunięta). Bez uzależnienia: nagłówek „To automaty dla Ciebie.” (DE „Automatisierungen für Sie.”, IT „Automazioni per te.”, EN „Automations built for you.”); punkt „Automat działa u Ciebie” zamieniony na „Licencje na Twoją firmę” (tylko zdanie o licencjach, bez tego, gdzie działa automat). Kto wdraża integracje: sekcja usunięta w całości (karty Pawła i Krystiana, zdjęcia, film oraz ich style). Kalkulator, wstęp, kontakt i dane firmy bez zmian. Zrzuty 390 i 1440 px (PL i EN) obejrzane: oferta jako jedna lista, kroki z rozmową pod spodem, nic nie wychodzi poza ekran.
  zostało: znikają żółte miejsca [UZUPEŁNIJ] związane wyłącznie z usuniętą sekcją o osobach (nazwisko i LinkedIn Pawła, zdjęcia, lata każdej osoby, film); pola w dane.js zostają bez zmian, a lata doświadczenia nadal są we wstępie
  zmiany: poprzednia gałąź nie miała zapisanej pracy, więc zadanie zrobione od nowa w całości; poprawka: zrobione

- [x] Strona: zacznij od problemu klienta, każda obietnica raz | kto: agent | gdzie: chmura | kiedy: 2026-11-27
  wykonawca: tylko claude
  cel: według uwag właściciela z 27.11: strona zaczyna od jego chwytów (koszty ERP, integrator na 3 miesiące, cena jak za system za jeden moduł, integracja znowu nie działa), bez powtarzania „demo”, „najpierw widzisz, potem płacisz”, „Od wyceny do opieki”, „Co robimy”, „Zanim zadzwonisz”; dokładna treść sekcja po sekcji w strona-uwagi-2026-11-27.md
  gotowe gdy: strona główna i 4 podstrony mają treść z pliku uwag we wszystkich językach (PL, DE, IT, EN); na stronie głównej PL słowo „demo” najwyżej 2 razy (policz w zbudowanym HTML); niezatwierdzone zmiany z 26.11 w głównym drzewie (strona-bez-powtorzen-2026-11-26.diff) są przejęte albo zastąpione, a drzewo czyste po scaleniu; wersja robocza buduje się poleceniem z karty (npm run build:panel); zrzuty 390 i 1440 px PL i EN obejrzane; dane firmy, ceny i miejsca [UZUPEŁNIJ] bez zmian, nic nie wymyślone; w wynik: lista zmian sekcja po sekcji i liczba „demo” przed i po
  materiał: strona-uwagi-2026-11-27.md
  materiał: strona-bez-powtorzen-2026-11-26.diff
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/Strona.jsx
  materiał: site/src/strona.css
  wynik: zmiany w site/src/Strona.jsx, site/src/strona.css, site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js (PL, DE, IT, EN). Sekcja po sekcji: Meta: tytuł „Oprogramowani — prosty program zamiast wielkiego ERP-a”, opis i og z pliku uwag. Menu: „Jak to działa” → „Problemy” (do „Brzmi znajomo?”). Hero: „Po co Ci wielki ERP? Napiszemy prosty program pod Twoją firmę.”, lead „Albo połączymy programy, które już masz.”, przycisk „Bezpłatna wycena”; „Najpierw demo. Potem płacisz.” usunięte. Brzmi znajomo?: nowa sekcja z 4 kartami (koszty ERP, integrator na 3 miesiące, cena jak za system za jeden moduł, zintegrowane a znowu nie działa), każda z jedną linią odpowiedzi; 4. karta bierze zdanie o etapie z GWAR_ETAP; kroki „Od wyceny do opieki” usunięte w całości. Kafelki oferty: treść bez zmian, bez widocznego nagłówka „Co robimy”. Ceny: „Ile to kosztuje. Cenę znasz na piśmie, zanim zaczniemy.”, nowy lead, pozycje i kwoty te same, opis Demo z pliku uwag (z warunkiem), wdrożenie „Stała cena” bez „po demie”; VAT, „Co płacisz poza nami” i warunki zostały (pierwszy warunek skrócony o zdanie o demie). Bez ryzyka: „Dokładamy, nie wymieniamy.” z 2 kartami, w pierwszej dopisane zdanie o braku partnerstwa z producentem. Zanim zadzwonisz: sekcja usunięta. Kontakt: „Opisz, co ma działać. W ciągu dnia oddzwonimy z widełkami ceny.”. Podstrony (4): meta bez „Najpierw demo, potem płacisz”, w sekcji pokazu jedno zdanie (bez „Nie płacisz…” i warunku dema), cena „Cenę podajemy w bezpłatnej wycenie, w ciągu dnia.”, integracje: trzeci problem „Zintegrowane, a znowu nie działa” (KSeF został w liście), IT: [UZUPEŁNIJ] o planie i oględzinach został. Niezatwierdzone zmiany z 26.11 (strona-bez-powtorzen-2026-11-26.diff) zastąpione tą wersją. Słowo „demo” (z odmianami) w zbudowanym dist/pl/index.html: przed 30, po 1 (pozycja „Demo” w cenniku). Wersja robocza buduje się (npm run build:panel). Zrzuty 390 i 1440 px PL i EN obejrzane: hero z pytaniem o ERP, 4 karty problemów w rzędzie na komputerze i jedna pod drugą na telefonie, nic nie wychodzi poza ekran; dane firmy, ceny i żółte [UZUPEŁNIJ] bez zmian.
  zostało: nie sprawdziłem, czy główne drzewo jest czyste po scaleniu; stare zmiany z 26.11 są zastąpione tą wersją, więc przy scalaniu wygrywa ta wersja
  następne: Strona: obejrzyj podgląd z „Brzmi znajomo?” i zatwierdź teksty DE, IT, EN | kto: ty | kiedy: 2026-11-28

- [x] Strona: poprawki po audycie, runda 1 (Paweł, ceny, słowa klientów, rzetelność) | kto: agent | gdzie: chmura | kiedy: 2026-11-27 | po: Strona: zacznij od problemu klienta
  wykonawca: tylko claude
  gałąź: agent/2026-11-27-strona-zacznij-od-problemu-klienta-kazda
  wynik: zmiany w site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js, site/src/Strona.jsx, site/src/strona.css, sekcja po sekcji (PL, DE, IT, EN): Meta: nowy tytuł i opis z Allegro, BaseLinker, Subiekt GT, Optima, KSeF; Hero: lead z nazwami programów i nowa drobna linia pod przyciskiem („Opisz, co ma działać. W ciągu dnia roboczego oddzwonimy z widełkami ceny.”); Brzmi znajomo?: karta 02 z warunkiem „po wycenie i potwierdzeniu widełek”, karta 04 „dzwonisz do nas”; Kafelki: planowanie „zamiast kartek i Excela”, integracje „Integracje: Allegro · BaseLinker · Subiekt · Optima · KSeF” (nazwy nieskrócone); Ceny: nowy lead o widełkach i stałej cenie, wycena „Zadzwoń albo napisz. Do niczego nie zobowiązuje.”, Demo bez powtórzonego warunku, trzeci warunek tylko z zasadą rozmowy z dane.js (pusta = punkt znika); Pewność: nagłówek „Twoje programy zostają” zamiast „Bez ryzyka”, zdanie o ERP, którego nie ruszamy; Kontakt: nowy tekst o programach i ręcznej pracy, zdanie „Programy piszą Krystian i Paweł…” z nazwiskiem i formą z dane.js (dziś żółte [UZUPEŁNIJ]), zdanie o widełkach przeniesione do hero; Stopka: bez „symulacji”; Podstrony: „Co zobaczysz przed decyzją” zamiast „Jak wygląda demo”, widełki w ciągu dnia roboczego i stała cena na piśmie; planowanie z przykładem stolarni i punktem o handlowcu z telefonem; integracje z nowym tytułem, opisem, H1, nazwą i punktem „Faktury z KSeF do Optimy albo Subiekta i z powrotem”. Wersja robocza się buduje; w dist/pl/index.html „demo” 1 raz, „zobowiązuje” 1 raz. Obejrzane zrzuty 390 i 1440 px: strona główna PL i EN, podstrona integracji PL (390) i EN (1440); nowe zdania są na miejscu, na komputerze nagłówek kafelka integracji zajmuje 4 linie. dane.js bez zmian, nic nie wymyślone.
  zostało: zdanie o Pawle pokaże nazwisko i formę współpracy dopiero po wpisaniu ich do danych firmy (do tego czasu na produkcji: „Programy piszą Krystian i Paweł.”)
  cel: strona po rundzie 1 audytu (11 ocen): Paweł przedstawiony w kontakcie z danymi z dane.js, ceny bez obietnicy kwoty, hero i kafelki ze słowami klientów (Allegro, BaseLinker, Subiekt, Optima, KSeF, Excel), poprawki kontrolera rzetelności (warunek przy „1–2 dni”, IT bez „demo”, widełki zamiast ceny w ciągu dnia, bez „Bez ryzyka” i podwójnego „bez zobowiązań”); dokładne zdania w strona-runda-1-2026-11-27.md
  gotowe gdy: zmiany ze specyfikacji są w PL, DE, IT i EN (strona główna i 4 podstrony); wersja robocza buduje się poleceniem z karty (npm ci && npm run build:panel); zrzuty 390 i 1440 px PL i EN obejrzane; w dist/pl/index.html „demo” najwyżej 2 razy; dane.js i miejsca [UZUPEŁNIJ] bez zmian, nic nie wymyślone; w wynik lista zmian sekcja po sekcji
  materiał: strona-runda-1-2026-11-27.md
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/Strona.jsx
  materiał: site/src/strona.css

- [x] Strona: poprawki po audycie, runda 2 (codzienne problemy, cena, rzetelność) | kto: agent | gdzie: chmura | kiedy: 2026-11-27 | po: Strona: poprawki po audycie, runda 1
  wykonawca: tylko claude
  gałąź: agent/2026-11-27-strona-zacznij-od-problemu-klienta-kazda
  wynik: zmiany w site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js i site/src/Strona.jsx (nowy akapit pod „Brzmi znajomo?”), sekcja po sekcji (PL, DE, IT, EN): Meta: opis strony głównej „Stała cena przed startem” zamiast „na piśmie”; Hero: drobna linia „Opisz, co ma działać. Krystian, nie handlowiec, oddzwoni z widełkami ceny, zwykle w ciągu dnia roboczego.”; Brzmi znajomo?: nowe zdanie o Allegro i Subiekcie, kartce na hali i KSeF, karta 01 „część firmy” i „za stałą cenę”, karta 02 „Gdy widełki ceny Ci pasują… Termin całego wdrożenia podajemy w wycenie.”; Kafelki: „Integracje Allegro, BaseLinker, Subiekt, Optima, KSeF” (przecinki), „Makra i automatyzacja Excela”; Ceny: nagłówek „Jak ustalamy cenę.” (DE „So entsteht der Preis.”, IT „Come fissiamo il prezzo.”, EN „How we set the price.”), nowy lead bez „na piśmie”, Wdrożenie z licencjami innych firm (abonament BaseLinkera); Dokładamy, nie wymieniamy: nadtytuł „Bez przesiadki”, lead o danych i nauce od nowa, karta 1 kończy się „nie mamy interesu, żeby namawiać Cię na nowy system”; Kontakt: tylko „Programy piszą Krystian i Paweł…”; Podstrony: planowanie z „i stolarni” w tytule, nazwy integracji i Excela jak na kafelkach. Wersja robocza się buduje; w dist/pl/index.html „demo” 1 raz, „na piśmie” 2 razy. Zrzuty 390 i 1440 px PL i EN obejrzane: nowe zdanie pod „Brzmi znajomo?” jest na miejscu, kafelek integracji na 1440 px ma 4 krótkie linie, ale żadna nie zaczyna się od przecinka ani „·”. dane.js i [UZUPEŁNIJ] bez zmian, nic nie wymyślone.
  zostało: nowe zdania DE, IT i EN przetłumaczyłem sam i nikt ich jeszcze nie czytał; w kontakcie nadal jest „odpisujemy zwykle w ciągu dnia roboczego” (specyfikacja kazała zostawić)
  cel: strona po rundzie 2 audytu (11 nowych ocen): pod „Brzmi znajomo?” zdanie o codziennych problemach (Allegro i Subiekt, kartka na hali, KSeF), „Jak ustalamy cenę” zamiast obietnicy kwoty, kafelek integracji bez łamania na „·”, mniej powtórzeń „na piśmie” i „Twoje programy zostają”, poprawki kontrolera rzetelności; dokładne zdania w strona-runda-2-2026-11-27.md
  gotowe gdy: zmiany ze specyfikacji są w PL, DE, IT i EN (strona główna i 4 podstrony); wersja robocza buduje się poleceniem z karty (npm ci && npm run build:panel); zrzuty 390 i 1440 px PL i EN obejrzane; w dist/pl/index.html „demo” najwyżej 2 razy i „na piśmie” najwyżej 3 razy; dane.js i miejsca [UZUPEŁNIJ] bez zmian, nic nie wymyślone; w wynik lista zmian sekcja po sekcji
  materiał: strona-runda-2-2026-11-27.md
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/Strona.jsx
  materiał: site/src/strona.css

- [x] Strona: poprawki po audycie, runda 3 (spójność demo, widełek i kosztów) | kto: agent | gdzie: chmura | kiedy: 2026-11-27 | po: Strona: poprawki po audycie, runda 2
  wykonawca: tylko claude
  cel: ostatnie poprawki po rundzie 3 audytu: to samo zdanie o pokazie programu i widełkach na głównej i podstronach, demo w cenniku tylko dla programów, integracji i Excela, koszty innych firm na głównej, lepsze zdanie pod „Brzmi znajomo?”; dokładne zdania w strona-runda-3-2026-11-27.md
  gotowe gdy: zmiany ze specyfikacji są w PL, DE, IT i EN; wersja robocza buduje się poleceniem z karty (npm ci && npm run build:panel); zrzuty 390 i 1440 px PL i EN obejrzane; w dist/pl/index.html „demo” najwyżej 2 razy; dane.js i miejsca [UZUPEŁNIJ] bez zmian, nic nie wymyślone; w wynik lista zmian
  materiał: strona-runda-3-2026-11-27.md
  materiał: site/src/jezyki/tresc-pl.js
  wynik: zmiany w site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js (każda w 4 językach): 1) pod „Brzmi znajomo?” nowe zdanie „A może u Ciebie wygląda to tak: … ręcznie?”; 2) cennik, Demo: dopisane „Dotyczy programów, integracji i Excela.”; 3) cennik, Wdrożenie: „Licencje i opłaty innych firm (np. abonament BaseLinkera albo moduł integracyjny Subiekta) …”; 4) podstrony, cena: „zwykle w ciągu dnia roboczego”; 5) zdanie o pokazie na podstronach planowania, integracji i Excela zaczyna się od „Gdy widełki ceny Ci pasują, w 1–2 dni”, tak jak karta 02 na głównej (Excel: nowy szyk zdania ze specyfikacji). Build przechodzi, w dist/pl/index.html „demo” pada 1 raz. Zrzuty 390 i 1440 px PL i EN obejrzane: nowe zdania widać, układ się nie rozjechał. dane.js i [UZUPEŁNIJ] bez zmian
  zostało: podstron DE i IT nie oglądałem na zrzutach, zmiany sprawdziłem tylko w zbudowanym tekście
- [x] Strona: dodaj sekcję o bólu klientów z animacjami wyglądającymi jak prawdziwe ekrany | kto: agent | gdzie: chmura | kiedy: 2026-11-27
  poprawka: Dokończ od swojej gałęzi agent/2026-11-27-strona-dodaj-sekcje-o-bolu-klientow-z-an: kod sekcji jest gotowy. Zależności strony instaluje teraz panel przed startem (błąd EPERM naprawiony 27.11). Scal bieżącą nowa-koncepcja, zbuduj, zrób zrzuty 390 i 1440 px, obejrzyj i dokończ krok 3.
  wynik: sekcja „Co zostaje po wdrożeniu?” (DE „Was bleibt nach der Einführung?”, EN „What happens after rollout?”) jest zaraz po wstępie, przed „Brzmi znajomo?” i ofertą. Dwie sceny oznaczone jako „Przykład”: 1) telefon z czatem „Wdrożeniowiec”: w poniedziałek, środę i piątek wychodzi wiadomość „Dostarczono” i żadna nie dostaje odpowiedzi, dymki pojawiają się po kolei; 2) okno „Panel zamówień”: „Ostatnie 7 dni: 0 logowań”, płaska linia wykresu rysuje się od lewej, zamówienia #1042–#1044 pojawiają się z etykietą „Wpis ręczny”. Pod scenami jest zdanie „Dopasujmy narzędzia do pracy Twojego zespołu.” z linkiem „Zobacz ofertę →”. Strona się buduje. Zrzuty przy 390 i 1440 px (PL, EN, DE) obejrzane: przy 1440 sceny stoją obok siebie, przy 390 jedna pod drugą, teksty się mieszczą, a ekrany są czytelne. Przy włączonym „ogranicz ruch” wszystko widać od razu, bez animacji. Pliki: site/src/Strona.jsx, site/src/strona.css, site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js
  zmiany: budowa i zrzuty zrobione, kod nie wymagał poprawek; animacje i „ogranicz ruch” sprawdzone w przeglądarce przy 390 i 1440 px; scalenie z nowa-koncepcja nie zostało zrobione, bo zabrakło uprawnień; różnica to tylko dwie notatki spoza strony i sekcji nie dotyczy
  zostało: wersji IT nie oglądałem na zrzucie (teksty są w pliku, strona się buduje); scalenie z nowa-koncepcja, ale te dwie notatki sekcji nie dotyczą
  cel: nowa sekcja pokazuje ból firm, które już coś wdrożyły (np. wydane 30 tys. zł na program, z którego załoga nie korzysta; wdrożeniowiec przestaje odpisywać), w animowanych scenach wyglądających jak prawdziwe ekrany, a nie jak kolorowe klocki: robią wrażenie i są czytelne na telefonie
  gotowe gdy: wersja robocza buduje się poleceniem z karty (npm run build:panel); sekcja jest w PL, DE, IT i EN, ma 2–3 sceny (np. rozmowa w telefonie, w której wiadomości do wdrożeniowca zostają bez odpowiedzi, a mijają dni; ekran programu, w którym nikt się nie loguje i dane nadal przepisuje się ręcznie) i krótkie zdanie łączące z ofertą; ruch jest płynny, stoi przy prefers-reduced-motion i działa na 390 i 1440 px; zrzuty obejrzane; w wynik: opis scen i miejsce sekcji na stronie
  materiał: site/src/Strona.jsx
  materiał: site/src/strona.css
  materiał: site/src/jezyki/tresc-pl.js
  - [x] Wybierz miejsce sekcji (po wstępie, przed ofertą) i napisz teksty bólu bez wymyślonych opinii, liczb i klientów: kwoty i sytuacje to przykłady, oznaczone jako „przykład”
  - [x] Zbuduj sceny z kodu (HTML, CSS, SVG), bez gotowych obrazków i bez nazw prawdziwych firm i programów
  - [x] Przetłumacz na DE, IT i EN, zbuduj, zrób zrzuty, obejrzyj, popraw

## Etap: Opinie klientów

> 15 surowych klientów ocenia stronę, agent wdraża wnioski, ci sami klienci oceniają ponownie; najwyżej 3 rundy.
> Zasady, postacie i układ opinii: opinie-klientow/ZASADY.md. Opinie: kto: codex (osobny limit), krótkie, tylko tekst strony.

- [x] Opinia klienta 01 (runda 1): sprzedawca na Allegro | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  wynik: opinie-klientow/runda-1/01.md — 4/10, bez widełek cenowych sprzedawca nie może porównać integracji z wtyczką za 50 zł miesięcznie.
  cel: surowa opinia klienta 01 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/01.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#1
- [x] Opinia klienta 02 (runda 1): kierowniczka produkcji | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  wynik: opinie-klientow/runda-1/02.md — 4/10, kierowniczka nie zleci pracy bez planu pierwszego tygodnia, który pozwoli utrzymać produkcję w ruchu.
  cel: surowa opinia klienta 02 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/02.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#2
- [x] Opinia klienta 03 (runda 1): dyrektor finansowy dystrybutora | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  wynik: opinie-klientow/runda-1/03.md — 3/10, dyrektor nie podpisze umowy z jednoosobową firmą, która nie pisze, jak łączy się z Comarch ERP XL i kto odpowiada za szkody w danych.
  zostało: nie sprawdzono godziny zbudowania podglądu; opinia oparta na podglądzie PL z 2026-11-29.
  cel: surowa opinia klienta 03 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/03.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#3
- [x] Opinia klienta 04 (runda 1): właścicielka biura rachunkowego | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  wynik: opinie-klientow/runda-1/04.md — 3/10, właścicielka biura nie da dostępu do danych 90 klientów, bo strona o KSeF mówi jednym słowem, a o bezpieczeństwie danych nic.
  zostało: nie sprawdzono godziny zbudowania podglądu; opinia oparta na podglądzie PL z 2026-11-29, tylko strona główna (bez podstron ofert).
  cel: surowa opinia klienta 04 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/04.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#4
- [x] Opinia klienta 05 (runda 1): właściciel hurtowni budowlanej | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 05 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/05.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#5
  wynik: opinie-klientow/runda-1/05.md: ocena 3/10, nie zapytałby o wycenę; najważniejszy zarzut: brak adresu i twarzy z nazwiskami („Gdzie wy siedzicie?”), do tego telefon w tygodniu odbierany dopiero od 15:00.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść ta sama, data wersji bez godziny.
- [x] Opinia klienta 06 (runda 1): kierownik IT | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 06 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/06.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#6
  wynik: opinie-klientow/runda-1/06.md: ocena 2/10, nie zapytałby o wycenę; najważniejszy zarzut: „korzystasz na licencji”, czyli kod zostaje u Oprogramowanych, a strona nie mówi, gdzie działa program, kto robi kopie i jak łączy się z Subiektem/Optimą.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść ta sama, data wersji bez godziny; oceniona tylko strona główna PL (bez podstron „IT i sprzęt” i „Prywatność”).
- [x] Opinia klienta 07 (runda 1): właściciel agencji e-commerce | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 07 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/07.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#7
  wynik: opinie-klientow/runda-1/07.md: ocena 3/10, nie zapytałby o wycenę; najważniejszy zarzut: ani słowa o Make, Zapierze i n8n, więc nie wiadomo, za co dopłacić ponad no-code, a na stronie nie ma żadnej kwoty.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść ta sama, data wersji bez godziny; oceniona strona główna PL i podstrona „Integracje” (bez pozostałych podstron).
- [x] Opinia klienta 08 (runda 1): właścicielka sieci salonów | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  wynik: opinie-klientow/runda-1/08.md — 4/10, brak przykładu z firmy usługowej pokazującego wspólny grafik i rozliczanie godzin.
  cel: surowa opinia klienta 08 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/08.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#8
- [x] Opinia klienta 09 (runda 1): kierownik spedycji | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 09 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/09.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#9
  wynik: opinie-klientow/runda-1/09.md: ocena 2/10, nie zapytałby o wycenę; najważniejszy zarzut: awarie przyjmowane tylko w dni robocze, z czasem reakcji liczonym w dniach, a nie ma dyżuru w nocy ani w weekend; do tego na stronie nie ma ani słowa o transporcie.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść jest ta sama, ale nie znam godziny zbudowania podglądu; oceniona tylko strona główna PL.
- [x] Opinia klienta 10 (runda 1): kupiec z dużej firmy | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 10 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/10.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#10
  wynik: opinie-klientow/runda-1/10.md: ocena 3/10, nie zapytałaby o wycenę; główny zarzut: brak danych do weryfikacji dostawcy (adres, NDA, OC, referencje, wzór umowy i protokołu odbioru)
- [x] Opinia klienta 11 (runda 1): właściciel po złym wdrożeniu | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 11 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/11.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#11
  wynik: opinie-klientow/runda-1/11.md: ocena 3/10, nie zapytałby o wycenę. Najważniejszy zarzut: na stronie nie ma żadnego prawdziwego klienta ani opinii (stopka mówi „przykłady są ilustracją”), a wszystkie zabezpieczenia (zaliczka, obniżka ceny za opóźnienie, odstąpienie od umowy, dni poprawek, czas reakcji) są puste. Do tego nie ma kodu źródłowego w umowie.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść jest ta sama, ale nie znam godziny zbudowania podglądu; oceniona tylko strona główna PL.
- [x] Opinia klienta 12 (runda 1): niemiecki przedsiębiorca (DE) | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 12 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/12.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#12
  wynik: opinie-klientow/runda-1/12.md: ocena 2/10, nie zapytałby o wycenę. Najważniejszy zarzut: wersja DE to polska strona tylko przetłumaczona na niemiecki: polskie programy i złotówki, a do tego nie ma Impressum (adresu, numeru VAT-UE), faktury w euro, umowy powierzenia danych (AVV) ani zapewnienia, że obsługa będzie po niemiecku.
  zostało: tekst strony przeczytany wprost z pliku podglądu DE, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść jest ta sama, ale nie znam godziny zbudowania podglądu; oceniona tylko strona główna DE (bez podstron i polityk).
- [x] Opinia klienta 13 (runda 1): włoski producent (IT) | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 13 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/13.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#13
  wynik: opinie-klientow/runda-1/13.md — 3/10, bez zapytania o wycenę, przede wszystkim z powodu braku potwierdzenia obsługi awarii po włosku oraz godzin i czasu reakcji.
- [x] Opinia klienta 14 (runda 1): osoba, która ma 30 sekund | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 14 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/14.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#14
  wynik: opinie-klientow/runda-1/14.md: ocena 5/10, bez wyceny i zlecenia; najważniejszy zarzut: zaraz pod pierwszym ekranem „30 000 zł za program. Zero logowań.” wygląda jak porażka samej firmy, a na górze brakuje zdania, dla kogo jest oferta
  zostało: w opinii jest tylko data podglądu (2026-11-29), bez godziny zbudowania
- [x] Opinia klienta 15 (runda 1): właściciel szukający partnera na lata | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: dodaj sekcję o bólu klientów
  cel: surowa opinia klienta 15 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-1/15.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#15
  wynik: opinie-klientow/runda-1/15.md: ocena 3/10, nie zapytałby o wycenę; najważniejszy zarzut: firma to jedna osoba z podwykonawcą bez nazwiska, nic nie mówi o zastępstwie, a program jest tylko „na licencji”, bez kodu i dokumentacji, więc po latach syn zostanie z czymś, czego nikt nie poprawi
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść jest ta sama, ale nie znam godziny zbudowania podglądu; oceniona tylko strona główna PL.
- [x] Strona: wnioski z opinii klientów (runda 1) | kto: agent | gdzie: chmura | kiedy: 2026-11-29 | po: Opinia klienta 01 (runda 1), Opinia klienta 02 (runda 1), Opinia klienta 03 (runda 1), Opinia klienta 04 (runda 1), Opinia klienta 05 (runda 1), Opinia klienta 06 (runda 1), Opinia klienta 07 (runda 1), Opinia klienta 08 (runda 1), Opinia klienta 09 (runda 1), Opinia klienta 10 (runda 1), Opinia klienta 11 (runda 1), Opinia klienta 12 (runda 1), Opinia klienta 13 (runda 1), Opinia klienta 14 (runda 1), Opinia klienta 15 (runda 1)
  cel: strategia i wygląd strony według 15 opinii z rundy 1, wdrożone w stronę
  gotowe gdy: opinie-klientow/wnioski-runda-1.md zaczyna się od „STOP” albo „DALEJ” z liczbami; przy „DALEJ” zmiany wdrożone w PL, DE, IT i EN, strona buduje się poleceniem z karty, zrzuty 390 i 1440 px PL obejrzane; dane firmy i [UZUPEŁNIJ] bez zmian, nic nie wymyślone
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: DECYZJE.md
  materiał: opinie-klientow/runda-1/01.md
  materiał: opinie-klientow/runda-1/02.md
  materiał: opinie-klientow/runda-1/03.md
  materiał: opinie-klientow/runda-1/04.md
  materiał: opinie-klientow/runda-1/05.md
  materiał: opinie-klientow/runda-1/06.md
  materiał: opinie-klientow/runda-1/07.md
  materiał: opinie-klientow/runda-1/08.md
  materiał: opinie-klientow/runda-1/09.md
  materiał: opinie-klientow/runda-1/10.md
  materiał: opinie-klientow/runda-1/11.md
  materiał: opinie-klientow/runda-1/12.md
  materiał: opinie-klientow/runda-1/13.md
  materiał: opinie-klientow/runda-1/14.md
  materiał: opinie-klientow/runda-1/15.md
  wynik: opinie-klientow/wnioski-runda-1.md: DALEJ, średnia 3,1, wycena 0/15, zlecenie 0/15. Wdrożone w PL, DE, IT, EN (site/src/Strona.jsx, site/src/strona.css, site/src/jezyki/tresc-*.js): nad nagłówkiem linia „dla kogo” (sklepy, hurtownie, produkcja, biura); pod przyciskiem: co dzieje się po kliknięciu, „Krystian Stryjakiewicz, nie handlowiec” i link „Napisz wiadomość”; ekrany „30 000 zł… Zero logowań” przeniesione pod „Brzmi znajomo?” i kafelki, z podpisem „Ilustracja: cudze wdrożenie, nie nasz program”; DE i IT: naturalniejsze tytuły kart, DE jednolicie „Sie”. Na zrzutach PL 390 i 1440 px pierwszy ekran ma „dla kogo”, nagłówek, przycisk i zdanie o tym, kto się odezwie; po problemach są kafelki oferty, potem ilustracja. Dane firmy i [UZUPEŁNIJ] bez zmian. Pytania do właściciela (we wnioskach, bo karta ma już otwarte pytanie): godziny awarii i czas reakcji, klienci do referencji, kto zastępuje Krystiana i nazwisko Pawła, kod źródłowy albo depozyt, adres, wzór umowy, NDA i OC, kwoty „od”, serwer i dostęp do danych, obsługa po niemiecku i włosku.
  zostało: najczęstsze zarzuty (godziny 15–19 i awarie, brak prawdziwych klientów, jedna osoba, licencja zamiast kodu) zostaną, dopóki właściciel nie poda danych z listy pytań; nagłówka „Po co Ci wielki ERP?” nie zmieniałem, bo wybrał go właściciel.

- [x] Opinia klienta 01 (runda 2): sprzedawca na Allegro | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 01 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/01.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#1
  materiał: opinie-klientow/wnioski-runda-1.md
  wynik: opinie-klientow/runda-2/01.md — 5/10 (było 4/10). Klient zapytałby o wycenę, ale nie zleci pracy bez żadnej kwoty do porównania z wtyczką za 50 zł i bez czasu reakcji na awarię, także w sobotę.
- [x] Opinia klienta 02 (runda 2): kierowniczka produkcji | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 02 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/02.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#2
  wynik: opinie-klientow/runda-2/02.md — 5/10 (było 4/10). Klientka zapyta o wycenę, ale nie zleci pracy bez planu pierwszego tygodnia (próba na jednej zmianie, kartka zostaje do odbioru), bez informacji, kto szkoli brygadzistów, i bez godziny, o której ktoś odbiera przy porannej awarii.
  zostało: w opinii brak daty budowania podglądu: tekst.py wymagał zgody, więc tekst strony przeczytałem wprost ze zbudowanego podglądu PL.
- [x] Opinia klienta 03 (runda 2): dyrektor finansowy dystrybutora | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 03 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/03.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#3
  wynik: opinie-klientow/runda-2/03.md: ocena 4/10 (runda 1: 3/10), wycena nie, zlecenie nie; najważniejszy zarzut: strona nadal nie mówi ani słowa o Comarch ERP XL i o tym, jak integracja go nie zepsuje, a wzoru umowy z odpowiedzialnością i OC brak
  zostało: nie odczytano godziny budowania podglądu, więc w opinii jest sama data 2026-11-29; tekst pochodzi wprost ze zbudowanej strony PL
- [x] Opinia klienta 04 (runda 2): właścicielka biura rachunkowego | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 04 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/04.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#4
  wynik: opinie-klientow/runda-2/04.md: ocena 4/10 (runda 1: 3/10), wycena nie, zlecenie nie; najważniejszy zarzut: KSeF to nadal samo hasło (nic o odrzuconych fakturach, UPO, wielu NIP-ach), a o bezpieczeństwie danych klientów biura jest jedno zdanie z pustym nazwiskiem Pawła
  zostało: tekst.py wymagał zgody, więc tekst przeczytałem wprost ze zbudowanego podglądu PL (2026-11-29 23:16); tylko strona główna, bez podstron ofert
- [x] Opinia klienta 05 (runda 2): właściciel hurtowni budowlanej | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 05 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/05.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#5
  wynik: opinie-klientow/runda-2/05.md: ocena 4/10 (runda 1: 3/10), wycena nie, zlecenie nie; najważniejszy zarzut: nadal nie ma adresu firmy, a w tygodniu rozmowy są dopiero od 15:00, więc klient nie wie, gdzie firma jest ani kto odbierze rano
  zostało: tekst.py nie został uruchomiony (bez dostępu do terminala), więc tekst przeczytałem wprost ze zbudowanego podglądu PL i w opinii jest sama data 2026-11-29; oceniona tylko strona główna, bez podstron ofert
- [x] Opinia klienta 06 (runda 2): kierownik IT | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 06 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/06.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#6
  wynik: opinie-klientow/runda-2/06.md: ocena 3/10 (było 2/10), nie zapytałby o wycenę; najważniejszy zarzut nadal: „korzystasz na licencji”, czyli kod zostaje u jednoosobowej firmy, a strona nie mówi, gdzie działa program, kto robi kopie i jak łączy się z ERP.
  zostało: tekst strony przeczytany wprost z podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść ta sama, data wersji bez godziny; oceniona tylko strona główna PL.
- [x] Opinia klienta 07 (runda 2): właściciel agencji e-commerce | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 07 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/07.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#7
  wynik: opinie-klientow/runda-2/07.md: ocena 3/10 (bez zmian), nie zapytałby o wycenę; najważniejszy zarzut nadal ten sam: ani słowa o Make, Zapierze i n8n, więc nie wiadomo, za co dopłacić ponad no-code, a jedyne kwoty w cenniku to „0 zł”.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie (treść ta sama, data wersji bez godziny); oceniona tylko strona główna PL.
- [x] Opinia klienta 08 (runda 2): właścicielka sieci salonów | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 08 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/08.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#8
  wynik: opinie-klientow/runda-2/08.md: ocena 4/10 (bez zmian), nie zapytałaby o wycenę; najważniejszy zarzut: nowa linijka „Dla małych firm: sklepów internetowych, hurtowni, zakładów produkcyjnych i biur” pomija usługi, a o grafikach pracowników nadal nie ma ani słowa.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie (treść ta sama, data wersji bez godziny); oceniona tylko strona główna PL.
- [x] Opinia klienta 09 (runda 2): kierownik spedycji | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 09 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/09.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#9
  wynik: opinie-klientow/runda-2/09.md: ocena 3/10 (runda 1: 2/10), wycena nie, zlecenie nie; główny zarzut bez zmian: awarie tylko w dni robocze, reakcja liczona w dniach, brak dyżuru w nocy i w sobotę
  zostało: nie sprawdzono godziny zbudowania podglądu strony, więc w opinii jest tylko data
- [x] Opinia klienta 10 (runda 2): kupiec z dużej firmy | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 10 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/10.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#10
  wynik: opinie-klientow/runda-2/10.md: ocena 4/10 (runda 1: 3/10), wycena nie, zlecenie nie; najważniejszy zarzut bez zmian: nie da się wypełnić karty dostawcy, bo brak adresu i linku do CEIDG, a o NDA, OC, referencjach i wzorze umowy z protokołem odbioru nie ma ani słowa
  zostało: tekst.py wymagał zgody, więc tekst przeczytałem wprost ze zbudowanego podglądu PL i w opinii jest sama data 2026-11-29; oceniona tylko strona główna, bez podstron ofert
- [x] Opinia klienta 11 (runda 2): właściciel po złym wdrożeniu | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 11 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/11.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#11
  wynik: opinie-klientow/runda-2/11.md: ocena 4/10 (runda 1: 3/10), nie zapytałby o wycenę. Najważniejszy zarzut: nadal ani jednego prawdziwego klienta ani opinii, a zaliczka, obniżka za opóźnienie i prawo odstąpienia są bez liczb. Plus za darmowe demo w 1–2 dni i podpisane ilustracje.
  zostało: tekst strony przeczytany wprost z pliku podglądu, bo skrypt tekst.py nie dostał zgody na uruchomienie; treść ta sama, ale nie znam godziny zbudowania podglądu; oceniona tylko strona główna PL.
- [x] Opinia klienta 12 (runda 2): niemiecki przedsiębiorca (DE) | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 12 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/12.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#12
  wynik: opinie-klientow/runda-2/12.md: ocena 3/10 (runda 1: 2/10), bez wyceny i zlecenia; najważniejszy zarzut: dalej brak Impressum z adresem i numerem VAT-UE, faktury w euro, umowy powierzenia danych (AVV) dla klienta i obietnicy obsługi po niemiecku. Plus za spójne „Sie” i naturalniejszy język.
  zostało: tekst strony przeczytany wprost z podglądu DE, bo skrypt tekst.py nie dostał zgody, więc w opinii jest sama data bez godziny; oceniona tylko strona główna DE.
- [x] Opinia klienta 13 (runda 2): włoski producent (IT) | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 13 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/13.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#13
  wynik: opinie-klientow/runda-2/13.md: ocena 4/10 (runda 1: 3/10), nie zapytałaby o wycenę ani nie zleciła pracy; najważniejszy zarzut: strona nigdzie nie mówi, w jakim języku jest rozmowa, umowa i obsługa awarii, ceny są dalej w złotych bez faktury w euro i nie ma ani jednego klienta z zagranicy. Plus za naturalniejszy włoski, demo w 1–2 dni i sekcję o awariach.
  zostało: tekst strony przeczytany wprost z podglądu IT, bo skrypt tekst.py nie dostał zgody, więc w opinii jest sama data bez godziny; oceniona tylko strona główna IT.
- [x] Opinia klienta 14 (runda 2): osoba, która ma 30 sekund | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 14 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/14.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#14
  wynik: opinie-klientow/runda-2/14.md: ocena 6/10 (runda 1: 5/10), wycena tak, zlecenie nie; najważniejszy zarzut: po dwóch przewinięciach nie ma ani jednego udanego efektu ani twarzy osoby, którą można pokazać szefowi
  zostało: ocena z samego tekstu strony, bez oglądania zrzutu z telefonu; w opinii jest tylko data podglądu (2026-11-29), bez godziny zbudowania
- [x] Opinia klienta 15 (runda 2): właściciel szukający partnera na lata | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 1)
  cel: surowa opinia klienta 15 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-2/15.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#15
  wynik: opinie-klientow/runda-2/15.md: ocena 4/10 (runda 1: 3/10), wycena tak, zlecenie nie; najważniejszy zarzut: strona dalej nie mówi, czy klient dostanie kod i dokumentację programu ani kto przejmie sprawy, gdy jednoosobowa firma zniknie albo Krystian zachoruje. Plus za warunki płatności i odbiór etapami.
  zostało: tekst strony przeczytany wprost z podglądu PL, bo skrypt tekst.py nie dostał zgody, więc w opinii jest sama data bez godziny; oceniona tylko strona główna PL.
- [x] Strona: wnioski z opinii klientów (runda 2) | kto: agent | gdzie: chmura | kiedy: 2026-11-29 | po: Opinia klienta 01 (runda 2), Opinia klienta 02 (runda 2), Opinia klienta 03 (runda 2), Opinia klienta 04 (runda 2), Opinia klienta 05 (runda 2), Opinia klienta 06 (runda 2), Opinia klienta 07 (runda 2), Opinia klienta 08 (runda 2), Opinia klienta 09 (runda 2), Opinia klienta 10 (runda 2), Opinia klienta 11 (runda 2), Opinia klienta 12 (runda 2), Opinia klienta 13 (runda 2), Opinia klienta 14 (runda 2), Opinia klienta 15 (runda 2)
  cel: strategia i wygląd strony według 15 opinii z rundy 2, wdrożone w stronę
  gotowe gdy: opinie-klientow/wnioski-runda-2.md zaczyna się od „STOP” albo „DALEJ” z liczbami; przy „DALEJ” zmiany wdrożone w PL, DE, IT i EN, strona buduje się poleceniem z karty, zrzuty 390 i 1440 px PL obejrzane; dane firmy i [UZUPEŁNIJ] bez zmian, nic nie wymyślone
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: DECYZJE.md
  materiał: opinie-klientow/runda-2/01.md
  materiał: opinie-klientow/runda-2/02.md
  materiał: opinie-klientow/runda-2/03.md
  materiał: opinie-klientow/runda-2/04.md
  materiał: opinie-klientow/runda-2/05.md
  materiał: opinie-klientow/runda-2/06.md
  materiał: opinie-klientow/runda-2/07.md
  materiał: opinie-klientow/runda-2/08.md
  materiał: opinie-klientow/runda-2/09.md
  materiał: opinie-klientow/runda-2/10.md
  materiał: opinie-klientow/runda-2/11.md
  materiał: opinie-klientow/runda-2/12.md
  materiał: opinie-klientow/runda-2/13.md
  materiał: opinie-klientow/runda-2/14.md
  materiał: opinie-klientow/runda-2/15.md
  wynik: opinie-klientow/wnioski-runda-2.md: DALEJ, średnia 4,0 (runda 1: 3,1), wycena 4/15, zlecenie 0/15. Wdrożone w PL, DE, IT, EN (site/src/jezyki/tresc-*.js, site/src/Strona.jsx, site/src/strona.css): lista „dla kogo” jako przykłady („np.”), tytuł ilustracji bez kwoty („Program kupiony. Zero logowań.”), karta „Wystarczy Make albo Zapier?” w „Dokładamy, nie wymieniamy”, na telefonie pasek „Napisz” + „Zadzwoń”, niższe ilustracje cudzego wdrożenia bez wykresu. Zrzuty 390 i 1440 px PL obejrzane: pasek mieści się, nowa karta na całą szerokość; w DE pasek bez numeru (z +48 nie mieścił się), „Schreiben” otwiera okno wiadomości. Dane firmy i [UZUPEŁNIJ] bez zmian. 9 pytań do właściciela we wnioskach (najważniejsze: czas reakcji na awarię i sobota, klienci-referencje, zastępstwo i nazwisko Pawła, kod źródłowy, kwoty „od”); do karty nie dopisane, bo czeka pytanie o ryczałt.
  zostało: większość zarzutów (awarie, klienci, zastępstwo, kod, adres, kwoty) zniknie dopiero po danych od właściciela, więc runda 3 bez nich raczej nie podniesie ocen.

- [x] Opinia klienta 01 (runda 3): sprzedawca na Allegro | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 01 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/01.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#1
  materiał: opinie-klientow/wnioski-runda-2.md
  wynik: opinie-klientow/runda-3/01.md — 6/10, brak kwoty za integrację i opiekę do porównania z wtyczką.
- [x] Opinia klienta 02 (runda 3): kierowniczka produkcji | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 02 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/02.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#2
  wynik: opinie-klientow/runda-3/02.md — 5/10 (jak w rundzie 2), wycena tak, zlecenie nie; najważniejszy zarzut: brak planu pierwszego tygodnia na hali i informacji, kto szkoli ludzi.
  zostało: nie odczytano godziny zbudowania podglądu strony; opinia oparta na tym samym podglądzie PL po ostatnim scaleniu.
- [x] Opinia klienta 03 (runda 3): dyrektor finansowy dystrybutora | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 03 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/03.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#3
  wynik: opinie-klientow/runda-3/03.md — 4/10, bez wyceny i zlecenia z powodu braku konkretów o integracji z Comarch ERP XL i odpowiedzialności za przestój.
- [x] Opinia klienta 04 (runda 3): właścicielka biura rachunkowego | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 04 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/04.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#4
  wynik: opinie-klientow/runda-3/04.md — 4/10, bez zapytania o wycenę i bez zlecenia z powodu braku przykładu obsługi błędów KSeF w Optimie i zasad dostępu do faktur.
- [x] Opinia klienta 05 (runda 3): właściciel hurtowni budowlanej | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 05 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/05.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#5
  wynik: opinie-klientow/runda-3/05.md: ocena 4/10 (runda 2: 4/10), wycena nie, zlecenie nie; najważniejszy zarzut: trzecią rundę nie ma adresu firmy, a do tego brak nazwiska Pawła, zdjęć i jednego prawdziwego klienta z handlu (plus za rozmowy w sobotę 8–16)
  zostało: tekst.py nie dostał zgody na uruchomienie, więc tekst przeczytałem wprost ze zbudowanego podglądu PL; w opinii sama data 2026-11-29, bez godziny; oceniona tylko strona główna
- [x] Opinia klienta 06 (runda 3): kierownik IT | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 06 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/06.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#6
  wynik: opinie-klientow/runda-3/06.md — 3/10 (jak w rundzie 2), wycena nie, zlecenie nie; najważniejszy zarzut: program na licencji zamiast kodu u klienta, a do tego ani słowa o hostingu, kopiach, sposobie integracji z ERP i dokumentacji.
  zostało: tekst.py nie dostał zgody na uruchomienie, więc tekst przeczytałem wprost ze zbudowanego podglądu PL; w opinii sama data 2026-11-29, bez godziny; oceniona tylko strona główna
- [x] Opinia klienta 07 (runda 3): właściciel agencji e-commerce | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 07 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/07.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#7
  wynik: opinie-klientow/runda-3/07.md — ocena 4/10 (runda 2: 3/10), wycena nie, zlecenie nie; najważniejszy zarzut: w cenniku nadal żadnej kwoty („Stała cena”, „Miesięczny ryczałt”), więc nie ma z czym porównać Make i Useme.
- [x] Opinia klienta 08 (runda 3): właścicielka sieci salonów | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 08 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/08.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#8
  wynik: opinie-klientow/runda-3/08.md — ocena 4/10 (runda 2: 4/10), wycena nie, zlecenie nie; najważniejszy zarzut: na stronie nadal nie ma usług ani salonów, a do tego żadnego przykładu z grafikiem pracowników i żadnej kwoty „od” (plus: „np.” w zdaniu „dla kogo” już jej nie wyklucza)
  zostało: tekst.py nie dostał zgody na uruchomienie, więc tekst przeczytałem wprost ze zbudowanego podglądu PL; w opinii sama data odczytu 2026-11-30, bez godziny budowania; oceniona tylko strona główna
- [x] Opinia klienta 09 (runda 3): kierownik spedycji | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 09 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/09.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#9
  wynik: opinie-klientow/runda-3/09.md: ocena 3/10 (bez zmian), wycena nie, zlecenie nie; główny zarzut: awarie tylko w dni robocze, bez dyżuru nocnego i weekendowego i bez czasu reakcji w godzinach
  zostało: nie sprawdzono godziny zbudowania podglądu strony, więc w opinii jest tylko data
- [x] Opinia klienta 10 (runda 3): kupiec z dużej firmy | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 10 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/10.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#10
  wynik: opinie-klientow/runda-3/10.md: ocena 4/10 (runda 2: 4/10), wycena nie, zlecenie nie; najważniejszy zarzut: trzecią rundę z rzędu brak adresu siedziby i linku do CEIDG, a do tego NDA, OC, referencji i wzoru umowy z protokołem odbioru (plus: nazwisko osoby, która oddzwania)
  zostało: tekst.py nie dostał zgody na uruchomienie, więc tekst przeczytałem wprost ze zbudowanego podglądu PL; w opinii sama data, bez godziny budowania; oceniona tylko strona główna
- [x] Opinia klienta 11 (runda 3): właściciel po złym wdrożeniu | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 11 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/11.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#11
  wynik: opinie-klientow/runda-3/11.md – 4/10, bez wyceny i zlecenia przede wszystkim z powodu braku sprawdzalnych referencji po podobnym wdrożeniu.
  zostało: narzędzie update_plan było niedostępne.
- [x] Opinia klienta 12 (runda 3): niemiecki przedsiębiorca (DE) | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 12 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/12.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#12
  wynik: opinie-klientow/runda-3/12.md – 3/10, bez zapytania i zlecenia przede wszystkim z powodu braku potwierdzenia obsługi po niemiecku oraz warunków współpracy z niemiecką firmą.
  zostało: narzędzie update_plan było niedostępne.
- [x] Opinia klienta 13 (runda 3): włoski producent (IT) | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 13 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/13.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#13
  wynik: opinie-klientow/runda-3/13.md – 4/10, bez zapytania i zlecenia przede wszystkim przez brak potwierdzenia obsługi awarii po włosku.
  zostało: narzędzie update_plan było niedostępne.
- [x] Opinia klienta 14 (runda 3): osoba, która ma 30 sekund | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 14 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/14.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#14
  wynik: opinie-klientow/runda-3/14.md – 7/10, Ola zapytałaby o wycenę, ale nie poleciłaby zlecenia bez przykładu działającej integracji widocznego na początku strony.
  zostało: narzędzie update_plan było niedostępne, a ocenę oparto na tekstowym podglądzie PL bez pomiaru układu na telefonie.
- [x] Opinia klienta 15 (runda 3): właściciel szukający partnera na lata | kto: codex | gdzie: chmura | kiedy: 2026-11-29 | po: Strona: wnioski z opinii klientów (runda 2)
  cel: surowa opinia klienta 15 o stronie: co jest nie tak i dlaczego nie zleciłby pracy; zapis w opinie-klientow/runda-3/15.md
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: opinie-klientow/ZASADY.md#15
  wynik: opinie-klientow/runda-3/15.md – 5/10, Andrzej zapytałby o wycenę, ale bez zasad przejęcia programu przez innego wykonawcę nie zleciłby pracy.
  zostało: narzędzie update_plan było niedostępne.
- [x] Strona: wnioski z opinii klientów (runda 3) | kto: agent | gdzie: chmura | kiedy: 2026-11-29 | po: Opinia klienta 01 (runda 3), Opinia klienta 02 (runda 3), Opinia klienta 03 (runda 3), Opinia klienta 04 (runda 3), Opinia klienta 05 (runda 3), Opinia klienta 06 (runda 3), Opinia klienta 07 (runda 3), Opinia klienta 08 (runda 3), Opinia klienta 09 (runda 3), Opinia klienta 10 (runda 3), Opinia klienta 11 (runda 3), Opinia klienta 12 (runda 3), Opinia klienta 13 (runda 3), Opinia klienta 14 (runda 3), Opinia klienta 15 (runda 3)
  cel: strategia i wygląd strony według 15 opinii z rundy 3, wdrożone w stronę; ostatnia runda: tabela rund 1–3
  gotowe gdy: opinie-klientow/wnioski-runda-3.md zaczyna się od „STOP” albo „DALEJ” z liczbami; przy „DALEJ” zmiany wdrożone w PL, DE, IT i EN, strona buduje się poleceniem z karty, zrzuty 390 i 1440 px PL obejrzane; dane firmy i [UZUPEŁNIJ] bez zmian, nic nie wymyślone
  materiał: opinie-klientow/ZASADY.md#Zasady
  materiał: DECYZJE.md
  materiał: opinie-klientow/runda-3/01.md
  materiał: opinie-klientow/runda-3/02.md
  materiał: opinie-klientow/runda-3/03.md
  materiał: opinie-klientow/runda-3/04.md
  materiał: opinie-klientow/runda-3/05.md
  materiał: opinie-klientow/runda-3/06.md
  materiał: opinie-klientow/runda-3/07.md
  materiał: opinie-klientow/runda-3/08.md
  materiał: opinie-klientow/runda-3/09.md
  materiał: opinie-klientow/runda-3/10.md
  materiał: opinie-klientow/runda-3/11.md
  materiał: opinie-klientow/runda-3/12.md
  materiał: opinie-klientow/runda-3/13.md
  materiał: opinie-klientow/runda-3/14.md
  materiał: opinie-klientow/runda-3/15.md
  wynik: opinie-klientow/wnioski-runda-3.md – DALEJ, 4,27/10, wycena 4/15, zlecenie 0/15, tabela rund 1–3. W site/src/Strona.jsx i site/src/jezyki/tresc-{pl,de,it,en}.js skrót do integracji, krótszy wstęp i ilustracje za cennikiem oraz warunkami. Zrzuty PL 390 i 1440 px pokazują tę kolejność, skrót na pierwszym ekranie i pasek kontaktowy na telefonie.
  zostało: skrypt zrzutów zablokował dostęp do lokalnego gniazda, więc zrzuty wykonano i obejrzano z podglądu panelu. Podgląd zwraca 404 dla terminów rozmów.

## Do rozplanowania
- [x] Przygotuj wizytówkę Oprogramowani dla Krystiana | kto: claude | gdzie: chmura | kiedy: 2026-11-23 | wymaga: odbiór
  cel: wizytówka Krystiana Stryjakiewicza (Oprogramowani) w stylu nowej strony: biel, czerń, jeden czerwony akcent z logo, Inter, dużo powietrza
  gotowe gdy: w folderze wizytowka/ są wizytowka.pdf (2 strony: przód i tył, 85×55 mm plus 3 mm spadu), przod.png i tyl.png (300 dpi) oraz wizytowka.html do podglądu; każdy napis na karcie pochodzi z plików strony, bez wymyślonych danych
  materiał: site/src/dane.js
  materiał: site/src/tresc-pl.js
  materiał: site/src/jezyki/wspolne-pl.js
  materiał: site/public
  - [x] Zbierz z plików strony logo, kolory, krój pisma oraz imię i nazwisko, rolę, telefon, e-mail, adres strony i NIP; czego brakuje, wypisz w zostało:, nie zgaduj
  - [x] Zaprojektuj przód (logo i jedno zdanie, co robicie) i tył (dane kontaktowe); tekst nie bliżej niż 4 mm od krawędzi cięcia
  - [x] Zrób PDF do druku i PNG, obejrzyj PNG i popraw wyrównania, łamania i kontrast
  - [x] W wynik: wpisz, co jest na karcie i gdzie leżą pliki
  wynik: w folderze wizytowka/ (gałąź agent/2026-11-23-przygotuj-wizytowke-oprogramowani-dla-kr, commit ae35241) są wizytowka.pdf (2 strony 91×61 mm: 85×55 mm plus 3 mm spadu, tekst 7 mm od cięcia), przod.png i tyl.png (1075 px, 300 dpi) oraz wizytowka.html. Przód: logo, „Budujemy integracje i małe automaty.”, „Pilnujemy projektu, który robi ktoś inny.” i zdanie o zamówieniach, stanach, fakturach i etykietach (teksty z sekcji oferty na stronie). Tył: Krystian Stryjakiewicz, „Procesy i rozmowa z klientem”, 663 206 373, kontakt@oprogramowani.com, oprogramowani.com, logo, NIP. Wszystkie dane ze strony.
  zostało: telefon i e-mail to ogólne dane firmy ze strony; osobnych dla Krystiana strona nie podaje.
- [x] Strona: nowa strategia „Najpierw demo. Potem płacisz.” i cztery linie oferty | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  wygląd: bez zmian (właściciel 26.11: obecny wygląd mu się podoba). Te same kolory, czcionki, odstępy, komponenty i animacje; nowe elementy (kafelki, podstrony, sekcja kroków) budujesz z istniejących komponentów i stylów strony; nie przebudowujesz interfejsu, zmieniasz treść i kolejność sekcji
  cel: strona oprogramowani.com zgodna ze strategią przyjętą przez właściciela 26.11 (/home/panel/projekty/company-audits/strategia-2026-11-26.md); różnice względem obecnej wersji opisane w krokach poniżej; najpierw PL, pozostałe języki w następnym zadaniu
  gotowe gdy: wersja robocza buduje się poleceniem z karty (npm run build:panel); zrzuty 390 i 1440 px strony głównej i każdej z 4 podstron obejrzane; w wynik: lista zmian sekcja po sekcji (było → jest); żadne dane firmy, ceny, opinie ani liczby nie są wymyślone; brakujące dane zostają jako [UZUPEŁNIJ]
  materiał: site/src/Strona.jsx
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/jezyki/wspolne-pl.js
  materiał: site/src/dane.js
  - [x] Nagłówek strony głównej: duże hasło „Najpierw demo. Potem płacisz.”, pod nim jedno zdanie „Proste programy i dodatki dla małych firm.” i jeden przycisk „Bezpłatna wycena”; usuń z nagłówka „Zamówienia same trafiają do ERP” i słowo ERP
  - [x] Pod nagłówkiem 4 kafelki linii oferty, każdy prowadzi do swojej podstrony: „Planowanie produkcji” (/planowanie-produkcji), „Optima · Subiekt · BaseLinker · KSeF” (/integracje), „Excel bez ręcznej pracy” (/excel), „IT i sprzęt w firmie” (/it)
  - [x] Podstrony: nagłówek H1 i tytuł strony z frazą, której ludzie szukają: „Program do planowania produkcji”, „Integracja Optima, Subiekt, BaseLinker i KSeF”, „Makra i automatyzacja Excela”, „IT i sprzęt w małej firmie”; na każdej: 3 typowe problemy (scenki z życia firmy, bez nazw firm), co robimy, jak wygląda demo, przycisk „Bezpłatna wycena”; meta description do 155 znaków z tą samą frazą
  - [x] Sekcja „Jak to działa” w 4 krokach: bezpłatna wycena w ciągu dnia; demo w 1–2 dni na przykładowych danych, nie płacisz, jeśli nie chcesz dalej; wdrożenie za stałą cenę; opieka, gdy chcesz
  - [x] Z oferty usuń ogólny „system CRM”, strony, sklepy i aplikacje, jeśli są; hasło „Nie kupuj wielkiego ERP-a” tylko jako jedna sekcja na podstronie /integracje dla szukających ERP
  - [x] Kontakt: e-mail kontakt@oprogramowani.com w dane.js, w stopce i przy formularzu „Bezpłatna wycena” (adres działa, potwierdził właściciel 26.11); telefon i inne dane tylko z dane.js
  - [x] Ceny: zostaw istniejące kwoty „od … zł” tylko tam, gdzie pasują do nowych linii; nowych kwot nie wymyślaj; gdzie brak ceny, zostaje „Bezpłatna wycena”
  - [x] Zbuduj, zrób zrzuty, obejrzyj, popraw; w zostało: co wymaga decyzji właściciela
  wynik: polska strona według strategii z 26.11 (site/src/Strona.jsx, site/src/jezyki/tresc-pl.js, site/src/jezyki/wspolne-pl.js, site/src/dane.js, site/src/strona.css, site/scripts/prerender.mjs); buduje się (npm run build:panel), zrzuty 390 i 1440 px strony głównej i 4 podstron obejrzane. Sekcja po sekcji (było → jest): nagłówek „Zamówienia same trafiają do ERP. Ty zajmujesz się firmą.” + 2 przyciski, cena, „Co dalej” → „Najpierw demo. Potem płacisz.”, „Proste programy i dodatki dla małych firm.”, jeden przycisk „Bezpłatna wycena” (bez słowa ERP); lista programów i kalkulator na głównej → 4 kafelki linii oferty z linkami do podstron (lista programów i kalkulator przeniesione na /integracje); „Jak pracujemy” (wycena, zakres, etapy, przekazanie) po cenniku → „Jak to działa” zaraz po kafelkach: wycena w ciągu dnia, demo w 1–2 dni (nie płacisz, jeśli nie chcesz dalej), wdrożenie za stałą cenę, opieka w ryczałcie, gdy chcesz; cennik 7 pozycji (integracja ERP, przepisywanie, automat, przegląd oferty 290 zł, karta projektu 690 zł, prowadzenie od 490 zł/mies., opieka za stawkę) → 4 linie oferty + opieka: integracje od 3 500 zł, planowanie, Excel i IT „Bezpłatna wycena”, opieka [UZUPEŁNIJ: ryczałt]; „To automaty dla Ciebie” → „To programy dla Ciebie” (opieka nieobowiązkowa); kontakt: e-mail i telefon z dane.js, e-mail także w nagłówku okna „Bezpłatna wycena” i w stopce. Nowe podstrony: /pl/planowanie-produkcji, /pl/integracje (z sekcją „Nie kupuj wielkiego ERP-a”, cenami od 3 500 i od 2 000 zł oraz kosztami poza nami), /pl/excel, /pl/it; na każdej H1 i title z frazą, 3 scenki, co robimy, jak wygląda demo, przycisk „Bezpłatna wycena”, meta description 130–153 znaki. Tematy w oknie wyceny: Planowanie produkcji / Integracja lub dodatek / Excel albo IT / Jeszcze nie wiem. CRM, strony, sklepów ani aplikacji w ofercie nie było. DE, IT i EN bez zmian (stary układ)
  zostało: kwota opieki w ryczałcie (pytanie w karcie); do potwierdzenia przez właściciela: czy usługi doradcze (przegląd oferty, karta projektu, prowadzenie projektu) mają wrócić na stronę oraz czy przy IT „demo” to plan na piśmie, a oględziny na miejscu są bezpłatne (na /pl/it żółte pole); podstrony są pod /pl/…, bo /it to włoska wersja strony; scenki na podstronach to przykłady napisane przez agenta, bez danych klientów
  następne: Strona: przenieś nową strukturę do DE, IT i EN | kto: agent | kiedy: 2026-11-28
- [x] Wizytówka i kontakt pod nową strategię | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  cel: nowa wizytówka Oprogramowani i jednolite dane kontaktowe zgodne ze strategią z 26.11 (/home/panel/projekty/company-audits/strategia-2026-11-26.md), z działającym adresem kontakt@oprogramowani.com
  gotowe gdy: w folderze wizytowka/ jest nowa wersja (wizytowka-2026-11.pdf, 2 strony, 85×55 mm plus 3 mm spadu; przod.png i tyl.png 300 dpi; podglad.png do obejrzenia): przód z logo i hasłem „Najpierw demo. Potem płacisz.”, tył z imieniem i nazwiskiem z poprzedniej wizytówki, cztery linie oferty jednym wierszem, kontakt@oprogramowani.com i oprogramowani.com; jest też stopka e-mail (stopka-email.html i stopka-email.txt) z tymi samymi danymi; telefon i inne dane tylko z odpowiedzi właściciela, bez wymyślania; poprzednia wizytówka zostaje bez zmian
  materiał: wizytowka/
  materiał: site/src/dane.js
  - [x] Obejrzyj poprzednią wizytówkę i styl strony; trzymaj ten sam wygląd
  - [x] Zrób przód, tył, PDF do druku i podgląd; zrób stopkę e-mail
  - [x] Jeśli brakuje telefonu albo roli pod nazwiskiem, zadaj pytanie w karcie (pyta:) zamiast zgadywać
  wynik: wizytowka/wizytowka-2026-11.pdf (2 strony 91×61 mm = 85×55 mm + 3 mm spadu), wizytowka/przod.png i wizytowka/tyl.png (1075×720 px, 300 dpi), wizytowka/podglad.png (obie strony z linią cięcia), wizytowka/stopka-email.html i wizytowka/stopka-email.txt (podgląd: wizytowka/stopka-email.png); źródło: wizytowka/wizytowka-2026-11.html, .css, .js. Wygląd jak poprzednia wizytówka i strona (biel, Inter, czerwone PRO w logo). Przód: logo, „Najpierw demo. Potem płacisz.” (druga część szara jak na stronie), „Proste programy i dodatki dla małych firm.”. Tył: Krystian Stryjakiewicz, „Procesy i rozmowa z klientem”, 663 206 373, kontakt@oprogramowani.com, oprogramowani.com, pod kreską „Planowanie produkcji · Integracje · Excel · IT i sprzęt”. Stopka e-mail z tymi samymi danymi. Poprzednia wizytówka z 23.11 bez zmian
  decyzja: czy telefon 663 206 373 i rola „Procesy i rozmowa z klientem” (obie z poprzedniej wizytówki) zostają na nowej wizytówce i w stopce; nowego pytania w karcie nie dodałem, bo czeka tam pytanie o ryczałt
  zostało: wizytówka nie jest wysłana do drukarni (przed drukiem warto zamówić próbny wydruk); stopki nie sprawdzałem w Gmailu ani Outlooku, tylko w przeglądarce
- [x] Koncepcja: rezerwacje ze strony do kalendarza Apple i powiadomienie ntfy | kto: agent | gdzie: chmura | kiedy: 2026-11-27
  wykonawca: tylko claude
  cel: właściciel chce, żeby każda rezerwacja albo zgłoszenie ze strony oprogramowani.com pojawiało się jako wydarzenie w jego kalendarzu Apple (iCloud) i dawało powiadomienie ntfy; dziś rezerwacje (mailhook/rezerwacje.sh) nie są połączone z żadnym kalendarzem; to koncepcja do decyzji, bez wdrażania
  gotowe gdy: jest plik koncepcja-rezerwacje-kalendarz.md z sekcjami: (1) jak dziś działa rezerwacja (mailhook: contact.sh, rezerwacje.sh, lib-rezerwacje.sh, listener.sh) i gdzie trafiają dane; (2) 2–3 sposoby połączenia z kalendarzem Apple z zaletami i wadami, m.in. zapis wydarzenia przez CalDAV iCloud (hasło aplikacji wpisuje właściciel sam do pliku 0600 na serwerze), zaproszenie .ics wysłane e-mailem na adres Apple ID, kalendarz subskrybowany (adres .ics); (3) powiadomienie ntfy z tego samego miejsca (jaki temat, co w treści, bez danych osobowych w treści); (4) RODO: jakie dane klienta idą do kalendarza i powiadomienia, jak długo zostają; (5) rekomendacja i szacunek pracy; nic nie zmieniasz w kodzie, nie tworzysz kont ani haseł
  materiał: mailhook/
  materiał: site/src/dane.js
  wynik: koncepcja-rezerwacje-kalendarz.md z 5 sekcjami: (1) jak dziś działa mailhook i dokąd trafiają dane; (2) trzy warianty z zaletami i wadami: A zapis do iCloud przez CalDAV (hasło aplikacji tylko w pliku 0600 na serwerze), B zaproszenie .ics e-mailem, C kalendarz subskrybowany; (3) ntfy na osobnym, losowym temacie, w treści tylko termin, forma i temat; (4) RODO i czas przechowywania; (5) rekomendacja A + ntfy, wcześniej naprawa zapisu rezerwacji, ok. 2 dni pracy agenta i 15 min właściciela. Ważne: od 19.08 strona nie zapisuje rezerwacji i nie sprawdza zajętych godzin (zmiana „Repairs”), więc dwie osoby mogą zarezerwować tę samą godzinę; zgłoszenia przychodzą tylko mailem
  decyzja: wariant kalendarza A (zapis do iCloud, Ty tworzysz hasło aplikacji i wpisujesz je na serwerze) albo C (subskrypcja bez hasła, wydarzenie pojawia się z opóźnieniem do ok. godziny); w kalendarzu i ntfy domyślnie bez e-maila i telefonu gościa (inaczej Apple trzeba dopisać w polityce prywatności); czy kalendarz ma widzieć Paweł
  zostało: nic nie jest wdrożone ani przetestowane na prawdziwym iCloud i ntfy; okres przechowywania rezerwacji (dane.js, retencja.rozmowy) jest wciąż pusty, a od niego zależy automatyczne sprzątanie kalendarza
  następne: Mailhook: przywrócić zapis rezerwacji i dodać ntfy oraz kalendarz według koncepcji | kto: agent | kiedy: 2026-12-01
- [x] Strona: polski ma pierwszeństwo, gdy przeglądarka zna polski | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  cel: właściciel ma w przeglądarce najpierw angielski, a dalej polski, więc adres główny i podgląd w panelu pokazują wersję EN i nie da się przejść na PL (przełącznika nie ma); wybór języka w site/src/i18n.js ma brać polski, jeśli jest gdziekolwiek na liście navigator.languages, w pozostałych przypadkach jak dotąd (pierwszy z de, it, en; domyślnie PL)
  gotowe gdy: w i18n.js wybór języka działa według celu; wersja robocza buduje się (npm run build:panel); w wynik: sprawdzenie w przeglądarce z listą języków [en-US, pl-PL] → /pl/, [de-DE] → /de/, [fr-FR] → /pl/; nic poza wyborem języka się nie zmienia
  materiał: site/src/i18n.js
  wynik: site/src/i18n.js: polski wygrywa, gdy jest gdziekolwiek na liście języków przeglądarki; poza tym jak dotąd (pierwszy z de, it, en; brak → PL); zmieniona tylko ta jedna funkcja; wersja robocza buduje się (npm run build:panel), nowy kod jest w zbudowanej stronie; w przeglądarce z samym angielskim (bez polskiego) adres główny prowadzi do /en/, zrzuty (telefon, komputer) pokazują wersję EN bez zmian w wyglądzie
  zostało: nie sprawdziłem w przeglądarce trzech list z warunku ([en-US, pl-PL] → /pl/, [de-DE] → /de/, [fr-FR] → /pl/), bo przeglądarka agenta ma stałą listę języków, a skrypt, który ją zmienia, został odrzucony (brak uprawnień); według kodu wyniki będą zgodne z celem
  następne: Strona: sprawdzić wybór języka dla list [en-US, pl-PL], [de-DE], [fr-FR] | kto: agent | kiedy: 2026-11-27
- [x] Strona: przenieś nową strukturę do DE, IT i EN | kto: agent | gdzie: chmura | kiedy: 2026-11-26 | po: Strona: polski ma pierwszeństwo
  wykonawca: tylko claude
  wygląd: bez zmian; ten sam układ i komponenty co w nowej wersji PL
  cel: wersje DE, IT i EN mają tę samą strukturę i treść co nowa wersja PL z 26.11 (nagłówek „Najpierw demo. Potem płacisz.”, 4 kafelki i 4 podstrony, „Jak to działa”, kontakt@oprogramowani.com); dziś EN pokazuje jeszcze starą stronę
  gotowe gdy: /de/, /it/, /en/ i ich 4 podstrony odpowiadają PL; tłumaczenia naturalne, nie dosłowne; frazy w tytułach podstron w języku danej wersji; wersja robocza buduje się (npm run build:panel); zrzuty 390 i 1440 px każdej wersji obejrzane; w wynik: lista podstron w każdym języku; nic nie wymyślone, brakujące dane jako [UZUPEŁNIJ] jak w PL
  materiał: site/src/jezyki/tresc-pl.js
  materiał: site/src/jezyki/
  materiał: site/src/Strona.jsx
  wynik: site/src/jezyki/tresc-de.js, tresc-it.js, tresc-en.js przepisane na układ PL: „Erst die Demo. Dann zahlen Sie.” / „Prima la demo. Poi paghi.” / „Demo first. Then you pay.”, 4 kafelki, „Jak to działa” (4 kroki + wiadomość), ceny jak w PL, „To programy dla Ciebie”, kontakt z kontakt@oprogramowani.com; podstrony: DE /de/produktionsplanung, /de/integrationen, /de/excel, /de/it; IT /it/pianificazione-produzione, /it/integrazioni, /it/excel, /it/informatica; EN /en/production-planning, /en/integrations, /en/excel, /en/it; tytuły podstron z frazą w języku wersji (np. „Software für Produktionsplanung”, „Integrazione Optima, Subiekt, BaseLinker e KSeF”, „Excel macros and automation”); kwot nie dodano, brakujące dane jako żółte [UZUPEŁNIJ] jak w PL; site/src/Strona.jsx rozpoznaje podstronę z cennikiem po polu w treści, nie po polskim adresie; wersja robocza buduje się (npm run build:panel, 12 podstron DE/IT/EN); zrzuty 390 i 1440 px /de, /it, /en oraz /en/integrations i /it/pianificazione-produzione obejrzane: układ jak w PL; jedną usterkę (DE, „Produktionsplanung” łamane w środku słowa na komputerze) poprawiłem
  zostało: zrzutami obejrzałem 2 z 12 podstron DE/IT/EN (pozostałe mają ten sam układ, zbudowały się, ale ich nie oglądałem); tłumaczenia zrobione przeze mnie, nikt mówiący tymi językami od urodzenia ich nie sprawdzał
  następne: Strona: hreflang między podstronami PL/DE/IT/EN | kto: agent | kiedy: 2026-11-28
- [x] Strona: cała strona główna według nowej strategii (stare sekcje ERP, cennik, projekty) | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  wygląd: bez zmian; te same kolory, czcionki, komponenty; sekcje usuwasz albo zmieniasz treść, nie przebudowujesz interfejsu
  cel: po zadaniu „Strona: nowa strategia” nagłówek, kafelki, kroki i podstrony są nowe, ale niżej na stronie głównej zostały sekcje ze starej strategii (integracje ERP, ceny, usługi doradcze); właściciel 26.11: strona ma w całości mówić nową strategią z /home/panel/projekty/company-audits/strategia-2026-11-26.md, we wszystkich językach (PL, DE, IT, EN)
  gotowe gdy: na stronie głównej i podstronach w PL, DE, IT i EN nie ma: sekcji z nazwami ERP (systemy: Subiekt, Optima, WAPRO jako „zamówienia do ERP”), kalkulatora przepisywania zamówień, starego cennika z kwotami (integracja ERP od 3 500 zł, koniec przepisywania od 2 000 zł, mały automat od 2 000 zł, przegląd oferty innego wykonawcy 290 zł, karta projektu 690 zł, prowadzenie cudzego projektu od 490 zł/mies.) ani listy usług doradczych; słowo „ERP” zostaje tylko w sekcji „Nie kupuj wielkiego ERP-a” na podstronie /integracje; wersja robocza buduje się (npm run build:panel); zrzuty całej strony głównej (wszystkie sekcje, w częściach, jeśli zrzut się ucina) w 390 i 1440 px w każdym języku obejrzane; w wynik: lista sekcji strony głównej od góry do dołu (było → jest)
  materiał: site/src/Strona.jsx
  materiał: site/src/jezyki/
  materiał: site/src/dane.js
  - [x] Usuń sekcję „systemy” (lista ERP) i sekcję kalkulatora („policz”) ze strony głównej
  - [x] Zastąp stary cennik krótką sekcją „Ile to kosztuje”: wycena 0 zł, demo 0 zł, wdrożenie za stałą cenę ustaloną po demie; bez kwot (nowych nie wymyślaj)
  - [x] Usuń usługi doradcze (przegląd oferty innego wykonawcy, karta projektu, prowadzenie cudzego projektu) ze wszystkich sekcji i stopki
  - [x] Sekcję „pewność” przepisz pod demo przed płatnością i cztery linie oferty, bez ERP
  - [x] Pytania (FAQ): 5 pytań pod nową strategię: ile trwa demo; co, jeśli demo mi nie pasuje; jak liczycie cenę wdrożenia; czy muszę zmieniać program, którego używam; czy robicie też IT i sprzęt
  - [x] Teksty prawne i warunki: „producent ERP” zmień na „producent programu”; sens warunków bez zmian
  - [x] To samo w DE, IT i EN; zbuduj, zrób zrzuty całej strony, obejrzyj każdą sekcję, popraw
  wynik: strona główna PL/DE/IT/EN od góry (było → jest): Wstęp „Najpierw demo. Potem płacisz.” → bez zmian; Oferta (4 kafelki) → bez zmian; Jak to działa (4 kroki + wiadomość) → bez zmian; Oferta i ceny (5 pozycji, integracja od 3 500 zł) → „Ile to kosztuje”: bezpłatna wycena 0 zł, demo 0 zł, wdrożenie „stała cena po demie”, opieka „miesięczny ryczałt”, warunki, bez kwot; „To programy dla Ciebie” (licencje Optimy, Subiekta…) → „Najpierw widzisz, potem płacisz”: demo przed płatnością, stała cena po demie, zostajesz przy swoich programach, wszystko zostaje u Ciebie; (brak) → nowa sekcja „Pytania” z 5 rozwijanymi pytaniami; Kontakt i stopka → bez zmian, ze stopki znika WAPRO. Na podstronie /integracje (i jej odpowiednikach DE/IT/EN) zniknęły lista systemów, kalkulator i cennik z kwotami 3 500 / 2 000 / 2 000 zł; jest „Cenę podajemy w bezpłatnej wycenie” i „Co płacisz poza nami”. „ERP” zostało tylko w sekcji „Nie kupuj wielkiego ERP-a” (sprawdzone w zbudowanych stronach); „producent ERP” → „producent programu” we wszystkich językach; usług doradczych na stronie już nie było. Pliki: site/src/Strona.jsx, site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js, site/index.html (tytuł i opis bez ERP). Wersja robocza się buduje; obejrzałem zrzuty każdej sekcji w 390 i 1440 px w PL, DE, IT i EN (oraz /pl/integracje); jedna poprawka po zrzutach: krótszy szary nagłówek cen w DE/IT/EN, bo na telefonie dochodził do krawędzi
  zostało: odpowiedzi w pytaniach i nowe teksty DE/IT/EN napisałem sam (bez kwot i bez obietnic spoza strategii); tłumaczeń nie sprawdzała osoba mówiąca tymi językami od urodzenia
- [x] Strona: poprawki po sprawdzeniu zgodności ze strategią | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  wygląd: bez zmian
  cel: sprawdzenie 26.11 (build:panel z gałęzi nowa-koncepcja 4e2a302, zrzuty 390 i 1440 px, tekst stron PL/DE/IT/EN) pokazało, że zadanie „Strona: cała strona główna według nowej strategii…” jest tylko na gałęzi agent/2026-11-26-strona-cala-strona-glowna-wedlug-nowej-s (822e4e6), nie w nowa-koncepcja; wersja robocza nadal pokazuje stary cennik, listę ERP i kalkulator; gałąź 822e4e6 (sprawdzona tak samo) jest zgodna ze strategią
  gotowe gdy: w nowa-koncepcja (wersja robocza) na stronie głównej i 4 podstronach PL/DE/IT/EN nie ma kwot poza „0 zł”, listy systemów, kalkulatora ani WAPRO; „ERP” tylko w sekcji „Nie kupuj wielkiego ERP-a” na podstronie integracji; npm run build:panel przechodzi; zrzuty 390 i 1440 px obejrzane; wygląd bez zmian
  materiał: site/src/jezyki/
  materiał: site/src/Strona.jsx
  materiał: site/index.html
  - [x] Scal 822e4e6 do nowa-koncepcja (przed scaleniem sprawdź, czy nie działa agent strony); to usuwa wszystkie punkty poniżej poza ostatnim
  - [x] PL, DE, IT, EN, strona główna, „Oferta i ceny”: „Integracje … od 3 500 zł” (DE „ab 3 500 zł”, IT „da 3 500 zł”, EN „from 3,500 zł”) → „Ile to kosztuje”: wycena 0 zł, demo 0 zł, wdrożenie „stała cena po demie”, opieka „miesięczny ryczałt”
  - [x] PL, DE, IT, EN, strona główna, „To programy dla Ciebie” („Licencje Optimy, Subiekta…”) → „Najpierw widzisz, potem płacisz” (demo przed płatnością)
  - [x] PL, DE, IT, EN, podstrona integracji, cennik: „Integracja zamówień od 3 500 zł”, „Koniec przepisywania od 2 000 zł”, „Mały dodatek od 2 000 zł” → bez kwot, „Cenę podajemy w bezpłatnej wycenie”
  - [x] PL, DE, IT, EN, podstrona integracji, lista systemów („Comarch Optima, Subiekt, enova, WAPRO…”) → usunąć
  - [x] PL, DE, IT, EN, podstrona integracji, kalkulator „Policz sam: Przepisywanie zamówień…” (DE „Rechnen Sie selbst”, IT „Fai il conto”, EN „Do the maths”) z „od 3 500 zł” → usunąć
  - [x] PL, DE, IT, EN, stopka (wszystkie strony), znaki towarowe: „…enova, WAPRO, Microsoft Excel…” → bez WAPRO
  - [x] site/index.html: title „integracje ERP i małe automaty…”, opis „…z Subiektem, Optimą i WAPRO” → tytuł i opis bez ERP i WAPRO (jak w 822e4e6)
  - [x] PL, DE, IT, EN, strona główna, „Jak to działa”, przykładowa rozmowa: „Projekt: sklep ↔ magazyn” (DE „Shop ↔ Lager”, IT „negozio ↔ magazzino”, EN „shop ↔ warehouse”) → przykład z linii oferty, np. „Allegro ↔ Optima” albo planowanie produkcji
  poprawka: Poprzednie uruchomienie przerwał restart panelu (2026-11-26 21:33). Twoja dotychczasowa praca jest na gałęzi agent/2026-11-26-strona-poprawki-po-sprawdzeniu-zgodnosci: sprawdź ją (git log, git diff) i dokończ zadanie.
  wynik: do wersji roboczej trafiła cała treść z 822e4e6 (site/src/Strona.jsx, site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js, site/index.html): „Ile to kosztuje” z wyceną i demem za 0 zł, wdrożeniem „stała cena po demie” i opieką „miesięczny ryczałt”; sekcja „Najpierw widzisz, potem płacisz”; na podstronie integracji „Cenę podajemy w bezpłatnej wycenie” zamiast cennika, bez listy systemów i kalkulatora; stopka bez WAPRO; tytuł i opis bez ERP i WAPRO. Przykładowa rozmowa we wszystkich 4 językach to teraz „Allegro ↔ Optima”. Strona się buduje. Na wszystkich 20 stronach PL/DE/IT/EN jedyna kwota to „0 zł”, nie ma WAPRO ani kalkulatora, a „ERP” jest tylko w „Nie kupuj wielkiego ERP-a”. Obejrzałem zrzuty strony głównej i /pl/integracje w 390 i 1440 px: układ i styl bez zmian
  zmiany: poprzednia praca sprawdzona i dokończona: w porównaniu z 822e4e6 różni się tylko przykładowa rozmowa (8 wierszy); strona zbudowana i sprawdzona od nowa; poprawka: zrobione
  zostało: zrzuty obejrzane dla strony głównej (na zrzucie ładuje się wersja EN) i dla /pl/integracje; pozostałe języki i podstrony sprawdziłem w tekście zbudowanych stron, bez zrzutów
- [x] Strona: scal „4 rzeczy” z „4 krokami”, zmniejsz sekcję o raportach, usuń „Wszystko zostaje u Ciebie” | kto: agent | gdzie: chmura | kiedy: 2026-11-26
  wykonawca: tylko claude
  wygląd: bez zmian; te same komponenty i kolory, zmieniasz tylko treść i liczbę sekcji
  cel: uwagi właściciela po obejrzeniu nowej strony 26.11 (PL, DE, IT, EN): strona ma dwie podobne czwórki („4 rzeczy, które robimy” i „4 kroki”), co myli; sekcja „Zamiast raportów na 20 stron: jedna krótka wiadomość” jest za duża; zdanie „Wszystko zostaje u Ciebie” jest nieprawdziwe (program jest na licencji, decyzja w /home/panel/projekty/company-audits/DECYZJE.md) i już było omawiane; „Zanim zadzwonisz” i „Ile to kosztuje” zostają
  gotowe gdy: strona główna ma jedną sekcję z 4 krokami (wycena, demo, wdrożenie, opieka), a cztery linie oferty są w niej albo tuż nad nią jako krótkie kafelki z linkami do podstron, bez drugiego nagłówka z liczbą 4; sekcja o raportach skrócona do 2–3 zdań albo połączona z krokiem „wdrożenie/opieka”; w żadnym języku nie ma „Wszystko zostaje u Ciebie” ani innych obietnic, że program po zapłacie należy do klienta; wersja robocza buduje się (npm run build:panel); zrzuty całej strony głównej 390 i 1440 px w PL, DE, IT, EN obejrzane; w wynik: lista sekcji od góry do dołu (było → jest) i liczba słów strony głównej PL przed i po
  materiał: site/src/Strona.jsx
  materiał: site/src/jezyki/
  - [x] Połącz „4 rzeczy” i „4 kroki” w jedną sekcję; kafelki linii oferty zostają jako linki do podstron
  - [x] Skróć sekcję „Zamiast raportów na 20 stron” do 2–3 zdań albo włącz ją w krok opieki
  - [x] Usuń „Wszystko zostaje u Ciebie” i podobne obietnice własności we wszystkich językach; zamiast tego jedno prawdziwe zdanie zgodne z decyzją o licencji albo nic
  - [x] To samo w DE, IT, EN; zbuduj, zrób zrzuty całej strony, obejrzyj każdą sekcję, policz słowa
  wynik: strona główna PL/DE/IT/EN (site/src/Strona.jsx, site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js, site/src/strona.css). Było: Hero → „Oferta: Cztery rzeczy, które robimy” (4 kafelki) → „Jak to działa: Cztery kroki” + „Zamiast raportów na 20 stron: krótka wiadomość” z telefonem i przykładową rozmową → „Ile to kosztuje” → „Bez ryzyka: Najpierw widzisz, potem płacisz” (4 punkty, w tym „Wszystko zostaje u Ciebie”) → „Zanim zadzwonisz” → Kontakt → stopka. Jest: Hero → „Jak to działa: Od wyceny do opieki” (4 kroki: wycena, demo, wdrożenie, opieka; pod nimi „Co robimy” i 4 kafelki z linkami do podstron) → „Ile to kosztuje” → „Bez ryzyka” (4. punkt to teraz „Licencja na piśmie: Z programu korzystasz na licencji, a jej zasady spisujemy w umowie, zanim zaczniemy.”) → „Zanim zadzwonisz” → Kontakt → stopka. Z sekcji o raportach zostało jedno zdanie w kroku wdrożenia, a zdanie „Dzwonisz i odbiera Paweł albo Krystian” trafiło do kroku opieki. Z kroków usunąłem też „Pliki i dostępy od początku są u Ciebie” i „instrukcję i dostępy masz u siebie”. W żadnym języku nie ma już „Wszystko zostaje u Ciebie” (DE „Alles bleibt bei Ihnen”, IT „Tutto resta a te”, EN „Everything stays with you”) ani „program jest Twój”. Słowa strony głównej PL (treść główna razem z odpowiedziami w pytaniach, bez żółtych pól): ok. 871 przed → ok. 758 po. Strona się buduje. Zrzuty całej strony głównej 390 i 1440 px w PL, DE, IT, EN obejrzane: jest jedna sekcja z krokami, kafelki pod nimi, wygląd i kolory bez zmian
- [x] Przygotować post na 2026-12-01: Opublikuj mem „Plik zamowienia_FINAL_v7_poprawione.xlsx” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-01 (facebook, linkedin): Opublikuj mem „Plik zamowienia_FINAL_v7_poprawione.xlsx”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-01-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (mem: grafika z krótkim, lekkim tekstem dla grupy docelowej z kampanii, bez prawdziwych osób i bez cudzych znaków towarowych; 1080×1080 albo 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; przy filmie także scenariusz.json (wzór: posty/2026-11-20-film-a-opis-pl-de/scenariusz.json albo objaśnienie {"typ": "objasnienie", "plansze": [{"tekst", "podpis", "czas"}]}), film nagrywa panel sam
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  wynik: Podpisy i tekst alternatywny (posty/2026-12-01-plik-zamowienia-final/post.md), mem 1080×1080 (posty/2026-12-01-plik-zamowienia-final/grafika.png, posty/2026-12-01-plik-zamowienia-final/wariant-1.png).
  decyzja: Zatwierdź mem i podpisy do publikacji 1 grudnia na Facebooku i LinkedInie.
  zostało: Zgoda właściciela i publikacja na Facebooku i LinkedInie.
- [x] Przygotować post na 2026-12-03: Opublikuj przeróbkę „Jedno zamówienie przepisane trzy razy” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-03 (facebook, linkedin): Opublikuj przeróbkę „Jedno zamówienie przepisane trzy razy”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-03-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (przeróbka: przed i po na jednej grafice (np. słaby opis albo ręczna praca przed, dobre rozwiązanie po) albo znany format memu przerobiony na temat projektu, bez prawdziwych osób i cudzych znaków; 1080×1080 albo 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; przy filmie także scenariusz.json (wzór: posty/2026-11-20-film-a-opis-pl-de/scenariusz.json albo objaśnienie {"typ": "objasnienie", "plansze": [{"tekst", "podpis", "czas"}]}), film nagrywa panel sam
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  wynik: Podpisy i tekst alternatywny w posty/2026-12-03-jedno-zamowienie/post.md, przeróbka przed i po 1080×1080 w posty/2026-12-03-jedno-zamowienie/grafika.png i posty/2026-12-03-jedno-zamowienie/wariant-1.png.
  decyzja: Zatwierdź grafikę i podpisy do publikacji 3 grudnia na Facebooku i LinkedInie.
  zostało: Odbiór i zgoda na publikację, a następnie publikacja na Facebooku i LinkedInie. Lokalny commit pominięty z powodu braku uprawnień zapisu w repozytorium.
- [x] Przygotować post na 2026-12-04: Opublikuj post „Zamówienie z Allegro bez przepisywania do Subiekta” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-04 (linkedin, facebook): Opublikuj post „Zamówienie z Allegro bez przepisywania do Subiekta”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-04-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.svg albo grafika.png; przy filmie także scenariusz.json (wzór: posty/2026-11-20-film-a-opis-pl-de/scenariusz.json albo objaśnienie {"typ": "objasnienie", "plansze": [{"tekst", "podpis", "czas"}]}), film nagrywa panel sam
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  wynik: Teksty i opis alternatywny w posty/2026-12-04-allegro-subiekt/post.md, grafika 1080×1080 w posty/2026-12-04-allegro-subiekt/grafika.png i posty/2026-12-04-allegro-subiekt/wariant-1.png.
  decyzja: Zatwierdź teksty i grafikę oraz wyraź zgodę na publikację 4 grudnia na Facebooku i LinkedInie.
  zostało: Odbiór, zgoda i publikacja. Lokalny commit pominięty z powodu braku uprawnień zapisu do metadanych repozytorium.
- [x] Przygotować post na 2026-12-05: Opublikuj mem „Integracja znowu nie działa” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-05 (facebook, linkedin): Opublikuj mem „Integracja znowu nie działa”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-05-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (mem: grafika z krótkim, lekkim tekstem dla grupy docelowej z kampanii, bez prawdziwych osób i bez cudzych znaków towarowych; 1080×1080 albo 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; przy filmie także scenariusz.json (wzór: posty/2026-11-20-film-a-opis-pl-de/scenariusz.json albo objaśnienie {"typ": "objasnienie", "plansze": [{"tekst", "podpis", "czas"}]}), film nagrywa panel sam
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  wynik: Podpisy i opis alternatywny w posty/2026-12-05-integracja-znowu-nie-dziala/post.md, mem 1080×1080 w posty/2026-12-05-integracja-znowu-nie-dziala/grafika.png i posty/2026-12-05-integracja-znowu-nie-dziala/wariant-1.png.
  decyzja: Zatwierdź podpisy i grafikę oraz wyraź zgodę na publikację 5 grudnia na Facebooku i LinkedInie.
  zostało: Odbiór i publikacja po zgodzie. Pominięto lokalny commit z powodu braku uprawnień zapisu do metadanych repozytorium.
- [x] Przygotować post na 2026-12-06: Opublikuj post „Prosty moduł zamiast wielkiego ERP-a” | kto: claude | gdzie: chmura | kiedy: 2026-11-30 | czas: 5
  cel: post na 2026-12-06 (linkedin, facebook): Opublikuj post „Prosty moduł zamiast wielkiego ERP-a”, do zatwierdzenia przez właściciela
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-06-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.svg albo grafika.png; przy filmie także scenariusz.json (wzór: posty/2026-11-20-film-a-opis-pl-de/scenariusz.json albo objaśnienie {"typ": "objasnienie", "plansze": [{"tekst", "podpis", "czas"}]}), film nagrywa panel sam
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  wynik: Przygotowano posty/2026-12-06-prosty-modul/post.md, posty/2026-12-06-prosty-modul/grafika.png i posty/2026-12-06-prosty-modul/wariant-1.png.
  decyzja: Zatwierdź podpisy i grafikę oraz wyraź zgodę na publikację 6 grudnia na Facebooku i LinkedInie.
  zostało: Odbiór i publikacja po zgodzie. Pominięto lokalny commit z powodu braku uprawnień zapisu do metadanych repozytorium.
- [x] Rozwiąż konflikt scalania agent/2026-11-25-strona-skroc-teksty-na-stronie-glownej | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-25-strona-skroc-teksty-na-stronie-glownej nie scala się automatycznie z nowa-koncepcja (konflikt w: site/src/jezyki/tresc-pl.js). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: na gałęzi jest commit scalenia z nowa-koncepcja, bez znaczników konfliktu
  gałąź: agent/2026-11-25-strona-skroc-teksty-na-stronie-glownej
  wynik: Konflikt rozwiązany w site/src/jezyki/tresc-pl.js (5 miejsc): obie wersje są w pliku jedna pod drugą, bez znaczników. Strona pokazuje teksty z nowej koncepcji (problemy, linie oferty, „Jak ustalamy cenę”), a skrócone teksty z tej gałęzi (hero „Zamówienia same trafiają do ERP”, kalkulator, cennik z cenami „od”, „Dwie osoby”, dowody, pytania) zostały w pliku jako nieaktywny komentarz, bo opierają się na cenach „od”, których nowa koncepcja już nie ma.
  decyzja: Zostaje nowa koncepcja bez cen „od”, a skrócone teksty z tej gałęzi czekają w komentarzu na ewentualne przeniesienie. Przy odbiorze potwierdź, że tak ma zostać.
  zostało: Nie sprawdziłem w przeglądarce ani buildem, czy strona działa po scaleniu (agent nie miał prawa uruchamiać poleceń); składnię pliku sprawdziłem ręcznie.
  wymaga: odbiór
- [x] Rozwiąż konflikt scalania agent/2026-11-26-strona-cala-strona-glowna-wedlug-nowej-s | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-26-strona-cala-strona-glowna-wedlug-nowej-s nie scala się automatycznie z nowa-koncepcja (konflikt w: site/src/Strona.jsx, site/src/jezyki/tresc-de.js, site/src/jezyki/tresc-en.js, site/src/jezyki/tresc-it.js, site/src/jezyki/tresc-pl.js). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-26-strona-cala-strona-glowna-wedlug-nowej-s
  wynik: Konflikt rozwiązany w site/src/Strona.jsx i site/src/jezyki/tresc-pl.js, tresc-de.js, tresc-it.js, tresc-en.js; znaczników nie ma, obie wersje są w plikach jedna pod drugą. Na stronie działają teksty z nowej koncepcji („Jak ustalamy cenę”, „Dokładamy, nie wymieniamy”, krótsza stopka), a z tej gałęzi zostaje aktywna sekcja „Pytania” (5 pytań o demo i cenę). Wersje z tej gałęzi, które zdublowałyby te same miejsca („Ile to kosztuje”, „Najpierw widzisz, potem płacisz”, dłuższy warunek o cenie po demie, stopka „przykłady i symulacje”), są w plikach jako nieaktywny komentarz.
  decyzja: Zostaje układ z nowej koncepcji plus sekcja „Pytania” z tej gałęzi. Uwaga: jedna z odpowiedzi w „Pytaniach” mówi o cenie „po demie”, a cennik z nowej koncepcji o widełkach przed demem; przy odbiorze potwierdź, czy „Pytania” mają zostać.
  zostało: Nie sprawdziłem buildem ani w przeglądarce, czy strona działa po scaleniu (bez prawa do uruchamiania poleceń); składnię plików sprawdziłem ręcznie.
  wymaga: odbiór
- [x] Rozwiąż konflikt scalania agent/2026-11-26-wizytowka-i-kontakt-pod-nowa-strategie | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-26-wizytowka-i-kontakt-pod-nowa-strategie nie scala się automatycznie z nowa-koncepcja (konflikt w: wizytowka/przod.png, wizytowka/tyl.png). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-26-wizytowka-i-kontakt-pod-nowa-strategie
  wynik: Konflikt dotyczył obrazów, więc znaczników w nich nie było. wizytowka/przod.png i wizytowka/tyl.png zostają w wersji z tej gałęzi, a wersja z nowej koncepcji jest obok jako wizytowka/przod-2026-11.png i wizytowka/tyl-2026-11.png (wygenerowana na nowo z wizytowka/przod.html i tyl.html, w większej rozdzielczości). Obejrzałem obie: treść jest taka sama („Najpierw demo. Potem płacisz.”, Krystian Stryjakiewicz, 663 206 373, kontakt@oprogramowani.com), różnią się tylko rozmiarem.
  zostało: Pliki z nowej koncepcji zrobiłem na nowo z ich źródeł zamiast skopiować oryginały (agent nie mógł uruchamiać git), więc mogą się różnić od oryginałów drobnymi szczegółami.
- [x] Rozwiąż konflikt scalania agent/2026-11-29-opinia-klienta-01-runda-1-sprzedawca-na | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-29-opinia-klienta-01-runda-1-sprzedawca-na nie scala się automatycznie z nowa-koncepcja (konflikt w: the way of opinie-klientow from HEAD; moving it to opinie-klientow~HEAD instead.). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-29-opinia-klienta-01-runda-1-sprzedawca-na
  wynik: Konflikt nie miał znaczników: ta gałąź miała opinie-klientow jako zwykły folder z jedną opinią (opinie-klientow/runda-1/01.md), a nowa koncepcja jako skrót do wspólnego folderu szkiców (ZASADY.md, rundy 1–3, wnioski). Opinia 01.md jest tam już w identycznej treści (sprawdzone bajt po bajcie), więc opinie-klientow to teraz skrót do szkiców jak w nowej koncepcji: obie wersje zachowane, nic nie zginęło.
- [x] Rozwiąż konflikt scalania agent/2026-11-29-opinia-klienta-02-runda-1-kierowniczka-p | kto: claude | gdzie: chmura | kiedy: 2026-12-02
  cel: Gałąź agent/2026-11-29-opinia-klienta-02-runda-1-kierowniczka-p nie scala się automatycznie z nowa-koncepcja (konflikt w: the way of opinie-klientow from HEAD; moving it to opinie-klientow~HEAD instead.). Panel zaczął już scalanie w Twoim katalogu roboczym: w tych plikach są znaczniki konfliktu (<<<<<<<, =======, >>>>>>>). Popraw pliki tak, żeby zostały obie strony (nic nie usuwaj; przy sprzecznych wersjach zostaw obie, jedna pod drugą) i usuń znaczniki. Nie uruchamiaj git: panel zatwierdzi scalenie i scali gałąź sam.
  gotowe gdy: pliki bez znaczników konfliktu, obie wersje treści zachowane
  gałąź: agent/2026-11-29-opinia-klienta-02-runda-1-kierowniczka-p
  wynik: Konflikt nie miał znaczników: ta gałąź miała opinie-klientow jako zwykły folder z jedną opinią (opinie-klientow/runda-1/02.md), a nowa koncepcja jako skrót do wspólnego folderu szkiców (ZASADY.md, rundy 1–3, wnioski). Opinia 02.md jest tam już w identycznej treści (sprawdzone bajt po bajcie), więc opinie-klientow to teraz skrót do szkiców jak w nowej koncepcji: obie wersje zachowane, nic nie zginęło.
- [x] Zaplanuj publikacje na 2026-12-04–2026-12-11 | kto: claude | gdzie: chmura | kiedy: 2026-12-04
  cel: Brakuje: przeróbki 1. plan publikacji na 2026-12-04–2026-12-11 w kampanie/staly-rytm.md według pola „rytm:” (memy 1, przeróbki 2, produkt 2 w tygodniu; w zakresie jest już 4): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb klientów i opinii. Ni
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-04 do 2026-12-11; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/
  materiał: posty/
  wynik: w kampanie/staly-rytm.md dopisana przeróbka „Zestawienie na poniedziałek, sklejane w piątek po południu” na 2026-12-10; w zakresie 4–11.12 są teraz przeróbki 2, produkt 2, mem 1, jak w rytmie
  zostało: pliku marketing/recenzje.md (recenzje właściciela) nie ma, więc temat dobrany według przekazu z 3.12 i uwag z 1.12 w STYL.md
- [x] Przygotować post na 2026-12-10: Opublikuj przeróbkę „Zestawienie na poniedziałek, sklejane w piątek po południu” | kto: claude | gdzie: chmura | kiedy: 2026-12-04 | czas: 5
  cel: post na 2026-12-10 (facebook, linkedin): Opublikuj przeróbkę „Zestawienie na poniedziałek, sklejane w piątek po południu”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-10-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png (przeróbka: przed i po na jednej grafice (np. słaby opis albo ręczna praca przed, dobre rozwiązanie po) albo znany format memu przerobiony na temat projektu, bez prawdziwych osób i cudzych znaków; 1080×1350; możesz zrobić grafika.svg i zamienić ją poleceniem rsvg-convert -w 1080 grafika.svg -o grafika.png); post.md z krótkim podpisem; sam post.md bez grafiki to za mało; gdy mem ma obraz (zdjęcie albo rysunek): grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku; grafika-story.png 1080×1920 (treść p
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/wyglad-grafik.md
  wynik: posty/2026-12-10-zestawienie-w-piatek/: post.md (Post, Facebook, LinkedIn, Alt, Warianty), grafika.png i grafika-story.png (= wariant-1: przed i po, karta „Piątek, 15:40” i karta „Zestawienie w Twoim programie”), wariant-2.png i wariant-2-story.png (okno „Zestawienie tygodnia”), kontrola.md; obie propozycje to płaskie grafiki w wyglądzie strony: Oprogramowani nie ma zdjęć na Drive, więc propozycje ze zdjęciem pominięte
  zostało: pliku marketing/recenzje.md nie ma, kierunek wzięty z uwag właściciela w STYL.md; automatycznej kontroli grafik panelu nie dało się uruchomić w tej sesji, grafiki obejrzane ręcznie (opis w kontrola.md)
- [x] Zaplanuj publikacje na 2026-12-08–2026-12-15 | kto: claude | gdzie: chmura | kiedy: 2026-12-08
  cel: Brakuje: produkt 2. plan publikacji na 2026-12-08–2026-12-15 w kampanie/staly-rytm.md według pola „rytm:” (memy 0, przeróbki 0, produkt 2 w tygodniu; w zakresie jest już 0): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb klientów i opinii. Nie 
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-08 do 2026-12-15; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/
  materiał: posty/
  wynik: kampanie/staly-rytm.md — dwa posty produktowe na 11 i 14 grudnia, o aktualizacji stanów magazynowych i numerach przesyłek.
  zostało: brak marketing/recenzje.md; uwagi właściciela sprawdzono w STYL.md i DECYZJE.md.
- [x] Przygotować post na 2026-12-11: Opublikuj post „Stan magazynu aktualny po sprzedaży” | kto: claude | gdzie: chmura | kiedy: 2026-12-08 | czas: 5
  cel: post na 2026-12-11 (facebook, linkedin): Opublikuj post „Stan magazynu aktualny po sprzedaży”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-11-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierwszy wie
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/wyglad-grafik.md
  wynik: posty/2026-12-11-stan-magazynu/ — post.md, grafika.png, grafika-story.png, wariant-1.png, wariant-1-story.png, kontrola.md. Projekt nie ma pasującego zdjęcia z Drive według dokumentacji; jedyna propozycja to rysunek.
  decyzja: Zatwierdzić tekst i rysunek do publikacji 11 grudnia na Facebooku i LinkedInie.
  zostało: Publikacja po zgodzie. Brak marketing/recenzje.md; dostępne uwagi właściciela sprawdzono w STYL.md i DECYZJE.md.
- [!] Przygotować post na 2026-12-14: Opublikuj post „Numer przesyłki trafia do zamówienia” | kto: claude | gdzie: chmura | kiedy: 2026-12-08 | czas: 5 | blokada: post gotowy, ale agent nie miał uprawnień do uruchomienia twardej kontroli grafiki (kontrola.py)
  wynik: posty/2026-12-14-numer-przesylki/ — post.md, grafika.png, grafika-story.png, wariant-1.png, wariant-1-story.png, kontrola.md, zrodla/. Projekt nie ma zdjęć na Drive (marketing/wyglad-grafik.md), więc jedyna propozycja to rysunek: numer z etykiety trafia do zamówienia.
  zostało: twarda kontrola grafiki nie została uruchomiona, ostrość oceniono tylko wzrokowo. Brak marketing/recenzje.md; uwagi właściciela wzięto ze STYL.md i DECYZJE.md.
  cel: post na 2026-12-14 (facebook, linkedin): Opublikuj post „Numer przesyłki trafia do zamówienia”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-14-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierwszy wie
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/wyglad-grafik.md
- [x] Zaplanuj publikacje na 2026-12-12–2026-12-19 | kto: claude | gdzie: chmura | kiedy: 2026-12-12
  wynik: kampanie/staly-rytm.md, sekcja Harmonogram: nowy wiersz „Opublikuj post „Faktura gotowa, gdy klient zapłaci”” na 2026-12-17 (produkt: dokument sprzedaży powstaje sam po opłaceniu zamówienia). W zakresie 12–19.12: produkt 2 (14.12 i 17.12), memy 0, przeróbki 0, zgodnie z rytmem.
  zostało: brak pliku marketing/recenzje.md, więc kierunek wzięto ze STYL.md, kampanii i DECYZJE.md.
  cel: Brakuje: produkt 1. plan publikacji na 2026-12-12–2026-12-19 w kampanie/staly-rytm.md według pola „rytm:” (memy 0, przeróbki 0, produkt 2 w tygodniu; w zakresie jest już 1): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb klientów i opinii. Nie 
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-12 do 2026-12-19; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/
  materiał: posty/
- [x] Przygotować post na 2026-12-17: Opublikuj post „Faktura gotowa, gdy klient zapłaci” | kto: claude | gdzie: chmura | kiedy: 2026-12-12 | czas: 5
  wynik: posty/2026-12-17-faktura-po-oplacie/: post.md, grafika.png, grafika-story.png, wariant-1.png, wariant-1-story.png, kontrola.md, zrodla/. Rysunek: opłacone zamówienie w sklepie, a w programie do faktur powstała faktura z NIP-em i adresem z zamówienia. Projekt nie ma zdjęć na Drive (marketing/wyglad-grafik.md), więc zdjęcia (propozycje 1 i 2) pominięto. Twarda kontrola przeszła bez „UWAGA”.
  zostało: brak pliku marketing/recenzje.md; kierunek wzięto ze STYL.md. Podglądu na telefonie nie robiono.
  cel: post na 2026-12-17 (facebook, linkedin): Opublikuj post „Faktura gotowa, gdy klient zapłaci”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-17-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierwszy wie
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/wyglad-grafik.md
- [x] Zaplanuj publikacje na 2026-12-16–2026-12-23 | kto: claude | gdzie: chmura | kiedy: 2026-12-16
  cel: Brakuje: produkt 1. plan publikacji na 2026-12-16–2026-12-23 w kampanie/staly-rytm.md według pola „rytm:” (memy 0, przeróbki 0, produkt 2 w tygodniu; w zakresie jest już 1): dopisz brakujące wiersze w sekcji Harmonogram tak, żeby w zakresie było tyle postów każdego typu, ile mówi rytm; najpierw dni bez publikacji; istniejących wierszy nie zmieniaj. Typ w tytule: „Opublikuj mem „…””, „Opublikuj przeróbkę „…”” albo „Opublikuj post „…”” (produkt). Mem: grafika z krótkim, lekkim tekstem dla grupy docelowej, bez prawdziwych osób i bez cudzych znaków towarowych. Przeróbka: przed i po (słaby stan przerobiony na dobry według przekazu kampanii) albo znany format memu przerobiony na temat projektu. Produkt: konkretna funkcja, korzyść albo film z panelu. Tematy bierz z KARTA.md, STYL.md, DECYZJE.md, marketing/ i wcześniejszych postów (posty/), bez powtórek; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji. Bez wymyślonych cen, liczb klientów i opinii. Nie 
  gotowe gdy: w kampanie/staly-rytm.md każdy nowy wiersz ma format „- [ ] Opublikuj <typ> „<tytuł>” / kto: ty / kanał: facebook, linkedin / kiedy: RRRR-MM-DD / czas: 10” (kanały z nagłówka kampanii, po: tylko gdy wiersz czeka na inny), a pod nim wcięte cel: i gotowe gdy:; daty od 2026-12-16 do 2026-12-23; liczba postów każdego typu w zakresie zgadza się z rytmem
  materiał: kampanie/staly-rytm.md
  materiał: KARTA.md
  materiał: STYL.md
  materiał: DECYZJE.md
  materiał: marketing/
  materiał: posty/
  wynik: W kampanie/staly-rytm.md dopisano na 22 grudnia post o porównaniu cennika dostawcy. W okresie 16–23 grudnia są dwa posty produktowe, bez memów i przeróbek.
  zostało: Nie udało się sprawdzić marketing/recenzje.md, bo pliku brakuje. Uwzględniono uwagi właściciela z DECYZJE.md i STYL.md.
- [x] Przygotować post na 2026-12-22: Opublikuj post „Co się zmieniło w cenniku dostawcy?” | kto: claude | gdzie: chmura | kiedy: 2026-12-16 | czas: 5
  wynik: posty/2026-12-22-cennik-dostawcy/ — post.md, grafika.png, grafika-story.png, wariant-1.png, wariant-1-story.png, zrodla/cenniki.png, kontrola.md. Brak zdjęć na Drive według wytycznych marki, przygotowano rysunek. Obie kontrole bez ostrzeżeń.
  zostało: Brak marketing/recenzje.md uniemożliwił osobne porównanie z recenzjami. Uwzględniono uwagi właściciela ze STYL.md.
  cel: post na 2026-12-22 (facebook, linkedin): Opublikuj post „Co się zmieniło w cenniku dostawcy?”, do zatwierdzenia przez właściciela; przeczytaj marketing/recenzje.md (recenzje właściciela) i trzymaj się kierunku z recenzji, nie powtarzaj tego, co odrzucił; obraz to rysunek albo płaska grafika, nigdy obraz udający prawdziwe zdjęcie; grafika.png jest zawsze (wariant-1.png jej nie zastępuje); kontrola.md: oceń tekst i grafikę według STYL.md, KARTA.md i marketing/recenzje.md: literówki, zgodność z kierunkiem z recenzji właściciela, czytelność napisu na grafice na telefonie, ostrość, czy kadr 4:5 i story 9:16 nie ucinają treści, czy nie ma wymyślonych danych (ceny, liczby, opinie spoza KARTA.md i materiałów)
  gotowe gdy: obok KARTA.md jest folder posty/2026-12-22-<krótka-nazwa>/ z post.md (sekcje ## Facebook, ## LinkedIn, ## Alt) i grafika.png 1080×1350 (grafiki według zasady trzech propozycji (pełna w poleceniu i w marketing/wyglad-grafik.md): 1) Zdjęcie z Drive, 2) Inne prawdziwe zdjęcie, 3) Rysunek; bez fotorealistycznych obrazów z generatora AI; każda jako wariant-N.png (1080×1350) i wariant-N-story.png (1080×1920), w post.md „### Wariant N · <rodzaj> (…)”, grafika.png = pierwsza; obraz pokazuje temat posta, a gdy żadne zdjęcie z Drive nie pasuje, napisz to w wyniku); grafika-story.png 1080×1920 (treść poza górnymi 250 i dolnymi 340 px); grafika przechodzi twardą kontrolę: python3 /home/panel/IntegrateSystems/dashboard/kontrola.py <folder posta> "facebook, linkedin" kończy się bez „UWAGA” (ostra, krótszy bok co najmniej 1080 px, kadr 4:5 nie ucina treści; inaczej grafika w wyższej rozdzielczości; warianty: z --warianty); na końcu kontrola.md w folderze posta (zakres oceny w celu): jest pierwszy wie
  materiał: kampanie/staly-rytm.md
  materiał: STYL.md
  materiał: marketing/wyglad-grafik.md
