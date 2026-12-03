# Wygląd grafik Oprogramowani

Każda grafika (post, story, mem, przeróbka) wygląda jak fragment strony oprogramowani.com w nowej wersji
(właściciel 1.12.2026: „Marketing Oprogramowani powinien być prowadzony w stylistyce i UI strony internetowej”).
Źródło: repozytorium strony `~/projekty/oprogramowani-onepager`, gałąź `nowa-koncepcja`: `site/src/strona.css`
(`:root`, `.btn`, `.karta`, `.kroki`, `.krok-odp`, `.ptaszki`, `.logo`, `.cytat`, `.hero .plama`, `.wd-panel`),
`site/src/Strona.jsx` (logo) i `site/src/jezyki/tresc-pl.js` (teksty, stan z 27–30.11).
Wzory: `posty/2026-12-01-plik-zamowienia-final/` … `posty/2026-12-08-jeden-modul/` (grafika, wariant-2, story).

Trzy propozycje grafiki ze standardu (zdjęcie z Drive, zdjęcie zmienione, rysunek): Oprogramowani nie ma zdjęć
na Drive, więc każda propozycja to „rysunek”, czyli skład HTML z tego pliku (karta, porównanie, kroki, cytat, okno
programu). Posty 1–8.12.2026 są przerobione 1.12 w tym wyglądzie (3–8.12 dostały 3.12 nowy przekaz i stopkę); zadanie „Przerób grafiki posta” dla nich zamknij
bez zmian, chyba że właściciel napisze inaczej.

## Kolory (`:root` w strona.css)

| Rola | Wartość | Uwagi |
|---|---|---|
| tło | `#ffffff` | sekcje jasne |
| tło 2 | `#f5f4f0` | sekcje „jasna2”, stopka; domyślne tło grafik z kartami |
| tekst | `#1d1b18` | nagłówki i treść, przycisk główny |
| szary | `#5c5750` / `#6b655d` | opisy, podpisy (kontrast AA) |
| linia | `rgba(29,27,24,0.1)` | kreski między wierszami |
| czerwony (akcent) | `#d93425` | logo „PRO”, nadtytuł, ptaszki, strzałka „→”, przycisk czerwony |
| czerwony ciemny | `#b92a1d` | najechanie, tekst na jasnoczerwonym |
| czerwony na ciemnym | `#ff7a6b` | nadtytuł i ptaszki na czarnej karcie |
| ciemne | `#141210` / `#211e1b` | czarna karta, sekcja ciemna |
| tekst na ciemnym | `#f5f2ec`, szary `#a8a096` | |
| zielony | `#2e7d4f` | stan „działa” w oknach programu |

Tło wstępu strony: miękkie plamy, czerwona `rgba(217,52,37,0.13)` w lewym górnym rogu i beżowa
`rgba(222,205,180,0.55)` w prawym dolnym. Grafiki mają je bez ruchu (klasa `bez-plam` wyłącza).

## Kroje i tekst

- Inter Variable (strona: `@fontsource-variable/inter`; pliki w `marketing/uklad/fonts`, licencja OFL obok),
  `font-feature-settings: "ss01", "cv11"`. Innych krojów nie używamy.
- Nagłówki 700, ciasne odstępy liter: h1 −0,045em, h2 −0,04em, h3 −0,03em; `text-wrap: balance`.
- Nadtytuł (`.eyebrow`): 600, czerwony, nad nagłówkiem, krótki („Brzmi znajomo?”, „Przed i po”).
- Treść 450–500, szara; jedno zdanie na punkt.
- Na płótnie 1080 px wszystko ok. 2,5× wersji telefonu: h2 76 px (story 92), h3 44–58, treść 31–38, nadtytuł 36.

## Kształty i odstępy

- Zaokrąglenie kart `--promien` 28 px na stronie → 56 px na grafice; okna programu 32 px; przyciski pigułki (999px).
- Cień karty: `0 1px 2px rgba(29,27,24,.04), 0 12px 40px rgba(29,27,24,.08)` (na grafice ×2,5).
- Margines płótna 88 px; story ma 150 px u góry i 170 px na dole (pola zakryte przez Instagram).
- Przyciski (`.btn`): pigułka, tekst 600; czarny (domyślny), czerwony (`czerwony`), biały, obrys.

## Logo

