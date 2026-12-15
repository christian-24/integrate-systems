# Dane Shield & Silent dla silnika „Marketing”: skąd jest każda liczba

Pliki: `dashboard/testy/dane/marketing-shield-2026-12.json` (rejestr 26.11-15.12.2026), `szkice/shield-silent/marketing/profil.json`,
`szkice/shield-silent/marketing/kurs.json`. Ścieżki źródeł względem `~/MarketingShield/`. Skróty:
**MJ** = `meta-analiza/Meta-jak-to-dziala.md` (stan 15.12 ok. 16:00), **R14P/R14W/R15P/R15W** = `meta-analiza/raporty/2026-12-14-poludnie.md`
itd., **CSV** = `meta-analiza/wskazniki.csv` (numer wiersza pliku, nagłówek = wiersz 1), **LEADY** = `meta-analiza/leady.md`,
**OCENA** = `Ocena-marketingu-2026-12-09.md`, **RYNEK** = `rynek-wroclaw/00-OCENA-RYNKU.md`, **CENY** = `rynek-wroclaw/01-oferta-ceny-dostepnosc.md`,
**GADS** = `google-ads/Wdrozenie-Google-Ads-podsumowanie.md` (numery wierszy pliku; plik ma dane konta, do repo trafiają tylko liczby i daty).
W repozytorium nie ma imion, nazwisk, modeli aut leadów, nazw firm klientów ani telefonów; `leady.md` zostaje poza repo.

## Kampanie (stan na start)

| id | Kampania | Wartości | Źródło |
|---|---|---|---|
| k1 | Wiadomości - Cisza | meta, rozmowy, cisza, start 26.11, 12 zł, wl, reklamy S1 S4 S5 | MJ w. 19 (tabela sekcji 2), w. 67 (okres 26.11-10.12); OCENA w. 9 i 13 (12 zł/dzień) |
| k2 | Formularz - Cisza | meta, zgłoszenia, cisza, start 9.12, 12 zł, wl, F1 F4 | MJ w. 16; `Plan-pierwszy-klient.md` w. 41-43 (opublikowany 9.12, 12 zł) |
| k3 | Ruch - bon (B1) | meta, kliknięcia, bony, start 6.12, koniec 19.12 23:59, 9 zł, wl, B1 | MJ w. 17 i 69 (6.12, 9 zł, do 19.12); R15W w. 13 (od 20.12 bez bonu) |
| k4 | Post: Nowość u nas: elastomerowa powłoka | promowany post, zgłoszenia, elastomer, start 13.12, 30 zł, wl | MJ w. 18 (Promuj 13.12, 30 zł); R14P w. 6 (14.12 włączona) |
| k5 | Post: Chcesz mieć święty spokój na święta? | promowany post, rozmowy, 5.12, 21 zł, wyl | MJ w. 20 (5.12, 21 zł, wyłączony, 0 zł, nigdy nie ruszył) |
| k6 | SNS - Wygłuszanie | google, zgłoszenia, cisza, start 25.11, 18 zł, wl | GADS w. 9-10 (opublikowana 25.11, 18 zł/dzień), w. 20-27 (sieć wyszukiwania, cel konwersji „Prośba o wycenę”, maksymalizacja kliknięć); RYNEK w. 218 |

Kampania Google, wybór celu: RYNEK 6.2 (w. 218) podaje tylko wynik. Cel `zgloszenia`, bo jedyną konwersją kampanii była
„Prośba o wycenę” (GADS w. 22), a od 5.12 formularz `generate_lead` i kliknięcie w numer (GADS w. 151); połączenia 60 s+
to cel nowej kampanii od 4.01 (RYNEK plan 8), nie tej. Nazwa jak w koncie (GADS w. 20), długi myślnik zamieniony na „-”.
Kampania jest wstrzymana, nie usunięta, więc `koniec` = null, a wyłączenie to zdarzenie z8.

## Zdarzenia (oś zmian)

