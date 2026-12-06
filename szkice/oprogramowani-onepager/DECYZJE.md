# Decyzje: Oprogramowani – strona WWW

## 2026-12-06: Marketing: animacje ze scenkami z programów zamiast kart z hasłem

- Kontekst: 3.12 właściciel odrzucił karty z hasłem („nic nie mówią”) i poprosił o animacje oraz własne nagrania (70% bez niego, 30% on). 6.12 obejrzał trzy animacje (platforma → program sprzedaży, cztery arkusze, mail → stary program): „W takie coś powinniśmy pójść. Jest to idealne. Próbować różne rzeczy. I czasami zwykłe posty, zwykłe zdjęcia, czasami sam tekst.”
- Decyzja: główna forma to animacje-scenki z programów, które sprawiają kłopot, 2–3 w tygodniu jako wiersze „Opublikuj film”; rytm zwykłych postów „produkt 2” (tekst, zdjęcie, wyjątkowo mem ≥7/10). Przekaz bez zmian („Ulepsz system pod siebie”). Opis w STYL.md (Formy) i kampanie/staly-rytm.md; wzory w marketing/animacje/.
- Skutki: pierwsze filmy 7.12 (cztery arkusze) i 9.12 (mail → stary program). Już przygotowane karty na 8.12 i 10.12 zostają, dopóki właściciel nie zdecyduje inaczej.
- Kto: agent

## 2026-12-03: Przekaz marketingu „Ulepsz system pod siebie”

- Kontekst: analiza z 3.12 zaleca sprzedawać rozwiązanie konkretnego procesu. Właściciel 3.12: „Zostaw tak, jak jest. Ja będę sam robił moduły, spersonalizowane per osoba. […] spersonalizujemy do Twojego systemu albo ulepszymy Twój system, nie wstawimy nowego.”
- Decyzja: styl, rytm i wygląd grafik bez zmian. Główne hasło „Ulepsz system pod siebie.” (wybór właściciela 3.12), pomocnicze: „Twój Subiekt, tylko mądrzejszy.”, „Moduł pod Ciebie, nie pod średnią rynku.”, „Dopisujemy brakujący kawałek do tego, co już masz.”, „Twoje programy. Nasz moduł. Bez przesiadki.”. Przekaz w kampanie/staly-rytm.md (Przekaz, Grupa docelowa), STYL.md i marketing/wyglad-grafik.md; stopka grafik „Ulepsz system pod siebie”. Posty 3–8.12 poprawione, grafiki wyrenderowane od nowa; poprzednie wersje w posty/<folder>/stare/2026-12-03/ i stare/2026-12-03/.
- Skutki: strona oprogramowani.com i gałąź nowa-koncepcja bez zmian; zdania strony do zmiany później w strona-przekaz-2026-12-03.md.
- Kto: agent

## 2026-12-02: Scalenie „skróć teksty” z nową koncepcją: aktywna nowa koncepcja

- Kontekst: W tresc-pl.js w 5 miejscach były sprzeczne wersje. Skrócone teksty z gałęzi „skróć teksty” używają funkcji cen „od” (OD, widelki, W, DOPLATY, lataOsoby), których po scaleniu nie ma już w pliku. Strona (Strona.jsx) i wersje DE/IT/EN czytają już sekcje z nowej koncepcji (problemy, linie, cennik.wycena/oferta).
- Decyzja: Obie wersje zostają w pliku jedna pod drugą. Aktywna jest nowa koncepcja, a wersja z gałęzi „skróć teksty” jest w komentarzu z dopiskiem „Scalenie 2.12.2026”. Wpisanie jej jako zwykłego kodu wywaliłoby stronę.
- Skutki: Strona wygląda jak w nowej koncepcji. Skrócone teksty można później przenieść z komentarzy do nowych sekcji.
- Kto: agent

## 2026-12-02: Jak odpowiedzi właściciela trafiły do dane.js

