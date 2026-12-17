# Decyzje: Hangar

Każda decyzja to osobny wpis, najnowsze na górze. Nagłówek wpisu: `## RRRR-MM-DD: krótki tytuł`.
Decyzje otwarte są pytaniami w `KARTA.md` („Pytania do właściciela”); po odpowiedzi trafiają tutaj. Decyzje techniczne kodu: `docs/DECYZJE.md` w repozytorium.

## 2026-12-17: Wersja testowa na serwerze jako osobna aplikacja
- Kontekst: właściciel chce otwierać Hangar na telefonie, testować i zlecać zmiany, ale nie jako część panelu.
- Decyzja: kod w /home/panel/projekty/hangar, aplikacja jako usługa użytkownika agent (port 4810 na 127.0.0.1) pod własnym adresem https://hangar.2-29-181-133.sslip.io przez Caddy, baza SQLite i sekrety w /home/agent/dane/hangar. Każdy commit na main przebudowuje i restartuje aplikację. Root potrzebny raz: adres w Caddy i utrzymanie usług agenta po wylogowaniu (zainstaluj-root.sh).
- Skutki: agenci panelu mogą zmieniać i przebudowywać Hangar bez uprawnień administratora; produkcja (Postgres, prawdziwe dane) to osobna decyzja.
- Kto: agent

## 2026-12-17: Nazwa Hangar zamiast Zerva Flow
- Kontekst: „Zerva Flow” to nazwa czegoś, co już istnieje.
- Decyzja: aplikacja nazywa się Hangar, przedrostki HG i hg_ (kody SKU, klucze API, ciasteczka).
- Kto: właściciel
