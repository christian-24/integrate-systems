# Strona WWW

- część projektu: company-audits
- faza: budowa
- klient: tak
- próg: pełna
- priorytet: 2
- stan: aktywny
- maszyna: chmura
- strona: site
- strona build: npm ci && npm run build:panel
- repozytorium: serwer `~/projekty/oprogramowani-onepager` (GitHub, gałąź nowa-koncepcja)
- github: christian-24/oprogramowani-onepager
- github gałąź: nowa-koncepcja
- założono: 2026-11-22

Strona marki Oprogramowani (oprogramowani.com). Nowa wersja według koncepcji w poc-apple-ux; podgląd i uwagi w zakładce Strona. Część projektu Oprogramowani (company-audits).

## Cel
Strona oprogramowani.com zamienia odwiedziny w zgłoszenia na bezpłatną wycenę albo rozmowę: pokazuje małej firmie, że
dopiszemy moduł albo połączenie do programów, które już ma (Subiekt, Optima, Allegro, BaseLinker, Excel), zamiast wstawiać
nowy system. Odbiorcy: małe firmy handlowe i produkcyjno-handlowe, od kilku do 50 osób (strategia-oprogramowani.md,
STYL.md).

## Zakres
- Nowa wersja strony na gałęzi `nowa-koncepcja` w czterech językach (pl, de, it, en), z adresami `/pl/`, `/de/`, `/it/`,
  `/en/` i językiem wybieranym z ustawień przeglądarki.
- Okno zgłoszenia (prośba o wycenę albo termin rozmowy) i mikroserwis `mailhook`, który wysyła zgłoszenie mailem.
- Dane firmy, cennik z widełkami, warunki współpracy, regulamin i polityka prywatności z odpowiedzi właściciela
  (`site/src/dane.js`).
- Przekaz według strategii z 26.11 i hasła „Ulepsz system pod siebie.” (DECYZJE.md, 2026-12-03); zdania strony do zmiany
  w strona-przekaz-2026-12-03.md.
- Podgląd w panelu (`npm run build:panel`), opinie klientów i audyty strony przed publikacją.
- Wdrożenie na serwer Hetzner wspólny z Opisarnią (README.md, docs/URUCHOMIENIE.md), po zgodzie właściciela.
- Posty marki w kampanii „Stały rytm” (kampanie/staly-rytm.md, STYL.md, posty/).

## Poza zakresem
- Wymyślone dane firmy, opinie, klienci i liczby; puste pole w `dane.js` zostaje puste do odpowiedzi właściciela.
- Na stronie bez oferty ogólnego CRM-u, stron, sklepów i aplikacji mobilnych (strategia-2026-11-26.md w projekcie głównym).
- Przełącznik języków na stronie (właściciel go nie chce, zadanie z 25.11).
- Tagi reklamowe i analityka bez identyfikatorów od właściciela.
- Wdrażanie zmian w repozytorium Opisarnia (Caddy, CSP na produkcji): to repozytorium ich nie wdraża, zmianę przygotowuje się
  w `Caddyfile.oprogramowani.snippet`.
- Rezerwacje w kalendarzu Apple i powiadomienia ntfy, dopóki właściciel nie zdecyduje (koncepcja-rezerwacje-kalendarz.md).

## Definicja ukończenia
- Produkcyjne `npm run build` przechodzi, a na zrzutach 390 i 1440 px w wymaganych polach nie ma `[UZUPEŁNIJ]`.
- Strona sprawdzona pięcioma audytami (klient, krytyczny klient, prawnik, projektant interfejsu, specjalista od konwersji),
  z poprawkami.
- Właściciel zamknął punkt kontrolny 2 zgodą na publikację.
- Nowa wersja działa na oprogramowani.com po HTTPS, a zgłoszenie wysłane z formularza dochodzi mailem na oba adresy
  odbiorców (test z README.md, sekcja 6).
- Terminu ukończenia nie ustalono (etapy w ZADANIA.md nie mają terminu).

