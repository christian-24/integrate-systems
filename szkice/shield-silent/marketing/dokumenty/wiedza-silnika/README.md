# Wiedza ogólna silnika „Marketing”

Stan wiedzy: 2026-12-15. Źródło: pliki `~/MarketingShield/rynek-wroclaw/` (05, 06, 07, 00) i `~/MarketingShield/meta-analiza/Meta-jak-to-dziala.md`, bez danych konkretnej firmy.

Zasady wspólne dla każdej firmy w panelu: lokalne usługi z wysokim biletem (ok. 1 000-15 000 zł), małe budżety reklamowe. Dane jednej firmy (profil, kurs, rejestr, dokumenty) leżą osobno, w folderze projektu i w `PANEL_MARKETING_DIR`. Tu nie ma nazw klientów, leadów ani liczb z konta konkretnej firmy; liczby z jednego konta są oznaczone „Przykład z praktyki:”.

## Pliki

| Plik | Co | Jak cytować |
|---|---|---|
| `zasady-meta.md` | Meta Ads: cele, faza uczenia, kreacje, obsługa leada, pomiar, mały budżet, benchmarki | `wiedza/zasady-meta.md, reguła N` (lista „1. Najważniejsze reguły”, 1-21) |
| `zasady-google-opinie.md` | Google Ads, wizytówka Google, lokalne SEO, opinie, strona docelowa | `wiedza/zasady-google-opinie.md, reguła N` (lista „1. Najważniejsze reguły”, 1-22) |
| `zasady-sprzedaz.md` | sprzedaż po zapytaniu, oferta, zaufanie, retencja, sezon, skrypty i follow-up | `wiedza/zasady-sprzedaz.md, reguła N` (lista „1. Najważniejsze reguły”, 1-23) |
| `zasady-rynku.md` | zasady rynku w jednej tabeli, mały budżet kontra duży, umiejętności, czego nie robić | `wiedza/zasady-rynku.md, zasada N` (tabela, 1-15) albo `Czego nie robić N` (lista, 1-10) |
| `meta-jak-to-dziala.md` | co jest czym w Meta, skąd są liczby, dlaczego trend kontaktów spada, wnioski dla raportów | `wiedza/meta-jak-to-dziala.md, sekcja N` |

Numeracja reguł jest taka jak w źródłach (05, 06, 07 i sekcje 5 i 10 z 00-OCENA-RYNKU). Przy zmianie wiedzy numerów się nie przesuwa: nowa reguła dostaje kolejny numer na końcu listy.

## Oznaczenia pewności

- **[TD]** twarde dane: dokumentacja platformy, badanie z opisaną metodą, przepis prawa.
- **[ZP]** zgodna opinia praktyków: kilka niezależnych źródeł mówi to samo.
- **[PO]** pojedyncza opinia, dane dostawcy narzędzia albo wyliczenie bez pomiaru.

## Jak używa tego silnik

- Każda reguła kontroli (`dashboard/marketing/reguly.py`) ma pole `zrodlo` z plikiem i numerem, np. `wiedza/zasady-meta.md, reguła 19` albo `wiedza/zasady-rynku.md, Czego nie robić 1`. Panel pokazuje ten plik obok wyniku reguły.
- Progi liczbowe (koszt rozmowy, czas odpowiedzi, udział z terminem) są w `kurs.json` firmy. Wiedza podaje uzasadnienie i widełki, kurs ustala próg dla konkretnej firmy.
- Orkiestrator dostaje wynik kontroli z odwołaniami do wiedzy, a nie całe pliki. Gdy potrzebuje szczegółu, czyta jeden plik przez `/api/marketing/wiedza?nazwa=...`.
- Lista plików i daty stanu: `dokumenty.wiedza()`, odczyt: `dokumenty.czytaj_wiedze(nazwa)` (tylko pliki z tego katalogu).

## Zasady edycji

- Stan wiedzy na górze każdego pliku: `Stan wiedzy: RRRR-MM-DD. Źródło: …`.
- Bez danych osób i bez nazw klientów. Przykład z jednej firmy tylko jako „Przykład z praktyki:”, bez nazwy firmy.
- Bez długich myślników; zamiast nich „:” albo „-”.
