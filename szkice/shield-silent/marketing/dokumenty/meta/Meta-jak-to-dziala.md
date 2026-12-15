# Meta: co jest czym, skąd są liczby i dlaczego jest 0 leadów

Stan na 15.12.2026, ok. 16:00. Wszystko poniżej sprawdzone na żywo w Ads Manager, w historii zmian konta i w Business Suite, nie tylko przepisane z raportów agenta.

## 1. Krótko: co się dzieje

1. **Od 10.12 o 21:30 nie ma żadnych nowych rozmów, bo wyłączono reklamy na wiadomości** (kampania „Wiadomości - Cisza”, reklamy S1, S4, S5). Dawały rozmowę za ok. 11-12 zł. W historii zmian jest to zapisane jako zmiana z Twojego konta. Każda zmiana zrobiona w Twoim Chrome, także przez sesję Claude, ma Twoje imię i nazwisko.
2. **Pieniądze poszły na formularz, który prawie nie działa.** Od 9.12 kosztował ok. 112 zł i dał 1 zgłoszenie (lead #1). W same dni 13-15.12 wydał 54 zł, ludzie kliknęli 26 razy i nie było ani jednego zgłoszenia. Ludzie klikają, otwiera się formularz z telefonem, autem i terminem, i rezygnują. Meta sama oznacza tę kampanię jako „Niskie wyniki”.
3. **Najwięcej wyświetleń (te 6 tys.) ma rolka bonów, bo to ona jest reklamą B1.** Na Facebooku 5 890 wyświetleń, z tego 5 690 z reklamy. Bez reklamy rolka miałaby ok. 200.
4. **Dziś o 15:34 z Twojego konta włączono z powrotem promowanie posta o elastomerze (30 zł dziennie).** Wczoraj o 17:26 było wyłączone. Przez 3 dni nie wydało ani złotówki, więc szkody nie ma, ale przy pracującej kampanii budżet dzienny wynosi teraz razem do 81 zł.

## 2. Co teraz działa (15.12)

| Nazwa w Meta | Co to jest | Cel | Budżet dzienny | Stan | Wydane od startu |
|---|---|---|---|---|---|
| Formularz - Cisza (F1, F4) | kampania z Ads Manager | zgłoszenia z formularza | 15 zł (od 15.12, wcześniej 42 zł od 14.12, 12 zł od 9.12) | **włączona** | ok. 112 zł, 1 zgłoszenie |
| Ruch - bon (B1, rolka bonów) | kampania z Ads Manager, reklama z istniejącej rolki | kliknięcia do shieldnsilent.pl/bon | 9 zł, do 19.12 | **włączona** | ok. 84 zł, ok. 200 kliknięć, 0 bonów (do sprawdzenia w sklepie) |
| Post: „Nowość u nas: elastomerowa powłoka” | **promowany post** (przycisk „Promuj”, 13.12) | zgłoszenia z formularza | 30 zł | **włączony dziś 15:34** | 0 zł (Meta go nie emituje) |
| Wiadomości - Cisza (S1, S4, S5) | kampania z Ads Manager | rozmowy w Messengerze i na IG | 12 zł | **włączona ponownie 15.12** (przerwa 10-15.12) | 158,62 zł, ok. 13 rozmów |
| Post: „Chcesz mieć święty spokój na święta?” | promowany post (5.12) | rozmowy | 21 zł | wyłączony | 0 zł, nigdy nie ruszył |

Do tego 2 wersje robocze w Business Suite („Pozyskaj kontakty” z 10.12 i „Zwiększ liczbę odwiedzin profilu” z 6.12). To porzucone szkice, nic nie wydają.

**Dlaczego widzisz „jedną reklamę”, a jest ich kilka:** Meta pokazuje reklamy w trzech miejscach i w każdym inaczej.
- **Na poście / w aplikacji Facebooka** widać tylko posty promowane przyciskiem „Promuj” (teraz elastomer). Reklamy z Ads Manager tam się nie pokazują, chyba że jak B1 korzystają z istniejącego posta.
- **Business Suite → Reklamy** pokazuje promowane posty jako „Promowany post na Facebooku”, a kampanie z Ads Manager jako „Nazwa > 1 zestaw reklam > 2 reklamy”. Na „Podsumowaniu reklam” widać tylko kilka ostatnich.
- **Ads Manager** pokazuje wszystko. Liczy się tylko ten widok.

## 3. Co jest czym

**Miejsca**
- **Ads Manager** (adsmanager.facebook.com): pełne zarządzanie reklamami. Tu jest prawda o tym, co jest włączone, ile kosztuje i co daje. „Historia” (ikona zegara po zaznaczeniu kampanii) pokazuje, kto i kiedy co zmienił.
- **Business Suite** (business.facebook.com): strona FB i konto IG w jednym. Posty, skrzynka (Messenger i IG), statystyki postów, uproszczony widok reklam, Centrum kontaktów (zgłoszenia z formularza).
- **Promuj / boost**: szybka reklama zrobiona z jednego posta. W Ads Manager ląduje jako osobna kampania o nazwie „Post: ...”. Ma własny budżet i łatwo o niej zapomnieć.

**Poziomy reklamy (od góry)**
1. **Kampania**: cel (wiadomości, formularz, ruch na stronę) i u nas także budżet dzienny.
2. **Zestaw reklam**: komu i gdzie (Wrocław + 40 km, wiek, FB/IG).
3. **Reklama**: konkretna grafika albo film z tekstem (S1, F4, B1...).

**Liczby**
- **Wyświetlenia**: ile razy materiał pojawił się na ekranie. Jedna osoba może dać kilka.
- **Widzowie**: ile różnych kont to widziało. Od 31.10.2026 Meta zastąpiła tym dawny „Zasięg” w statystykach Facebooka.
- **Częstotliwość**: wyświetlenia podzielone przez widzów. Powyżej 3 w tygodniu ludzie zaczynają mieć dość reklamy.
- **Kliknięcia linku / CTR**: ile osób kliknęło przycisk albo link i jaki to procent wyświetleń.
- **Wyświetlenia strony docelowej**: ile kliknięć naprawdę załadowało stronę. Przy B1 tylko ok. 1 na 3 kliknięcia kończy się wejściem na /bon (48 ze 157 w dniach 7-13.12). Reszta to przypadkowe kliknięcia w rolkach albo ludzie, którzy zamknęli stronę, zanim się wczytała.
- **Wyniki / Koszt wyniku**: zależą od celu kampanii. W formularzu wynik to zgłoszenie, w ruchu kliknięcie, w wiadomościach rozmowa. **Licznik rozmów w Meta pokazuje pustą kreskę, choć ludzie piszą.** Rozmowy liczy się w skrzynce.
- **„X z reklam”** przy poście: ta część wyświetleń pochodzi z płatnej reklamy, a nie z zasięgu organicznego.

**Dlaczego liczby się różnią między ekranami:** statystyki w Business Suite kończą się zwykle na wczoraj („Ostatnie 30 dni: 15 lis - 14 gru”). Ads Manager pokazuje okres, który ustawisz, także dzisiaj. Do tego dochodzi przypisanie wyniku: wynik liczy się do 7 dni po kliknięciu albo do 1 dnia po obejrzeniu reklamy.

## 4. Dlaczego jeden post ma 6 tys. wyświetleń, a inne 0-200

| Materiał | Facebook | Instagram | Skąd ta liczba |
|---|---|---|---|
| Rolka bonów (6.12) | 5 890, z tego 5 690 z reklamy B1 | 379 | płacimy 9 zł dziennie |
| „Cały korek trąbi” (rolka AI, 7.12) | razem ok. 1 000 | | rolki Meta pokazuje obcym, ale ogląda się je średnio 4 s |
| Audi SQ7 (rolka, 3.12) | 23 | 794 | IG pokazuje rolki obcym, na FB prawie nikt nas nie obserwuje |
| Posty ze zdjęciem (nadkola 13.12, bon E36 10.12, elastomer 9.12) | **0** | 217-275 | na FB strona ma 7 obserwujących, więc zdjęcia nie trafiają do nikogo |

Wniosek: na Facebooku organicznie działają tylko rolki, a zdjęcia mają 0. Na IG (40 obserwujących) każdy post ma ok. 200 wyświetleń. Same posty nie dadzą klientów przed świętami. Leady dają tylko reklamy i dobra odpowiedź na wiadomość.

## 5. Dlaczego trend idzie w dół

| Okres | Co działało | Wydane | Kontakty | Koszt kontaktu |
|---|---|---|---|---|
| 26.11-10.12 | reklamy na wiadomości S1, S4, S5 | 158,62 zł | ok. 13 rozmów | ok. 12 zł |
| 9.12-15.12 | formularz F1, F4 | ok. 112 zł | 1 zgłoszenie | ok. 112 zł |
| 6.12-15.12 | bon B1 | ok. 84 zł | ok. 200 kliknięć, ok. 1/3 doszła na stronę | bonów: brak danych |

1. **Wyłączyliśmy kanał, który dawał kontakty.** Ocena z 9.12 kazała wyłączyć wiadomości, gdy ruszy formularz, licząc, że formularz da numery telefonów. Nie dał: w formularzu trzeba od razu podać telefon nieznanemu studiu, a w Messengerze wystarczy jedno kliknięcie „Ile kosztuje?”.
2. **Rozmowy z wiadomości też nie zamieniały się w klientów,** bo w odpowiedziach brakowało konkretnego terminu (zob. `leady.md`). Problem jest więc podwójny: mniej kontaktów i słabe domykanie tych, które są.
3. **Budżet się rozjechał:** bony (B1) i elastomer to przekaz inny niż „cisza w aucie”. Ocena z 9.12 mówiła: elastomer wstrzymać do lutego, reklamę bonów do obcych traktować jako słabą.
4. **Święta:** 24-27.12 to martwy okres, a część osób pisze „po nowym roku” (lead #3). Jeśli ktoś ma przyjechać przed świętami, trzeba go umówić w tym tygodniu.

## 6. Co z tego wynika (do decyzji właściciela, nic nie zostało zmienione)

1. **Włączyć z powrotem „Wiadomości - Cisza” (12-15 zł dziennie).** To jedyna kampania, która dawała kontakty za ok. 12 zł. Pierwsza odpowiedź zawsze z ceną dla tego auta i dwoma terminami.
2. **Formularz zmniejszyć z 42 do ok. 15 zł dziennie** albo zostawić do progu 250 zł (zostało ok. 140 zł). Przy obecnym wyniku 0 zgłoszeń za 54 zł w 3 dni nie ma sensu dawać mu 42 zł dziennie.
3. **Wyłączyć promowanie elastomeru,** albo potwierdzić, że włączenie dziś o 15:34 było celowe.
4. **B1 (bony):** sprawdzić w sklepie, czy sprzedał się jakikolwiek bon. Jeśli nie, wyłączyć przed 19.12.
5. **Dziś wysłać szkice A, B, C z `leady.md`** (leady #2, #6, #7). Każdy ma cenę i dwa terminy w tym tygodniu. To najszybsza droga do klienta przed świętami. Szkice wysyłasz tylko Ty.

Proponowany budżet: 12-15 zł (wiadomości) + 15 zł (formularz) + 9 zł (bon do 19.12) = ok. 36-39 zł dziennie, zamiast 81 zł teraz.

## 7. Co agent raportujący zrobił dobrze, a co źle

**Dobrze:**
- Liczby się zgadzają z Ads Manager i Business Suite: formularz 49,43 zł za 7-13.12 z 1 zgłoszeniem, B1 157 kliknięć i 48 wejść na stronę, FB 0 wyświetleń postów ze zdjęciem, rolka bonów 5 690 z 5 890 wyświetleń z reklamy.
- Poprawnie zauważył, że 14.12 włączono elastomer (30 zł dziennie), i zaproponował wyłączenie.
- Zbudował rejestr 14 leadów ze szkicami odpowiedzi według zasady: cena i dwa terminy.

**Źle albo za słabo:**
- **Nie powiązał spadku kontaktów z wyłączeniem reklam na wiadomości 10.12.** Napisał tylko, że „dopływ kontaktów słabnie”. To był najważniejszy wniosek.
- W południe 14.12 dał trend 🟢 za jedne umówione oględziny, mimo 4 dni bez nowego kontaktu. Uczciwiej byłoby 🟡 albo 🔴.
- Rekomendował „nie ruszać formularza” po podniesieniu budżetu do 42 zł, choć formularz miał 1 zgłoszenie za 49 zł przy celu 25 zł.
- Nie podał na górze raportu łącznego budżetu dziennego i listy wszystkich włączonych rzeczy, więc trudno było zobaczyć, ile reklam naprawdę działa.
- Dzisiejszy raport o 8:00 się nie odpalił, bo Mac albo aplikacja Claude nie działały. Raport z 14:00 ruszył dopiero o 15:51.
- Pierwsze, ręczne uruchomienie 14.12 zmieniło reklamy (wyłączyło elastomer, podniosło budżet formularza do 42 zł). W raporcie jest napisane, że na Twoją prośbę, a w historii Meta widać to jako Twoje zmiany.

Instrukcja agenta jest poprawiona (patrz `README.md`): każdy raport zaczyna się od listy włączonych kampanii z budżetem i od zmian z historii Meta od ostatniego raportu. Agent porównuje też kanały między sobą i nie daje 🟢 bez nowych kontaktów.

## 8. Zmiany po tej analizie (15.12.2026, na prośbę właściciela)
- Ok. 16:30: włączona z powrotem kampania „Wiadomości - Cisza” (S1, S4, S5, 12 zł dziennie).
- Ok. 16:40: budżet „Formularz - Cisza” zmniejszony z 42 do 15 zł dziennie. Dziś formularz wydał już ok. 23 zł, więc na dziś praktycznie skończył.
- Elastomer (30 zł dziennie) zostaje: właściciel włączył go świadomie.
- Suma budżetów: ok. 66 zł dziennie (12 + 15 + 9 + 30), po końcu bonu 19.12 ok. 57 zł.
