# Rozwój panelu na serwerze

Panel (IntegrateSystems) rozwija agent na serwerze, nie na Macu. Właściciel rozmawia z nim w aplikacji Claude:
na telefonie i w przeglądarce przez Remote Control (zakładka Code, sesja „Rozwój panelu”), na Macu także przez SSH.
Commit na gałęzi `rozwoj` wdraża się sam.

## Układ

| Co | Gdzie | Kto |
|----|-------|-----|
| Produkcja | `/home/panel/IntegrateSystems`, port 4801, https://2-29-181-133.sslip.io | użytkownik `panel`; agent jej nie zmienia |
| Kopia robocza | `/home/agent/rozwoj/IntegrateSystems`, gałąź `rozwoj` | użytkownik `agent` (sesje SSH i Claude) |
| Panel testowy | port 4802, https://test.2-29-181-133.sslip.io, dane przykładowe, bez agentów | `panel-testowy.service` jako `agent` |
| Sesja Claude na telefonie | `claude-zdalnie.service`: Remote Control w kopii roboczej, aplikacja Claude → Code → „Rozwój panelu” | użytkownik `agent` |
| Wdrożenie | `/usr/local/bin/wdroz-panel` | samo po commicie na `rozwoj` (`wdroz-panel-auto.path`, zapasowo co 5 min); ręcznie przycisk w panelu: Serwer → Rozwój panelu |

Instalacja i aktualizacja skryptów: `sudo bash uruchom/serwer/zainstaluj-rozwoj.sh` (w repozytorium produkcji).

## Zasady dla agenta w kopii roboczej

- Pracujesz tylko na gałęzi `rozwoj` w `/home/agent/rozwoj/IntegrateSystems`. Nie masz dostępu do GitHuba, sekretów
  (`/etc/integrate`), sudo ani produkcji (port 4801 zablokowany); tak ma zostać. Klucze SSH konta `agent` są w pliku
  roota `/etc/ssh/klucze-agenta`; nie dopisujesz kluczy.
- Przed pracą: `git fetch origin && git merge origin/main` (origin to repozytorium produkcji; trafiają tam też
  zmiany kart z serwera).
- Po zmianie: testy `cd dashboard/testy && python3 -m unittest discover -q`, potem
  restart panelu testowego `pkill -u agent -f '^/usr/bin/python3 dashboard/server.py'` (systemd uruchamia go
  ponownie po 3 s) i sprawdzenie na https://test.2-29-181-133.sslip.io (albo
  `curl -s http://127.0.0.1:4802/`). Hasło panelu testowego widzi właściciel w panelu.
- **Commit na `rozwoj` = wdrożenie na produkcję** (po ok. 20 s, gdy testy przejdą). Commitujesz tylko gotową,
  sprawdzoną zmianę (testy zielone, panel testowy obejrzany), opis po polsku: co i po co. Prace w toku trzymasz
  bez commita albo na innej gałęzi.
- Nie usuwasz funkcji panelu bez zgody właściciela. Zmiany w `uruchom/serwer/` (usługi, sudo, zapora) wymagają
  ponownej instalacji przez `ops` i decyzji właściciela.

## Co robi wdrożenie (automat i przycisk)

0. Automat pomija commit, którego wdrożenie już się nie udało; następny commit na `rozwoj` próbuje ponownie.
1. Testy na zatwierdzonym commicie gałęzi `rozwoj` (jako `agent`, w osobnej kopii).
1a. Agenci w trakcie pracy: wdrożenie czeka, aż skończą (najwyżej 30 min; stan „Czekam, aż agenci skończą pracę”),
   panel w tym czasie nie zaczyna nowych zadań. Potem wdraża i tak: uruchomienie przeżywa restart (nakładka usługi
   `panel-agenci.conf`, `KillMode=process`) albo panel po starcie je dokańcza (AGENCI.md, „Restart panelu”).
