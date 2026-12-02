# Wygląd grafik Shield & Silent

Każda grafika (post, story, reklama, mem) wygląda jak z jednej marki: profil na Instagramie i Facebooku ma być
jednolity i ładny w siatce (decyzja właściciela 30.11.2026). **Jest jeden układ: jasny.** Wzór:
posty/2026-11-26-reklama-s1/grafika.png, posty/2026-11-26-reklama-s4/grafika.png,
posty/2026-11-26-reklama-s5/grafika-story.png, posty/2026-11-30-post-dnia/grafika.png (rysunek techniczny wybrany przez
właściciela) oraz posty/2026-12-01-post-dnia/wariant-1.png … wariant-3.png (trzy rodzaje obrazu).
Przed oddaniem połóż swoją grafikę obok wzoru i porównaj: logo, kroje, kolory i proporcje muszą się zgadzać.

## Propozycje grafiki posta (właściciel 1.12.2026)

„Moje zdjęcia naturalne najlepiej brać z Google Drive'a i tam lekko je przerobić. Jak nie jesteśmy w stanie
wygenerować naturalnego zdjęcia, to zrezygnować ze zdjęcia, które próbuje wyglądać naturalnie, i zaproponować
alternatywę, np. coś narysowanego.”

Każdy post dostaje do 3 propozycji, w tej kolejności pierwszeństwa:

1. **Zdjęcie z Drive**: prawdziwe zdjęcie właściciela z `media/drive` (tylko do odczytu; także klatka z jego filmu
   `.MOV`, np. `ffmpeg -ss 2 -i plik.MOV -frames:v 1 klatka.jpg`), pasujące do tematu posta. Tylko lekka poprawka: kadr
   pod 4:5 i 9:16, ekspozycja, balans bieli, prostowanie. Bez upiększania AI i bez zmiany treści zdjęcia.
2. **Inne prawdziwe zdjęcie**: drugie zdjęcie właściciela (`media/drive` albo `media/`) albo inny kadr tego samego,
   obrobione tak samo jak 1. **Zakaz obrazów z generatora, które udają prawdziwe zdjęcie, i zmiany treści
   zdjęć** (właściciel 2.12.2026: klienci widzą i komentują, że to AI): żadnych fotorealistycznych aut, wnętrz,
   warsztatów ani tła z `$imagegen`, żadnej innej pory roku ani dodanych elementów. Generowane rysunki, ilustracje,
   grafiki animacyjne i rzemieślnicze (wyraźnie nierealne) są dozwolone, patrz 3.
3. **Rysunek**: rysunek techniczny cienką czarną kreską na złamanej bieli z delikatną siatką, akcenty w złocie marki
   (wzór: marketing/wzory/rysunek-techniczny.png, posty/2026-11-30-post-dnia/grafika.png) albo płaska grafika
   (wzór: marketing/wzory/ilustracja.png). Zawsze, gdy żadne prawdziwe zdjęcie nie pokazuje jasno tematu posta. Rysunek ma wyglądać jak rysunek, nigdy
   jak udawane zdjęcie. Dobra alternatywa jest też zdjęcie studyjne produktu (wzór: marketing/wzory/zdjecie-studyjne.png).

Pliki: `wariant-N.png` (1080×1350) i `wariant-N-story.png` (1080×1920) w folderze posta, w `post.md` w sekcji
„## Warianty” nagłówek z rodzajem, np. `### Wariant 1 · Zdjęcie z Drive (Cupra)`, pod nim podpis. `grafika.png`
i `grafika-story.png` to pierwsza propozycja, „## Post” to jej podpis. Stare grafiki przenosimy do `stare/`, nie
kasujemy. Każdy wariant przechodzi kontrolę: `python3 dashboard/kontrola.py <folder posta> "<kanał>" --warianty`.

**Obraz musi pokazywać to, o czym mówi tekst posta.** Gdy żadne zdjęcie z Drive nie pasuje do tematu, pomijamy 1 i 2
i piszemy to wprost w wyniku zadania. Zdjęć AI ani zmienionych nie podpisujemy jako realizacji ani auta klienta.

Odrzucone przez właściciela (nie powtarzać):
- filmowe, nocne zdjęcia AI z rozbryzgami (stare grafiki postów dnia);
- widoczna marka auta (znaczek, napis na klapie, logo na feldze);
- auto na jezdni: tylko zaparkowane;
- kolaże i zagadki bez związku z tekstem (np. lipiec i grudzień z różnymi felgami, trzy zbliżenia);
- samo auto na parkingu, które nic nie mówi o temacie;
- białe napisy na oponach.