| id | Kiedy | Co | Kto (`na_prosbe`) | Źródło i wybór godziny |
|---|---|---|---|---|
| z1 | 10.12 21:30 | Wiadomości - Cisza wl → wyl | właściciel | historia Meta: MJ w. 7 (zmiana z konta właściciela); RYNEK sekcja 6.2 |
| z2 | 14.12 17:00 | Formularz 12 → 42 zł | agent (`null`) | R14P w. 46-48 („ok. 17:00, na prośbę właściciela”); MJ sekcja 7 (agent zmienił reklamy). Godzina „ok.” |
| z3 | 14.12 17:26 | elastomer wl → wyl | agent (`null`) | MJ w. 10 („wczoraj o 17:26”); R14P w. 47 i CSV w. 36 mówią „ok. 17:00”, wybrano 17:26 z historii |
| z4 | 15.12 15:34 | elastomer wyl → wl | właściciel | R15W w. 15 (historia), MJ w. 10 i sekcja 8 (świadomie) |
| z5 | 15.12 16:19 | Wiadomości - Cisza wyl → wl | agent (`true`) | R15W w. 15 (historia: 16:19). MJ w. 104 i RYNEK 6.2 podają „ok. 16:30”: wybrano 16:19 |
| z6 | 15.12 16:26 | Formularz 42 → 15 zł | agent (`true`) | R15W w. 15 i CSV w. 52 (16:26). MJ w. 105 podaje „ok. 16:40”: wybrano 16:26 |
| z7 | 30.11 (dzień) | SNS - Wygłuszanie 18 → 25 zł | właściciel | GADS w. 144-146 („decyzja właściciela”; tego dnia także limit stawki 6 → 9 zł). Godzina nieznana |
| z8 | 7.12 (dzień) | SNS - Wygłuszanie wl → wyl | właściciel | GADS w. 153-155 („Kampania wstrzymana (7.12.2026)”, decyzja właściciela); RYNEK w. 218. Godzina nieznana, wynik 22.11-6.12 obejmuje cały 6.12 |

Kto: w historii Meta wszystkie zmiany są z konta właściciela (także te z sesji Claude w jego Chrome, MJ w. 7; NAJNOWSZY.md
w. 15: „wszystkie z konta właściciela”). Pole `na_prosbe` (runda 3) mówi, czy agent zmienił reklamę na wyraźną prośbę właściciela:
- z2, z3 (14.12): zmienił agent (pierwsze ręczne uruchomienie, MJ sekcja 7), więc `agent`. Prośbę właściciela podaje tylko raport
  samego agenta (R14P w. 46: „na prośbę właściciela”); MJ sekcja 7 zalicza tę zmianę do błędów agenta i zaznacza, że w historii
  Meta widać ją jako zmianę właściciela. Prośba niepotwierdzona przez właściciela: `na_prosbe` = `null` (reguła zmiany_agenta: 🟡).
- z5, z6 (15.12 16:19 i 16:26): zmiany po analizie zrobił Claude na prośbę właściciela (MJ sekcja 8, nagłówek „Zmiany po tej
  analizie (15.12.2026, na prośbę właściciela)”; RYNEK 8.1 pkt 3: „Claude ustawia na prośbę właściciela”), więc `agent`,
  `na_prosbe` = `true` (reguła: tylko informacja). Decyzje d8 i d9 zostają decyzjami właściciela (`kto` = właściciel).
- z4 (15.12 15:34, elastomer): włączył właściciel świadomie (MJ sekcja 8), `właściciel`, `na_prosbe` = `null`.
  Dla zmian właściciela `na_prosbe` jest zawsze `null` (rejestr odrzuca inną wartość).
Pominięte: edycja formularza 14.12 ok. 10:31 (CSV w. 10, nie wiadomo, co zmieniono).

## Migawki wskaźników

Zasada: na poziomie kampanii migawki zwykłe (`narastajaco: false`) nie nachodzą na siebie; migawki narastające są osobno.
Dla jednego dnia brany jest ostatni odczyt (wieczór, do 20:10), bo południowy zawiera się w nim.

