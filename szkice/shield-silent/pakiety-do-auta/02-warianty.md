# Osiem wariantów wydania auta · krok 02

Najlepszy punkt wyjścia dla studia to **V3**. Klient widzi, które strefy zostały wygłuszone, a w schowku zostają wyłącznie miękkie rzeczy i karta. Dla podstawowego detailingu lepiej pasuje V1, dla droższych zabezpieczeń V4. To alternatywy, nie zestawy do sumowania.

|Wariant|Usługa|Zł za wydanie 50 / 200|Wydatek na serię 50 / 200|W tym start zł|U / S / B|Wstępny werdykt|
|---|---|---:|---:|---:|---|---|
|V1 Pod ręką|01|28,00 / 11,73|1400,00 / 2345,00|0|9 / 8 / 8|POLECANY|
|V2 Pierwsze mycie|02|105,00 / 97,00|5250,00 / 19400,00|0|9 / 8 / 9|WARUNKOWO|
|V3 Cisza w kabinie|03 / 04 / 05|37,00 / 17,13|1850,00 / 3425,00|0|9 / 9 / 9|POLECANY|
|V4 Historia ochrony|07 / 08|89,00 / 77,00|4450,00 / 15400,00|0|9 / 9 / 10|POLECANY|
|V5 Po odbiorze|Sell Ready|18,50 / 7,13|925,00 / 1425,00|0|6 / 7 / 8|WARUNKOWO|
|V6 Poranek bez szronu|01 / 03|52,00 / 37,00|2600,00 / 7400,00|0|8 / 7 / 6|WARUNKOWO|
|V7 Po myciu|Mycie / Kompleksowe|10,20 / 4,23|510,00 / 845,00|0|6 / 6 / 4|NIE POLECANY|
|V8 Czarne pudełko|08|89,00 / 73,75|4450,00 / 14750,00|250|7 / 10 / 6|WARUNKOWO|

## Jak czytać koszty

Wszystkie kwoty w zł brutto. **zrodlo_ceny = szacunek** dla produktów, opakowań, druku i matryc według [researchu](01-research.md) i własnych założeń dla małych nakładów. Numery w tabelach odsyłają do produktów z kroku 01. Dostawcy i adresy w JSON to kandydaci do wyceny. Dostępność, minima, rozmiary i ceny nie zostały potwierdzone. Nie składano zamówień.

- Każda seria zaczyna od pustego magazynu. H oznacza hurt z minimalnym nakładem, D detal, D50 krótki druk 50 sztuk. Dla druków na zamówienie detal nie występuje (null w JSON). W V7 bilet i miniinstrukcja to uproszczone wersje nr 38 i 34. Stawka obejmuje papier i toner.
- Dla każdej pozycji wybieram niższy wydatek na całą partię. Kupuję po jednej sztuce na auto lub pełne minimum hurtowe, jeśli jest tańsze. Przy 50 autach 100 mikrofibr nr 10 zostawia 50 na stanie. Przy 200 autach 250 ściereczek nr 15 zostawia 50. Nadwyżka obciąża pierwszą serię w całości. Minima traktuję jako progi, bez wielokrotności kartonów.
- Koszt wydania = (zakupy + liczba aut × opakowanie + matryca) / liczba aut. Zaokrąglenie do grosza. Bez robocizny, dostaw i projektu graficznego. Procenty liczę od kosztu wydania dla 50 / 200 i cen regularnych z [briefu](BRIEF.md). Promocje 01 i 02 ze Strategii zysku zwiększą udział kosztu.
- U / S / B to użyteczność, styl i wartość biznesowa w skali 1–10. Wyżej oceniam częste użycie, spójność z wnętrzem auta i szansę powrotu przy niskim koszcie. Na opakowaniu małe białe logo na czerni, jeden czerwony akcent. Bez zapachów i haftów na powierzchniach roboczych.

## V1. Pod ręką

