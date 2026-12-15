# Marketing (silnik)

## Co to jest
Uniwersalny silnik marketingu w panelu IntegrateSystems dla właściciela firmy: zapisuje historię kampanii, wskaźników, leadów i decyzji, wyznacza kurs (cele, progi, budżet) i sprawdza kierunek regułami z wiedzy ogólnej. Pierwsza firma: Shield & Silent.

## Jak uruchomić
Silnik jest częścią panelu: `python3 dashboard/server.py`, potem Marketing → Kierunek. Testy: `cd dashboard/testy && python3 -m unittest test_marketing_akceptacja -q`.

## Struktura
- `dashboard/marketing/`: moduły silnika (rejestr, kurs, reguly, kontrola, dokumenty, orkiestrator, api), umowa `UMOWA.md`
- `dashboard/marketing/wiedza/`: wiedza ogólna (zasady Meta, Google i opinie, sprzedaż, rynek)
- `<projekt>/marketing/`: profil, kurs, dokumenty i raporty firmy
- `~/dane/marketing/<projekt>/`: rejestr i pliki prywatne (poza repozytorium)

## Dokumentacja
- [Karta projektu](KARTA.md): cel, zakres, zasady pracy
- [Zadania](ZADANIA.md): etapy, terminy, bieżąca praca
- [Decyzje](DECYZJE.md): dziennik decyzji
- [Architektura](docs/ARCHITEKTURA.md)
- [Uruchomienie i wdrożenie](docs/URUCHOMIENIE.md)
