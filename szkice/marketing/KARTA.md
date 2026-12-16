# Karta projektu: Marketing (silnik)

- stan: aktywny
- priorytet: 2
- maszyna: chmura
- założono: 2026-12-16
- repozytorium: IntegrateSystems, dashboard/marketing (kod), dashboard/marketing/wiedza (wiedza ogólna)

Karta jest umową między właścicielem a agentami pracującymi nad silnikiem marketingu. Agent czyta ją na początku każdej sesji.

## Cel
Jeden silnik, który pomaga prowadzić marketing dowolnej firmy z panelu: zapisuje historię kampanii, wskaźników, leadów i decyzji, wyznacza kurs (cele, KPI, kamienie, budżet, progi) i co dzień sprawdza kierunek regułami z dokumentów (światła i następny krok). Pierwsza firma: Shield & Silent.

## Zakres
- Rejestr historii na projekt: kampanie i zmiany (kto, co, z czego na co, kiedy), migawki wskaźników, lejek leadów (zapytanie, wycena, termin, oględziny, zadatek, klient, stracony z powodem), decyzje z uzasadnieniem, treści.
- Kurs na projekt: `marketing/profil.json` i `marketing/kurs.json` obok karty projektu.
- Kontrola kierunku: reguły w `dashboard/marketing/reguly.py`, raport `marketing/raporty/kontrola-RRRR-MM-DD.md` w projekcie.
- Orkiestrator: model z listy (`dashboard/marketing/modele.json`, zmiana w panelu), tylko analiza i propozycje.
- Wiedza ogólna wspólna dla wszystkich firm: `dashboard/marketing/wiedza/`.
- Widok: Marketing → Kierunek, Rejestr, Plan, Dokumenty (globalnie z wyborem projektu i na stronie projektu).

## Poza zakresem
- Wysyłanie czegokolwiek klientom i leadom (wiadomości, komentarze, maile, SMS). Szkice są tylko dla właściciela.
- Tworzenie, edycja, włączanie i wyłączanie reklam i budżetów w Meta i Google: tylko odczyt.
- Dane osób w repozytorium: rejestr i pliki prywatne są w `~/dane/marketing/<projekt>/` (0600).

## Definicja ukończenia
Każdy aktywny projekt z marketingiem ma profil i kurs; kontrola na danych projektu wskazuje te same problemy co analiza ręczna (test akceptacyjny `dashboard/testy/test_marketing_akceptacja.py` na danych Shield & Silent 10-15.12.2026); raport kontroli powstaje codziennie bez udziału właściciela.

## Zasady pracy agentów
- Poziom swobody: 2 (agent pracuje sam, pyta przed operacjami ryzykownymi).
- Wymagają zgody właściciela: każda zmiana w reklamach, budżetach i na stronie, każda wiadomość do klienta, nowe reguły zmieniające próg czerwonego światła.
- Umowa modułów: `dashboard/marketing/UMOWA.md`. Każda reguła ma test i źródło w wiedzy ogólnej.
- Teksty dla właściciela po polsku, bez długich myślników.

## Pytania do właściciela
1. Model „Astra”: jaki to dostawca i identyfikator modelu? Do czasu odpowiedzi jest na liście modeli jako niedostępny.
   termin: 2026-12-18
   propozycja: podać dostawcę i identyfikator; do tego czasu główny Fable 5.2 (high), zapasowe Opus 5.5 i Sonnet 5.5
   Odpowiedź: podać dostawcę i identyfikator; do tego czasu główny Fable 5.2 (high), zapasowe Opus 5.5 i Sonnet 5.5
2. Czy orkiestrator przy twardym limicie subskrypcji ma od razu podać wynik z reguł, bez próby modelu zapasowego?
   termin: 2026-12-18
   opcja: tak, od razu reguły
   opcja: nie, najpierw model zapasowy
   propozycja: nie, najpierw model zapasowy
   Odpowiedź: nie, najpierw model zapasowy