**Dwie powierzchnie, dwie ściereczki.** Przy odbiorze pokaż różnicę między tkaninami. Kartę wsuń pod opaskę, całość do schowka.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|34. Instrukcja A6 · Pierwsza pielęgnacja i termin kontroli|n/d / 2,00 od 200|Saxoprint · Logo w druku|50 × 6,00 D50|200 × 2,00 H|
|10. Mikrofibra bez obszycia 40 × 40 · Kurz na plastikach wnętrza|14 / 6,00 od 100|ADBL przez dystrybutora · Bez znakowania produktu|100 × 6,00 H|200 × 6,00 H|
|15. Ściereczka 15 × 18 · Osobna do ekranu|9 / 2,50 od 250|Asgard przez agencję · Mały znak w rogu tylko w hurcie, detal bez nadruku|50 × 9,00 D|250 × 2,50 H|

**Opakowanie** · Czarna papierowa opaska z logo. Saxoprint, 1,00 / 0,60 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · 01 (1990 zł) 1,41% / 0,59%.

**Ryzyka** · Brudna tkanina rysuje ekran. Nie używać do suchego lakieru.

**POLECANY** · Mały zestaw do codziennego użytku bez płynów.

## V2. Pierwsze mycie

**Od szamponu po osuszanie.** Dla osób myjących ręcznie. Wpisz datę pierwszego mycia według instrukcji powłoki. Wydaj do domu.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|34. Instrukcja A6 · Pierwsza pielęgnacja i termin kontroli|n/d / 2,00 od 200|Saxoprint · Logo w druku|50 × 6,00 D50|200 × 2,00 H|
|1. Szampon neutralny bez wosku 500 ml · Mycie ręczne po dopuszczeniu przez wykonawcę|55 / 34,00 od 12|ADBL przez dystrybutora · Bez znakowania produktu|50 × 34,00 H|200 × 34,00 H|
|14. Rękawica z mikrofibry · Mycie nadwozia po spłukaniu brudu|35 / 14,00 od 50|ADBL przez dystrybutora · Bez znakowania produktu|50 × 14,00 H|200 × 14,00 H|
|13. Ręcznik twisted loop 50 × 60 · Osuszanie umytego nadwozia|75 / 35,00 od 50|ADBL przez dystrybutora · Bez znakowania produktu|50 × 35,00 H|200 × 35,00 H|

**Opakowanie** · Duży czarny karton z uchwytem i osobną przegrodą na butelkę. Packhelp (packhelp.pl), 16,00 / 12,00 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · 02 (2990 zł) 3,51% / 3,24%.

**Ryzyka** · Sprawdzić zgodność konkretnego szamponu z systemem. Bez automatycznego użycia na macie i PPF. Ryzyko wycieku i mrozu.

**WARUNKOWO** · Pełny zestaw ma sens tylko przy własnym myciu.

## V3. Cisza w kabinie

**Wiesz, które miejsca wygłuszyliśmy.** Zaznacz wykonane strefy i omów je przy aucie. Wsuń kartę między złożone tkaniny do zamkniętego schowka.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|34. Karta stref wygłuszenia A6 · Zakres prac i kontakt w razie stuków|n/d / 2,00 od 200|Saxoprint · Logo w druku|50 × 6,00 D50|200 × 2,00 H|
|12. Wafel 40 × 60 · Wewnętrzna strona szyb|20 / 8,00 od 100|ADBL przez dystrybutora · Bez znakowania produktu|100 × 8,00 H|200 × 8,00 H|
|15. Ściereczka 15 × 18 · Osobna do ekranu|9 / 2,50 od 250|Asgard przez agencję · Mały znak w rogu tylko w hurcie, detal bez nadruku|50 × 9,00 D|250 × 2,50 H|

**Opakowanie** · Miękka czarna koperta tekstylna bez zamka. Asgard przez agencję, 6,00 / 4,00 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · 03 (2990 zł) 1,24% / 0,57%, 04 (3990 zł) 0,93% / 0,43%, 05 (4490 zł) 0,82% / 0,38%.