Co jest na Drive (stan 1.12.2026): detailing i mycie (Cupra: mycie kół i nadkoli, przed i po; Skoda, Honda CR-V,
Mercedes A220, Ford Fusion, BMW: wnętrza i nadwozia przed i po, felgi, auta w studiu pod sześciokątnym światłem).
Nie ma zdjęć wygłuszania drzwi, maty ani bonu: te tematy dostają rysunek albo zdjęcie z `media/` (wygłuszenie od
środka z 22.11).

**Więcej rysunków (właściciel 1.12.2026):** przy tematach wygłuszania, audio i bonów rysunek albo płaska grafika
jest pierwszym wariantem (Drive nie ma takich zdjęć); zdjęcie z Drive zostaje pierwsze przy detailingu i myciu. Nowe
zdjęcie z Drive panel sam dokłada jako wariant „Nowe zdjęcie z Drive (<folder>)” do najbliższego posta (indeks
`media/indeks-drive.json`).

## Skład

Gotowy skład bez Pillow: `marketing/uklad/sklad.py` (HTML + `dashboard/html-do-pdf.py`, czcionki i style
w `marketing/uklad/`). Przykład:

```
python3 marketing/uklad/sklad.py posty/<dzień>-<nazwa> 1 obraz.jpg --rodzaj zdjecie \
  --nadtytul "Zimowa porada" --t1 "Gdzie zostaje sól:" --t2 "progi czy nadkola?" \
  --zdanie "Sprawdź oba miejsca przy myciu." --y 45 --render "<python z Playwright> <panel>/dashboard/html-do-pdf.py"
```

`--rodzaj rysunek` kładzie rysunek na papierze bez przyciemnień. Źródła zostają w `zrodla/` folderu posta.

## Animacje (właściciel 1.12.2026)

Krótkie animowane posty z rysunków marki, bo nie mamy zdjęć klientów przy wygłuszaniu. Wzory:
posty/2026-12-03-animacja-fale/ (fale dźwięku wchodzą przez nadkole i drzwi, gasną po położeniu maty) i
posty/2026-12-05-animacja-warstwy-drzwi/ (drzwi składają się po kolei: blacha, mata, pianka, boczek).

- **Format:** pętla 6–10 s, `film.mp4` 1080×1920 (Reels i Story; górne 250 px i dolne 340 px bez napisów) i
  `film-4x5.mp4` 1080×1350 (feed), 30 kl./s, cicha ścieżka dźwięku (muzykę właściciel dodaje w Instagramie).
- **Wygląd:** jasny układ marki jak w postach: pasek z logo, rysunek techniczny na papierze z delikatną siatką, ruch
  tylko w złocie #9A7B4F (fale jako cienkie łuki, mata jako złote kreskowanie, pianka jako złote kropki), pod spodem
  nadtytuł, tytuł Playfair z kursywą w złocie i jedno zdanie. Etykiety w ruchu: krótkie wersaliki („MATA”, „2 · MATA”).
- **Pętla:** koniec wraca do pierwszej klatki (warstwy znikają albo fale wracają), bez cięcia.
- **Bez:** napisów udających dane (decybele, procenty, „-50% hałasu”), cen spoza cennika, logo marek aut, ludzi i
  podpisu „realizacja”.

Jak zrobić kolejną:
1. Rysunek bazowy bez złota i bez fal (1536×1024, styl rysunku technicznego) do `marketing/wzory/animacje/`
   (generowanie: `codex exec … image_generation`, opis sceny „bez złotych akcentów, bez fal, bez kreskowania”). Gotowe:
   `auto-z-boku.png`, `drzwi-bez-boczka.png`.
2. Wpis w `ANIM` w `marketing/uklad/animacja.py`: plik rysunku, czas, tekst (nadtytuł, tytuł, kursywa, zdanie),
   warstwy SVG we współrzędnych rysunku (1536×1024) i funkcja `draw(t)` w JS, która ustawia położenie i
   przezroczystość warstw w chwili `t` sekund.
3. Render: `/home/agent/narzedzia/pw/bin/python marketing/uklad/animacja.py <nazwa> posty/<dzień>-animacja-<temat>`
   (źródła HTML i rysunek trafiają do `zrodla/`), obejrzyj klatki (`ffmpeg -ss 2 -i film.mp4 -frames:v 1 klatka.png`).
4. `post.md` z „## Post” (1–3 zdania, CTA, maks. 5 hashtagów) i wiersz publikacji w kampanii:
   `- [ ] Opublikuj animację „…” | kto: ty | kanał: reels, instagram story | kiedy: … | czas: 10` z
   `materiał: posty/<folder>/post.md`.

## Zasady zdjęć (obróbka prawdziwych zdjęć)