- Kontekst: Odpowiedzi z formularza 2.12 nie pasowały wprost do części pól: kara była liczona „za tydzień od etapu”, a właściciel napisał „opóźnienie jedno −10% na cały projekt”; gwarancja była w dniach, a właściciel napisał „gwarancja na dokumencie z określonymi modułami”.
- Decyzja: Kara: jednorazowo −10% ceny całego projektu za opóźnienie z naszej winy; liczba tygodni do odstąpienia jest teraz opcjonalna. Gwarancja: nowe pole gwarancjaDokument = „tak”, strona pisze „gwarancję dajemy na piśmie: dokument wymienia moduły, które obejmuje”; liczba dni jest opcjonalna. Adres zapisany w polskim szyku „Osiedle Nowe 19, 63-620 Laski”. Data regulaminu „1.12.2026” (zapis liczbowy, bo trafia też do DE/IT/EN). Serwer „Hetzner Online GmbH”, bez kraju, bo kraj centrum danych nie jest potwierdzony. „Brevo” nie rozstrzyga, czy dane zostają w EOG, więc to pole jest puste.
- Skutki: Teksty we wszystkich czterech językach (tresc-pl/de/it/en.js). Wersja produkcyjna nadal się nie zbuduje, bo brakuje 12 wymaganych pól.
- Kto: agent

## 2026-12-01: Grafiki w wyglądzie strony, rytm bez wymuszonych memów

- Kontekst: Właściciel 1.12: marketing ma wyglądać jak strona, mem z plikami „zamowienia_FINAL_v7_poprawione.xlsx” nie ma sensu, na tydzień brakuje grafik.
- Decyzja: Grafiki postów i story składamy z HTML w kolorach, kroju Inter, kartach, krokach i oknach programu ze strony (marketing/wyglad-grafik.md, marketing/uklad/). Rytm kampanii „Stały rytm”: przeróbki 2, produkt 2, mem 1; mem tylko z oceną drugiego modelu co najmniej 7/10 (STYL.md). Post 1.12 to przeróbka „Integrator: jakieś 3 miesiące”; stary mem w posty/2026-12-01-plik-zamowienia-final/stare/.
- Skutki: Posty 1–6.12 mają nowe grafika.png, grafika-story.png i 2 warianty; stare grafiki w stare/ każdego posta.
- Kto: agent

## 2026-12-01: Jedno zadanie z danymi do strony

- Kontekst: Dane firmy do strony były w dwóch zadaniach z 11 i 15 polami (standard: najwyżej 8 pól), oba po terminie 27.11.
- Decyzja: Pytania połączone w zadanie „Oprogramowani: dane do strony i decyzje” (8 pól, pola opcjonalne pominięte); oba stare zadania anulowane jako zastąpione, „Strona: wpisz dane firmy…” czeka na nowe zadanie.
- Skutki: Pominięte pola opcjonalne (Subiekt GT czy nexo, platformy sklepów, nazwisko i forma Pawła, demo, referencje, ryczałt opieki, dopłaty) zostają puste; strona buduje się bez nich.
- Kto: agent

## 2026-11-30: Tablica zleceń w poście na 6 grudnia

- Kontekst: Post „Prosty moduł zamiast wielkiego ERP-a” ma pokazać jeden program dla małej firmy.
- Decyzja: Pokazujemy tablicę zleceń produkcji z trzema etapami.
- Skutki: Podpisy opisują wspólną kolejkę dla biura i hali, a grafika przedstawia etapy zleceń.
- Kto: agent

Każda decyzja to osobny wpis, najnowsze na górze. Nagłówek wpisu: `## RRRR-MM-DD: krótki tytuł`.

## 2026-11-30: Opinie klientów, runda 3 — skrót do integracji i cennik przed ilustracjami

Kontekst: średnia 4,27/10, 4/15 zapytań, 0/15 deklaracji zlecenia. Opinia 14 wskazuje, że na telefonie trudno szybko trafić na integracje. Opinie 05 i 08 wskazują, że ilustracje utrudniają dotarcie do konkretów.

Decyzja: na pierwszym ekranie PL, DE, IT i EN dodać tekstowy skrót do lokalnej podstrony integracji, skrócić otwarcie „Brzmi znajomo?” i pokazać ilustracje po cenniku oraz warunkach współpracy.

Skutki: klient może od razu przejść do opisu Allegro–Subiekt. Braki wymagające potwierdzenia właściciela pozostają we wnioskach rundy 3. W karcie nadal czeka pytanie o ryczałt.

