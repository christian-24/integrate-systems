# Styl postów Oprogramowani

Zadanie „Przygotować post na RRRR-MM-DD: …” wykonujesz według tego pliku. Ścieżki są względem folderu karty (tu leży KARTA.md).

## Co powstaje
1. Folder `posty/RRRR-MM-DD-krotka-nazwa/` (data z tytułu zadania, nazwa małymi literami bez polskich znaków).
2. `post.md` z sekcjami `## Facebook` (2–4 zdania, na końcu oprogramowani.com), `## LinkedIn` (3–6 krótkich akapitów,
   na końcu pytanie albo zaproszenie do kontaktu) i `## Alt` (jedno zdanie: co widać na grafice).
3. `grafika.png` (1080×1350) i `grafika-story.png` (1080×1920) w wyglądzie strony: skład z HTML według
   `marketing/wyglad-grafik.md` (`python3 marketing/uklad/renderuj.py posty/<folder>`). Do tego `wariant-N.png`
   i `wariant-N-story.png` z sekcją `## Warianty` w `post.md` (wariant 1 = grafika.png). Bez zdjęć ze stocku,
   fotorealistycznych obrazów AI i grafik w innym stylu. Post bez grafiki nie jest gotowy.
4. Na koniec `python3 <panel>/dashboard/kontrola.py posty/<folder> "<kanał>" --warianty`; każdy wariant musi przejść.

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
- **Przeróbka**: przed i po na jednej grafice: chaos w Excelu albo ręczne przepisywanie → prosty program albo integracja;
  albo znany format memu przerobiony na temat projektu (sam układ, bez cudzej grafiki).
- **Produkt**: jedna konkretna rzecz, którą robimy (integracja zamówień, tablica zleceń produkcji, Excel bez ręcznej
  pracy), i korzyść dla firmy.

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
