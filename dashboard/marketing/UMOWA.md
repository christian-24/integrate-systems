# Silnik „Marketing”: umowa modułów (15.12.2026)

Uniwersalny silnik marketingu dla każdego projektu w panelu. Trzy funkcje: **rejestr historii**, **kurs** (cele, plan,
progi), **kontrola kierunku** (reguły jako testy na danych, światła, następny krok). Nad tym **orkiestrator** (model
z listy, decyduje o kolejnym kroku). Wiedza ogólna jest wspólna (`dashboard/marketing/wiedza/`), dane firmy są osobno.

Zakazy (twarde, sprawdzane testami tam, gdzie się da):
- Silnik i orkiestrator nigdy nic nie wysyłają klientom ani leadom. Szkice tylko dla właściciela.
- Meta i Google: tylko odczyt. Żadnego tworzenia, edycji, włączania, wyłączania reklam ani budżetów.
- Tokeny i dane osób: 0600 poza repozytorium, nigdy w `/api/data`, nigdy w gicie. W rejestrze nie ma imion,
  nazwisk ani telefonów (odrzucane), lead to „#4”.
- Teksty dla właściciela po polsku, bez długich myślników (znaki U+2013 i U+2014 zabronione w tekstach wyjściowych).
- Tylko biblioteka standardowa Pythona 3 (jak reszta panelu).

## Pliki

| Plik | Co | Właściciel modułu |
|---|---|---|
| `dashboard/marketing/__init__.py` | pusty pakiet | rejestr |
| `dashboard/marketing/wspolne.py` | wspólne: `teraz()`, `parse_kiedy()`, `liczba()`, `bez_myslnikow()`, `MYSLNIKI`, `PRYWATNE_POLA`, `TELEFON` | rejestr |
| `dashboard/marketing/rejestr.py` | rejestr historii (zapis/odczyt, walidacja wpisów) | rejestr |
| `dashboard/marketing/importy.py` | import `wskazniki.csv` (format analizy Meta) i zasilenie z pliku JSON | rejestr |
| `dashboard/marketing/kurs.py` | profil firmy i kurs (cele, KPI, kamienie, budżet, progi, plan) | kurs (Codex) |
| `dashboard/marketing/reguly.py` | katalog reguł i ich ocena | reguly |
| `dashboard/marketing/kontrola.py` | uruchomienie reguł, światło ogólne, raport markdown | reguly |
| `dashboard/marketing/dokumenty.py` | lista dokumentów projektu i wiedzy z datą stanu | dokumenty |
| `dashboard/marketing/wiedza/*.md` | wiedza ogólna (bez danych konkretnej firmy) | dokumenty |
| `dashboard/marketing/orkiestrator.py`, `modele.json` | lista modeli, wybór modelu, uruchomienie analizy | orkiestrator |
| `dashboard/marketing/api.py` | `api_get(path, query)` i `writes()` dla server.py | api-ui |
| `szkice/shield-silent/marketing/profil.json`, `kurs.json` | profil i kurs S&S | dane-ss |
| `szkice/shield-silent/marketing/dokumenty/**` | dokumenty S&S (bez danych osób) | dokumenty |
| `szkice/shield-silent/marketing/raporty/kontrola-RRRR-MM-DD.md` | raporty kontroli (wynik silnika) | reguly (zapis), dane-ss (pierwszy) |
| `dashboard/testy/dane/marketing-shield-2026-12.json` | dane S&S 26.11-15.12 do testu akceptacyjnego | dane-ss |
| `dashboard/testy/test_marketing_*.py` | testy, jeden plik na moduł | każdy swój |

## Gdzie leżą dane

- Profil i kurs: w folderze projektu, `marketing/profil.json` i `marketing/kurs.json` (folder projektu = folder z
  prawdziwym `KARTA.md`, `server.load_projects()` → `index[pid]`, potem `os.path.dirname(realpath(KARTA.md))`).
  Zapis przez `projekt.write_atomic` pod `server._write_lock`, z wersją (skrót sha1 treści, 12 znaków); inna wersja = 409.
- Rejestr: `PANEL_MARKETING_DIR` (domyślnie `~/dane/marketing`), plik `<pid>/rejestr.json`, katalogi 0700, plik 0600,
  zapis tmp + `os.replace` (wzór `wyniki.Wyniki._write_json`). Pliki prywatne dokumentów (z imionami): `<pid>/prywatne/`.
- Lista modeli: `dashboard/marketing/modele.json` (domyślna, w repo), nadpisanie `PANEL_MARKETING_DIR/modele.json`.

## Model danych rejestru (`rejestr.json`)

```json
{"wersja": 1,
 "kampanie":  [Kampania], "zdarzenia": [Zdarzenie], "wskazniki": [Migawka],
 "leady": [Lead], "decyzje": [Decyzja], "tresci": [Tresc]}
```

Czas: tekst `RRRR-MM-DD` albo `RRRR-MM-DDTGG:MM` (czas lokalny Polski, bez strefy). `wspolne.parse_kiedy(t)` daje
`datetime` (sam dzień = 00:00). Kwoty w zł jako liczby (float), przecinek dziesiętny akceptowany na wejściu.
Każdy wpis ma `id` (tekst, nadawany przez rejestr: prefiks + kolejny numer, np. `z12`), `zrodlo` (skąd fakt: plik,
sekcja albo „historia Meta”) i opcjonalne `uwagi`.

**Kampania** (stan początkowy, zmiany przez zdarzenia):
`{"id","nazwa","kanal":"meta|google|wizytowka|strona|inne","cel":"rozmowy|zgloszenia|klikniecia|zasieg|polaczenia|inne",
"przekaz":"tekst krótki, np. cisza|bony|elastomer","typ":"kampania|promowany_post","start":kiedy,"koniec":kiedy|null,
"budzet_dzienny":zł,"stan":"wl|wyl","daje_kontakty":bool (cel rozmowy/zgloszenia/polaczenia → true),"reklamy":["S1","S4"]}`

**Zdarzenie** (oś czasu zmian: kto, co, z czego na co, kiedy):
`{"id","kiedy","kanal","obiekt": nazwa kampanii albo reklamy,"pole":"stan|budzet_dzienny|cel|kreacja|grupa|inne",
"z": wartość przed,"na": wartość po,"kto":"właściciel|agent|meta|inne","zrodlo","uwagi"}`
Dla `pole` = `stan` wartości `wl`/`wyl`; dla `budzet_dzienny` liczby. `rejestr.stan_kampanii(dane, kiedy)` odtwarza
stan i budżet każdej kampanii na chwilę `kiedy` (kampania przed `start` albo po `koniec` = `wyl`).

**Migawka** wskaźników za okres:
`{"id","od":kiedy,"do":kiedy,"kanal","poziom":"kampania|reklama|post|konto","obiekt","wydane","wyswietlenia","zasieg",
"klikniecia","wyswietlenia_strony","rozmowy","zgloszenia","narastajaco":bool,"zrodlo","uwagi"}`
Brak liczby = `null` (nie 0). `narastajaco: true` = suma od startu kampanii do `do` (ma pierwszeństwo przy koszcie
kontaktu od startu). Kontakty migawki = `rozmowy` + `zgloszenia` (null traktowane jak brak danych).