- Kto: agent

## 2026-11-29: Opinie klientów, runda 2: lista „dla kogo” jako przykłady, karta o Make/Zapier, pasek „Napisz” na telefonie

Kontekst: 15 opinii z rundy 2 (opinie-klientow/wnioski-runda-2.md): średnia 4,0, wycena 4/15, zlecenie 0/15. 9 z 10 głównych zarzutów to dane, które może podać tylko właściciel (czas reakcji na awarię, klienci, zastępstwo, kod, kwoty, adres i umowa, serwer). W KARTA.md czeka pytanie o ryczałt, więc nowego pytania nie wolno dodać. Zamknięta lista branż w hero wprost wykluczała salony i transport (08, 09).
Decyzja: linia „dla kogo” z „np.” (lista to przykłady; nowych branż nie dopisuję, bo tego nie wiemy). Tytuł ilustracji bez kwoty („Program kupiony. Zero logowań.”). W „Dokładamy, nie wymieniamy” trzecia karta „Wystarczy Make albo Zapier?” (powiemy na wycenie, gdy gotowe narzędzie wystarczy; ta sama obietnica szczerości co w pierwszej karcie). Na telefonie pasek na dole: „Napisz” (okno wiadomości) i „Zadzwoń”; w DE/IT/EN bez numeru na pasku, bo z +48 nie mieści się na 390 px. Ilustracje cudzego wdrożenia na telefonie niższe, bez wykresu. To samo w DE, IT, EN. 9 pytań do właściciela zapisane we wnioskach, nie w karcie.
Skutki: gdy właściciel potwierdzi usługi albo transport, dopisać je w hero.dla (tresc-*.js). Karta o Make/Zapier to obietnica rozmowy przy wycenie; jeśli właściciel jej nie chce, wystarczy usunąć jeden wpis w pewnosc.punkty w 4 językach. Pytania z wniosków przenieść do karty po zamknięciu pytania o ryczałt.
- Kto: agent

## 2026-11-29: Opinie klientów, runda 1: „dla kogo” bez zmiany nagłówka, pytania do właściciela tylko we wnioskach

Kontekst: 15 opinii z rundy 1 (opinie-klientow/wnioski-runda-1.md): średnia 3,1, wycena 0/15. 11 klientów nie wie, czy strona jest dla nich („Po co Ci wielki ERP?”), ale ten nagłówek i karty „Brzmi znajomo?” wybrał właściciel (uwagi 27.11). Większość zarzutów to brakujące dane (godziny awarii, czas reakcji, klienci, zastępstwo, kod, adres, ceny). W KARTA.md czeka pytanie o ryczałt, więc nowego pytania nie wolno dodać.
Decyzja: nagłówek bez zmian; nad nim linia „Dla małych firm: sklepów internetowych, hurtowni, zakładów produkcyjnych i biur.” (branże, o których strona już pisze). Pod przyciskiem: co się dzieje po kliknięciu, pełne nazwisko Krystiana (jak w informacji RODO w formularzu) i link „Napisz wiadomość”. Ilustracja cudzego wdrożenia przeniesiona pod „Brzmi znajomo?” i kafelki, z podpisem „Ilustracja: cudze wdrożenie, nie nasz program”. DE i IT: naturalniejsze tytuły kart, DE jednolicie „Sie”. 8 pytań do właściciela (godziny awarii, klienci-referencje, zastępstwo, kod, adres/umowa/NDA/OC, kwoty „od”, serwer i dane, obsługa po DE/IT) zapisane we wnioskach, nie w karcie.
Skutki: linię „dla kogo” zmienia jeden klucz hero.dla w tresc-*.js; gdy właściciel obsługuje też usługi (salony, transport), wystarczy dopisać je tam. Pytania z wniosków trzeba przenieść do karty, gdy obecne pytanie o ryczałt zostanie zamknięte.
- Kto: agent

## 2026-11-27: Poprawki po audycie strony na jednej gałęzi agenta