**Ryzyka** · Sprawdzić zapach materiału i dopasowanie koperty. Nie zostawiać luzem na fotelu.

**POLECANY** · Dokumentuje niewidoczną pracę bez twardych dodatków.

## V4. Historia ochrony

**Dokumenty i pielęgnacja w jednym miejscu.** Wpisz identyfikator zabezpieczenia i termin przeglądu. Dokumenty włóż do etui, ręcznik wydaj do domu.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|40. Czarne etui A6 · Przechowywanie historii prac|60 / 22,00 od 50|Asgard przez agencję · Bez znakowania produktu|50 × 22,00 H|200 × 22,00 H|
|35. Certyfikat A6 · Produkt, data i warunki przeglądów|n/d / 8,00 od 100|Saxoprint · Logo w druku|50 × 12,00 D50|200 × 8,00 H|
|34. Instrukcja A6 · Pierwsza pielęgnacja i termin kontroli|n/d / 2,00 od 200|Saxoprint · Logo w druku|50 × 6,00 D50|200 × 2,00 H|
|13. Ręcznik twisted loop 50 × 60 · Osuszanie umytego nadwozia|75 / 35,00 od 50|ADBL przez dystrybutora · Bez znakowania produktu|50 × 35,00 H|200 × 35,00 H|

**Opakowanie** · Czarny karton z białym logo, etui na ręczniku. Packhelp (packhelp.pl), 14,00 / 10,00 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · 07 (6990 zł) 1,27% / 1,10%, 08 (12490 zł) 0,71% / 0,62%.

**Ryzyka** · Tylko dla udokumentowanej ochrony. Nie rozszerzać gwarancji. Sprawdzić światło kieszeni A6 i rozmiar kartonu.

**POLECANY** · Łączy historię auta z konkretnym terminem powrotu.

## V5. Po odbiorze

**Jak oceniasz naszą pracę?** Na wierzchu podpis wykonawcy, wewnątrz ściereczka i osobny QR. Wręcz każdemu niezależnie od opinii.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|38. Podziękowanie z podpisem · Model auta i podpis wykonawcy|n/d / 1,50 od 200|Saxoprint · Logo w druku|50 × 4,00 D50|200 × 1,50 H|
|36. Karta QR Google · Bezpośrednie przejście do formularza opinii|n/d / 1,50 od 200|Saxoprint · Logo w druku|50 × 4,00 D50|200 × 1,50 H|
|15. Ściereczka 15 × 18 · Osobna do ekranu|9 / 2,50 od 250|Asgard przez agencję · Mały znak w rogu tylko w hurcie, detal bez nadruku|50 × 9,00 D|250 × 2,50 H|

**Opakowanie** · Czarna koperta z papierowym języczkiem. Saxoprint, 1,50 / 1,00 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · Sell Ready (490 zł) 3,78% / 1,46%.

**Ryzyka** · Sprawdzić skan na wydruku. Bez nagrody i sugestii liczby gwiazdek. Dwie kartki mogą trafić do kosza.

**WARUNKOWO** · Łatwo poprosić o opinię, lecz papier dominuje nad użytecznością.

## V6. Poranek bez szronu

**Osłoń szybę na noc.** Dla parkujących na zewnątrz. Na karcie opisz zakładanie i suszenie. Worek umieść w zabezpieczonej wnęce bagażnika.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|33. Składana osłona szyby · Ograniczenie szronu na postoju|50 / 21,00 od 50|Asgard przez agencję · Bez znakowania produktu|50 × 21,00 H|200 × 21,00 H|
|12. Wafel 40 × 60 · Wewnętrzna strona szyb|20 / 8,00 od 100|ADBL przez dystrybutora · Bez znakowania produktu|100 × 8,00 H|200 × 8,00 H|
|34. Instrukcja A6 · Pierwsza pielęgnacja i termin kontroli|n/d / 2,00 od 200|Saxoprint · Logo w druku|50 × 6,00 D50|200 × 2,00 H|