**Lead** (lejek; bez danych osobowych):
`{"id":"#4","kanal","zrodlo":"wiadomosci|formularz|komentarz|telefon|polecenie|google|wizytowka|strona|inne",
"kampania": nazwa|null,"kod": "S1"|null,"pierwszy_kontakt":kiedy,"pierwsza_odpowiedz":kiedy|null,
"odpowiedz_cena":bool|null,"odpowiedz_termin":bool|null,"etap":Etap,"etapy":[{"etap","kiedy"}],
"powod_utraty":tekst|null,"wartosc":zł|null,"zrodlo","uwagi"}`
Etap: `zapytanie` → `wycena` → `termin` (zaproponowany) → `ogledziny` (umówione albo odbyte) → `zadatek` → `klient`;
osobno `stracony` (wymaga `powod_utraty`). Pola `imie`, `nazwisko`, `telefon`, `email`, `osoba` są odrzucane; tekst
z numerem telefonu (`wspolne.TELEFON`) też.

**Decyzja**: `{"id","kiedy","kto","co","dlaczego","oczekiwany_efekt","sprawdzic_po":kiedy|null,"wynik":tekst|null,"zrodlo"}`

**Treść** (publikacja organiczna): `{"id","kiedy","kanal":"instagram|facebook|tiktok|youtube|inne","tytul","rodzaj":"post|rolka|relacja","zrodlo"}`

### rejestr.py (API)
```python
class Rejestr:
    def __init__(self, katalog=None, now=None)   # katalog domyślnie PANEL_MARKETING_DIR albo ~/dane/marketing
    def wczytaj(self, pid) -> dict                # pusty szkielet, gdy brak pliku
    def zapisz(self, pid, dane) -> None           # 0600, atomowo
    def dodaj(self, pid, rodzaj, wpis) -> (kod, blad, wpis)   # rodzaj: kampanie|zdarzenia|wskazniki|leady|decyzje|tresci
    def zmien(self, pid, rodzaj, id, zmiany) -> (kod, blad, wpis)
    def usun(self, pid, rodzaj, id) -> (kod, blad)
    def zasil(self, pid, dane, zastap=False) -> (kod, blad, liczby)  # import całego zestawu (np. z pliku JSON)
def waliduj(rodzaj, wpis) -> (wpis_znormalizowany, blad|None)
def stan_kampanii(dane, kiedy) -> {nazwa: {"stan","budzet_dzienny","kanal","cel","przekaz","daje_kontakty"}}
def kontakty(dane, od, do) -> list   # leady z pierwszy_kontakt w [od, do)
def podsumowanie(dane) -> dict        # tylko liczby (do /api/data wolno tylko to)
```
### importy.py
```python
def wczytaj_wskazniki_csv(tekst, rok_domyslny=None) -> list[Migawka]  # format ~/MarketingShield/meta-analiza/wskazniki.csv
def zasil_z_pliku(rejestr, pid, sciezka, zastap=False)
```
`wskazniki.csv`: separator `;`, przecinek dziesiętny, kolumny `data;pora;kanal;nazwa;wydane_zl;wyswietlenia;zasieg;
klikniecia;rozmowy;zgloszenia_formularz;koszt_kontaktu_zl;uwagi`. `kanal`: `reklama_7d|kampania_7d` = okres 7 dni
z `uwagi` („okres 7-13.12”), `reklama_dzis|kampania_dzis` = dzień `data` do pory, `post_ig|post_fb|post_fbig` = post,
`obserwujacy` = konto. `wyswietlenia_strony` z `uwagi` („48 wejsc na strone”, „6 wyswietlen strony docelowej”).
Wiersze z tej samej pory i dnia dla tego samego obiektu zastępują wcześniejsze (idempotentnie).

## kurs.py (profil i kurs)

`profil.json`: `{"firma","branza","miasto","opis","cennik":[{"usluga","cena_od"}],"kanaly":["meta","google",...],
"limit_budzetu_mies": zł,"zasady_wlasciciela":["..."],"wiedza":["zasady-meta.md",...],"rejestr_zrodla":{...}}`

`kurs.json`:
```json
{"okres": {"od": "2026-12-16", "do": "2027-01-15"},
 "budzet": {"dzienny_limit": 50, "miesieczny_limit": 1500},
 "progi": {"koszt_rozmowy": 15, "koszt_zgloszenia": 25, "koszt_kontaktu": 25, "koszt_klienta": 250,
           "czas_odpowiedzi_min": 15, "strona_docelowa_proc": 50, "przerwa_tresci_dni": 3,
           "dni_bez_kontaktu": 2, "mnoznik_kosztu": 2, "min_wydatki_oceny": 50,
           "termin_w_odpowiedzi_proc": 100, "zapytanie_ogledziny_proc": 40},
 "cele": [{"id","nazwa","kpi","cel","jednostka","kierunek":"min|max","do_dnia"}],
 "kamienie": [{"id","nazwa","termin","kryterium","stan":"otwarty|osiagniety|nieosiagniety"}],
 "plan": [{"nr","co","kto","koszt","efekt","miernik","termin","stan"}]}
```
```python
DOMYSLNE_PROGI: dict
def wczytaj(folder) -> {"profil": dict, "kurs": dict, "wersja": {"profil": str, "kurs": str}}
def zapisz(folder, co, dane, wersja) -> (kod, blad, nowa_wersja)   # co: profil|kurs; walidacja typów, 409 przy innej wersji
def waliduj_profil(d) / waliduj_kurs(d) -> (dane, blad|None)
def progi(kurs) -> dict          # DOMYSLNE_PROGI nadpisane przez kurs["progi"]
def limit_dzienny(profil, kurs) -> zł   # kurs.budzet.dzienny_limit, inaczej miesieczny/30, inaczej profil.limit_budzetu_mies/30
def postep_celow(kurs, fakty) -> list    # fakty: {kpi: wartość}; światło na cel; kierunek min = co najmniej, max = co najwyżej
```

## reguly.py i kontrola.py

Reguła = funkcja `(ctx) -> Wynik | None` z metadanymi. `ctx` buduje `kontrola.kontekst(rejestr_dane, profil, kurs, teraz)`:
`{"teraz", "dane", "profil", "kurs", "progi", "limit_dzienny", "stan": stan_kampanii(teraz)}`.

Wynik: `{"id","nazwa","swiatlo":"zielone|zolte|czerwone|brak_danych","wniosek": zdanie,"dowody":[zdania z liczbami],
"nastepny_krok": zdanie,"zrodlo":"plik wiedzy i reguła, np. wiedza/zasady-meta.md, reguła 19","liczby":{...}}`

Reguły obowiązkowe (id, warunek, źródło):
1. `kanal_wylaczony`: kampania z `daje_kontakty`, która w 7 dniach przed wyłączeniem dała ≥1 kontakt (leady z jej
   `kampania` albo migawki z rozmowy/zgloszenia > 0), została wyłączona; od wyłączenia do ponownego włączenia (albo teraz)
   minęły ≥ `dni_bez_kontaktu` dni, nowych kontaktów 0, a inne kampanie wydawały → przyczyna braku kontaktów. Nadal
   wyłączona: 🔴; włączona ponownie w ostatnich 7 dniach: 🟡 („przyczyna przerwy, obserwuj”). Wniosek podaje nazwę,
   chwilę wyłączenia (`10.12 21:30`) i liczbę dni. Źródło: wiedza/zasady-rynku.md (Czego nie robić 1), zasady-meta.md reg. 3 i 19.
