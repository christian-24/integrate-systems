# Pakiet do auta po usłudze: brief dla agentów

Zlecenie właściciela (16.12.2026): zaplanować, co wkładamy klientowi do auta po zakończeniu usługi, policzyć koszty i zakupy hurtowe, wskazać, gdzie zamówić, dać 7-8 wariantów, a potem w 6-7 iteracjach sprawdzić, które pakiety naprawdę się przydają i pasują do stylu studia. Na końcu widok do porównania.

Pracę robi seria 10 zadań w etapie „Pakiet do auta po usłudze” w ZADANIA.md. Każde zadanie czyta pliki poprzednich z tego folderu i dopisuje swoje. Ten folder (`/home/panel/IntegrateSystems/szkice/shield-silent/pakiety-do-auta/`) jest wspólny dla wszystkich kroków. Pliki zapisuj tutaj pod ścieżką bezwzględną, nie na gałęzi projektu, bo kolejny krok nie widzi gałęzi poprzedniego.

## Pliki w folderze

| Plik | Kto pisze |
|---|---|
| `BRIEF.md` | ten opis, nie zmieniaj |
| `01-research.md` | krok 01 |
| `02-warianty.md`, `warianty.json` | krok 02 |
| `03-iteracja-1.md` … `09-iteracja-7.md` | kroki 03-09; każdy aktualizuje `warianty.json` i przed zmianą kopiuje go do `historia/warianty-po-kroku-NN.json` (NN = numer poprzedniego kroku) |
| `oceny.csv` | kroki 02-09 dopisują wiersze: `krok,id,nazwa,przydatnosc,styl,wartosc_biznesowa,koszt_50_szt,werdykt` |
| `widok.html`, `widok.pdf`, `widok.png` | krok 10 |

## Firma

Shield & Silent Studio, Piława koło Wrocławia (shieldnsilent.pl). Usługi: detailing (mycie detailingowe, korekta lakieru, wnętrze), powłoki ceramiczne (lakier, szyby, felgi), folie PPF i zmiana koloru, wygłuszanie aut (maty, nadkola, redukcja rezonansów).

Cennik pakietów: 01 Detail 1 990 zł (7-10 h), 02 Detail + Ceramic 2 990 zł (14-18 h), 03 Comfort Detail 2 990 zł (wnętrze premium, wosk, wygłuszenie 2 przednich nadkoli, 11-14 h), 04 Comfort + One Step 3 990 zł, 05 Sound Detail Plus 4 490 zł, 06 Protect & Comfort 5 290 zł, 07 Protect & Sound 6 990 zł, 08 Project Car Pro 12 490 zł. Usługi pojedyncze: mycie wnętrza lub z zewnątrz 150 zł, kompleksowe 250 zł, Sell Ready 490 zł. Typowe zlecenie 2 000-3 500 zł, ok. 7 zleceń tygodniowo (ok. 30 miesięcznie, ok. 350 rocznie). Ceny dokładne sprawdź w KARTA.md i Strategia-zysku.md projektu, jeśli się różnią.

## Zasady

