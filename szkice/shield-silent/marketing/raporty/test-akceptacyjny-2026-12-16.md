# Test akceptacyjny silnika Marketing: Shield & Silent, dane 10-15.12.2026

Stan: 2026-12-16. Silnik dostał tylko dane (kampanie, zmiany z historii Meta, migawki wskaźników, leady bez danych osób, decyzje, treści) i sam doszedł do tych samych wniosków co analiza ręczna z 15.12. Test w kodzie: `dashboard/testy/test_marketing_akceptacja.py`. Pełny raport kontroli: `kontrola-2026-12-15.md`.

| Analiza ręczna (15.12) | Co wskazał silnik | Światło |
|---|---|---|
| Wyłączenie kampanii wiadomości 10.12 21:30 to przyczyna 0 nowych rozmów | 15.12 12:00: „Wiadomości - Cisza wyłączona 10.12 21:30; przerwa 4,6 dnia, 0 nowych kontaktów, a inne kampanie wydawały. To przyczyna braku kontaktów.” Po włączeniu 15.12 16:19: to samo jako przyczyna przerwy, „obserwuj powrót kontaktów” | 🔴, po włączeniu 🟡 |
| Formularz ok. 112 zł za 1 zgłoszenie przy celu 25 zł | „Formularz - Cisza: 112 zł za 1 zgłoszenie, cel 25 zł. Koszt 4,5× celu.” Krok odsyła do decyzji z 15.12 (ocena 21.12) i podaje, kiedy wydatki dojdą do progu oceny | 🔴 |
| Suma budżetów 66 zł dziennie przy limicie ok. 50 zł | „Suma budżetów włączonych kampanii 66 zł dziennie (ok. 1980 zł miesięcznie), limit 50 zł: 32% ponad.” | 🔴 |
| B1: ok. 1/3 kliknięć dochodzi na stronę | „Ruch - bon (B1): do strony doszło 48 ze 157 kliknięć (31%), próg 50%.” Krok: sprawdzić wynik sprzedaży bonów przed końcem 19.12, nie oceniać po kliknięciach | 🟡 |
| 0 z 12 rozmów z terminem | na 9.12: „0 z 12 zapytań z terminem w pierwszej odpowiedzi”; na 15.12: „0 z 13” (od 10.12 doszła 13. rozmowa, też bez terminu) | 🔴 |

Dodatkowo silnik wskazał: 0 nowych kontaktów od 10.12 15:36 przy wydatkach ok. 155 zł (🔴), 11 szkiców czeka na wysłanie i 12 leadów bez kolejnej próby (🔴), 1 z 14 zapytań do oględzin (🔴), koszt klienta przy 0 klientach (🔴), rozproszenie na 3 kampanie kontaktowe i 3 przekazy (🟡), elastomer włączony z budżetem 30 zł bez emisji (🟡), częste zmiany budżetu formularza (🟡), zmiany w reklamach zrobione przez agenta 14.12 (🟡), leady do umówienia przed świętami 24-27.12 (🟡).

Następny krok silnika na 15.12 wieczorem: „Wyślij szkice jutro do 10:00: #4, #7, #6, #5, #2, #9, #10, #11 i 3 inne (wysyła tylko właściciel); potem kolejne próby po 1, 3, 7 i 14 dniach, każda z nową wartością i terminem. #3: kontakt 2.01.” To ta sama kolejność co w rekomendacjach (`NAJNOWSZY.md`, ocena rynku sekcja 8.1): najpierw domknięcie, potem dopływ, potem koszt.

Czego silnik nie ocenia (brak danych): czasu pierwszej odpowiedzi (w rejestrze nie ma godzin odpowiedzi) i sprzedaży bonów.