## Zasady pracy agentów
- Poziom swobody: 2 (agent pracuje sam, pyta przed operacjami ryzykownymi).
- Wymagają zgody właściciela: wdrożenie, publikacja, wysyłka wiadomości, migracja danych, `git push --force`, usuwanie danych, wydatki.
- Stan pracy agent zapisuje w ZADANIA.md, decyzje w DECYZJE.md.
- Kod, komentarze, identyfikatory i dokumentacja po polsku; istniejących polskich identyfikatorów nie tłumaczymy (CLAUDE.md).
- Tekst interfejsu dopisujemy we wszystkich czterech językach (`tresc-<język>.js`, `wspolne-<język>.js`) z identyczną strukturą.
- Danych firmy nie zgadujemy: są tylko w `site/src/dane.js` i pochodzą z odpowiedzi właściciela.
- Pole `dzien` wysyłane do `/api/kontakt` jest zawsze po polsku; zmiana kształtu formularza wymaga zmiany `contact.sh`
  i odwrotnie.
- W `contact.sh` logujemy tylko na stderr i zachowujemy czyszczenie pól (`sanituj`) dla każdego nowego pola.
- Nowy zewnętrzny zasób (skrypt, obraz, analityka, API) wymaga zmiany CSP w `Caddyfile.oprogramowani.snippet`.
- `.env` i `lokalny-test/.env.local-test` nie trafiają do gita; ich wartości nie wypisujemy.
- Zmiany sprawdzamy na stosie `lokalny-test`; wersję roboczą budujemy poleceniem z karty i oglądamy zrzuty 390 i 1440 px.
- Posty przygotowujemy według STYL.md.

## Pytania do właściciela

1. Ile kosztuje opieka po wdrożeniu w miesięcznym ryczałcie (zł na miesiąc)? Strona ma na to miejsce w kroku „Opieka, gdy chcesz” i w cenniku; dziś zamiast kwoty jest „cena w wycenie”.
   termin: 2026-12-03
   opcja: podaję jedną kwotę „od … zł / mies.”
   opcja: na razie bez kwoty, „cena w wycenie”
   propozycja: na razie bez kwoty, „cena w wycenie”
   Odpowiedź: na razie bez kwoty, „cena w wycenie”
1. Jak długo przechowujecie dane z formularza i rozmów, które nie skończyły się umową? Polityka prywatności musi to podawać (RODO); bez tego strona nie wyjdzie na produkcję.
   termin: 2026-12-05
   opcja: 12 miesięcy od ostatniego kontaktu, logi serwera 30 dni, kopie zapasowe 30 dni
   opcja: 24 miesiące od ostatniego kontaktu, logi serwera 30 dni, kopie zapasowe 30 dni
   propozycja: 12 miesięcy od ostatniego kontaktu, logi serwera 30 dni, kopie zapasowe 30 dni
   Odpowiedź: 12 miesięcy od ostatniego kontaktu, logi serwera 30 dni, kopie zapasowe 30 dni
1. Jakie warunki obsługi ma podawać strona? Bez nich nie wyjdzie na produkcję, a dziś przy cenniku widać żółte [UZUPEŁNIJ]: termin płatności faktury, czas reakcji na awarię, godziny pracy, godziny telefonu i zasada bezpłatnej rozmowy.
   termin: 2026-12-05
   opcja: faktura 14 dni, reakcja na awarię w 1 dzień roboczy, prace pon–pt 8:00–16:00, telefon pon–pt 9:00–17:00, jedna bezpłatna rozmowa na firmę
   opcja: faktura 7 dni, reakcja na awarię w 2 dni robocze, prace pon–pt 9:00–17:00, telefon pon–pt 9:00–17:00, jedna bezpłatna rozmowa na firmę
   propozycja: faktura 14 dni, reakcja na awarię w 1 dzień roboczy, prace pon–pt 8:00–16:00, telefon pon–pt 9:00–17:00, jedna bezpłatna rozmowa na firmę
   Odpowiedź: faktura 14 dni, reakcja na awarię w 1 dzień roboczy, prace pon–pt 8:00–16:00, telefon pon–pt 9:00–17:00, jedna bezpłatna rozmowa na firmę
