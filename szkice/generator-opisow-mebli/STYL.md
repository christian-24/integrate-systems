# Styl postów Opisarni

Zadanie „Przygotować post na RRRR-MM-DD (stały rytm)” wykonujesz według tego pliku. Folder karty to ten, w którym leży KARTA.md
(dowiązania w repozytorium prowadzą do niego); wszystkie ścieżki niżej są względem folderu karty.

## Co powstaje
1. Folder `posty/RRRR-MM-DD-krotka-nazwa/` (data z tytułu zadania, nazwa małymi literami bez polskich znaków).
2. `post.md`:
   ```
   # Tytuł posta (do 70 znaków)

   ## Facebook
   Tekst: 2–5 zdań, konkret dla sprzedawcy mebli, na końcu „opisarnia.pl”. Bez hasztagów lub najwyżej 2.

   ## LinkedIn
   Tekst: 4–8 krótkich akapitów, ton osobisty (właściciel pisze od siebie), na końcu pytanie albo zaproszenie do testu.

   ## Alt
   Jedno zdanie: co widać na grafice.
   ```
3. `grafika.svg`: kopia `szablony/post-kwadrat.svg`. Zmieniasz wyłącznie teksty w `<tspan>` (nagłówek: do 3 wierszy po ok. 18 znaków;
   tekst: do 5 wierszy po ok. 38 znaków; zbędne `<tspan>` usuń). Kolorów, czcionek i układu nie zmieniaj. PNG robi panel.
4. Wiersz w `kampanie/staly-rytm.md`, sekcja „Harmonogram”:
   `- [ ] Tytuł posta | kanał: facebook, linkedin | kiedy: RRRR-MM-DD | wymaga: zgoda`
5. Swoje zadanie oznacz `[x]`.

## Treść
- Źródła: `marketing/plan-10-kont.md` (kalendarz, gotowe posty w `marketing/linkedin/drafts/`), `metryki.md`, DECYZJE.md.
  Najpierw wykorzystaj post przewidziany w planie na ten dzień albo najbliższy niewykorzystany; sprawdź w Harmonogramie, czego już użyto.
- Obiecuj tylko to, co daje konto Free: 10 opisów miesięcznie, po polsku i po niemiecku, bez karty. Nie obiecuj importu z pliku ani analizy zdjęć.
- Nigdy „buduję”, „wkrótce”, „gdy ruszy”: Opisarnia działa produkcyjnie.
- Bez nazw firm, klientów i osób. Bez liczb, których nie ma w repozytorium.
- Język: polski, rzeczowo, bez wykrzykników i emotek (najwyżej jedna).

## Typy postów (pole „rytm:” w kampanii)
- **Mem** („Opublikuj mem …”): grafika z krótkim, lekkim tekstem dla sprzedawcy mebli (do ok. 12 słów), bez prawdziwych
  osób i cudzych znaków towarowych (bez logo Allegro); krótki podpis z opisarnia.pl.
- **Przeróbka** („Opublikuj przeróbkę …”): przed i po na jednej grafice: słaby opis mebla przerobiony na dobry, po polsku
  i po niemiecku (opis „po” z Opisarni dla tych samych atrybutów); albo znany format memu przerobiony na temat opisów.
- **Produkt** („Opublikuj post …” albo film): jedna funkcja albo korzyść Opisarni, film z panelu.
- Mem i przeróbka mają `grafika.png`: zrób `grafika.svg` (przy memie możesz odejść od układu szablonu) i zamień ją:
  `rsvg-convert -w 1080 grafika.svg -o grafika.png`.

## Filmy
Film powstaje ze studia (`studio/szablony/`, `studio/marka.json`) jako `posty/…/scenariusz.json`; nagrywa go panel.
- Post z kanałem reels ma zawsze film. Post tylko na facebook albo linkedin ma film, gdy plan na ten dzień go przewiduje.
- Szablony: `pokaz-generatora` (cały formularz, opis PL, potem DE), `pokaz-problem-de` (2 plansze z problemem, krótki pokaz
  z opisem DE), `objasnienie-bledy` (plansze poradnikowe, bez strony).
- Kolejność: na zmianę pokaz i objaśnienie; ten sam szablon nie dwa razy z rzędu; w każdym pokazie inny mebel
  (sprawdź `scenariusz.json` poprzednich postów).
- Hak: jedno zdanie do 60 znaków, najlepiej do ok. 40 (widz czyta go w 3 s). Nie powtarzaj „po polsku i po niemiecku”
  z planszy końcowej.
- W `objasnienie-bledy` trzy błędy piszesz pod ten post (szablon ich wymaga); objaśnienie do 30 s.
- Poprawka jednego posta zmienia tylko jego `scenariusz.json`. Szablonu i marki nie zmieniasz.

## Czego nie robisz
Nie publikujesz, nie wysyłasz, nie zmieniasz kodu Opisarni ani szablonu.
