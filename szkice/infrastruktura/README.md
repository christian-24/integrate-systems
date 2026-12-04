# Infrastruktura (serwer, GitHub, migracja z PC)

## Co to jest
Jedno stałe środowisko pracy w chmurze (D13): serwer Hetzner CAX11 z panelem IntegrateSystems, agentami
i repozytoriami, dostępny z Maca i iPhone'a; do tego zabezpieczenie danych z PC i jego sprzedaż. Użytkownik projektu
to właściciel. Projekt nie ma własnego kodu: skrypty, jednostki systemd i wzory konfiguracji leżą w repozytorium
IntegrateSystems w `uruchom/serwer/`. Od 2026-12-04 projekt wyłączony (DECYZJE.md).

## Jak uruchomić
Panel na serwerze działa jako usługa `panel.service` za Caddy (HTTPS, logowanie hasłem w panelu). Instalatory
z `uruchom/serwer/` uruchamia właściciel jako `ops` (sudo) z repozytorium produkcji; każdy sprawdza zgodność
`uruchom/serwer` z GitHubem. Nowy serwer od zera: `ksiega/MIGRACJA.md`, „Odtworzenie serwera”. Szczegóły
w docs/URUCHOMIENIE.md.

## Struktura
W tym folderze:
- `KARTA.md`: cel, zakres, definicja ukończenia, zasady pracy agentów.
- `ZADANIA.md`: etapy „Serwer”, „Migracja z PC”, „Konektory agentów” i „Do rozplanowania”.
- `DECYZJE.md`: dziennik decyzji (D13, osobny serwer Arm, konektory agentów, wyłączenie projektu).
- `zlecenia/Tracking-wynikow-panel.md`: zlecenie dla rozwoju panelu: odczyt wyników postów i reklam (5 etapów).
- `docs/`: architektura i uruchomienie.

W repozytorium IntegrateSystems (ścieżki od jego katalogu głównego):
- `uruchom/serwer/`: instalatory `zainstaluj-*.sh`, skrypty (`kopia.sh`, `zdrowie.sh`, `zapis-kart.sh`, `odtworz.sh`,
  `wdroz-panel.sh`), jednostki `*.service`, `*.timer`, `*.path`.
- `uruchom/serwer/konfiguracja/`: wzory bez haseł (`Caddyfile`, `panel.service`, `panel.env.przyklad`).
- `ksiega/MIGRACJA.md`: plan migracji z PC, kopie, użytkownik agenta, Storage Box, odtworzenie serwera.
- `ROZWOJ.md`: rozwój panelu na serwerze (kopia robocza agenta, panel testowy, wdrożenie).
- `INSTALACJA.md`: instalacja i logowanie narzędzi, Automat, powiadomienia.

## Dokumentacja
- [Karta projektu](KARTA.md): cel, zakres, zasady pracy
- [Zadania](ZADANIA.md): etapy, terminy, bieżąca praca
- [Decyzje](DECYZJE.md): dziennik decyzji
- [Architektura](docs/ARCHITEKTURA.md)
- [Uruchomienie i wdrożenie](docs/URUCHOMIENIE.md)