`O<span>PRO</span>GRAMOWANI`: tekst 800, „PRO” na czerwonym `#d93425` (biały tekst), obrócone o −4°, zaokrąglenie
4 px na stronie (10 px na grafice), 0,8 wielkości. Na grafice zawsze w lewym górnym rogu; po prawej krótka etykieta
rodzaju („Przed i po”, „Prosty moduł”).

## Elementy grafik (fragmenty strony)

| Element | Klasa w `marka.css` | Ze strony | Do czego |
|---|---|---|---|
| karta | `.karta`, `.karta.ciemna`, `.karta-tag`, `.ptaszki`, `.krzyzyki` | oferta, cennik | produkt, jedna myśl |
| porównanie | `.porownanie` (karta biała „przed” z krzyżykami, czarna „po” z ptaszkami) | „Brzmi znajomo?” | przeróbka |
| lista kroków | `.kroki`, `.krok`, `.krok-nr`, `.krok-odp` (→ czerwona) | „Jak to działa” | produkt, przebieg |
| cytat | `.cytat`, `.cudzy`, `.cytat-kto` | `.cytat`, karty „Brzmi znajomo?” | zdanie klienta, mem tekstowy |
| okno programu | `.okno`, `.okno-gora`, `.tabela`, `.chip`, `.komunikat`, `.tablica`, `.zlec` | „Co zostaje po wdrożeniu?” | fragment UI prostego programu, mem |
| rozmowa | `.rozmowa`, `.dymek`, `.dymek.ja` | telefon z rozmową | dialog |
| podpis mema | `.podpis` | | krótka puenta pod oknem albo kartą |

Stopka każdej grafiki: hasło „Ulepsz system pod siebie” i czerwona pigułka „oprogramowani.com” (od 3.12.2026;
wcześniej „Proste programy i integracje”).

## Ton (strona i STYL.md)

- Słowa klienta: zamówienia, Excel, integracja, program sprzedaży, kartka na hali. Bez żargonu IT i ozdobników.
- Zaczynamy od problemu klienta („Brzmi znajomo?”), potem jedna linia odpowiedzi: ulepszamy system, który klient już ma
  (STYL.md, sekcja Przekaz). Nagłówek strony „Po co Ci wielki ERP?” to stary przekaz; na grafikach go nie używamy.
- Krótkie zdania, bez wykrzykników, bez słownictwa z gier, najwyżej jedna emotka w memie.
- Bez cen, terminów, liczby klientów, opinii i wyników spoza KARTA.md, DECYZJE.md i analiz. Bez obietnic z nowej
  strony, której jeszcze nie opublikowano (np. „demo w 1–2 dni”, „najpierw demo, potem płacisz”).
- Na grafice bez nazw i logotypów cudzych programów (Allegro, Subiekt, BaseLinker, Optima tylko w tekście posta):
  „sklep”, „platforma sprzedażowa”, „program sprzedaży”.

## Czego nie robimy

- Memów z obrazkami ze stocku, cudzych formatów memów z grafiką, zdjęć ludzi.
- Fotorealistycznych obrazów AI. Gdy potrzebny obraz, to fragment UI albo karta złożona z HTML.
- Innych kolorów, krojów i układów niż powyżej (np. pomarańczowe strzałki, ilustracje paczek i telefonów).

## Skład i render

Każda grafika to fragment HTML w folderze posta: `zrodla/<nazwa>.tresc.html` (treść płótna: `.gora`, `.srodek`,
`.dol`; pierwszy wiersz może mieć klasy płótna, np. `<!-- plotno: jasne2 -->`). Skrypt składa z niego post
1080×1350 i story 1080×1920 i renderuje je narzędziem panelu `dashboard/html-do-pdf.py` (Chromium, bez sieci):

```
python3 marketing/uklad/renderuj.py posty/<dzień>-<nazwa>            # wszystkie grafiki posta
python3 marketing/uklad/renderuj.py posty/<dzień>-<nazwa> wariant-2  # jedna
```

Nazwy: `grafika.tresc.html` → `grafika.png` i `grafika-story.png`; `wariant-2.tresc.html` → `wariant-2.png`
i `wariant-2-story.png`. `wariant-1.png` to kopia `grafika.png`. Najprościej skopiować fragment z posta-wzoru
i zmienić teksty. Po renderze obejrzyj PNG i uruchom
`python3 <panel>/dashboard/kontrola.py posty/<folder> "<kanał>" --warianty`.
Gotowy fragment z listą kroków, kartami albo oknem programu mieści się na płótnie posta, gdy nagłówek ma najwyżej
3 wiersze, a lista najwyżej 3 punkty.