2. `git pull` produkcji, scalenie `rozwoj` do `main`.
3. Restart panelu, kontrola: `/api/data` odpowiada, strona pokazuje widok bez błędu JavaScript (Playwright).
4. Push `main` do GitHuba.
5. Błąd w punkcie 3: produkcja wraca do poprzedniego commita (`git reset --keep`, zmiany kart na dysku zostają),
   panel startuje ponownie, właściciel dostaje powiadomienie. Dziennik: panel, Serwer → Rozwój panelu.
6. Postęp w panelu: pasek „Wdrożenie: …” nad każdym widokiem (czeka na start, testy w toku, czeka na agentów,
   scalanie i restart, gotowe, nieudane z liczbą testów). Źródło: pole `deploy.progress` w `/api/data`
   (`server.deploy_progress`), liczone z `stan.json` i `ostatnie.log` w katalogu wdrożenia. Przy nieudanych testach
   Serwer → Rozwój panelu pokazuje nazwy testów i komunikat błędu z dziennika (bez sekretów).
7. Liczba testów i szacunek: testy biegną przez `uruchom/serwer/testy_postep.py` z testowanego commita (wyjście jak
   `unittest discover -q`), który liczy testy przed startem i co kilka sekund zapisuje „N z M, błędów K, ostatni plik”.
   Skrypt wdrożenia przepisuje to do `stan.json` (pola `stage`, `stageAt`, `stages`, `tests`) i po każdym wdrożeniu
   dopisuje czasy etapów do `historia.json` (10 ostatnich). Panel pokazuje „Testy: 612 z 990, 0 błędów”, pasek
   postępu i „zostało ok. N min” (`server.deploy_estimate`); stary stan bez tych pól: sam etap i szacunek z historii.
   Zmiana skryptu działa po instalacji: `sudo install -m 755 uruchom/serwer/wdroz-panel.sh /usr/local/bin/wdroz-panel`
   (albo cały `zainstaluj-rozwoj.sh`).

## Wersje panelu

Numer wersji to kolejny numer commitu „Wdrożenie z gałęzi rozwoj (<sha>)” na gałęzi produkcji (pierwszy rodzic),
z datą commitu, np. „v44 · 30.11 19:27”. Panel liczy go przy starcie (`dashboard/wersje.py`) i trzyma w pamięci;
bez gita albo bez wdrożeń: „nieznana”. Zmiany wersji to tematy commitów, które weszły tym wdrożeniem, bez scaleń,
bez „Panel: zmiany z serwera”, „WIP” i commitów tylko w `szkice/` albo `raporty/`; grupa z „Obszar:” na początku
tematu albo z plików (panel.html, agents.py, server.py, standard/). Listy zmian 30 ostatnich wdrożeń są w
`uruchomienia/wersje.json` (liczone raz, potem z pliku). Widok: Serwer → Wersje (`#koszty?k=wersje`, `GET /api/wersje`),
numer w stopce menu, po wdrożeniu komunikat „Nowa wersja vN: K zmian”. Temat commita pisz więc „Obszar: co się
zmieniło”, po polsku; dopiski w nawiasach na końcu tematu lista pomija.

## Kontekst

Pamięć z rozmów na Macu: `~/.claude/projects/-home-agent-rozwoj-IntegrateSystems/memory/` (użytkownik `agent`).
Rozmowy z Maca (bez obrazów, klucze zamaskowane): `/home/agent/rozwoj/rozmowy-mac/`.

## Zlecenia w widoku Agenci

Panel na serwerze czyta katalog `/home/agent/rozwoj`. Ustaw `PANEL_ROZWOJ_DIR`, aby wskazać inny
katalog. Pusta wartość wyłącza odczyt. Na Macu i PC katalog trzeba wskazać jawnie.

- Nazwij plik `ZLECENIE-nazwa.md` i wpisz tytuł w pierwszym wierszu. Sam plik `.md` oznacza kolejkę.
- Gdy zlecenie rusza, panel rozpoznaje odpowiadający mu `ZLECENIE-nazwa.log` ze zdarzeniami JSON
  Claude lub Codex (po jednym na wiersz). Odczytuje istniejące pliki i sam nie zapisuje tam logów.