Kontekst: zadanie „Strona: zacznij od problemu klienta…” skończyło się [x], ale jego gałąź (agent/2026-11-27-strona-zacznij-od-problemu-klienta-kazda) czeka na „Scal” w panelu, a nowe zadania panel zaczyna od nowa-koncepcja. Rundy audytu (audyt-strony-2026-11-27.md) muszą budować na tej pracy.
Decyzja: zadania „Strona: poprawki po audycie, runda N” mają pole `gałąź:` z tą samą gałęzią, więc panel pracuje dalej na niej i poprawki się sumują. Audyt buduje stronę w osobnym klonie (nowa-koncepcja + ta gałąź), a w repozytorium projektu nic nie scala.
Skutki: jedno „Scal” tej gałęzi w panelu wnosi do nowa-koncepcja całą pracę z 27.11 (problem klienta i wszystkie rundy). Jeśli właściciel nie chce którejś rundy, cofa jej commit na gałęzi przed scaleniem.
- Kto: agent

## 2026-11-27: „Brzmi znajomo?” bez widocznego nagłówka nad kafelkami, demo tylko w cenniku

Kontekst: uwagi właściciela 27.11 (strona-uwagi-2026-11-27.md) pozwalały zamienić nagłówek „Co robimy” na „Planowanie, integracje, Excel, IT” albo go usunąć; „demo” najwyżej 2 razy na stronie głównej; pozycje cennika „bez zmian”, ale cena wdrożenia brzmiała „Stała cena po demie”.
Decyzja: nad kafelkami nie ma widocznego nagłówka (kafelki same mówią, co robimy), tekst „Planowanie, integracje, Excel, IT” jest tylko dla czytników ekranu. Menu: „Problemy” (do „Brzmi znajomo?”), „Oferta”, „Ceny”, „Kontakt”. W cenniku zostały te same pozycje i kwoty, zmienione tylko opisy: wdrożenie „Stała cena” (bez „po demie”), opis „Cały spisany zakres. Bez stawki godzinowej.”; pierwszy warunek bez zdania o cenie po demie. Zdanie o płatności za etap (GWAR_ETAP) jest w 4. karcie problemu, więc pod blokiem „Bezpłatna wycena” na stronie głównej już go nie ma (na podstronach zostaje). Niezatwierdzone zmiany z 26.11 (strona-bez-powtorzen-2026-11-26.diff) zastąpione: kroki i pytania usunięte, z diffu przejęte „Dokładamy, nie wymieniamy” i krótszy warunek o zmianach. To samo w DE, IT, EN.
Skutki: słowo „demo” pada na stronie głównej PL raz (nazwa pozycji w cenniku; przedtem 30 razy w HTML). Łatwo przywrócić widoczny nagłówek, jeśli właściciel woli.
- Kto: agent

## 2026-11-27: Kalendarz i ntfy dla rezerwacji: minimum danych, osobny temat ntfy, bez nowego pytania w karcie

Kontekst: koncepcja koncepcja-rezerwacje-kalendarz.md (rezerwacje ze strony do kalendarza Apple i ntfy). W karcie czeka pytanie o ryczałt, więc nowego pytania nie wolno dodać. Przy czytaniu kodu wyszło, że od zmiany „Repairs” (19.08.2026) contact.sh nie zapisuje rezerwacji do rezerwacje.jsonl i nie obsługuje GET /api/terminy.
Decyzja: domyślnie wydarzenie w kalendarzu i powiadomienie ntfy bez danych osobowych gościa (tylko termin, forma, temat, ID rezerwacji; e-mail i telefon zostają w mailu). Osobny, losowy temat ntfy dla strony (nie temat panelu), adres w .env mailhooka. Osobny kalendarz iCloud „Oprogramowani – rozmowy”. Rekomendowany wariant A (CalDAV) + ntfy, poprzedzony przywróceniem zapisu rezerwacji; wybór A albo C i zakres danych właściciel zatwierdza przy odbiorze (wiersz decyzja:).
Skutki: przy minimalnym zakresie polityka prywatności nie wymaga dopisania Apple; wariant pełny (e-mail i telefon w kalendarzu) wymaga dopisania Apple jako odbiorcy w 4 językach. Wdrożenie to osobne zadanie (proponowane w następne:).
- Kto: agent

