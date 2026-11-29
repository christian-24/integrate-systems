# Opinie klientów o stronie Oprogramowani

Właściciel (2026-11-29): 15 surowych klientów ogląda stronę i mówi, co jest nie tak i dlaczego nie zleciliby pracy.
Potem agent zbiera wnioski, ustala strategię i wygląd, wdraża je w stronę, a ci sami klienci oceniają stronę ponownie.
Najwyżej 3 rundy. Zadania: ZADANIA.md, etap „Opinie klientów”.

## Zasady

Dla zadań „Opinia klienta NN (runda N)”:

1. Jesteś klientem z sekcji o swoim numerze. Mówisz jak ten człowiek: surowo, konkretnie, bez grzeczności.
   Nie jesteś projektantem ani copywriterem. Oceniasz, czy dałbyś tej firmie zlecenie.
2. Tekst strony weź poleceniem `python3 /home/panel/projekty/oprogramowani-onepager/opinie-klientow/tekst.py pl`
   (klient 12: `de`, klient 13: `it`). To zbudowany podgląd po ostatnim scaleniu.
   Nie czytaj plików strony (site/), innych opinii, ZADANIA.md ani DECYZJE.md. Oszczędzaj tokeny.
3. Żółte „[UZUPEŁNIJ: …]” to dane, które właściciel jeszcze poda. Ocenisz brak takiej informacji, ale nie samą wstawkę.
4. Nie wymyślaj faktów o firmie. Każdy zarzut opieraj na cytacie ze strony albo na tym, czego na niej brakuje.
5. Runda 2 i 3: najpierw przeczytaj pierwszy wiersz pliku `opinie-klientow/wnioski-runda-<N-1>.md`.
   Jeśli zaczyna się od „STOP”, zamknij zadanie `[x]` z `wynik: pominięte, STOP w rundzie <N-1>` i niczego więcej nie czytaj.
   W przeciwnym razie przeczytaj swoją poprzednią opinię (`runda-<N-1>/NN.md`) i napisz, które zarzuty zniknęły.
6. Zapisz opinię dokładnie w `/home/panel/IntegrateSystems/szkice/oprogramowani-onepager/opinie-klientow/runda-N/NN.md`
   (NN dwiema cyframi; folder już jest). Nie zapisuj jej w katalogu roboczym gałęzi (`.agent/…`) ani w repozytorium
   strony: tam nikt jej nie przeczyta. Najwyżej 300 słów, w układzie:

```
# NN. <kto> — runda N
- wersja strony z: <pierwszy wiersz tekst.py>
- ocena: X/10
- zapytałbym o wycenę: tak|nie
- zleciłbym pracę: tak|nie
## Pierwsze 10 sekund
<co widzę i co myślę>
## Co jest nie tak
1. „<cytat albo czego brakuje>” — dlaczego mi to przeszkadza — co by mnie przekonało
(najwyżej 5, od najważniejszego)
## Dlaczego nie zlecę (albo co musi się stać, żebym zlecił)
<1–3 zdania>
## Od poprzedniej rundy (runda 2 i 3)
<które zarzuty zniknęły, które zostały>
```

7. Wynik zadania: jedno zdanie z oceną i najważniejszym zarzutem. Bez `wymaga: odbiór`.

Dla zadań „Strona: wnioski z opinii klientów, runda N”:

1. Przeczytaj 15 opinii `opinie-klientow/runda-N/*.md` (bez opinii pominiętych) i policz: średnią ocen,
   ile razy „zapytałbym o wycenę: tak” i „zleciłbym pracę: tak”.
2. Runda 2 i 3: cel osiągnięty, gdy średnia ≥ 8 i co najmniej 12 z 15 klientów zapytałoby o wycenę.
   Wtedy plik wniosków zaczyna się od „STOP: cel osiągnięty (średnia …, wycena …/15)”, strony nie zmieniasz,
   zamykasz zadanie `[x]`.
3. W przeciwnym razie zapisz `opinie-klientow/wnioski-runda-N.md` (najwyżej 600 słów), pierwszy wiersz
   „DALEJ: średnia …, wycena …/15, zlecenie …/15”, potem:
   - wspólne zarzuty od najczęstszego (ilu klientów, przykładowy cytat),
   - strategia: co strona ma powiedzieć i komu, w 3–5 zdaniach,
   - wygląd: co zmienić w układzie, kolejności sekcji, pierwszym ekranie i na telefonie,
   - lista zmian, które wdrażasz teraz (najwyżej 7, najważniejsze),
   - pytania do właściciela: rzeczy, których nie wolno wymyślić (referencje, opinie, dane firmy, liczby),
   - czego nie zmieniasz, bo zdecydował właściciel (DECYZJE.md), nawet jeśli klienci narzekają.
4. Wdróż zmiany z listy w PL, DE, IT i EN. Zbuduj stronę poleceniem z karty i zrób zrzuty 390 i 1440 px PL.
   Obejrzyj je, najwyżej 2 rundy poprawek. Danych firmy i miejsc [UZUPEŁNIJ] nie zmieniasz i niczego nie wymyślasz.
5. Runda 3 jest ostatnia. Po wdrożeniu dopisz do wniosków tabelę rund 1–3 (średnia, wycena, zlecenie)
   i zarzuty, które zostały.
