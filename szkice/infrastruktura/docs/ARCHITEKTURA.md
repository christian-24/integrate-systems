# Architektura: Infrastruktura (serwer, GitHub, migracja z PC)

## Przegląd
Jeden serwer Hetzner CAX11 (Arm) w Helsinkach. Caddy przyjmuje HTTPS i przekazuje ruch do panelu na adresie lokalnym
(port 4801); logowanie robi sam panel. Panel działa jako użytkownik `panel`, agenci jako osobny użytkownik `agent`
(bez sudo, bez sekretów, zapora na adresy lokalne). Kod i karty idą przez GitHub: repozytoria projektów w `~/projekty`
użytkownika `panel`, karty i raporty z serwera do GitHuba co 15 min. Rozwój panelu: kopia robocza agenta na gałęzi
`rozwoj`, panel testowy, wdrożenie samo po commicie (`ROZWOJ.md`). Codzienna kopia i kontrola zdrowia co 10 min,
powiadomienia przez ntfy. Serwer Opisarni jest osobny i poza zakresem (DECYZJE.md, 2026-11-17).

## Komponenty
Ścieżki od katalogu głównego repozytorium IntegrateSystems.

| Komponent | Odpowiedzialność | Gdzie |
|---|---|---|
| Caddy | HTTPS, przekazanie do panelu | wzór `uruchom/serwer/konfiguracja/Caddyfile` |
| Panel | usługa systemd, `dashboard/server.py` | wzór `uruchom/serwer/konfiguracja/panel.service`; ustawienia według `konfiguracja/panel.env.przyklad` |
| Użytkownik agenta | izolacja agentów: prawa, reguła sudo dla `claude`, zapora nftables | `uruchom/serwer/zainstaluj-uzytkownika-agenta.sh`; opis `ksiega/MIGRACJA.md`, „Użytkownik agenta” |
| Rozwój panelu | kopia robocza agenta, panel testowy, sesja Remote Control | `uruchom/serwer/zainstaluj-rozwoj.sh`, `panel-testowy.service`, `claude-zdalnie.service`; opis `ROZWOJ.md` |
| Wdrożenie | testy, scalenie `rozwoj` do `main`, restart, kontrola, push, cofnięcie przy błędzie | `uruchom/serwer/wdroz-panel.sh`, `wdroz-panel-auto.{path,timer,service}`, `sprawdz-panel.py`, `testy_postep.py` |
| Kopia | codzienne archiwum, opcjonalnie szyfrowana wysyłka poza serwer | `uruchom/serwer/kopia.sh`, `kopia.{service,timer}` |
| Odtworzenie | sprawdzenie i rozpakowanie archiwum kopii | `uruchom/serwer/odtworz.sh` |
| Kontrola zdrowia | panel, miejsce na dysku, logowanie Claude, wiek kopii, zapis kart | `uruchom/serwer/zdrowie.sh`, `zdrowie.{service,timer}` |
| Zapis kart | commit i push zmian w `szkice/` i `raporty/` co 15 min | `uruchom/serwer/zapis-kart.sh`, `zapis-kart.{service,timer}`, `zainstaluj-zapis-kart.sh` |
| Wspólna część instalatorów | zgodność z `origin/main`, kopia do `/usr/local/lib/integrate` | `uruchom/serwer/instalacja-wspolne.sh` |
| Dodatki panelu | Codex, Google Drive tylko do odczytu, podgląd stron, rozpoznawanie mowy, token Hetzner do kosztów | `zainstaluj-codex.sh`, `zainstaluj-drive.sh` (+ `drive-wlacz.sh`, `drive@.service`), `zainstaluj-podglad.sh`, `zainstaluj-glos.sh`, `ustaw-token-hetznera.sh` |
| Zbieranie konfiguracji | bieżąca konfiguracja bez sekretów do porównania ze wzorami | `uruchom/serwer/zbierz-konfiguracje.sh` |

## Dane
- Produkcja panelu: `/home/panel/IntegrateSystems`; repozytoria projektów: `/home/panel/projekty`.
- Ustawienia i sekrety: `/etc/integrate/` (tylko root i panel). Zawartość tu nieopisana; lista plików i miejsca
  sekretów: `ksiega/MIGRACJA.md`, „Pliki konfiguracji serwera”.
- Kopia: `/home/panel/kopie/RRRR-MM-DD.tar.gz`, 14 najnowszych, stan w `ostatnia.json`; zawartość w
  `ksiega/MIGRACJA.md`, „Serwer: kopie i kontrola zdrowia”.
- Kopia poza serwerem: Storage Box z kontem pomocniczym i migawkami, archiwa szyfrowane; zadanie „Załóż Storage Box…”
  otwarte (`ZADANIA.md`). Backups Hetznera włączone (zadanie z 2026-11-20).
- Dane z PC: tabela „Dane do zabrania z PC” w `ksiega/MIGRACJA.md`; przeniesienie stanu z `SPIS.md` kopii PC otwarte.

## Integracje
| Usługa | Do czego | Uwierzytelnienie | Gdy nie odpowiada |
|---|---|---|---|
| GitHub | prywatne repozytorium `integrate-systems`, repozytoria projektów | klucz SSH serwera (konto `panel`) | zapis kart i push wdrożenia nie przechodzą; kontrola zdrowia pokazuje ostatni zapis kart |
| Claude Code (subskrypcja Max) | agenci i raport PM | logowanie `panel` i `agent` (`claude auth login`) | stan `login` albo `limit` w panelu; kontrola zdrowia zgłasza `claude-agent` |
| ntfy | powiadomienia | adres tematu w ustawieniach panelu | brak powiadomień; stan widać w panelu |
| Hetzner | serwer, Backups, Storage Box | konto Hetzner z 2FA (właściciel) | awarię całego serwera zgłasza zewnętrzny monitoring (UptimeRobot, `ksiega/MIGRACJA.md`); odtworzenie według „Odtworzenie serwera” |
| Google Drive | pliki projektów tylko do odczytu | rclone `drive.readonly`, logowanie właściciela w panelu | dotyczy tylko projektów z podłączonym Drive (DECYZJE.md, 2026-11-24) |
| Notion | odczyt wybranych stron | własna integracja z prawem odczytu w konfiguracji projektu | nieustalone: stan podłączenia nie jest opisany w plikach projektu |