## 2026-11-26: Jedna sekcja „Jak to działa” z kafelkami oferty, zdanie o licencji zamiast „Wszystko zostaje u Ciebie”

Kontekst: uwagi właściciela po obejrzeniu strony 26.11: dwie czwórki („4 rzeczy” i „4 kroki”) mylą, sekcja „Zamiast raportów na 20 stron” jest za duża, a „Wszystko zostaje u Ciebie” jest nieprawdziwe, bo program jest na licencji (company-audits/DECYZJE.md, 2026-05-25).
Decyzja: na stronie głównej jest jedna sekcja „Jak to działa: Od wyceny do opieki” z czterema krokami. Pod krokami jest mały nagłówek „Co robimy” (bez liczby) i cztery kafelki z linkami do podstron; menu: najpierw „Jak to działa”, potem „Oferta”. Sekcję o raportach razem z przykładową rozmową na telefonie usunąłem. Zostało z niej jedno zdanie w kroku 3, a zdanie „Dzwonisz i odbiera Paweł albo Krystian” jest teraz w kroku 4. Punkt „Wszystko zostaje u Ciebie” zastąpiłem punktem „Licencja na piśmie: Z programu korzystasz na licencji, a jej zasady spisujemy w umowie, zanim zaczniemy.”. Z kroków usunąłem „pliki i dostępy są u Ciebie”. To samo w DE, IT, EN.
Skutki: zakres licencji (np. czy klient może zmienić wykonawcę) trzeba spisać we wzorze umowy; strona nic więcej nie obiecuje.
- Kto: agent

## 2026-11-26: Adresy podstron DE, IT i EN w języku wersji

Kontekst: wersje DE, IT i EN dostały nową strukturę z PL, w tym cztery podstrony linii oferty. Polskie adresy (/en/planowanie-produkcji) byłyby dla obcojęzycznego gościa i wyszukiwarki niezrozumiałe; regulamin i prywatność już mają adresy w języku wersji (/de/agb, /en/terms).
Decyzja: adresy podstron w języku wersji: /de/produktionsplanung, /de/integrationen, /de/excel, /de/it; /it/pianificazione-produzione, /it/integrazioni, /it/excel, /it/informatica; /en/production-planning, /en/integrations, /en/excel, /en/it. Polskie adresy bez zmian. Podstrona z cennikiem integracji, kalkulatorem i listą programów rozpoznawana po polu `ceny` w treści, nie po adresie „integracje”. KSeF w DE/IT/EN objaśniony raz jako polski system e-faktur; kwoty i braki ([UZUPEŁNIJ]) jak w PL.
Skutki: podstrony nie mają jeszcze hreflangów między językami (adresy się różnią); dodanie ich to osobna, mała zmiana w prerenderze. Zmiana adresu = zmiana klucza w podstrony i adres w kafelkach oraz cenniku danego języka.
- Kto: agent

## 2026-11-26: Wizytówka 2026-11: telefon i rola z poprzedniej wizytówki

Kontekst: nowa wizytówka i stopka e-mail pod strategię „Najpierw demo. Potem płacisz.”; telefon i rola pod nazwiskiem mają pochodzić od właściciela, a w karcie jest już otwarte pytanie (ryczałt opieki), więc nowego pytania nie wolno dodać. Poprzednia wizytówka (23.11) leży tylko na swojej gałęzi i ma pliki o tych samych nazwach (przod.png, tyl.png).
Decyzja: telefon 663 206 373 i rola „Procesy i rozmowa z klientem” wzięte z poprzedniej wizytówki, odebranej przez właściciela (telefon jest też w site/src/dane.js); właściciel potwierdza je przy odbiorze (wiersz decyzja:). Bez NIP i bez innych danych. Cztery linie oferty w skrócie jednym wierszem: „Planowanie produkcji · Integracje · Excel · IT i sprzęt”. Na przodzie hasło jak w nagłówku strony (druga część szara) i zdanie „Proste programy i dodatki dla małych firm.”. Poprzednia wizytówka zostaje bez zmian na swojej gałęzi; nowa ma treść w jednym pliku wizytowka/wizytowka-2026-11.js.
Skutki: zmiana roli albo telefonu = jeden wiersz w wizytowka-2026-11.js i w stopka-email.html/.txt, potem render od nowa. Gałęzi starej wizytówki nie scalać bez zmiany nazw jej plików (kolizja przod.png, tyl.png).
- Kto: agent

