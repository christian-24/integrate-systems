# Uruchomienie i wdrożenie: Infrastruktura (serwer, GitHub, migracja z PC)

## Wymagania
- Serwer Hetzner CAX11 (Arm). Wersja Ubuntu do potwierdzenia: `KARTA.md` podaje 26.04, `ksiega/MIGRACJA.md`
  („Odtworzenie serwera”) 24.04.
- Użytkownicy: `ops` (sudo), `panel` (usługi, bez sudo), `agent` (agenci); SSH tylko kluczem, zapora 22/80/443.
- Pakiety: `python3 git sqlite3 caddy gnupg rclone age`; Claude Code dla `panel` i `agent` (`~/.local/bin/claude`).
- Klucz SSH serwera dodany w GitHubie.
- Pliki `/etc/integrate/panel.env` i `/etc/integrate/serwer.env` według wzorów
  `uruchom/serwer/konfiguracja/panel.env.przyklad` i `uruchom/serwer/serwer.env.przyklad`; sekrety wpisuje właściciel
  z menedżera haseł.

## Uruchomienie lokalne
Projekt nie ma własnej aplikacji. Panel lokalnie (Mac): `python3 dashboard/server.py` (`dashboard/README.md`).
Na serwerze kroki od czystej maszyny do działającego panelu: `ksiega/MIGRACJA.md`, „Odtworzenie serwera” (punkty 1–11),
w skrócie: `panel.service` i `Caddyfile` z `uruchom/serwer/konfiguracja/`, `systemctl enable --now panel`,
`systemctl reload caddy`, potem instalatory (jako `ops`):

```
sudo bash /home/panel/IntegrateSystems/uruchom/serwer/zainstaluj-zapis-kart.sh
sudo bash /home/panel/IntegrateSystems/uruchom/serwer/zainstaluj-kopie-i-zdrowie.sh
sudo bash /home/panel/IntegrateSystems/uruchom/serwer/zainstaluj-uzytkownika-agenta.sh
sudo bash /home/panel/IntegrateSystems/uruchom/serwer/zainstaluj-rozwoj.sh
```

Logowanie Claude agenta: w panelu (`ksiega/MIGRACJA.md`, „Użytkownik agenta”).

## Testy
- Testy panelu: `cd dashboard/testy && python3 -m unittest discover -q` (`ROZWOJ.md`); wdrożenie uruchamia je samo
  i bez zielonych testów nie wdraża.
- Stan serwera: `sudo bash /home/panel/IntegrateSystems/uruchom/serwer/zainstaluj-uzytkownika-agenta.sh --sprawdz`
  (także warunki sprzedaży PC), `systemctl list-timers kopia.timer zdrowie.timer zapis-kart.timer`,
  `sudo -u panel zdrowie` bez „zle”.
- Próba odtworzenia kopii: `odtworz --sprawdz` (`ksiega/MIGRACJA.md`, „Odtworzenie serwera”); data i czas próby
  nieuzupełnione w tym dokumencie.

## Wdrożenie
- Panel: commit na gałęzi `rozwoj` wdraża się sam (`wdroz-panel`: testy, scalenie do `main`, restart, kontrola,
  push na GitHub); ręcznie przycisk w panelu, Serwer → Rozwój panelu. Przy błędzie kontroli produkcja wraca do
  poprzedniego commita i właściciel dostaje powiadomienie. Opis: `ROZWOJ.md`, „Co robi wdrożenie”.
- Skrypty serwera: zmiana w `uruchom/serwer/` działa dopiero po ponownym uruchomieniu instalatora przez `ops`
  i po decyzji właściciela; instalator przerywa, gdy `uruchom/serwer` różni się od GitHuba.
- Cofnięcie całego serwera: Backups Hetznera albo odtworzenie z kopii (`ksiega/MIGRACJA.md`). Wycofanie użytkownika
  agenta: `ksiega/MIGRACJA.md`, „Użytkownik agenta”.
