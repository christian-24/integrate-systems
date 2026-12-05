# Testy zlecone (TestNow)

## Co to jest
Płatne testy stron i aplikacji na zlecenie platformy testerskiej: właściciel przechodzi funkcje z listy testu i zgłasza
błędy funkcjonalne, treści i wyglądu według wymagań testu. Agent przygotowuje notatki wymagań i listy kontrolne;
nie działa na testowanych stronach ani na koncie platformy. Projekt bez kodu, niepilny, najwyżej 3 h tygodniowo,
od 2026-12-04 wyłączony (DECYZJE.md). Nazwa platformy: nieustalona (KARTA.md, „Zasoby i ograniczenia”).

## Jak uruchomić
Nie dotyczy: projekt nie ma aplikacji do uruchomienia. Praca przy teście idzie na Macu: notatka wymagań testu,
przejście funkcji z nagrywaniem ekranu, zgłoszenia wysyła właściciel. Szczegóły w docs/URUCHOMIENIE.md.

## Struktura
- `KARTA.md`: cel, zakres, zasady pracy agentów, odpowiedzi właściciela.
- `ZADANIA.md`: etap „Test #152976” (zakończony) i „Do rozplanowania” (szablon notatki, lista kontrolna, nagrywanie ekranu).
- `DECYZJE.md`: dziennik decyzji.
- `docs/`: architektura i uruchomienie (opis procesu, bo kodu nie ma).
- Notatki wymagań: jeden plik na test, `test-<numer>-requirements.md` obok `KARTA.md` (na serwerze w tym folderze
  jeszcze ich nie ma).

## Dokumentacja
- [Karta projektu](KARTA.md): cel, zakres, zasady pracy
- [Zadania](ZADANIA.md): etapy, terminy, bieżąca praca
- [Decyzje](DECYZJE.md): dziennik decyzji
- [Architektura](docs/ARCHITEKTURA.md)
- [Uruchomienie i wdrożenie](docs/URUCHOMIENIE.md)