- Zdarzenie końca lub plik `ZLECENIE-nazwa.wynik.md` przenosi zlecenie do historii. Wynik otwiera się
  jako tekst. Po 15 minutach bez zapisu i bez zdarzenia końca stan jest nieznany.
- Panel musi mieć prawo odczytu tych plików i dostępu do katalogu. Odczytuje ostatnie 2 MiB logu.
  Jeśli w logu brakuje daty startu, karta podaje czas od pierwszej obserwacji logu.

## Sprzątanie kopii roboczych

Zlecenia pracują w kopiach `/home/agent/rozwoj/wt-*` (`git worktree add`). Usuwa je `dashboard/kopie_robocze.py`
w panelu testowym (jedyny panel z prawem zapisu w kopii roboczej agenta): minutę po starcie i co 15 minut.

- Kopia znika przez `git worktree remove` bez `--force`, potem `git worktree prune`; gałąź zostaje.
- Warunki: brak niezatwierdzonych zmian i plików nieśledzonych, HEAD jest przodkiem `rozwoj`, w kopii nic nie działa
  (proces z katalogiem bieżącym w kopii albo `claude -p`, `codex exec`, `dashboard/przebieg.py` ze ścieżką kopii),
  kopia nie jest zablokowana (`git worktree lock`).
- Gałąź z commitami po utworzeniu kopii, już scalona: kopia znika od razu. Kopia bez własnej pracy: po 1 dniu.
- Kopia zakończonego zlecenia (jest `ZLECENIE-<nazwa>.wynik.md` albo wynik zlecenia, które wymienia kopię), która
  zostaje przez zmiany albo brak scalenia: jeden dopisek „Kopia robocza wt-… zostaje: …” w tym wyniku (widok Agenci).
- Skrypt zlecenia po swoim `git merge` może usunąć kopię od razu: `python3 dashboard/kopie_robocze.py <ścieżka kopii>`
  (bez ścieżki: przegląd wszystkich kopii jak w panelu).

## Zmiany wyglądu: obowiązkowo na dużym zestawie

Dane przykładowe (`dashboard/przyklad`, 3 projekty) są za małe, żeby ocenić wygląd. Każdą zmianę wyglądu sprawdzasz
też na zestawie w skali produkcji (`dashboard/przyklad-duzy/zbuduj.py`: 10 projektów, 44 sprawy dla Ciebie, w tym
30 po terminie, tytuły ponad 100 znaków, nazwy z nawiasami, 12 publikacji w tygodniu, pytania z opcjami, zgody,
odbiory). Dane są syntetyczne, daty liczone od dziś.

```
python3 dashboard/przyklad-duzy/zbuduj.py /tmp/duzy
PANEL_REGISTRY=/tmp/duzy/projekty.json PANEL_HOST=127.0.0.1 PANEL_PORT=4803 PANEL_TOKEN= python3 dashboard/server.py
```

- Zrzuty Playwright (`/home/agent/narzedzia/pw/bin/python`) zmienionych widoków w 390 i 1440 px, w obu motywach;
  porównaj z poprzednimi (ta sama nazwa z `-przed` / `-po`). Panel zatrzymaj po sprawdzeniu.
- `dashboard/testy/test_asystent_duzy.py` (z renderem, bez `PANEL_TESTY_BEZ_RENDERU`) pilnuje na tym zestawie: liczb
  spraw z jednego źródła (`projekt.owner_counts` = `pm.py` = `/api/data` = menu = karta = listy panelu), kart domyślnych
  bez duplikatów, startu scen bez listy, braku poziomego przewijania 390–1920 px i błędów JS.
- Odpowiedź modelu z długim akapitem pokazuje atrapa Claude (`dashboard/testy/atrapa_claude.py`, wiadomość
  z „długa odpowiedź”), np. `PANEL_CLAUDE=dashboard/testy/atrapa_claude.py`.