2. `koszt_kontaktu`: per kampania z celem kontaktowym: koszt kontaktu (narastająco od startu, inaczej suma migawek
   rozłącznych) > `mnoznik_kosztu` × próg (zgloszenia → `koszt_zgloszenia`, rozmowy → `koszt_rozmowy`) przy wydatkach
   > `min_wydatki_oceny` → 🔴 „zmiana”; > 3× i brak kontaktów → 🔴 z „można wyłączyć przed 7 dniami” (reg. 19).
   Kontakty 0 i wydatki > próg × mnoznik → 🔴. Wniosek: „Formularz - Cisza: 112 zł za 1 zgłoszenie, cel 25 zł”.
3. `brak_kontaktow`: 0 nowych kontaktów przez ≥ `dni_bez_kontaktu` dni, a wydatki w tym czasie > 0 → 🔴.
4. `suma_budzetow`: suma `budzet_dzienny` kampanii `wl` teraz > `limit_dzienny` → 🟡 (≤ 20% ponad) albo 🔴 (> 20%);
   dowody: lista kampanii z budżetami, suma, limit, miesięcznie ×30.
5. `strona_docelowa`: kampania z celem kliknięcia (albo migawki z `wyswietlenia_strony`): wyświetlenia strony /
   kliknięcia < `strona_docelowa_proc` % → 🟡 (< 50%) albo 🔴 (< 25%); dowody z okresem i liczbami (48 ze 157 = 31%).
6. `termin_w_odpowiedzi`: leady ze źródłem rozmowa/komentarz z `odpowiedz_termin` znanym: udział z terminem
   < `termin_w_odpowiedzi_proc` → 🔴, gdy < 50%; 🟡 poniżej progu. Wniosek „0 z 12 rozmów z terminem w pierwszej odpowiedzi:
   problem domknięcia”. Źródło: zasady-sprzedaz.md reg. 4, zasady-rynku.md zasada 2.
7. `przerwa_tresci`: największa przerwa między kolejnymi treściami w ostatnich 14 dniach albo od ostatniej do teraz
   > `przerwa_tresci_dni` → 🟡 (🔴 > 2× próg).
8. `czas_odpowiedzi`: mediana (pierwsza_odpowiedz − pierwszy_kontakt) w minutach > próg → 🟡, > 60 min → 🔴.
9. `lejek`: zapytania → oględziny < `zapytanie_ogledziny_proc` % (przy ≥ 5 zapytaniach) → 🔴 < połowa progu, inaczej 🟡.
10. `rozproszenie`: więcej niż 1 kampania z celem kontaktowym albo więcej niż 2 różne `przekaz` wśród włączonych → 🟡
   (zasady-meta.md reg. 5, zasady-rynku.md Czego nie robić 6).
11. `wlaczona_bez_emisji`: kampania `wl` z budżetem > 0, od włączenia ≥ 4 h, a ostatnie migawki 0 zł → 🟡.
12. `czeste_zmiany`: ≥ 3 zdarzenia budżetu/stanu tej samej kampanii w 7 dniach albo zmiana budżetu > 20% → 🟡
   (zasady-meta.md reg. 7).
Reguła bez potrzebnych danych zwraca `brak_danych` z jednym zdaniem, czego brakuje. Liczby w tekstach jak w Polsce:
„112 zł”, „31%”, przecinek dziesiętny.

```python
REGULY: list   # funkcje z atrybutami id, nazwa, zrodlo
def ocen(ctx) -> list[Wynik]
# kontrola.py
def kontekst(dane, profil, kurs, teraz) -> dict
def uruchom(dane, profil, kurs, teraz) -> {"teraz","swiatlo","nastepny_krok","wyniki":[...],"liczby":{...}}
   # swiatlo = najgorsze z wyników; nastepny_krok = krok pierwszej czerwonej (kolejność REGULY), inaczej żółtej
def raport_md(wynik, projekt_nazwa) -> str     # układ: ## Stan (światło, następny krok) / ## Czerwone / ## Żółte /
                                               # ## Zielone / ## Brak danych; każdy punkt z dowodami i źródłem
def zapisz_raport(folder, wynik, nazwa) -> sciezka   # marketing/raporty/kontrola-RRRR-MM-DD.md, nadpisuje ten dzień
```

## dokumenty.py
```python
def lista(folder) -> [{"sciezka":"marketing/dokumenty/rynek/00-OCENA-RYNKU.md","tytul","grupa","stan":"RRRR-MM-DD"|null,
                       "rozmiar","prywatny":false}]
def wiedza() -> [ta sama postać dla dashboard/marketing/wiedza/*.md, grupa "Wiedza ogólna"]
def czytaj_wiedze(nazwa) -> tekst|None        # tylko pliki z wiedza/, bez ../
def stan_z_tekstu(tekst) -> "RRRR-MM-DD"|None  # „Stan na 15.12.2026”, „Aktualizacja: 15.12.2026”, „raport 15.12.2026”,
                                                # „stan: 2026-12-15”; inaczej None
```
Grupa = nazwa podkatalogu w `marketing/dokumenty/` (np. `rynek`, `meta`, `plany`, `audyt`, `partnerstwa`).
Plik `marketing/dokumenty/INDEKS.md` opisuje dokumenty i datę stanu każdego (tabela: plik, co, stan, źródło).

## orkiestrator.py
`modele.json`: `{"glowny": "claude-fable-5-2", "effort": "high", "zapasowe": ["claude-opus-5-5"],
"modele": [{"id","nazwa","dostawca":"claude|codex|inny","effort":["low","medium","high"],"uwagi"}]}`.
Model nieznany (np. „Astra”) można dopisać w panelu; brak dostępu = pomijany z komunikatem.
```python
def modele() -> dict; def zapisz_modele(dane) -> (kod, blad)
def wybierz_model(konf, limity) -> {"model","effort","dlaczego"}   # główny, chyba że limit/niedostępny → zapasowy
def polecenie(konf_wybor, prompt) -> list[str]   # claude -p --model M --effort E --fallback-model Z, bez narzędzi zapisu
def prompt(projekt, wynik_kontroli, kurs, podsumowanie) -> str      # bez danych osób
def analizuj(pid, ...) -> {"model","nastepny_krok","analiza","propozycje":[{"tytul","kto":"ty|agent","dlaczego"}]}
```
Orkiestrator tylko proponuje. Nie zakłada zadań, nie pisze do nikogo, nie zmienia reklam. Wynik zapisuje do
`marketing/raporty/orkiestrator-RRRR-MM-DD.md`. Bez modelu (limit, brak CLI) zwraca wynik kontroli z regułami.

