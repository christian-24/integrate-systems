# Pakiet do auta: co jest gdzie

Stan: 17.12.2026.

## Do zakupu

- [koszyk.md](koszyk.md): lista zakupów po sklepach z linkami, ilościami i sumami. Na górze Start (10 aut), pod spodem Premium.
- [koszyk.html](koszyk.html): ta sama lista na telefon, z przełącznikiem Start i Premium, polami ilości i sumami liczonymi na bieżąco. Działa bez internetu.
- [koszyk.json](koszyk.json): te same dane w formacie dla panelu (sklepy, pozycje, ilości, ceny, linki, uwagi).
- [koszyk-zrodlo/koszyk.py](koszyk-zrodlo/koszyk.py): skrypt, który z `koszyk.json` robi `koszyk.md` i `koszyk.html`.
- [ceny-sprawdzone.md](ceny-sprawdzone.md): ceny sprawdzone w sieci 16.12, wersja Start i Premium.

## Karta A6 (czarny karton, biały toner)

- [karta-A6-white.pdf](karta-A6-white.pdf): karta do druku w Versoprincie, wybrany wariant B (przód i tył, spad 3 mm, wszystko w krzywych).
- [karta-wariant-A.pdf](karta-wariant-A.pdf): wariant A, najskromniejszy: małe auto na przodzie, cztery strefy na tyle.
- [karta-wariant-B.pdf](karta-wariant-B.pdf): wariant B, duży rysunek auta na przodzie i sześć stref na tyle.
- [karta-podglad-A-przod.png](karta-podglad-A-przod.png), [karta-podglad-A-tyl.png](karta-podglad-A-tyl.png): podgląd wariantu A.
- [karta-podglad-B-przod.png](karta-podglad-B-przod.png), [karta-podglad-B-tyl.png](karta-podglad-B-tyl.png): podgląd wariantu B.
- [karta-A6-white-v1.pdf](karta-A6-white-v1.pdf), [karta-v1-podglad-przod.png](karta-v1-podglad-przod.png), [karta-v1-podglad-tyl.png](karta-v1-podglad-tyl.png): poprzednia, gęstsza wersja karty z 16.12.
- [karta-zrodlo/karta.py](karta-zrodlo/karta.py): skrypt karty z wariantami A i B.
- [karta-zrodlo/rysunek.py](karta-zrodlo/rysunek.py): zamienia rysunek techniczny auta z marketingu na cienką kreskę, [karta-zrodlo/rysunek-auto-z-boku.png](karta-zrodlo/rysunek-auto-z-boku.png) to oryginał, [karta-zrodlo/rysunek-auto-szkielet.png](karta-zrodlo/rysunek-auto-szkielet.png) wynik.
- [karta-zrodlo/sprawdz.py](karta-zrodlo/sprawdz.py): kontrola PDF (kolor White, brak fontów i obrazów, wymiary) i odczyt QR, wynik w [karta-zrodlo/kontrola.txt](karta-zrodlo/kontrola.txt).
- [logo-biale.png](logo-biale.png): logo białe na przezroczystym tle, do wgrania w Letice przy kopertach. [logo.png](logo.png): logo czarne na jasne tło.

## Wizualizacje

- [wizualizacje/opis.md](wizualizacje/opis.md): opis trzech wizualizacji AI do wewnętrznego porównania (nie do reklam).
- [wizualizacje/combo-03-05.png](wizualizacje/combo-03-05.png): V3 Cisza w kabinie w schowku.
- [wizualizacje/combo-07-08.png](wizualizacje/combo-07-08.png): V4 Historia ochrony na fotelu.
- [wizualizacje/combo-02.png](wizualizacje/combo-02.png): V2 Pierwsze mycie w ręce przy wydaniu.

## Research i iteracje

- [BRIEF.md](BRIEF.md): zlecenie i zasady całej serii (styl, firma, format plików).
- [01-research.md](01-research.md): research produktów, dostawców i konkurencji (46 pozycji, ceny z wiedzy, bez sieci).
- [02-warianty.md](02-warianty.md): osiem wariantów pakietu z kosztami i wstępnym werdyktem.
- [03-iteracja-1.md](03-iteracja-1.md): iteracja 1, co zostaje w aucie po trzech miesiącach.
- [04-iteracja-2.md](04-iteracja-2.md): iteracja 2, chemia bezpieczna dla ceramiki i folii.
- [warianty.json](warianty.json): aktualne warianty w formacie z briefu.
- [oceny.csv](oceny.csv): oceny wariantów z kolejnych kroków.
- [historia/](historia/): kopie `warianty.json` sprzed zmian w kolejnych krokach.