**Opakowanie** · Czarny worek na złożoną osłonę z oddzielną kieszenią. Asgard przez agencję, 9,00 / 6,00 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · 01 (1990 zł) 2,61% / 1,86%, 03 (2990 zł) 1,74% / 1,24%.

**Ryzyka** · Sprawdzić rozmiar szyby i mocowanie. Mokrej maty nie składać z czystym waflem. Zapasy poza sezonem.

**WARUNKOWO** · Przy garażowaniu osłona będzie zbędna.

## V7. Po myciu

**Czysty ekran między wizytami.** Wydaj do ręki razem z kluczykami. Bilet trafia do dokumentów, instrukcja zostaje ze ściereczką.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|15. Ściereczka 15 × 18 · Osobna do ekranu|9 / 2,50 od 250|Asgard przez agencję · Mały znak w rogu tylko w hurcie, detal bez nadruku|50 × 9,00 D|250 × 2,50 H|
|38. Bilet z datą mycia · Przypomnienie o ostatniej wizycie|n/d / 0,30 od 1|Druk własny studia · Logo w druku|50 × 0,30 H|200 × 0,30 H|
|34. Miniinstrukcja do schowka · Jak prać ściereczkę|n/d / 0,40 od 1|Druk własny studia · Logo w druku|50 × 0,40 H|200 × 0,40 H|

**Opakowanie** · Papierowa kieszonka z nadrukiem studia. Saxoprint, 0,50 / 0,40 zł za komplet z oznaczeniem. Bez matrycy.

**Udział w cenie zlecenia** · Mycie (150 zł) 6,80% / 2,82%, Kompleksowe (250 zł) 4,08% / 1,69%.

**Ryzyka** · Dwa druki przy jednej tkaninie. Nawet przy 200 sztukach brak progu hurtowego na ściereczkę.

**NIE POLECANY** · Zbyt duży udział w cenie pojedynczego mycia.

## V8. Czarne pudełko

**Na trasę i do garażu.** Po otwarciu widoczny podpis. Pod nim kubek i pędzelek rozdzielone tkaniną. Wręcz do ręki poza autem.

|Produkt z researchu i zastosowanie|Detal / hurt od szt.|Dostawca i znakowanie|Zakup dla 50|Zakup dla 200|
|---|---:|---|---:|---:|
|38. Podziękowanie z podpisem · Model auta i podpis wykonawcy|n/d / 1,50 od 200|Saxoprint · Logo w druku|50 × 4,00 D50|200 × 1,50 H|
|43. Czarny kubek termiczny · Napój w trasie|85 / 38,00 od 50|Asgard przez agencję · Bez znakowania produktu|50 × 38,00 H|200 × 38,00 H|
|19. Miękki pędzelek bez metalu · Kurz w kratkach nawiewu|30 / 12,00 od 50|ADBL przez dystrybutora · Bez znakowania produktu|50 × 12,00 H|200 × 12,00 H|
|10. Mikrofibra bez obszycia 40 × 40 · Kurz na plastikach wnętrza|14 / 6,00 od 100|ADBL przez dystrybutora · Bez znakowania produktu|100 × 6,00 H|200 × 6,00 H|

**Opakowanie** · Gotowe sztywne czarne pudełko na magnes z białym tłoczeniem i papierowym wypełnieniem. Lokalna introligatornia we Wrocławiu, gotowe pudełko i tłoczenie, 18,00 / 15,00 zł za komplet z oznaczeniem. Matryca do tłoczenia na wieku 250 zł.

**Udział w cenie zlecenia** · 08 (12490 zł) 0,71% / 0,59%.

**Ryzyka** · Sprawdzić szczelność kubka, wysokość wieka i stabilność zawartości. Twarde elementy mogą stukać.

**WARUNKOWO** · Mocny efekt przy odbiorze, słabszy związek z usługą.