## api.py (wpięcie w server.py jak wyniki.py)
GET (zwracają `(kod, dict)`):
- `/api/marketing?project=pid` → `{"profil","kurs","wersja","kontrola": uruchom(...),"podsumowanie","modele"}`
- `/api/marketing/rejestr?project=pid` → cały rejestr (zdarzenia, migawki, leady bez danych osób, decyzje, treści)
- `/api/marketing/dokumenty?project=pid` → `{"dokumenty": lista(folder), "wiedza": wiedza()}`
- `/api/marketing/wiedza?nazwa=zasady-meta.md` → `{"tekst"}`
POST (słownik `writes()`; `(kod, blad[, dodatki])`):
- `/api/marketing/wpis` `{"project","rodzaj","wpis"}`, `/api/marketing/wpis/zmien` `{"project","rodzaj","id","zmiany"}`,
  `/api/marketing/wpis/usun`, `/api/marketing/profil` `{"project","dane","wersja"}`, `/api/marketing/kurs` (j.w.),
  `/api/marketing/kontrola` `{"project"}` (uruchamia i zapisuje raport), `/api/marketing/orkiestrator` `{"project"}`,
  `/api/marketing/modele` `{"dane"}`, `/api/marketing/import-wskaznikow` `{"project","csv"}`.
Do `/api/data` trafia najwyżej `marketing: {pid: {"swiatlo","nastepny_krok"}}`.

## Runda 2 (16.12, po weryfikacji): nowe pola i zasady

- Lead: `ostatnia_wiadomosc` (kiedy|null, chwila ostatniej wiadomości w rozmowie), `kolej` (`wlasciciel` = czeka na odpowiedź studia,
  `klient` = studio odpisało, czeka klient | null), `szkic` (bool|null: przygotowany szkic odpowiedzi czeka na wysłanie przez właściciela).
- Migawka: `kod` (tekst|null, kod reklamy np. „F1”; importer bierze go z początku nazwy „F1 Drzwi od 1590”), `opinie` (liczba|null,
  łączna liczba opinii, poziom `konto`, obiekt np. „Wizytówka Google”).
- Kampania: nazwa unikalna w projekcie (bez względu na kanał); powtórzona nazwa = 400.
- Kurs: `martwe_okresy`: `[{"od","do","nazwa"}]` (np. święta 24-27.12), `etap_spotkania` (tekst, domyślnie „oględziny”: nazwa etapu
  `ogledziny` w tekstach dla właściciela).
- Czas: `wspolne.teraz()` = czas polski (`Europe/Warsaw`, bez strefy w wyniku). Liczby: tylko skończone (`math.isfinite`).
- Rejestr: uszkodzony plik nie jest nadpisywany (zapis odmawia, kod 500, kopia `.bad`); zapis z `mkstemp` + `fcntl.flock` na `rejestr.lock`.
- Kontrola: KPI celów liczone tylko w okresie kursu (`od` … `teraz`); etap leada na chwilę `teraz` z historii `etapy`;
  „następny krok” według wpływu, nie kolejności listy (patrz reguly.py PRIORYTET), z uwzględnieniem otwartych decyzji (`sprawdzic_po`)
  i kamieni kursu (obiekt z otwartą decyzją: krok odsyła do jej daty zamiast pytać ponownie).

## Runda 3 (16.12, weryfikacja końcowa): nowe pola i zasady

- Lead: `nastepny_kontakt` (kiedy|null): uzgodniona data następnego kontaktu (np. klient pisze „po nowym roku” → `2027-01-02`).
  Nie wcześniej niż `pierwszy_kontakt` (inaczej 400). Do tej chwili lead nie trafia do list „do zrobienia” (follow_up,
  krok termin_w_odpowiedzi, martwy_okres); liczniki historyczne (np. „0 z 13”) go liczą. Teksty wspominają go osobno: „#3: kontakt 2.01”.
  Gdy data minie, rytm prób liczy się od niej.
- Zdarzenie: `na_prosbe` (bool|null): zmianę zrobił agent na wyraźną prośbę właściciela. Dla `kto` = `właściciel` tylko `null`
  (inna wartość = 400). Reguła `zmiany_agenta`: zmiany agenta bez `na_prosbe: true` → 🟡; z `na_prosbe: true` → informacja w
  dowodach (zielone, gdy innych brak).
- follow_up: kolejność leadów w krokach (`reguly.kolejnosc_leadow`): etap (wycena i termin przed zapytaniem; oględziny i zadatek
  wyżej), potem `wartosc` malejąco, potem najnowsza `ostatnia_wiadomosc`. Krok podaje termin: „dziś”, a przy kontroli od 18:00
  „jutro do 10:00”, gdy próba jest zaległa. `liczby.kolejnosc` = lista id w tej kolejności, `liczby.termin_wyslania`.
  Pola bez historii (`kolej`, `ostatnia_wiadomosc`, `szkic`) przy kontroli wcześniejszej niż ostatni wpis rejestru: dowód
  „Stan rozmów z dnia ostatniego wpisu rejestru (<data>)”; lead, którego etap zmienił się po `teraz` (np. stracony później),
  nie jest „bez kolei”.
- koszt_kontaktu przy otwartej decyzji: prognoza (`reguly.prognoza_progu`), kiedy wydatki od ostatniej zmiany budżetu albo
  włączenia osiągną próg oceny = max(`mnoznik_kosztu` × próg kosztu, `min_wydatki_oceny`) przy obecnym budżecie dziennym
  („przy 15 zł dziennie próg oceny 50 zł wypada ok. 18.12; decyzja z 15.12, ocena 21.12”). `liczby`: `od_zmiany`,
  `wydane_od_zmiany`, `prog_oceny`, `prog_oceny_dnia`.
- Listy w tekstach: obcięta lista zawsze z dopiskiem „i N innych” (`reguly.lista_tekst`, `lista_id`); obcięte dowody kończy
  wiersz „I N innych … (lista obcięta).”.
- Daty wpisów z samym dniem (treści, koniec kampanii z planu): w tekstach sam dzień („10.12”), nigdy następna północ („11.12”)
  ani godzina chwili raportu (`reguly.dzien_wpisu`). Do obliczeń nadal koniec dnia.
- Sumy wydatków (brak_kontaktow, koszt_klienta, kanal_wylaczony): gdy kampania z budżetem była włączona ponad 12 h okresu bez
  migawek wydatków, dowód dostaje „suma niepełna: brak migawek dla <kampanie>” (`reguly.luki_migawek`).
- Źródła: przerwa_tresci = „próg z kursu (przerwa_tresci_dni)” (wiedza ogólna nie podaje progu przerwy); martwy_okres =
  `wiedza/meta-jak-to-dziala.md, sekcja 3 pkt 5`. Źródło reguły zaczyna się od `wiedza/` albo `próg z kursu`.

## Runda 4 (16.12, prośba właściciela): kontrola decyzji, kierunek w czasie, rynek

Cel właściciela: wiedzieć o każdej decyzji i o tym, w którą stronę idzie marketing; marketing ma trzymać się wiedzy
(teorii) i reagować na rynek (konkurencja, virale). Silnik nadal tylko proponuje i informuje: nic nie wysyła klientom ani
konkurencji, z Meta, Google i stron konkurencji tylko czyta, niczego nie włącza ani nie zmienia w reklamach.

### Nowe rodzaje w rejestrze (`RODZAJE` += `propozycje`, `konkurencja`)