| id | Obiekt, okres | Liczby | Źródło |
|---|---|---|---|
| w1 | Wiadomości, 26.11-10.12 21:30, narastająco | 158,62 zł, 13 rozmów | MJ w. 19 i 67 („ok. 13 rozmów”, uwagi). Zgodne z LEADY: 12 rozmów do 8.12 + lead #2 z 10.12 |
| w2 | Formularz, 9.12-15.12 16:00, narastająco | 112 zł, 1 zgłoszenie | MJ w. 8, 16, 68 („ok. 112 zł”, uwagi); RYNEK sekcja 11 pkt 1 rozstrzyga na 112 zł |
| w3 | B1, 7-13.12 | 65,29 zł, 7 512 wyśw., 5 505 zasięgu, 157 kliknięć, 48 wyśw. strony | CSV w. 9; R14P tabela Reklamy |
| w4 | B1, 14.12 do 20:10 | 8,01 zł, 944, 855, 19 kliknięć, 5 wyśw. strony | CSV w. 34 |
| w5 | B1, 15.12 do 20:10 | 6,83 zł, 569, 451, 22 kliknięcia, 6 wyśw. strony | CSV w. 57 |
| w6 | Wiadomości, 14.12 do 20:10 | 0 zł, 0 rozmów | CSV w. 35 |
| w7 | Wiadomości, 15.12 16:19-20:10 | 5,15 zł, 537, 468, 2 kliknięcia, 0 rozmów | CSV w. 56; R15W Trend |
| w8 | Formularz, 14.12 do 20:10 | 5,32 zł, 522, 7 kliknięć, 0 zgłoszeń | CSV w. 33 |
| w9 | Formularz, 15.12 do 20:10 | 26,77 zł, 2 058, 1 801, 17 kliknięć, 0 zgłoszeń | CSV w. 52 |
| w10, w11 | elastomer, 14.12 i 15.12 do 20:10 | 0 zł, 0 | CSV w. 36 i 58 |
| w12-w15 | reklamy F1, F4: 14.12 i 15.12 | F1 4,66 / 0; F4 0,66 / 26,77 zł | CSV w. 31, 32, 51, 50 |
| w16-w18 | reklamy S1, S4, S5: 15.12 od 16:19 | 1,82 / 3,33 / 0 zł; rozmowy `null` | CSV w. 53-55; R15W: „Rozmów per reklama Meta nie liczy” (w CSV wpisane 0) |
| w19 | Formularz, 7-13.12 | 49,43 zł, 3 744 wyśw., 26 kliknięć, 1 zgłoszenie | CSV w. 4. Kampania od 9.12. Nachodzi na narastającą w2 (to samo zgłoszenie #1) |
| w20 | Wiadomości, 7-13.12 | 46,71 zł, 4 779 wyśw., 23 kliknięcia, 6 rozmów | CSV w. 8 (7.12: 5, 10.12: 1, liczone w skrzynce). Nachodzi na narastającą w1 |
| w21, w22 | reklamy F4, F1: 7-13.12 | F4 27,63 zł / 2 089 / 1 652 / 9 kliknięć / 1 zgłoszenie; F1 21,80 zł / 1 655 / 1 114 / 17 / 0 | CSV w. 2 i 3 (w CSV nazwy z dopiskiem „formularz”) |
| w23-w25 | reklamy S1, S4, S5: 7-13.12 | S1 33,46 zł / 3 295 / 2 429 / 13; S4 7,77 / 827 / 791 / 6; S5 5,48 / 657 / 604 / 4; rozmowy `null` | CSV w. 5-7 |
| w26 | SNS - Wygłuszanie (Google), 25.11-6.12, narastająco | 270,21 zł, 509 wyśw., 67 kliknięć, zgłoszenia `null` | OCENA w. 8 (22.11-6.12, 270,21 zł, 67 kliknięć); GADS w. 155 (509 wyświetleń, 0 konwersji, 0 klientów); RYNEK w. 213 i 218 |
| w27 | Wizytówka Google, 9.12 | opinie 0 | OCENA w. 21 („0 opinii Google”) |
| w28 | Wizytówka Google, 15.12 | opinie 0 | RYNEK w. 15 i 208 (6.2: „Opinie Google 0”); w. 218 (weryfikacja od 8.12) |

Migawki 7-13.12 (w19-w25) są nienarastające i nachodzą na narastające w1 i w2; przy koszcie od startu pierwszeństwo ma
narastająca (UMOWA, model Migawka). Kampania Formularz działa od 9.12, Wiadomości do 10.12 21:30, a okres w CSV to 7-13.12,
więc `od` zostaje 7.12 (tak jak w źródle i w imporcie `wskazniki.csv`).

Google w26: raport Google obejmuje 22.11-6.12 (OCENA w. 8), ale kampania ruszyła 25.11 (GADS w. 9), więc `od` = start
i `narastajaco: true` (cała historia kampanii). Zgłoszenia `null`, nie 0: konwersja „Prośba o wycenę” nie liczyła („Błędna
konfiguracja”, GADS w. 151), pomiar z GA4 dopiero od 5.12. 0 klientów (GADS w. 155, RYNEK w. 218) zapisane w uwagach
i w decyzji d10; w LEADY nie ma leada z Google.

Formularz 13-15.12: 54 zł, 26 kliknięć, 0 zgłoszeń (MJ w. 8, RYNEK w. 216) nie jest migawką, bo nachodzi na w19, w8 i w9
(dzień 13.12 jest w w19). Fakt jest w uwagach w19 i w polu „dlaczego” decyzji d9.

Kod reklamy (`kod`): w migawkach reklam pierwszy wyraz nazwy (F1, F4, S1, S4, S5), tak jak bierze go import `wskazniki.csv`;
w3-w5 (Ruch - bon) mają kod B1, bo kampania ma jedną reklamę (CSV w. 9: „B1 Bon film”). Migawki kampanii z kilkoma
reklamami: `null`.

Świadomie pominięte (nachodzą na wpisy wyżej albo są „ok.” bez okresu): odczyty z południa (CSV w. 10-13, 40-45),
B1 narastająco ok. 84 zł / ok. 200 kliknięć (MJ w. 17 i 69, bez liczby wejść na stronę), B1 6-8.12 17,33 zł (OCENA w. 10),
wyświetlenia profilu wizytówki 29 (RYNEK w. 271, okres nieznany). Rozbieżność: suma migawek formularza z raportów
(49,43 + 5,32 + 26,77 = 81,52 zł) jest niższa niż 112 zł z Ads Manager; obowiązuje 112 zł (RYNEK 11 pkt 1).

## Leady (#1-#14, LEADY wiersze 10-23)

| Lead | Wiersz | Pierwszy kontakt | Źródło, kampania, kod | Etap (z kolumny „Etap”) | Wartość | Termin w 1. odp. |
|---|---|---|---|---|---|---|
| #1 | 10 | 10.12 15:36 | formularz, Formularz - Cisza, F4 (R14P w. 15: zgłoszenie z F4) | umówiony → ogledziny (wpis 14.12) | 1 590 | null |
| #2 | 11 | 10.12 08:45 | wiadomości (IG), Wiadomości - Cisza, S | wycena niepodana → zapytanie | 2 790 | false (odpowiedź bez ceny i terminu) |
| #3 | 12 | 5.12 | wiadomości, S | wycena podana → wycena (9.12) | 2 510 | false |
| #4 | 13 | 2.12 | wiadomości, S | termin zaproponowany → termin (9.12 23:57) | 5 290 („+”) | false |
| #5 | 14 | 5.12 | wiadomości, S | termin zaproponowany → termin (9.12 23:56) | 2 510 | false |
| #6 | 15 | 7.12 22:33 | wiadomości (IG), S | wycena (8.12) | 2 790 | false |
| #7 | 16 | 3.12 („ok. 3.12 lub wcześniej”) | wiadomości, S | wycena (przed 3.12, wpisano 3.12) | 3 490 | false |
| #8 | 17 | 7.12 21:02 | wiadomości, S | stracony: brak możliwości kontaktu (R14P w. 35, 14.12) | 0 | false |
| #9-#11 | 18-20 | 7.12 | wiadomości, S | nowy → zapytanie | 1 590 | false |
| #12 | 21 | 4.12 | wiadomości (IG), S | nowy → zapytanie | 1 590 | false |
| #13, #14 | 22-23 | 2.12 („ok. 2.12”, uwagi) | wiadomości, S | nowy → zapytanie | 1 590 | false |

- **12 rozmów z oceny 9.12** („0 z 12 rozmów dostało konkretny termin”, OCENA w. 19; okres 26.11-8.12, OCENA w. 9): to leady
  #3-#14, czyli wszystkie z kodem S i pierwszym kontaktem 2-7.12. Lead #2 (10.12) i #1 (formularz) są poza tą dwunastką.
- **#2 też ma `odpowiedz_termin: false`**: LEADY w. 11 mówi o odpowiedzi 10.12 „bez ceny i terminu”. Dlatego silnik liczy
  „0 z 13”, a nie „0 z 12”. Jeśli ma zostać dokładnie liczba z oceny 9.12, wystarczy u #2 wpisać `null`.
- `pierwsza_odpowiedz` wszędzie `null`: LEADY podaje przy odpowiedziach tylko dzień (bez godziny) i nie zawsze pierwszą odpowiedź.
- `odpowiedz_cena` tylko tam, gdzie opis jedynej odpowiedzi jest jednoznaczny (#2, #9-#12 bez ceny; #6 cennik), reszta `null`.
- Kod reklamy: LEADY podaje tylko „S” (bez numeru S1/S4/S5); dla #1 F4 z R14P.
- Kontakty zgadzają się z migawkami: 5 rozmów 7.12 i 1 z 10.12 (CSV w. 8) to #6, #8-#11 i #2.

### Pola rundy 2: ostatnia wiadomość, kolej, szkic

| Lead | `ostatnia_wiadomosc` (LEADY, kolumna „Ostatnia wiadomość”) | `kolej` | `szkic` (LEADY w. 30-53) |
|---|---|---|---|
| #1 | `null`: telefon właściciela przed 14.12, dzień nieznany (w. 10) | `null` (umówiony, w. 28) | false (szkic #1 „NIEAKTUALNE”, w. 34) |
| #2 | 10.12 (w. 11) | klient | true (szkic A, w. 39-40) |
| #3 | 9.12 (w. 12) | klient | false (następny krok 2.01.2027, bez szkicu; `nastepny_kontakt` 2027-01-02) |
| #4 | 9.12 23:57 (w. 13) | klient | true (szkic D, w. 49-50) |
| #5 | 9.12 23:56 (w. 14) | klient | true (szkic D) |
| #6 | 8.12 (w. 15) | klient | true (szkic B, w. 43-44) |
| #7 | 3.12 (w. 16) | klient | true (szkic C, w. 46-47) |
| #8 | 7.12 (w. 17) | `null` (stracony, nie można pisać) | false |
| #9-#11 | 7.12 (w. 18-20) | klient | true (szkic E, w. 52-53) |
| #12 | 4.12 (w. 21) | klient | true (szkic E) |
| #13, #14 | 3.12 (w. 22-23) | klient | true (szkic E) |

- `kolej`: „Czeka na odpowiedź studia: Nikt. We wszystkich rozmowach ostatnia wiadomość jest od studia” (LEADY w. 27-28;
  tak samo R14P w. 34, R15W w. 45), więc `klient` dla każdej rozmowy z ostatnią wiadomością od studia.
- Dni bez godziny zapisane jako sam dzień (RRRR-MM-DD). `szkic` to stan na 15.12; szkice powstały 14-15.12 (RYNEK w. 214),
  pole nie ma daty, więc przy kontroli na wcześniejszy dzień nie mówi, od kiedy szkic czeka. Treści szkiców (z imionami)
  zostają w LEADY.
- `nastepny_kontakt` (runda 3): uzgodniona data następnego kontaktu. Tylko #3: 2027-01-02 (LEADY w. 12, kolumna „Następny krok”:
  „2.01.2027 zapytać o termin”; RYNEK 8.1 pkt 1: „(#3): kontakt 2.01”; klient chce zakres „po nowym roku”). Pozostałe leady `null`.
  Do tej daty #3 nie jest w liście „do zrobienia” (follow_up, termin_w_odpowiedzi, martwy_okres); w liczniku „0 z 13” zostaje.
- Historia `etapy`: daty etapów z kolumny „Etap” i raportów; #1 `ogledziny` 14.12 (w. 10: „info od właściciela 14.12”;
  R14P w. 5), #8 `stracony` 14.12 (R14P w. 35). Na 12.12 oba leady są jeszcze zapytaniami.

## Treści (publikacje)

| Dzień | Tytuł | Rodzaj | Źródło |
|---|---|---|---|
| 1.12 | Prezent dla kogoś, kto ma wszystko | post | CSV w. 29 |
| 3.12 | Audi SQ7, czyszczenie wnętrza | rolka | CSV w. 27-28 |
| 4.12 | Chcesz mieć święty spokój, -10% | post | CSV w. 25-26 |
| 6.12 | Nie wiesz, co wybrać na prezent (rolka bonu) | rolka | CSV w. 23-24 |
| 7.12 | Cały korek trąbi | rolka | CSV w. 22 |
| 8.12 | Nic nie chcę na święta, bon 450 | post | CSV w. 20-21 |
| 9.12 | Elastomerowa powłoka | post | CSV w. 18-19 |
| 10.12 | Bon E36 | post | CSV w. 16-17 |
| 13.12 17:00 | Co daje wygłuszenie nadkoli | post | CSV w. 14-15; R14P w. 29 (godzina) |
| 15.12 17:25 | Nie jesteśmy najtańsi | rolka | CSV w. 59-60; R15W Posty (godzina) |

Kanał: `instagram`, gdy post ma wiersz IG (FB w uwagach); 6.12 `facebook` (główny zasięg z reklamy na FB).

## Decyzje

| id | Kiedy | Co | Źródło |
|---|---|---|---|
| d1 | 15.11 | budżet 1 500 zł/mies. | `Leady-i-kamienie-milowe.md` w. 3-4 |
| d2 | 18.11 | bez gratisów i rabatów | `audyt/00-Podsumowanie.md` w. 50-51; `Strategia-zysku.md` dźwignia 2 |
| d3 | 8.12 (pierwszy zapis) | kod ŚWIĘTA -10% na samo wygłuszanie do 31.12, bez pakietów | CENY w. 82 i tabela 3.1; `Plan-pierwszy-klient.md` w. 46. Data decyzji nieznana |
| d4 | 6.12 (start) | B1 9 zł do 19.12 | MJ w. 17; OCENA w. 13 |
| d5 | 10.12 21:30 | wyłączenie wiadomości po starcie formularza | OCENA w. 51; MJ w. 71; RYNEK 11 pkt 7 |
| d6 | 14.12 ok. 17:00 | formularz 12 → 42 zł, elastomer wyłączony | R14P Rekomendacje i w. 46-48; wynik z R15W Trend |
| d7 | 15.12 15:34 | elastomer włączony i zostaje | MJ w. 10 i 106; RYNEK plan 3 |
| d8 | 15.12 16:19 | wiadomości z powrotem 12 zł | MJ w. 78 i 104; RYNEK plan 3 (bez edycji do 22.12) |
| d9 | 15.12 16:26 | formularz 42 → 15 zł | MJ w. 79 i 105; RYNEK plan 3 (do 21.12) |
| d10 | 7.12 | wstrzymać Google Ads (SNS - Wygłuszanie); wynik do 6.12: 270,21 zł, 67 kliknięć, 0 klientów | GADS w. 153-155; OCENA w. 53 (wznowić z filmem i pomiarem telefonów); RYNEK plan 8. Powód niezapisany |

## profil.json

Cennik: CENY tabela 3.1 (w. 57-60: drzwi przód 1 590, nadkola przód 1 290, drzwi + nadkola przód 2 790, rozszerzone 5 290)
i w. 64 (pakiety 01-08: 1 290, 1 990, 2 990, 3 990, 3 590, 5 290, 6 990, 12 490; 01, 02 i 05 z przekreśloną wyższą ceną).
Nazwa pakietu 06 („PROTECT & COMFORT”) ze strony `strona/cennik.html`. Miasto: `Plan-pierwszy-klient.md` w. 51 (Piława).
Limit 1 500 zł: `Leady-i-kamienie-milowe.md` w. 4. Zasady: `Plan-pierwszy-klient.md` w. 37 (Claude nie pisze do klientów),
`audyt/00-Podsumowanie.md` w. 51 (bez gratisów i rabatów), CENY w. 82 (kod ŚWIĘTA), RYNEK plan 10 (rabat leada #3),
`meta-analiza/README.md` (reklamy tylko odczyt), OCENA w. 38-40 (cena i dwa terminy).

## kurs.json: progi i dlaczego

| Próg | Wartość | Uzasadnienie |
|---|---|---|
| koszt_zgloszenia, koszt_kontaktu | 25 zł | OCENA w. 50 („zgłoszenie do 25 zł”); RYNEK 6.2 („cel był 25 zł”) |
| koszt_rozmowy | 15 zł | Dokumenty: rozmowa kosztowała ok. 11-12 zł (OCENA w. 9, MJ w. 67), RYNEK plan 9 celuje w 10-15 zł. Wybrano górę przedziału 15 zł: przy `mnoznik_kosztu` 2 alarm wypada przy 30 zł, czyli dawnym celu „do 30 zł” (`Plan-pierwszy-klient.md` w. 14) |
| koszt_klienta | 200 zł | `Leady-i-kamienie-milowe.md` w. 65 („do 200 zł”, 10% wartości zlecenia) |
| czas_odpowiedzi_min | 15 | RYNEK plan 2 |
| strona_docelowa_proc | 50 | R15W („poniżej połowy”) |
| przerwa_tresci_dni | 3 | OCENA w. 47 („bez przerw dłuższych niż 3 dni”) |
| dni_bez_kontaktu | 2 | wartość z umowy; przy ok. 1 rozmowie dziennie (12 zł budżetu, 12 zł za rozmowę) 2 dni bez kontaktu to sygnał (R15W liczy „3 dni z rzędu”) |
| mnoznik_kosztu | 2 | `rynek-wroclaw/05-zasady-meta.md` reg. 19 (wyłączenie przed 7 dniami dopiero przy 3×; 2× = zmiana) |
| min_wydatki_oceny | 50 zł | wartość z umowy; raporty biorą ok. 60 zł dla formularza (R14W Rekomendacje) |
| termin_w_odpowiedzi_proc | 100 | RYNEK plan 2 („100% odpowiedzi z terminem”) |
| zapytanie_ogledziny_proc | 40 | RYNEK plan 2 i 6.2 („min. 40%”) |

Budżet: 50 zł dziennie i 1 500 zł miesięcznie (R15W w. 13). Okres i plan: RYNEK sekcja 8 (16.12.2026-15.01.2027), 15 punktów
skrótowo; `koszt` jako liczba tylko tam, gdzie plan podaje kwotę (0 zł, Google ok. 450 zł/mies.), opis w `koszt_opis`.
Cele c1-c4: RYNEK, „Cel na 15.01.2027 (szac.)”: 25-35 rozmów i zapytań, 8-12 oględzin, 3-5 klientów z zadatkiem, 5 opinii
(w polu `cel` dolna granica, przedział w nazwie). c5-c8: RYNEK plan 2, 3 i 9. Kamienie: RYNEK plan 1, 3, 4, 5, 8, 10, 15
(„pierwszy tydzień stycznia” zapisany jako 6.01, koniec bloku 8.2).
