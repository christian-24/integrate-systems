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
2. **Zdjęcie zmienione**, gdy prawdziwe nie pasuje wprost: zdjęcie z Drive zmienione generowaniem obrazów (`$imagegen`
   z dołączonym zdjęciem), np. inna pora roku, inne tło, usunięta tablica, znaczek marki albo napisy z opony. Zawsze
   wiarygodne, według „Zasad zdjęć” poniżej. Wzór: posty/2026-12-01-post-dnia/wariant-2.png.
3. **Rysunek**: rysunek techniczny cienką czarną kreską na złamanej bieli z delikatną siatką, akcenty w złocie marki
   (wzór: marketing/wzory/rysunek-techniczny.png, posty/2026-11-30-post-dnia/grafika.png) albo płaska ilustracja
   (wzór: marketing/wzory/ilustracja.png). Zawsze, gdy zdjęcie nie pokazuje jasno tematu posta; poza tym jako
   alternatywa. Dobra alternatywa jest też zdjęcie studyjne produktu (wzór: marketing/wzory/zdjecie-studyjne.png).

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

## Skład

Gotowy skład bez Pillow: `marketing/uklad/sklad.py` (HTML + `dashboard/html-do-pdf.py`, czcionki i style
w `marketing/uklad/`). Przykład:

```
python3 marketing/uklad/sklad.py posty/<dzień>-<nazwa> 1 obraz.jpg --rodzaj zdjecie \
  --nadtytul "Zimowa porada" --t1 "Gdzie zostaje sól:" --t2 "progi czy nadkola?" \
  --zdanie "Sprawdź oba miejsca przy myciu." --y 45 --render "<python z Playwright> <panel>/dashboard/html-do-pdf.py"
```

`--rodzaj rysunek` kładzie rysunek na papierze bez przyciemnień. Źródła zostają w `zrodla/` folderu posta.

## Zasady zdjęć (zdjęcie zmienione i każde zdjęcie AI)

Cel: zdjęcie nie może wyglądać jak AI. Ma wyglądać jak praca dobrego fotografa reportażowego.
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
  w złocie, pod spodem jedno zdanie drobnym bezszeryfowym (Inter), grafit #1C1C1C. Bez napisu „ILUSTRACJA AI”.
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
Zostaje: obraz bez napisów, logo marek, tablic i twarzy; napisy i znak marki nakładamy w układzie marki; grafika AI
nie jest realizacją ani naszym autem; realizacje i auta klientów tylko na prawdziwych zdjęciach.