**Propozycja** (prefiks `p`): `{"id","kiedy","zrodlo_prop":"kontrola|orkiestrator|konkurencja|viral|reczna","regula": id|null,
"obiekt": nazwa kampanii albo tekst|null,"klucz": tekst (do odróżniania powtórek),"co": zdanie (co zrobić),
"dlaczego_teoria": "wiedza/plik.md, reguła/sekcja: zdanie" (zawsze z odwołaniem do wiedzy albo „próg z kursu”),
"dlaczego_rynek": zdanie z liczbami z rejestru,"oczekiwany_efekt","miernik": "kontakty|koszt_kontaktu|wydane|zasieg|
ogledziny|klienci|inne","stan":"czeka|przyjeta|odrzucona|wygasla","odpowiedz_kiedy": kiedy|null,"decyzja": id|null,
"powod_odrzucenia": tekst|null,"zrodlo","uwagi"}`.
Propozycja nigdy niczego nie wykonuje. `klucz` = `regula + "|" + obiekt` (małe litery); nowa propozycja z tym samym kluczem,
gdy poprzednia `czeka`, nie powstaje (aktualizuje się `dlaczego_rynek` i `kiedy`). Propozycja, której reguła jest już zielona
albo której obiekt ma otwartą decyzję (`sprawdzic_po` w przyszłości), przechodzi w `wygasla` przy następnej kontroli.

**Obserwacja konkurencji** (prefiks `o`; `k` mają kampanie): `{"id","kiedy","firma","kanal":"meta_reklamy|facebook|instagram|tiktok|youtube|
google|strona|inne","co":"reklama|post|film|oferta|cena|promocja|usluga|opinie|inne","opis": krótko (do 300 znaków),
"surowe": tekst z publicznego źródła (do 4000 znaków),"link": url|null,"liczby": {"reakcje","komentarze","udostepnienia",
"wyswietlenia","opinie","ocena"} (wartości liczba|null)|null,"zbieranie": "RRRR-MM-DD"|null (null = wpis ręczny),
"zrodlo","uwagi"}`. Walidacja w `konkurencja.waliduj_wpis(wpis) -> (wpis, blad)` (rejestr woła ją leniwie). Telefony
w `opis`/`surowe` są zamieniane na „[telefon]” (nie odrzucane); imion i nazwisk autorów opinii zbieranie nie zapisuje.
`firma` musi być na liście `profil.konkurenci[].nazwa` albo wpis ręczny. Duplikat (ta sama firma + link, albo ta sama firma
+ kanał + opis) nie powstaje: `dodaj` zwraca 200 z istniejącym wpisem i `"duplikat": true` w liczbach zbierania.

**Decyzja** (rozszerzenie, pola opcjonalne): `"propozycja": id|null`, `"obiekt": tekst|null`, `"miernik"` jak w propozycji,
`"zgodnosc": [{"zasada","zrodlo","uwaga"}]` (wyliczane przy zapisie przez `decyzje.zgodnosc`, nie wpisywane ręcznie),
`"ocena": {"kiedy","swiatlo":"zielone|zolte|czerwone|za_wczesnie|brak_danych","zdanie","przed":{},"po":{}}|null`
(wyliczane, zapisywane po `sprawdzic_po`). Odrzucenie propozycji też jest decyzją: `co` = „Nie robić: …”, `dlaczego` =
powód właściciela.

**Profil**: `"konkurenci": [{"nazwa","strona","facebook","instagram","tiktok","youtube","google","uslugi","uwagi"}]`
(adresy publiczne albo null), `"marza_proc": liczba|null` (do szacunku zysku; null = pokazujemy przychód minus koszt reklamy).
**Kurs**: `"harmonogram": {"kontrola": ["07:00","15:00"], "analiza": "07:15"|null, "konkurencja": {"dzien": "pon",
"godzina": "06:00"}|null, "powiadomienia": true}`; `"viral": {"mnoznik": 3, "okno_dni": 30, "min_punktow": 5, "min_wartosc": 500}`.
Brak pól = te wartości domyślne.

### decyzje.py (moduł „decyzje”)
```python
def propozycje_z_kontroli(dane, wynik_kontroli, teraz) -> (nowe:list[Propozycja], zmienione:list[id], wygasle:list[id])
    # z wyników czerwonych i żółtych z działaniem (nie „obserwuj”, nie brak_danych); bez zapisu, zapis robi wołający
def przyjmij(dane, id, teraz, zmiana_co=None, sprawdzic_po=None) -> (decyzja, propozycja)   # decyzja kto=właściciel
def odrzuc(dane, id, teraz, powod) -> (decyzja, propozycja)
def zgodnosc(decyzja, ctx) -> list   # zasady wiedzy i właściciela: zmiana budżetu > 20% (zasady-meta reg. 7), suma > limit,
                                     # nowa kampania przy rozproszeniu, rabat/gratis/darmowe poza wyjątkami z profil.zasady_wlasciciela,
                                     # wyłączenie kanału, który dawał kontakty, decyzja w martwym okresie
def ocena_decyzji(dane, decyzja, teraz, okno_dni=7) -> Ocena   # miernik przed i po (okno przed `kiedy` i po), światło:
                                     # poprawa = zielone, bez zmiany = żółte, pogorszenie = czerwone, przed sprawdzic_po = za_wczesnie
def historia_wpis(wynik_kontroli, postep_celow, teraz) -> dict   # {"kiedy","swiatlo","licz":{"czerwone","zolte","zielone",
                                     # "brak_danych"},"reguly":{id: swiatlo},"cele":{id: wartość}}
def kierunek(historia:list, teraz, dni=7) -> {"trend":"lepiej|gorzej|bez_zmian|za_malo_danych","zdanie","zmiany":[
                                     # {"regula","z","na"}],"punkty":[{"dzien","czerwone","zolte","zielone"}]}
```
Historia kontroli: `PANEL_MARKETING_DIR/<pid>/historia-kontroli.jsonl` (0600, jeden wiersz na kontrolę, najwyżej 2000 wierszy).

### konkurencja.py i virale.py (moduł „rynek”)
```python
# konkurencja.py
def waliduj_wpis(w) -> (wpis, blad)
def prompt_zbierania(profil, ostatnie:list) -> str     # po polsku; tylko publiczne strony; wynik wyłącznie JSON
def polecenie_zbierania(wybor_modelu, prompt) -> list[str]   # claude -p, narzędzia tylko WebFetch i WebSearch
                                     # (--allowedTools "WebFetch WebSearch", --disallowedTools reszta, --strict-mcp-config)
def parsuj_wynik(tekst, profil, teraz) -> list[Obserwacja]   # odrzuca firmy spoza listy, przycina, czyści telefony
def zbierz(pid, profil, rejestr, teraz, uruchom=None) -> {"nowe":n,"duplikaty":n,"blad":tekst|null,"model"}
def zmiany(dane, od) -> [{"firma","wpisy":[id],"zdanie"}]   # co nowego od chwili `od`
# virale.py
def wykryj(dane, kurs, teraz, folder=None) -> list[Viral]   # własne: migawki poziom post/reklama i wyniki postów projektu
                                     # (posty/*/wyniki.json, jeśli są); konkurencja: obserwacje z liczbami
# Viral: {"id": stały skrót,"kto":"my|konkurencja","firma"|null,"kiedy","gdzie": kanał,"co": tytuł/opis,"link",
#   "liczby":{...},"mediana": liczba,"mnoznik": liczba,"skutek": {"kontakty","leady":[id],"ogledziny","klienci",
#   "przychod","koszt_reklamy","wynik","zysk_szac"|null,"okno":"7 dni po"}|null,"zdanie"}
```
Viral = wartość (zasięg, inaczej wyświetlenia) ≥ `mnoznik` × mediana tego samego kanału z `okno_dni`, przy ≥ `min_punktow`
punktach i wartości ≥ `min_wartosc`; mniej punktów = brak wykrycia (nie zgadujemy). Skutek własnego virala: leady z `pierwszy_kontakt` w 7 dniach po,
z tego samego kanału (albo kampanii/kodu), przychód = suma `wartosc` leadów na etapie zadatek/klient, wynik = przychód
minus koszt reklamy obiektu, `zysk_szac` = przychód × marza_proc/100 minus koszt reklamy (tylko gdy marza_proc).