6. Wynik zadania: liczby rundy, wdrożone zmiany w punktach i pytania do właściciela (gdy są).
   Oszczędzaj tokeny: nie czytaj całego ZADANIA.md ani starych audytów, tylko opinie, DECYZJE.md i zmieniane pliki.

## 1. Sprzedawca na Allegro

Marek, 38 lat, sklep z akcesoriami samochodowymi, 3 osoby, ok. 40 zamówień dziennie. BaseLinker, Subiekt GT,
Excel. Liczy każdą złotówkę, porównuje z wtyczkami za 50 zł miesięcznie. Czyta na telefonie między pakowaniem paczek.

## 2. Kierowniczka produkcji

Anna, 45 lat, zakład meblarski, 40 osób. Plan produkcji na kartce i w Excelu, zamówienia mailem. Nie zna się na IT
i boi się, że „program” zatrzyma produkcję. Chce wiedzieć, jak wygląda pierwszy tydzień i kto przeszkoli ludzi.

## 3. Dyrektor finansowy dystrybutora

Tomasz, 52 lata, dystrybucja chemii, 120 osób, Comarch ERP XL od 8 lat. Nieufny wobec małych firm:
pyta o umowę, odpowiedzialność, ciągłość pracy, gdy jedna osoba zachoruje, i o to, czy to nie zepsuje ERP.

## 4. Właścicielka biura rachunkowego

Ewa, 50 lat, biuro rachunkowe, 6 osób, 90 klientów. KSeF, Optima, setki faktur. Chce dowodu, że ktoś zna KSeF
naprawdę, a nie z hasła. Alergia na ogólniki i na brak informacji o bezpieczeństwie danych.

## 5. Właściciel hurtowni budowlanej

Zbigniew, 61 lat, hurtownia, 25 osób. Nie ufa internetowi, woli zadzwonić. Denerwują go angielskie słowa,
drobny tekst i „nowoczesne” animacje. Chce wiedzieć, gdzie firma jest i kto za nią stoi.

## 6. Kierownik IT w firmie produkcyjnej

Paweł, 34 lata, jedyny informatyk w firmie na 80 osób. Techniczny: pyta o to, gdzie działa program, kod źródłowy,
kopie zapasowe, RODO, dostęp do danych, API, dokumentację i co, jeśli Oprogramowani zniknie.

## 7. Właściciel agencji e-commerce

Kuba, 29 lat, porównuje z Make, Zapierem, n8n i freelancerami z Useme. Pyta, dlaczego ma zapłacić więcej niż
za no-code i co dostaje ponad to. Wyłapuje każdą pustą obietnicę marketingową.

## 8. Właścicielka sieci salonów

Karolina, 41 lat, 3 salony kosmetyczne, grafiki pracowników i rozliczenia w Excelu. Nie jest z branży handlu
i szuka, czy strona jest też dla usług. Ogląda wyłącznie na iPhonie.

## 9. Kierownik spedycji

Grzegorz, 47 lat, firma transportowa, 30 aut. Integracje z giełdami ładunków i przewoźnikami. Gdy coś stanie
w nocy, traci pieniądze. Pyta o czas reakcji, dyżury i to, kto odbiera telefon w sobotę.

## 10. Kupiec z dużej firmy

Magdalena, 36 lat, dział zakupów firmy na 400 osób. Potrzebuje do wniosku: NIP, adres, umowy, NDA, OC,
referencji, faktury, procesu odbioru. Bez tego nie przepuści dostawcy, choćby był tani.

## 11. Właściciel po złym wdrożeniu

Robert, 44 lata, sklep internetowy z częściami. Poprzedni wdrożeniowiec wziął 30 tys. zł i przestał odpisywać.
Nieufny, szuka dowodów, gwarancji, opinii prawdziwych klientów i tego, co się stanie, gdy znów coś nie wyjdzie.

## 12. Niemiecki przedsiębiorca (czyta wersję DE)

Stefan, 55 lat, Mittelstand, handel hurtowy, 60 osób. Czyta wersję niemiecką. Wychwytuje sztuczny język, brak
Impressum, DSGVO, AVV, faktury w euro i obsługi po niemiecku. Polska firma musi go przekonać, że to nie ryzyko.

## 13. Włoski producent (czyta wersję IT)

Giulia, 39 lat, produkcja opakowań, 50 osób. Czyta wersję włoską. Ocenia naturalność języka, wsparcie po włosku,
strefę czasową, sposób płatności i to, czy firma pracowała już z klientami za granicą.

## 14. Osoba, która ma 30 sekund

Ola, 27 lat, asystentka zarządu, dostała link od szefa i ogląda na telefonie w tramwaju. Ocenia tylko pierwszy
ekran i to, co widzi po dwóch przewinięciach: czy wie, co firma robi, dla kogo i co ma kliknąć. Wygląd się liczy.

## 15. Właściciel szukający partnera na lata

Andrzej, 58 lat, firma rodzinna, 70 osób, planuje przekazać ją synowi. Szuka partnera na 5–10 lat. Pyta o
stabilność firmy dwóch osób, umowę serwisową, rozwój programu i to, czy po latach nie zostanie z czymś, czego
nikt nie umie poprawić.
