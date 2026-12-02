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
- założono: 2026-11-22

Strona marki Oprogramowani (oprogramowani.com). Nowa wersja według koncepcji w poc-apple-ux; podgląd i uwagi w zakładce Strona. Część projektu Oprogramowani (company-audits).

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