### harmonogram.py i api.py (moduł „harmonogram”)
- `harmonogram.Harmonogram(get_projekty, notify, teraz=None).start()`: wątek, co 60 s; czas polski. Projekty z
  `marketing/profil.json`, aktywne (nie wstrzymane, nie wyłączone, nie przykładowe). Zadania: kontrola o godzinach z
  `kurs.harmonogram.kontrola` (zapis raportu, historia, propozycje, ocena decyzji po `sprawdzic_po`), analiza modelem o
  `analiza` (gdy CLI dostępne), zbieranie konkurencji w dniu i godzinie z `konkurencja`. Stan
  `PANEL_MARKETING_DIR/<pid>/harmonogram.json` (ostatnie uruchomienia; po restarcie zaległe zadanie z tego samego dnia
  rusza raz). Start z `server.py` obok `get_meta_analiza().start()`, nie przy imporcie (testy go nie uruchamiają).
- Powiadomienie ntfy (jedno na projekt po każdej kontroli z harmonogramu, tylko gdy coś się zmieniło), link `#marketing`:
  „Marketing <projekt>: kierunek gorzej (czerwone 6 → 7: koszt kontaktu). 2 nowe propozycje do decyzji. Decyzja z 15.12
  oceniona: zadziałała.” Także: każda nowa decyzja w rejestrze (od dowolnego autora) trafia do najbliższego powiadomienia
  („Nowe decyzje: …”). Bez danych osób, bez kwot leadów. Powiadomienie przez `get_agents()._send_ntfy(text, link)`.
- Nowe GET: `/api/marketing/decyzje?project=` → `{"propozycje":[...],"decyzje":[... z ocena i zgodnosc],"kierunek":
  kierunek(...),"harmonogram":{"ostatnie":{...},"nastepne":{...}}}`; `/api/marketing/rynek?project=` →
  `{"konkurenci":[...],"obserwacje":[... bez pola surowe; surowe przez /api/marketing/obserwacja?project=&id=],
  "zmiany": zmiany(od ostatniego zbierania),"virale": wykryj(...),"zbieranie":{"ostatnie","nastepne","stan"}}`.
- Nowe POST: `/api/marketing/propozycja/przyjmij` `{"project","id","co"?,"sprawdzic_po"?}`, `/propozycja/odrzuc`
  `{"project","id","powod"}`, `/konkurencja/zbierz` `{"project"}` (202, w tle), `/harmonogram` `{"project","dane"}`
  (zapis do kurs.harmonogram przez kurs.zapisz z wersją).
- `/api/data` `marketing[pid]` += `"propozycje_czeka": n`, `"kierunek": "lepiej|gorzej|bez_zmian|za_malo_danych"`.

### Panel (moduł „ui”, `dashboard/panel.html`)
Podzakładki silnika: Kierunek, **Decyzje**, **Rynek**, Rejestr, Plan, Dokumenty (zamiast osobnych Konkurencja i Virale:
mniej widoków).
- Kierunek: na górze „Kierunek w czasie” (zdanie trendu + mały wykres liczby czerwonych/żółtych/zielonych z dni) i
  „Propozycje do decyzji” (karta: co, dlaczego według wiedzy, dlaczego według rynku, oczekiwany efekt; przyciski Przyjmij,
  Zmień i przyjmij, Odrzuć z powodem). Pod spodem harmonogram: ostatnia i następna kontrola, analiza, zbieranie.
- Decyzje: wszystkie decyzje od najnowszej (także odrzucone propozycje): co, kto, kiedy, dlaczego, zgodność z wiedzą
  (ostrzeżenia), ocena przed/po ze światłem, „sprawdzić po”.
- Rynek: „Co nowego u konkurencji” (zmiany od ostatniego zbierania), oś czasu obserwacji z filtrem firmy i rodzaju,
  surowy tekst po rozwinięciu, link; „Virale” (karty: co, gdzie, kiedy, liczby, mnożnik ponad medianę, skutek i wynik);
  przycisk „Zbierz teraz”.
- Asystent: przy `propozycje_czeka` > 0 wiersz „Marketing: N propozycji do decyzji (<projekt>)” prowadzący do Kierunku
  (wzór: istniejący wiersz „Marketing: brakuje grafik …”).

## Runda 5 (16.12, po weryfikacji rundy 4): mniej, trafniej, rynek w propozycjach

**Propozycje (decyzje.py, reguly.py):**
- Grupy działań: propozycje z reguł o tym samym działaniu łączą się w jedną (pole `reguly`: lista id). Grupy:
  `domkniecie` = follow_up, termin_w_odpowiedzi, lejek, koszt_klienta, czas_odpowiedzi, martwy_okres;
  `budzet` = suma_budzetow, rozproszenie, czeste_zmiany; `kanal` = kanal_wylaczony, brak_kontaktow; reszta osobno.
  `klucz` = grupa (albo reguła) + obiekt. Treść `co` bierze krok reguły o najwyższym PRIORYTECIE w grupie.
- Przed zapisem każda propozycja przechodzi przez `zgodnosc` (jak decyzja); propozycja z ostrzeżeniem o złamaniu zasady
  właściciela nie powstaje, inne ostrzeżenia trafiają do pola `zgodnosc` propozycji. Sprzeczność z inną czekającą
  (włącz/wyłącz albo zwiększ/zmniejsz ten sam obiekt, „zostaw jedną kampanię X” przy „włącz Y”) = zostaje ta o wyższym
  priorytecie, druga nie powstaje. `rozproszenie` wskazuje do zostawienia kampanię zgodną z wiedzą (wiadomości przed
  formularzem: zasady-rynku zasada 4, meta-jak-to-dziala 3.2), nie tę, która akurat jest włączona.
- Bez propozycji: żółte `suma_budzetow` (≤ 20% ponad), `wlaczona_bez_emisji` przed 24 h od włączenia.
- Pole `priorytet` (1 = najważniejsza); `stan` `czeka` mają najwyżej 3 propozycje, kolejne dostają stan `kolejka`
  (wchodzą, gdy zwolni się miejsce). Wygasanie: `czeka`/`kolejka` starsze niż 7 dni → `wygasla` z `uwagi` „bez decyzji”.
