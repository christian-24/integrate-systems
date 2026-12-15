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