- Pakiet do auta to nie promocja ani gratis w reklamie (właściciel odrzucił gratisy w kampanii). To część wydania auta: efekt „wow” przy odbiorze, pielęgnacja po usłudze, opinia Google (studio ma 0 opinii), polecenie, powrót klienta (odświeżenie powłoki, kolejna usługa). Koszt ma być mały względem zlecenia, liczony jako % ceny pakietu usług, i może być stopniowany według pakietu.
- Styl marki: prawie czarny (#080909), biel (#f6f4ef), czerwony akcent (#ff2638), białe heksagony LED, gruba nowoczesna czcionka bezszeryfowa, minimalizm premium. Odrzucone: drewno, beż, złoto, kursywy szeryfowe, kicz, rzeczy „doklejone” (wielkie kokardy, zawieszki prezentowe), absurdalne gadżety. Liczy się rzecz, której klient naprawdę używa, a nie chowa do szafy. Zobacz STYL.md i marketing/wyglad-grafik.md.
- Auto po wygłuszeniu nie może po wydaniu niczego grzechotać ani pachnieć tanim zapachem. Zimą płyny w aucie zamarzają. Chemia niewłaściwa do ceramiki lub matowej folii PPF szkodzi powłoce.
- Teksty dla klienta bez długich myślników (– —): kropka, przecinek, dwukropek albo zwykły „-”.
- Zadania w panelu nie mają internetu. Ceny i dostawców podawaj z wiedzy, zawsze z polem `zrodlo_ceny`: `szacunek` albo `cennik producenta (z pamięci, do sprawdzenia)`. Niczego nie zmyślaj jako sprawdzonego. Krok 10 zbiera listę cen do sprawdzenia przez właściciela.
- Niczego nie zamawiaj, nie publikuj, nie wysyłaj do klientów.

## Format `warianty.json`

```json
{"warianty": [{
  "id": "V1", "nazwa": "", "haslo": "", "dla_pakietow": "np. 01-02",
  "koncepcja": "",
  "produkty": [{"nazwa": "", "po_co": "", "cena_detal_zl": 0, "cena_hurt_zl": 0, "min_ilosc": 0,
                "dostawca": "", "adres_dostawcy": "", "znakowanie": "", "zrodlo_ceny": "szacunek"}],
  "opakowanie": "", "koszt_szt_przy_50": 0, "koszt_szt_przy_200": 0, "koszt_jednorazowy_zl": 0,
  "proc_zlecenia": "", "przydatnosc": 0, "styl": 0, "wartosc_biznesowa": 0,
  "ryzyka": "", "werdykt": ""
}]}
```

Oceny 1-10. `id` wariantu nie zmienia się między krokami; wariant wymieniony na nowy dostaje kolejne id (V9, V10…).

## Perspektywy iteracji (kroki 03-09)

1. Klient po wygłuszeniu i pakiecie Comfort: trzech realnych klientów (handlowiec w Skodzie Superb, 40 tys. km rocznie; mama w Volvo XC60; fan BMW M po pakiecie Sound). Produkt po produkcie: czy użyją w 3 miesiące, gdzie położą, czy coś grzechocze lub pachnie, co wyląduje w koszu.
2. Klient po detailingu, ceramice i PPF: bezpieczeństwo chemii dla powłok i folii (pH, brak wosków na mat), to, co realnie utrzymuje efekt i warunki gwarancji (instrukcja mycia, harmonogram, szampon, quick detailer lub top coat, ręcznik), sensowne pojemności.
3. Właściciel: koszt jako % zlecenia, minuty kompletowania jednego pakietu, magazyn, termin ważności chemii, rytm zamówień przy 30 autach miesięcznie; wartość: opinie Google, polecenia, powrót, sprzedaż uzupełnień. Który wariant do którego pakietu usług.
4. Spójność liczb i dostawców: przeliczyć każdy koszt od nowa, sprawdzić min. ilości i realność cen hurtowych względem detalicznych, ujednolicić dostawców (najlepiej 3-5 firm na całość), oznaczyć ceny najbardziej niepewne.
5. Marka i styl: jeden system wizualny dla wszystkich wariantów (pudełko, kolor, materiał, znakowanie: tłoczenie, biały nadruk, srebrny lub biały hot-stamping, wypukły lakier UV; karta z QR do opinii; jak to leży w aucie). Odrzucić elementy niezgodne ze stylem.
6. Ryzyka: zima (co zostawić w aucie, co w pudełku do domu), grzechotanie po wygłuszeniu, zapachy i alergie, etykiety CLP przy chemii pod własną marką, żywność (termin, temperatura), luźne przedmioty w kabinie przy hamowaniu.
7. Werdykt: 7-8 dopracowanych wariantów, przy każdym POLECANY, WARUNKOWO albo NIE POLECANY z powodem; rekomendacja: które 2-3 wdrożyć najpierw, do których pakietów, jakie pierwsze zamówienie (ilości, kwota) i u kogo.

## Combo, grawer i realny wygląd (prośba właściciela 16.12.2026 wieczorem)

Właściciel obejrzał stan po kroku 03 i chce do końcowego widoku trzy rzeczy.

**1. Combo dla każdego pakietu usług.** Dla mycia (150-250 zł), Sell Ready, 01 i 02, 03-05, 06, 07 i 08 jeden gotowy zestaw z produktów z końcowych wariantów. Dla każdego zestawu: co wchodzi, co dokładamy przy dodatkach do usługi (np. ceramika felg, powłoka na szyby, PPF reflektorów), co zostaje w aucie, a co klient zabiera do domu, i czego nie łączymy (np. chemii z papierem w jednej kieszeni). Tabela: pakiet usług, combo, koszt przy 50 i 200 szt., % ceny pakietu. Combo mogą się powtarzać między pakietami, jeśli to ma sens.

**2. Znakowanie, w tym grawer.** Dla każdego produktu: czy da się oznakować logo i czym. Grawer laserowy na metalu albo skórze (drewno odpada, bo nie pasuje do stylu). Tłoczenie albo hot-stamping na kartonie, papierze i ekoskórze. Haft albo tłoczenie na mikrofibrze. Nadruk UV na twardym tworzywie. Etykieta na butelce. Do tego minimalna ilość, koszt znakowania za sztukę przy 50 i 200 szt., koszt przygotowania (matryca, projekt) i czas realizacji. Każde combo liczymy w dwóch wersjach: bez logo i z logo. Można zaproponować 1-2 grawerowane drobiazgi, jeśli spełniają zasady z tego briefu (używane na co dzień, nie grzechoczą, nie są kiczem), np. metalowa zawieszka lub skórzane etui na kluczyk.

**3. Realny wygląd.** 4-6 realistycznych wizualizacji najważniejszych combo w prawdziwej scenie: zestaw na fotelu pasażera, w schowku, w bagażniku, w ręce przy wydaniu auta. Styl marki: czarne opakowania, biel, czerwony akcent, minimalizm. Logo nie rysujemy przez $imagegen, tylko nakładamy z pliku: `pakiety-do-auta/logo-biale.png` (białe, przezroczyste tło) na czarne opakowania, `pakiety-do-auta/logo.png` (czarne) na jasne. To wizualizacja do decyzji właściciela, nie do reklam ani postów.

Pliki:

| Plik | Kto pisze |
|---|---|
| `combo.md`, `combo.json`, `znakowanie.csv` | zadanie „combo dla każdego pakietu usług” |
| `wizualizacje/combo-<pakiet>.png` (1600×1200), `wizualizacje/opis.md` | zadanie „realny wygląd zestawów” |

`znakowanie.csv`: `produkt,metoda,min_ilosc,koszt_szt_50,koszt_szt_200,koszt_przygotowania,dni_realizacji,dostawca,adres,zrodlo_ceny`.