- Pole propozycji `ocena_po` (kiedy|null) zapisywane w rejestrze (prognoza progu oceny z reguły).
- Rynek: `konkurencja.propozycje_z_rynku(dane, profil, kurs, teraz, od)` i `virale.propozycje_z_viralow(virale, profil,
  teraz)` zwracają propozycje (bez id) w tym samym kształcie, `zrodlo_prop` `konkurencja`/`viral`, z odwołaniem do wiedzy;
  nigdy rabat ani gratis w odpowiedzi na promocję konkurencji (zasada właściciela); harmonogram łączy je z propozycjami
  kontroli przed zapisem (te same zasady: zgodność, sprzeczności, limit 3).

**Decyzje (decyzje.py):**
- Pole `wykonanie`: `{"stan":"czeka|wykonana|niewykonana","kiedy","zrodlo":"rejestr|wlasciciel"}`. Decyzja o kampanii
  (stan, budżet) jest `wykonana`, gdy w rejestrze jest zdarzenie na tym obiekcie po `kiedy` zgodne z decyzją; inne
  oznacza właściciel w panelu. Ocena „zadziałała/nie” tylko dla `wykonana`; `czeka` po terminie → światło `zolte`
  „Nie wiem, czy wykonana”.
- Ocena: liczy tylko leady wymienione w decyzji (`#N` w `co`) albo z obiektu decyzji; bez obiektu i numerów: całość z
  dopiskiem „cały marketing”. Minimalna próba: co najmniej 3 zdarzenia miernika w sumie przed+po albo zmiana ≥ 50%;
  inaczej `zolte` „Za mało danych, by ocenić”. Decyzje bez `sprawdzic_po` oceniane po `kiedy` + 7 dni.
  `zapisz_oceny` zapisuje tylko zmienione oceny (porównanie bez `kiedy`), jedną transakcją.
- Zgodność: kampania rozpoznawana także po słowie przekazu (np. „elastomer”), „promowanie/promowany” = boost
  (zasady-meta reg. 17); ostrzeżenie o sumie budżetów tylko dla decyzji, która sumę podnosi; zmiany w procentach;
  wyjątek z zasad właściciela z warunkiem („bez łączenia z pakietami”) nie obejmuje decyzji, która ten warunek łamie;
  decyzja, w której agent/silnik pisze do klientów albo zmienia reklamy bez prośby właściciela = ostrzeżenie (zasady 1 i 4).
- Kierunek: `kierunek(historia, teraz, dni=7, kurs=None)` liczy trend z celów kursu (`cele` w historii: kontakty,
  koszt kontaktu, oględziny, klienci; wartość teraz vs 7 dni temu z kierunkiem min/max); pole `cele`:
  `[{"id","nazwa","teraz","wczesniej","zmiana":"lepiej|gorzej|bez_zmian"}]`; światła reguł jako drugi wiersz
  (`zdanie_reguly`). `zmiany` z `z` = null dla reguły, której wcześniej nie było (tekst „nowe”).

**Rynek (konkurencja.py, virale.py):**
- Obserwacja: `ceny: [{"usluga","cena_od"}]|null` i `aktywna_od: kiedy|null` (start reklamy). `porownanie_cen(dane,
  profil)` → `[{"usluga","nasza_cena","konkurenci":[{"firma","cena_od","kiedy"}]}]` (ostatnia cena każdej firmy).
- `profil.konkurenci[].priorytet`: `wysoki` (wygłuszanie: co tydzień) | `zwykly` (co 4 tygodnie); `zbierz` w danym
  przebiegu bierze firmy należne; prompt mówi wprost, że FB/IG/TikTok/Ad Library mogą wymagać logowania: wtedy zapisz,
  że nie było dostępu, bez zgadywania.
- Virale: mediana osobno dla formatu (rolka/film vs zdjęcie/karuzela, z `wyniki.json` `kind`); karta ma `jak`:
  `{"format","temat","dlugosc_s","godzina","hak"}` (z danych, null gdy brak); skutek bez dopasowanych leadów =
  `"przypisanie": "brak"` i zdanie „Nie da się przypisać leadów do tego posta (brak kodu albo źródła)” zamiast 0 zł.

**Harmonogram i API (harmonogram.py, api.py):**
- Powiadomienie: najważniejsza propozycja z treścią (do 120 znaków), liczba pozostałych; nowe decyzje z `kto`;
  oceny tylko przy zmianie światła (brak danych raz); zmiany u konkurencji i nowe virale (po jednym zdaniu); listy
  skrócone („i N innych”). Raz w tygodniu (poniedziałek po kontroli 7:00) podsumowanie tygodnia: wynik celów vs
  poprzedni tydzień, decyzje tygodnia (kto, ocena), konkurencja; też plik `marketing/raporty/tydzien-RRRR-MM-DD.md`.
- Oceny jedną transakcją (`decyzje.zapisz_oceny`), bez zapisu niezmienionych; nic ciężkiego pod `_rlock` poza zapisem.
- Start harmonogramu: zapisane `w_toku` (konkurencja, analiza) → `przerwane`; `rynek_widok` `w_toku` tylko przy
  wpisie w pamięci procesu. `harmonogram.json` z `fcntl.flock` na `harmonogram.lock`.
- „Sprawdź teraz” zapisuje się w `ostatnie.kontrola` (`"tryb":"reczna"`).
- `/api/marketing/decyzje`: decyzje bez `zgodnosc` dostają ją wyliczoną przy odczycie (bez zapisu); propozycje z
  `priorytet`, `kolejka` osobno (`kolejka`: liczba). Nowy POST `/api/marketing/decyzja/wykonanie`
  `{"project","id","stan":"wykonana|niewykonana"}`. `/api/marketing/rynek` += `ceny: porownanie_cen(...)`.
  POST `/propozycja/odrzuc`: `powod` tylko tekst (inaczej 400).

## Runda 6 (16.12 wieczorem, uwagi właściciela po pierwszym użyciu)

Właściciel: „za dużo decyzji, nie wiem, co mam zrobić, a co dzieje się samo”; „panel ma sam decydować więcej”; „jasny cel,
kiedy jaki lead”; „w Rynku brak cen, a mamy raport z cenami; ma być ranking i co jest u nas słabe”; „czy na pewno pisać
ponownie do tych ludzi”. Zakazy bez zmian (nic do klientów, Meta/Google tylko odczyt, bez rabatów).

**A. Tryb decyzji (kurs `autonomia`: `"weto"` domyślnie | `"zgoda"`).**
- `weto`: silnik sam wybiera jedną konkretną decyzję w granicach zasad (budżet ≤ limit, bez rabatów, bez pisania do klientów,
  wiedza) i zapisuje ją jako propozycję w stanie `czeka_weto` z `weto_do` (domyślnie dziś 20:00, a po 18:00 jutro 12:00).
  Po `weto_do` bez weta propozycja sama staje się decyzją (`kto: "silnik"`, `przyjeta_auto: true`), z `wykonanie.stan = czeka`,
  gdy wymaga działania właściciela (reklamy, wiadomości), albo `wykonana`, gdy dotyczy tylko planu. Weto = odrzucenie z powodem.
- Treść ma być rozstrzygnięta, bez „zdecyduj, które…”: np. suma budżetów → „Wyłącz Formularz - Cisza (15 zł): koszt 4,5×
  celu; suma spadnie z 66 do 51 zł”; wybór według reguł (najpierw kampania bez kontaktów i najgorszy koszt, nigdy kanał, który
  daje kontakty; elastomer = decyzja właściciela z 15.12, nie ruszać bez niego → wtedy pytanie, nie decyzja).