## 2026-11-26: Strona PL pod strategię „Najpierw demo. Potem płacisz.”

Kontekst: zadanie każe dać podstrony /planowanie-produkcji, /integracje, /excel, /it i usunąć z oferty to, co nie pasuje do czterech linii; adres /it jest już zajęty przez włoską wersję strony, a w cenniku były usługi doradcze (przegląd oferty 290 zł, karta projektu 690 zł, prowadzenie projektu od 490 zł / mies.) i opieka za stawkę godzinową.
Decyzja: podstrony mają adresy pod językiem: /pl/planowanie-produkcji, /pl/integracje, /pl/excel, /pl/it (bez kolizji z /it). Usługi doradcze zniknęły z oferty (nie należą do żadnej z czterech linii); jedyna zostawiona kwota z dawnych to integracja od 3 500 zł, a na /integracje także „koniec przepisywania” i „mały dodatek” od 2 000 zł. Opieka zgodnie ze strategią w miesięcznym ryczałcie (pole DANE.ryczalt, puste = „cena w wycenie”) zamiast stawki godzinowej. Tematy w oknie wyceny: Planowanie produkcji / Integracja lub dodatek / Excel albo IT / Jeszcze nie wiem (zmienione we wszystkich 4 językach, żeby numeracja tematów się zgadzała). Przy IT „demo” to plan na piśmie (sieć, sprzęt, cena) przed zakupami. Kalkulator i lista programów przeszły na /integracje. DE/IT/EN zostają w starym układzie do następnego zadania. E-mail i telefon są w dane.js (DANE.kontakt).
Skutki: powrót usług doradczych = dopisanie pozycji w tresc-pl.js; podstrony w DE/IT/EN wymagają tłumaczenia sekcji „podstrony” w kolejnym zadaniu.
- Kto: agent

## 2026-11-25: Bez banera zgody; regulamin bez zmian treści

Kontekst: uwagi z 25.11 każą dodać baner zgody z Consent Mode v2, jeśli strona ma tagi analityki lub reklam; strona przeszła z „darmowej godziny” na „bezpłatną wycenę”.
Decyzja: strona nie ładuje żadnego tagu Google ani piksela reklamowego (jedyna analityka to opcjonalny Plausible bez cookies, wyłączony, dopóki DANE.analityka jest puste), więc baneru zgody nie dodajemy. Baner z Consent Mode v2 (domyślnie odmowa) dodamy razem z tagiem Google Ads, gdy właściciel poda identyfikator konta. Regulamin i polityka prywatności zostają bez zmian treści (zmieniona tylko nazwa formularza na „Bezpłatna wycena”); zdania o „pierwszej rozmowie” w regulaminie dopasujemy przy zadaniu z danymi prawnymi. Usunięte dane strukturalne FAQPage, bo sekcji pytań już nie ma.
Skutki: dodanie Google Ads = nowy tag + baner + wpis w CSP (Caddyfile.oprogramowani.snippet i kopia w repozytorium Opisarni).
- Kto: agent

## 2026-11-23: Treść i układ wizytówki Krystiana

Kontekst: wizytówka ma mieć wyłącznie napisy z plików strony; trzeba było wybrać zdanie na przód, rolę i tło.
Decyzja: na przodzie pierwsze zdanie z hero.lead („Łączymy Allegro, sklep i BaseLinkera z Twoim programem do faktur i magazynu (ERP): Subiektem, Optimą albo WAPRO.”), bo to pełne zdanie strony, które mówi, co robimy. Rola to „Procesy i rozmowa z klientem” z sekcji „O nas”. Obie strony białe, czerwony tylko w logo, tekst 7 mm od linii cięcia. Telefon i e-mail to ogólne dane firmy ze strony.
Skutki: zmiana zdania albo roli to podmiana jednego wiersza w wizytowka/wizytowka.html; PDF i PNG trzeba potem wyrenderować od nowa.
- Kto: agent