Od 2.12.2026 nie robimy z generatora obrazów udających zdjęcia ani nie zmieniamy treści zdjęć (decyzja
właściciela); generowane rysunki i grafiki animacyjne są dozwolone. Poniższe
zasady dotyczą kadrowania i obróbki prawdziwych zdjęć. Cel: zdjęcie nie może wyglądać jak AI. Ma wyglądać jak praca dobrego fotografa reportażowego.
- Pełna klatka, obiektyw 35 mm, f/5.6–f/8; ostrość spójna i fizycznie poprawna; poprawna ekspozycja, naturalny
  balans bieli, spokojna korekcja kolorów; czysta kompozycja.
- Zakazane: filmowe światło, HDR, przesadny kontrast; doklejone efekty (rozbryzg, iskry); bokeh z latarni jako
  ozdoba; idealnie gładki lakier, auta o dziwnych proporcjach albo ucięte w kwadrat.
- Miejsce: Wrocław i okolice (bloki z wielkiej płyty na Popowicach i Kozanowie, kamienice na Nadodrzu i Ołbinie,
  ulice z torowiskiem, osiedla domków na płaskim terenie). Bez gór, obcych znaków i napisów, bez twarzy.
- Pora roku zgodna z datą publikacji. Grudzień i styczeń: liściaste drzewa bez liści, bez iglaków w tle, bez
  dekoracji świątecznych (chyba że post o nich mówi), szaro i mokro, resztki śniegu, breja, sól na autach.
- Pora dnia zmienia się między postami: rano ok. 7:30 (niebieska godzina, zapalone okna), południe pochmurne,
  15:30–16:30 zmierzch (białe latarnie LED i pojedyncze sodowe).
- Auta: popularne w Polsce kompakty i SUV-y, bez logo, tablice nieczytelne, brud i sól tam, gdzie naprawdę osiadają
  (nadkola, progi, dół drzwi).

## Zasady układu

- **Jasny układ (domyślny):** tło kość słoniowa #F5F3EF; na górze pasek z logo „SHIELD & SILENT STUDIO” (tarcza, mały
  napis wersalikami); obraz; pod nim albo na jasnej karcie z cieniem: nadtytuł wersalikami z rozstrzeleniem
  w złocie (#9A7B4F, np. „DRZWI PRZÓD”), tytuł krojem szeryfowym (Playfair Display), druga część tytułu kursywą
  w złocie, pod spodem jedno zdanie drobnym bezszeryfowym (Inter), grafit #1C1C1C. Bez dodatkowej etykiety na projekcie graficznym.
- **Obraz** zajmuje co najmniej połowę kadru. Bez grafik z samego tekstu i bez kolorowych teł.
- **Bez ciemnego układu.** Grafitowe tło z białym pogrubionym tytułem i pomarańczowym akcentem (stary styl memów
  i „Grand Silent Auto”) nie jest już używane w nowych grafikach.
- **Dozwolona zmienność:** blok tekstu może stać trochę wyżej albo niżej, na pasku pod obrazem albo na jasnej karcie
  z cieniem, wyrównany do lewej albo do prawej, żeby nie zasłaniał ważnej części obrazu. Pasek z logo u góry, kroje,
  kolory, wielkości liter i marginesy zostają zawsze te same.
- **Kolory:** tylko te powyżej. Bez neonów, czystych błękitów, żółtych, czerwonych i zielonych teł.
- **Logo:** media/2026-11-18-wizytowka-logo.jpg (biała tarcza na ciemnym; na jasnym tle w grafitowej wersji).
- **Story 1080×1920:** górne 250 px i dolne 340 px bez napisów (pasek Instagrama). **Post 1080×1350.**
- **Tekst:** najwyżej 2 linijki tytułu i 1 zdanie. Cena tylko z KARTA.md albo z zatwierdzonej kampanii.
- **Memy:** w tym samym jasnym układzie co każdy post (obraz, pasek z logo, nadtytuł, tytuł szeryfowy z kursywą
  w złocie, jedno zdanie). Humor tylko w tekście i obrazie, nie w kolorach ani krojach.
- Twarze i tablice rejestracyjne klientów rozmyte albo usunięte.

## Decyzja z 30.11.2026 o grafikach postów (zastąpiona 1.12.2026)

Fotorealistyczne grafiki AI jako domyślny obraz posta zastępuje kolejność z „Propozycji grafiki posta” powyżej.
Zostaje: obraz bez napisów, logo marek, tablic i twarzy; napisy i znak marki nakładamy w układzie marki.
Grafika AI nie jest realizacją ani naszym autem. Realizacje i auta klientów pokazujemy wyłącznie na prawdziwych zdjęciach.