- Lista „Do zrobienia przez Ciebie” = decyzje z `wykonanie.stan = czeka` (konkretna czynność, gdzie, do kiedy) + wiadomości do
  leadów. Wszystko inne panel robi sam (oceny, kontrole, historia) i tylko informuje.
- `zgoda` = jak w rundzie 5 (przyciski Przyjmij/Odrzuć).

**B. Plan dostaw leadów (`kurs.plan_leadow`, liczony gdy brak).** Tydzień po tygodniu w okresie kursu: oczekiwane rozmowy
(budżet kampanii kontaktowych / koszt rozmowy z ostatnich 14 dni, inaczej próg `koszt_rozmowy`), oględziny (× `zapytanie_ogledziny_proc`),
klienci (× 50%), z datą końca tygodnia, oraz „jest” z rejestru i światło. Funkcja `kurs.plan_leadow(kurs, dane, teraz)` →
`[{"od","do","rozmowy":{"plan","jest"},"ogledziny":{...},"klienci":{...},"swiatlo"}]` i zdanie „Do 23.12: 6-8 rozmów, 1-2
oględziny; jest 0 rozmów” (widełki ±25%). Cel okresu = suma tygodni zgodna z celami kursu.

**C. Kolejne próby kontaktu (reguła `follow_up`).** Lead ma `proby: [kiedy]` (wysłane wiadomości studia po pierwszej
odpowiedzi; wpisuje właściciel albo agent przy imporcie). Ciepły (auto + zakres albo cena podana): rytm 1, 3, 7, 14 dni,
najwyżej 4 próby. Zimny (bez auta, nie dostał ceny): jedna ostatnia wiadomość z ceną, potem po 7 dniach
propozycja „zamknąć jako stracony (brak odpowiedzi)”. Lead z odmową w rozmowie → `stracony` z powodem i nigdy w krokach.
Krok `follow_up` grupuje leady według tego, co mają dostać („#10, #11, #13, #14 nigdy nie dostali ceny: jedna wiadomość z ceną od
1 590 zł”; „#4, #5, #7: jedno przypomnienie, potem zamknąć”), bez „kolejne próby po 1, 3, 7 i 14 dniach” dla zimnych.

**D. Ceny rynku i ranking (Rynek).** Plik `szkice/shield-silent/marketing/ceny-rynku-2026-12-15.json` (z
`dokumenty/rynek/01-oferta-ceny-dostepnosc.md`, `firmy.csv`, `08-dossier-firm.md`): `{"stan":"2026-12-15","zrodlo",
"uslugi":[{"usluga","nasza_cena","nasza_uwaga","ceny":[{"firma","cena_od","netto":bool,"uwaga"}]}],"slabe":[{"obszar","my",
"rynek","zrodlo"}]}`. Import jednorazowy do rejestru jako obserwacje `konkurencja` (`co: "cena"`, `zbieranie: null`,
`zrodlo: "raport rynku 15.12.2026"`, `ceny`), firmy dopisane do `profil.konkurenci` (wszystkie 45, `priorytet` jak dotąd).
`konkurencja.ranking(dane, profil)` → per usługa: nasza cena, mediana, min, max, nasze miejsce („3. najtańszy z 4”), werdykt
(`za_tanio` < 0,8 mediany | `ponizej` | `w_medianie` ±10% | `powyzej` | `brak_ceny` = „niewidoczni”) i zdanie. „Co u nas słabe”:
lista z `slabe` (opinie 0, brak gwarancji na stronie, brak cen korekty/PPF, ceramika za tania itd., z liczbami i źródłem).

**E. Panel: co wymaga Ciebie.** Na górze Kierunku jedna sekcja „Do zrobienia przez Ciebie” (najwyżej 5 pozycji, z terminem)
i „Decyzje silnika do weta” (z `weto_do`); reszta pod „Co silnik zrobił sam” (zwinięte). W Decyzjach przy każdej decyzji
jasno: „Ocena automatyczna 21.12, nic nie robisz” albo „Do wykonania przez Ciebie”. Przyciski Zmień/Usuń w Rejestrze tylko
po „Edytuj” (to poprawki danych, nie zadania). Plan dostaw leadów: tabela tygodni w Kierunku. Rynek: „Ranking cen” i
„Co u nas słabe”.

**Korekta właściciela (ważniejsza niż A i E) i wykonanie rundy 6.**
- Właściciel tylko decyduje: Tak albo Nie (Nie z powodem). Kierunek na górze: „Do Twojej decyzji” (najwyżej 5,
  `decyzje.LIMIT_CZEKA`), potem „Claude zdecyduje sam” (`czeka_weto` z `weto_do`, przycisk Nie), „Claude wykonuje”
  (`wykonanie.stan`: czeka, w_toku, wykonana, blad, czeka_na_maca, recznie) i „Plan dostaw leadów”. Właściciel nie
  oznacza wykonania (przyciski Wykonana i Nie wykonana usunięte z panelu; endpoint zostaje dla zgodności).
- Propozycja ma pole `dzialanie` {typ: wylacz|wlacz|budzet|wiadomosc|zamknij_lead|plan|kolejnosc|ocena|inne, obiekt,
  z, na, tresc} (`decyzje.rozstrzygnij`). Suma budżetów ponad limit: silnik wybiera kampanię
  (`wybierz_do_wylaczenia`: bez kontaktów w 14 dniach, największy wydatek, nigdy kontaktowa ani z otwartą decyzją
  właściciela) i pyta „Wyłączyć X (15 zł dziennie)? Suma spadnie z 66 do 51 zł.”.
- Weto (`kurs.autonomia`, domyślnie `weto`) tylko dla decyzji wewnętrznych (`decyzje.WEWNETRZNE`: plan, kolejnosc,
  ocena, zamknij_lead). Po `weto_do` `rozstrzygnij_weto` (w kontroli, przed propozycjami) zapisuje decyzję
  `kto: silnik`, `przyjeta_auto: true`, `wykonanie: wykonana` (źródło `silnik`) i sam zamyka leady w rejestrze.
  Reklamy i wiadomości do klientów zawsze Tak/Nie; po Tak `wykonanie.stan = czeka`.
- Wykonawcy nie ma: `decyzje.wykonaj_kolejke` to zaślepka (silnik tylko czyta Meta i Google, nic nie wysyła klientom).
- C: `reguly.nastepna_proba` (cena | proba | ostatnia | zamknij), krok follow_up grupuje leady; zamknięcia idą osobną
  propozycją `zamknij|leady` (weto).
- D: `konkurencja.ceny_rynku`, `ranking`, `slabe`, `import_raportu`; `api.import_cen_rynku` przy kontroli (raz na
  raport: obserwacje `co: cena`, firmy z firmy.csv do `profil.konkurenci`). GET /api/marketing/rynek: `ranking`,
  `slabe`, `raport_cen`. GET /api/marketing/decyzje: `autonomia`, `weto`, `plan_leadow`.
- E: Rejestr: Zmień i Usuń po „Edytuj dane”. Asystent: „Marketing: N do decyzji (projekt)”.
