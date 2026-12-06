# Styl postów Oprogramowani

Zadanie „Przygotować post na RRRR-MM-DD: …” wykonujesz według tego pliku. Ścieżki są względem folderu karty (tu leży KARTA.md).

## Formy (właściciel 6.12.2026)
- **Animacja** (główna forma, 2–3 w tygodniu): krótka scenka z programu, którego klient używa i który sprawia kłopot:
  cztery arkusze z tym samym zamówieniem i innymi danymi, mail przepisywany ręcznie do starego programu, zamówienie
  przechodzące samo z platformy do programu sprzedaży. Ma wyglądać jak nagranie prawdziwego ekranu, nie jak
  prezentacja: zwykłe okna, kursor, zegar, krótkie napisy u góry, na końcu mały pasek „Ulepsz system pod siebie ·
  oprogramowani.com”. Wzory i render: marketing/animacje/README.md (render na Macu). W folderze posta: film.mp4
  (1080×1920), film-4x5.mp4 (1080×1350), grafika.png (klatka z filmu), scenariusz.md (stan: nagrane, sposób: panel),
  post.md. Bez cudzych nazw i logo na ekranie, bez kopii zrzutów prawdziwych programów, bez cen.
- **Zwykły post** (2 w tygodniu): sam tekst albo tekst ze zdjęciem z pracy (biurko, ekran, kartka z zamówieniami).
  Post z samym tekstem nie potrzebuje grafiki ani kontroli grafiki.
- **Nagranie właściciela** (czasem): zza pleców, scenariusz w marketing/animacje/nagranie/scenariusz.md.
- Nie robimy już kart z samym hasłem w stylu strony (właściciel 3.12: „nic nie mówią”). Wzór kart z
  marketing/wyglad-grafik.md zostaje tylko do okładek i przeróbek, gdy właściciel o nie poprosi.

## Co powstaje (post z grafiką)
1. Folder `posty/RRRR-MM-DD-krotka-nazwa/` (data z tytułu zadania, nazwa małymi literami bez polskich znaków).
2. `post.md` z sekcjami `## Facebook` (2–4 zdania, na końcu oprogramowani.com), `## LinkedIn` (3–6 krótkich akapitów,
   na końcu pytanie albo zaproszenie do kontaktu) i `## Alt` (jedno zdanie: co widać na grafice).
3. `grafika.png` (1080×1350) i `grafika-story.png` (1080×1920) w wyglądzie strony: skład z HTML według
   `marketing/wyglad-grafik.md` (`python3 marketing/uklad/renderuj.py posty/<folder>`). Do tego `wariant-N.png`
   i `wariant-N-story.png` z sekcją `## Warianty` w `post.md` (wariant 1 = grafika.png). Bez zdjęć ze stocku,
   fotorealistycznych obrazów AI i grafik w innym stylu. Post bez grafiki nie jest gotowy, chyba że to zwykły post z samym tekstem.
4. Na koniec `python3 <panel>/dashboard/kontrola.py posty/<folder> "<kanał>" --warianty`; każdy wariant musi przejść.

## Przekaz (właściciel 3.12.2026)
- Hasło: „Ulepsz system pod siebie.” Na grafikach w stopce (marketing/wyglad-grafik.md).
- Mówimy: ulepszymy i dopasujemy system, który klient już ma (Subiekt, Optima, Allegro, BaseLinker, Excel).
  Dopisujemy brakujący moduł albo połączenie, pod konkretną firmę i osobę. Nie wstawiamy nowego systemu.
- Hasła pomocnicze: „Twój Subiekt, tylko mądrzejszy.”, „Moduł pod Ciebie, nie pod średnią rynku.”, „Dopisujemy
  brakujący kawałek do tego, co już masz.”, „Twoje programy. Nasz moduł. Bez przesiadki.” Nazwa programu tylko
  w tekście posta; na grafice „Twój program sprzedaży, tylko mądrzejszy”.
- Nie piszemy: „napiszemy prosty program”, „nowy system”, „prosty moduł zamiast ERP-a”, „Po co Ci wielki ERP?”.
  Duże wdrożenie albo drogą integrację wolno pokazać jako kontrast, ogólnie, bez marek, cen i nazw konkurencji
  (np. „integracja wyceniona jak cały system”); odpowiedź to zawsze ulepszenie tego, co klient ma.
- Pełny przekaz i grupa docelowa: kampanie/staly-rytm.md (Marketing → Strategia w panelu).

## Rytm i memy (właściciel 1.12.2026)
- Rytm kampanii: przeróbki 2, produkt 2, mem 1 na tydzień. Mem nie jest obowiązkowy.
- Każdy mem przed zapisaniem ocenia drugi model (`~/.local/bin/codex exec --skip-git-repo-check -s read-only -C <folder> "…"`,
  ocena 1–10 i jedno zdanie dlaczego). Poniżej 7 nie używasz formy mema: ten sam temat idzie jako przeróbka albo
  post o produkcie. Ocenę wpisz w nagłówku wariantu w `post.md`, np. `### Wariant 1 · Mem (ocena 9/10)`.
- Odrzucone przez właściciela: mem z listą plików `zamowienia_FINAL_v7_poprawione.xlsx` („nie jest zabawny, nie ma
  sensu”). Żart musi wynikać z bólu klienta (ERP za drogi, integrator mówi „3 miesiące”, cena jak za cały system za
  jeden moduł, integracja znowu nie działa, ręczne przepisywanie zamówień z Allegro do Subiekta) i coś mówić.

## Typy postów
- **Mem**: grafika z krótkim, lekkim tekstem (do ok. 12 słów), sytuacja, którą właściciel małej firmy zna z biura:
  Excel w wielu wersjach, ręczne przepisywanie zamówień, integracja, która znowu nie działa.
- **Przeróbka**: przed i po na jednej grafice: chaos w Excelu albo ręczne przepisywanie → moduł albo połączenie dopisane
  do programów, które klient już ma;
  albo znany format memu przerobiony na temat projektu (sam układ, bez cudzej grafiki).
- **Produkt**: jedna konkretna rzecz, którą dopisujemy do systemu klienta (połączenie zamówień, tablica zleceń produkcji,
  Excel bez ręcznej pracy), i korzyść dla firmy.

## Ton
- Jak na stronie: rzeczowo, prostymi słowami klienta („zamówienia”, „Excel”, „integracja”, „Allegro”), bez żargonu IT.
- Bez wykrzykników, najwyżej jedna emotka w memie. Bez słownictwa z gier.
- Bez prawdziwych osób, zdjęć ludzi i cudzych logotypów na grafikach. Nazwy systemów (Subiekt, Optima, BaseLinker,
  Allegro) tylko w tekście.

## Czego nie piszesz
- Cen, terminów wdrożenia, liczby klientów, opinii i wyników, których nie ma w KARTA.md, DECYZJE.md albo analizach.
- Obietnic, których nie ma na obecnej stronie oprogramowani.com (np. „demo przed zapłatą”), dopóki nowa strona nie
  jest opublikowana. Link: sam adres oprogramowani.com.

## Czego nie robisz
Nie publikujesz i nie wysyłasz wiadomości. Nie zmieniasz strony ani kodu.
