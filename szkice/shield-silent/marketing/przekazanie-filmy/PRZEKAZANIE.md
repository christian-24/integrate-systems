# Przekazanie: filmy Shield & Silent (12–13.12.2026)

Dla następnego czatu. Kolejność: 1) przeczytaj, 2) zabierz to, co potrzebne (skrypty są w `narzedzia/`,
gotowe filmy w folderach postów), 3) usuń robocze katalogi z listy na dole i ten folder.

## Gotowe filmy (w panelu, Shield & Silent → posty)

| Post | Plik główny | Co to jest |
|---|---|---|
| posty/2026-12-20-film-audi-a6-przygotowanie-do-ceramiki | film-bez-muzyki.mp4 | Audi A6, przygotowanie do ceramiki, pod „Loser” Tame Impala (83 BPM), kroje marki, 4 napisy. Piosenkę dodać w Instagramie. |
| ten sam folder | wersja-*.mp4 | Próby: wersja-1/2/3 (pierwsze, ffmpeg), wersja-zywa (efekty, 129,5 BPM), wersja-skos (skośne cięcie, rytm reela z M4), wersja-kino / wersja-kino2 (styl promo innego studia), wersja-129bpm-* (z dźwiękiem reela z M4, to NIE jest „Loser”). Do usunięcia, jeśli właściciel nie wybierze którejś. |
| posty/2026-12-21-film-cupra-po-detailingu | film-bez-muzyki.mp4 | Cupra po detailingu w stylu reela z BMW M4: ciemne zbliżenia, drop na 8. bicie „Loser” (83 BPM), cięcia co bit. Oryginały 4K z Dysku „Cupra /Po”. |

Wszystkie pliki „bez muzyki” są do publikacji z piosenką dodaną w Instagramie. Muzyki z YouTube nie pobieramy.
Podglądy na telefon (prywatne strony): https://claude.ai/artifact/9j7KgSsyCxiKstBWzbkAdb (Audi),
https://claude.ai/artifact/QL7FArYyWdh78xKTxuYE66 (Cupra).

## Czego chce właściciel (wnioski z rozmowy)

- Film ma „żyć” i wyglądać drogo: mało przejść, jeden spójny język przejść, element zostaje i współgra z następnym.
- Krój: marka (Playfair tytuły, Inter podpisy, złote etykiety #B8955F). Bebas Neue i znaki „#$&” przy odszyfrowaniu odrzucone.
- Obraz: głęboka czerń, lekko przygaszone kolory (saturate 0.45–0.62, contrast 1.1), bez mlecznej szarości, mało ziarna.
- Muzyka: „Loser” Tame Impala, 83 BPM (Tunebat, Chordify, Shazam). Dźwięk z reela automoor (BMW M4) to inny utwór, 129,5 BPM.
- Tablice zawsze rozmyte albo ujęcia bez tablic.
- Wzory, które przysłał: reel automoor BMW M4 (garaż, kluczyk, drop i światła), promo innego studia (paski, odszyfrowany
  tytuł, zdania nad cięciami), Lexus RC F (mycie, makro, ciemno), Porsche GT3 (gotowe auto, zapalenie świateł na dropie).
- Nie dawać dostępu do całej galerii: oryginały wysyła sam przez „Zachowaj w Plikach” → Dysk.

## Jak to zrobione (narzedzia/)

- `shots*.py`: wycięcie klatek z nagrań (HLG → SDR przez zscale/tonemap, odszumienie hqdn3d, deband, skala lanczos, cas,
  krzywe). Rozmycie tablicy IMG_4354 ruchomym prostokątem (PLATE54).
- `render*.html` + `go.js`: kompozycja klatka po klatce w Chromium (Playwright):
  `NODE_PATH=/home/agent/narzedzia/mcp/node_modules OUT=out PAGE=render7.html Q=98 node go.js [od] [do] [krok]`.
  render5/6/7 to ostatni styl (po 3 recenzjach); render7 = Cupra.
- Składanie: klatki → x264 (preset slow, tune film, crf 17), plansza końcowa praca-sq7/seg/karta.mp4 (fade 0,4 s),
  wersja bez muzyki (anullsrc). `sklej.sh` to wcześniejszy wariant.
- `bpm.py`: tempo i faza bitu z pliku audio.

## Do nagrania przy następnym aucie

Lista 9 ujęć w posty/2026-12-20-film-audi-a6-przygotowanie-do-ceramiki/scenariusz.md („Do nagrania w studiu”).
Materiał gotowy na kolejne filmy w tym stylu: Dysk „Skoda/Po” (wyjazd zza czarnej kurtyny, logo, felgi),
„Audi sq7/Po” (wnętrze: fotele, kierownica, listwy). Wszystko 4K HLG.

## Do usunięcia po przejęciu (robocze, ok. 5 GB, dysk serwera był w 89%)

- /home/agent/praca-a6 (zrodla = kopie nagrań Audi 720p od właściciela, zywy/kl = klatki, zywy/out* = rendery,
  cupra = kopie 4K z Dysku, wzor* = pobrane reele wzorcowe tylko do analizy, wynik, seg, ark)
- /home/agent/praca-sq7 (wcześniejsze filmy SQ7, Cupra, Skoda, Polo, F30; plansza seg/karta.mp4 jest potrzebna
  do nowych filmów, przenieś ją albo pobierz z Dysku „Marketing /shield_silent_end_card.mp4”)
- ten folder: szkice/shield-silent/marketing/przekazanie-filmy
- niewybrane wersje wersja-*.mp4 w poście z 20.12 (ok. 400 MB), po decyzji właściciela
