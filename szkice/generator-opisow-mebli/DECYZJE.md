# Decyzje: Opisarnia (generator opisów mebli)

Każda decyzja to osobny wpis, najnowsze na górze. Nagłówek wpisu: `## RRRR-MM-DD: krótki tytuł`.
Szkic z kopii na Macu; źródła: decyzje/decyzje.json i docs/adr/ (ADR 0001–0030). Uzupełnione danymi z PC (audyt 2026-11-14).

## 2026-12-18: Plan publikacji 18–23.12: jeden post produktowy na 22.12, typ liczony z tytułu
- Kontekst: zadanie panelu podało „Brakuje: produkt 2”, bo panel liczy wiersz „Opublikuj post …” z kanałem reels jako film (post_kind w agents.py), więc nie policzył posta o Centrum opisów z 21.12. Według definicji z zadania (typ z tytułu: „Opublikuj post” = produkt) w zakresie były już: przeróbka 1 (18.12), memy 2 (19 i 20.12), produkt 1 (21.12). Plik marketing/recenzje.md nie istnieje.
- Decyzja: dopisany jeden post produktowy na 22.12 (pierwszy wolny dzień): „Opis pod Allegro: wybierasz profil, zanim klikniesz Generuj” (profil marketplace z zakresu KARTA.md, temat dotąd nieużyty). 23.12 zostaje wolny (decyzja go/no-go). Dwa nowe posty dałyby 3 produkty w tygodniu, czyli więcej, niż mówi rytm.
- Skutki: tydzień 18–23.12 ma memy 2, przeróbkę 1, produkt 2. Licznik panelu dalej pokaże produkt 0, dopóki posty z kanałem reels liczy jako filmy; do poprawy w panelu, nie w kampanii. Odwracalne: wiersz można przesunąć albo usunąć przed przygotowaniem posta.
- Kto: agent

## 2026-12-14: Plan publikacji 14–21.12: gotowy mem z 19.12 w harmonogramie, dni i tematy
- Kontekst: rytm kampanii to memy 2, przeróbki 1, produkt 2 w tygodniu; w zakresie 14–21.12 były tylko filmy z 15 i 17.12 (nie liczą się do rytmu). Mem na 19.12 („Łatwe w czyszczeniu”) był już przygotowany w posty/, ale bez wiersza w harmonogramie. Plik marketing/recenzje.md (recenzje właściciela) nie istnieje.
- Decyzja: 16.12 post o edycji wyniku, 18.12 przeróbka łóżka 160 × 200, 19.12 gotowy mem „Łatwe w czyszczeniu”, 20.12 mem „Kolor: jak na zdjęciu”, 21.12 post o Centrum opisów. 14.12 pominięty (brak czasu na przygotowanie posta w dniu publikacji). Tematy bez powtórek względem wcześniejszych postów; kierunek z brakującego pliku recenzji zastępują reguły STYL.md (tylko to, co daje konto Free, bez wymyślonych liczb).
- Skutki: tydzień ma 5 publikacji według rytmu i 2 filmy. Odwracalne: wiersze można przesunąć albo usunąć przed przygotowaniem posta; właściciel zmienia propozycję w oknie publikacji.
- Kto: agent

## 2026-12-04: Projekt wstrzymany do 14.12.2026
- Kontekst: właściciel skupia pracę na Oprogramowani, Shield & Silent i aplikacji parafialnej.
- Decyzja: Projekt wstrzymany do 14.12.2026 — decyzja właściciela.
- Skutki: agenci, Automat, raport PM i marketing nie biorą zadań projektu; zadania, terminy i zakres bez zmian. Panel wznowi projekt sam w dniu wznowienia.
- Kto: właściciel

## 2026-12-05: Film AI „Pierwsze zdanie opisu” — przykład i język poleceń
- Kontekst: film z 12.12 (sposób: ai) wychodzi tego samego dnia co post „Pierwsze zdanie opisu decyduje, czy kupujący czyta dalej”; narzędzia AI do wideo słabo rozumieją polskie polecenia i źle generują tekst w kadrze.
- Decyzja: film używa tego samego własnego przykładu co post (szafka RTV, te same dwa zdania). Polecenia dla AI są po angielsku, napisy i lektor (syntetyczny, CapCut) po polsku; wszystkie napisy dodaje CapCut, nie generator. Meble w stylu ilustracji 3D „clay”, bez ludzi i rąk.
- Skutki: film i post mówią jednym głosem; brak literówek z generatora w kadrze; brak ujęć udających prawdziwy produkt. Jedyny prawdziwy ekran to zrzut ekranu Opisarni (scena 6).
- Kto: agent

## 2026-12-02: Zgoda na maile aktywacyjne i powiadomienie o limicie
- Kontekst: forma D przyjęta w pytaniu 14 obejmuje instrukcje aktywacyjne i komunikat o wykorzystaniu limitu.
- Decyzja: uzależnić dwie instrukcje od udokumentowanej zgody na e-mail marketingowy. W trzecim mailu podać wyłącznie stan limitu, a wysyłkę uzależnić od testu równowagi.
- Skutki: konta bez zgody nie otrzymają instrukcji e-mailem. Komunikat o limicie kieruje do licznika. Cena planu Solo i link do zakupu pozostają poza tym szablonem.
- Kto: agent

## 2026-12-01: Źródło rejestracji w pomiarze kanałów
- Kontekst: po checkpoincie pytanie 12 przewiduje liczenie kont według kanału pozyskania.
- Decyzja: zapisywać oddzielnie opcjonalny parametr `utm_source` i odpowiedź z listy w formularzu. Link może prowadzić na stronę główną lub do rejestracji. Przy nawigacji bez przeładowania strona przechowuje UTM w pamięci. W zestawieniu pierwszeństwo ma UTM, potem odpowiedź z formularza.
- Skutki: oba sygnały można porównać, a każde konto trafia do jednej grupy. Konta bez źródła trafiają do grupy „brak danych”. Zapytanie jest w metryki.md.
- Kto: agent

## 2026-11-30: Przykładowa komoda do posta na 4 grudnia
- Kontekst: post pokazuje przeróbkę jednego zdania w PL i DE dla sprzedawców mebli.
- Decyzja: użyć danych demonstracyjnych białej matowej komody z lakierowanego MDF, o wymiarach 120 × 80 × 40 cm i z trzema szufladami otwieranymi na nacisk. Oba opisy zredagować z tych samych atrybutów.
- Skutki: przykład jest gotowy do oceny właściciela. Przed publikacją właściciel zatwierdza tekst i ilustrację.
- Kto: agent

## 2026-11-30: Darmowy przegląd opisu: zasady zgłoszeń i rejestr bez danych osobowych
- Kontekst: forma A z marketing/formy-grudzien.md (przyjęta w pytaniu 14) potrzebuje ogłoszenia, przypomnienia i szablonów. Do ustalenia zostały szczegóły: jak przyjmować zgłoszenia, co zapisywać, jak długo i czy przypomnienie wychodzi, gdy miejsca się skończą.
- Decyzja: 10 miejsc, jedna oferta na osobę, zgłoszenia do pt. 11.12 (link w komentarzu albo w wiadomości prywatnej), odpowiedź w 48 h, ostatnie do 13.12; jedno przypomnienie do osoby, która nie odpisała na wynik. Rejestr zgłoszeń w marketing/przeglad-opisu.md bez imion, nazwisk i nazw firm; link do oferty tylko do wysłania wyniku, wiersze usuwane po go/no-go 23.12 (zostają sumy). Bez zbierania e-maili; link do rejestracji tylko w wiadomości z wynikiem. Przy 10 zgłoszeniach przed 8.12 zamiast posta z przypomnieniem idzie komentarz „miejsca zajęte”. Ogłoszenie i przypomnienie jako posty w folderach posty/ według STYL.md (Facebook i LinkedIn, grafika z szablonu).
- Skutki: przegląd nie tworzy listy kontaktów, więc nie wymaga osobnej zgody marketingowej. Pomiar 14.12 liczy konta po dacie rejestracji, bez łączenia ich z osobą. Odwracalne do publikacji 1.12: daty i limit zmienia się w post.md i przeglad-opisu.md.
- Kto: agent

## 2026-11-26: Film A w wersji AI: ekran z filmu z 20.11, polecenia AI po angielsku
- Kontekst: zadanie zleciło scenariusz filmu A (publikacja 27.11) do zrobienia w narzędziu AI, a ten sam film panel nagrał już 20.11 jako nagranie ekranu (posty/2026-11-20-film-a-opis-pl-de/film.mp4, obejrzane przez właściciela). AI nie może pokazać prawdziwej Opisarni, a udawanie ekranu jest zakazane.
- Decyzja: wersja AI ma 8 scen po 5 s: 3 sceny AI (hak, problem, efekt) z ilustracyjną komodą bez ludzi, napisów i logo; 4 sceny ekranu wycięte z filmu z 20.11 (oznaczone „zrzut ekranu”); plansza końcowa w edytorze w kolorach studio/marka.json. Polecenia dla AI po angielsku (narzędzia wideo rozumieją je dokładniej), napisy i lektor po polsku. Opis pod filmem zostaje z post.md z 20.11.
- Skutki: właściciel nie nagrywa ekranu na nowo; do publikacji 27.11 może wybrać film z 20.11 albo wersję AI. Odwracalne: scenariusz ma stan „propozycja”.
- Kto: agent

## 2026-11-25: Post 3 (rachunek ryzyka eksportu): poprawione zdanie o 38% zwrotów
- Kontekst: draft z 26.06 pisał, że 38% zwrotów mebli to rozbieżność między opisem a tym, co klient rozpakował. W danych projektu (CLAUDE.md, dane rynkowe) 38% to rozbieżność zdjęcie–rzeczywistość, nie opis.
- Decyzja: w poście zdanie mówi o zdjęciu, a opis przedstawia jako drugą połowę tej samej oferty. Usunięte też uogólnienie „niemiecki kupujący czyta dokładniej i mniej wybacza” (brak źródła w repozytorium). Ostatni akapit według planu 10 kont, punkt 4 (post 3). Post tylko w wersji LinkedIn, bo tylko ten kanał ma wiersz w kampanii.
- Skutki: post nie przypisuje liczbie 38% więcej, niż mówi źródło. Odwracalne do chwili publikacji.
- Kto: agent

## 2026-11-24: Filmy na grudzień: 6 publikacji, podział 3 panel, 2 AI, 1 właściciel
- Kontekst: karta ma pole „nagrywa: panel 50, ai 40, ty 10”, a harmonogram kampanii (kampanie/staly-rytm.md) kończył się na 27.11 i nie miał filmów na grudzień. Realne okno według marketing/formy-grudzien.md to 1–18.12 (po 20.12 sprzedawcy nie odpisują), decyzja go/no-go 23.12.
- Decyzja: 6 filmów w dniach 3, 7, 10, 12, 15 i 17.12 (dwa na tydzień, poza dniami innych publikacji właściciela: 1, 4, 8 i 18.12). Przy 6 filmach podział 50/40/10 daje 3 panel, 2 AI, 1 właściciel. Kolejność (panel, AI, panel, AI, ty, panel) jest taka, w jakiej panel sam przydziela sposób kolejnym filmom. Tematy z planu 10 kont (slot B), form grudniowych (C, D, B) i gotowych draftów LinkedIn. Film nagrywany telefonem to mierzenie prawdziwego mebla, bo tylko tam potrzebna jest prawdziwa rzecz.
- Skutki: właściciel ma 6 publikacji po 15 min i jedno nagranie telefonem (ok. 30 min, 14.12). Sposób wpisany w wierszu to propozycja; gdy panel przydzieli inaczej, zmienia się tylko sposób wykonania, temat zostaje. Odwracalne: wiersz można usunąć albo przesunąć przed przygotowaniem scenariusza.
- Kto: agent

## 2026-11-21: Porządki: odpowiedź „z 4” w pytaniu 8 bez dopytywania
- Kontekst: na pytanie 8 w KARTA.md (ilu kontaktów na LinkedIn, w tym z branży meblowej) właściciel odpowiedział „z 4”. Odpowiedź jest niejednoznaczna, a od liczby zależał tylko szacunek 2–4 kont z postów i moment uruchomienia rezerwy.
- Decyzja: czytam ją jako około 4 kontakty z branży meblowej i nie zadaję pytania ponownie. Postów nie liczę jako źródła kont w prognozie na 30.11; rezerwa (partia 4) rusza według punktu 7 planu, czyli przy mniej niż 4 kontach Free 25.11, bez przyspieszania.
- Skutki: żadne zadanie ani termin się nie zmienia; główne źródła kont to 23 zaproszenia i wiadomości do znajomych. Gdy liczba kontaktów jest inna, wystarczy poprawić odpowiedź w karcie; prawdziwy wynik pokaże pomiar 25.11.
- Kto: agent

## 2026-11-21: Porządki: wdrożenie SEC-2 i SEC-4 wykonuje agent za zgodą
- Kontekst: zadanie „Wdróż poprawki SEC-2 i SEC-4 na produkcję” było u właściciela (20 min) i składało się z poleceń w terminalu (push, sprawdzenie CI, `caddy validate`, `curl`).
- Decyzja: zadanie przechodzi na agenta z polem `wymaga: zgoda`; właściciel tylko zgadza się na wdrożenie.
- Skutki: gdy agent nie ma uprawnienia do push albo dostępu do serwera Opisarni, zadanie kończy się blokadą z nazwą brakującego uprawnienia. Odwracalne: wystarczy przywrócić `kto: ty`.
- Kto: agent

## 2026-11-21: Porządki: grupy na Facebooku wyszukuje agent, dubel zamknięty
- Kontekst: „Wybierz 3–5 grup sprzedawców na Facebooku i przeczytaj regulaminy” było u właściciela (30 min); obok wisiało zadanie „Dokończ: nazw i regulaminów grup…” z tym samym zakresem i dopiskiem o przepisach o mailach marketingowych.
- Decyzja: listę grup z zasadami o promocji przygotuje agent (marketing/grupy-facebook.md w folderze karty); „Dokończ…” zamknięte jako dubel, a sprawdzenie przepisów o mailach przeniesione do „Przygotuj teksty 3 maili aktywacyjnych z oceną RODO”.
- Skutki: u właściciela zostaje dołączenie do grup i pisanie w nich. Regulamin grupy prywatnej może być widoczny dopiero po dołączeniu; agent zaznaczy to przy grupie.
- Kto: agent

## 2026-11-21: Porządki: firmy z uwagami w wiadomości 1 (STIPA, Ramaro i cztery bez potwierdzonego eksportu)
- Kontekst: zadanie „Przygotuj szkice wiadomości 1…” zostawiło otwarty wybór: STIPA i Ramaro mają strony po niemiecku, a przy Alan Meble, Meble North, Miloni i VERYSIMPL draft nie potwierdza sprzedaży za granicę. Plan (marketing/plan-10-kont.md, punkt 5) każe pomijać firmy, które mają już opisy po niemiecku.
- Decyzja: STIPA pominięta (ma niemiecką wersję sklepu). Ramaro dostaje zaproszenie; wiadomość 1 tylko wtedy, gdy opisy produktów nie są po niemiecku. Cztery firmy bez potwierdzonego eksportu zostają z szablonem: odpowiedź „nie mamy opisów po niemiecku” też otwiera rozmowę.
- Skutki: 23 zaproszenia zamiast 24. Fakty pochodzą z researchu z czerwca i lipca; właściciel sprawdza firmę 2 minuty przed kontaktem i może zdecydować inaczej.
- Kto: agent

## 2026-11-21: Porządki: identyfikatory kont własnych jako zadanie właściciela
- Kontekst: pytanie 11 w KARTA.md ma odpowiedź przyjmującą sposób (podać identyfikatory raz), ale samych liczb nie ma; zna je tylko właściciel. Bez nich pomiar 23.11 liczy konto z testu rejestracji z 18.11 jako konto Free.
- Decyzja: nowe zadanie „Podaj identyfikatory kont własnych i testowych do pomiaru” (właściciel, 5 min, 2026-11-23) zamiast kolejnego pytania w karcie; wpisanie do metryki.md zrobi agent. Zadanie „Zdecyduj go/no-go” dostało czas 15 min.
- Skutki: w KARTA.md nie ma pytania bez odpowiedzi. Zadania „Przejrzyj stare filmy przed nagraniem filmu C” (skutek pytania 6) nie zakładam: filmy nagrywa teraz panel ze scenariusza, a filmu C nie ma w harmonogramie do 30.11.
- Kto: agent

## 2026-11-18: Maile weryfikacyjne przywrócone
- Kontekst: przy rejestracji nie przychodził mail weryfikacyjny; Brevo wyłączył nieużywany klucz SMTP 14.10, więc nikt nie mógł dokończyć rejestracji (0 kont).
- Decyzja: nowy klucz SMTP Brevo w .env produkcji (/home/deploy/generator-opisow-mebli, nie /opt jak w docs/deploy-hetzner.md), restart backendu i workera.
- Skutki: rejestracja działa; promocja może ruszyć. Klucz ujawniony w rozmowie do usunięcia w Brevo.
- Kto: właściciel

## 2026-11-18: Pierwsze 10 kont: wariant B
- Kontekst: pomiar startowy 18.11: 0 kont, 0 aktywnych, 0 płacących; checkpoint 30.11 wymaga co najmniej 10 kont Free.
- Decyzja: plan z marketing/plan-10-kont.md w wariancie B: 4 posty LinkedIn, 3 filmy, 24 firmy w 3 partiach i 10–15 wiadomości do znajomych z branży; 0 zł, ok. 8 h w 12 dni. Najpierw sprawdzenie rejestracji (mail weryfikacyjny).
- Skutki: publikuje i pisze do ludzi tylko właściciel; punkt kontrolny 25.11 (mniej niż 4 konta uruchamia rezerwę).
- Kto: właściciel

## 2026-11-14: Faza marketing i terminy etapów
- Kontekst: produkcja aktualna, Stripe live, JDG zarejestrowana.
- Decyzja: projekt przechodzi w fazę marketingu (promocja i ocena zwrotu); terminy: produkcja 17.11, checkpoint 30.11, go/no-go 23.12, ZDJ-5 tylko po „go” w styczniu 2027.
- Skutki: widok „Pokaz” rozwijany dalej po poprawie UI.
- Kto: właściciel

## 2026-10-29: Silnik Claude Haiku z zapasowym Mistralem
- Kontekst: wybór dostawcy LLM w produkcji.
- Decyzja: Claude Haiku jako główny silnik, Mistral jako zapas; przełączenie od 2026-11-13 (#123, ADR 0045).
- Skutki: backend produkcyjny potrzebuje klucza Anthropic; wg stanu z 06.11 go nie miał.
- Kto: właściciel, Claude Code

## 2026-10-27: Cele walidacji zamiast bramki 200 adresów
- Kontekst: bramka ADR 0001 niespełniona; Brevo wyłączył klucz SMTP 14.10.
- Decyzja: cele do 2026-12-23: 40 kont Free, 20 aktywnych, 3 płacących; checkpoint 30.11 (mniej niż 10 kont → zmiana kanałów).
- Skutki: formalna decyzja go/no-go przesunięta na 23.12. Rekomendacja z tego dnia: faza „utrzymanie + walidacja”.
- Kto: właściciel, Claude Code

## 2026-06-21: Auto-strojenie promptu z granicami przeciw dopasowaniu do zbioru testowego
- Kontekst: jakość opisów stroiliśmy ręcznie.
- Decyzja: automatyczna pętla wariant, ocena, wybór, z ograniczeniami przeciw overfittingowi (ADR 0030).
- Skutki: zmiany promptu przechodzą przez ocenę na zbiorze ewaluacyjnym.
- Kto: właściciel, Claude Code

## 2026-06-17: Ewaluacja promptu oddzielona od providera produkcyjnego
- Kontekst: harness strojenia używa sędziego AI.
- Decyzja: sędzia (OpenAI nano) działa tylko offline, z konfiguracją rozłączną od produkcji (ADR 0029).
- Skutki: produkcja zostaje na providerze zgodnym z RODO.
- Kto: właściciel, Claude Code

## 2026-06-17: Język niemiecki dla wszystkich, bez blokady planem
- Kontekst: DE był zablokowany w POST /generate.
- Decyzja: odblokowanie DE dla wszystkich użytkowników, także w demo anonima (ADR 0027).
- Skutki: quota anonima liczona per język.
- Kto: właściciel, Claude Code

## 2026-06-16: Bezpieczeństwo: gate skanu zależności, anonimizacja faktur, real-IP, jednolity 401
- Kontekst: audyt SEC-3, SEC-5, SEC-1 przed wejściem płacących.
- Decyzja: pip-audit i npm audit w CI, anonimizacja faktur przy usunięciu konta, real-IP za proxy, 401 zamiast 403 przeciw enumeracji użytkowników (ADR 0023–0026).
- Skutki: SEC-2 i SEC-4 nadal otwarte.
- Kto: właściciel, Claude Code

## 2026-06-13: Jeden prefiks /api i rewrite w proxy
- Kontekst: uruchomienie bez Dockera nie działało przez niespójne ścieżki.
- Decyzja: front woła tylko /api/*, proxy usuwa prefiks (ADR 0021).
- Skutki: działają oba tryby, Docker i natywny.
- Kto: właściciel, Claude Code

## 2026-06-10: Stripe i generacja wsadowa
- Kontekst: Faza 1, płatności i import.
- Decyzja: synchronizacja subskrypcji i idempotencja webhooków Stripe, faktury lokalne z interfejsem KSeF, batch przez Celery z pollingiem (ADR 0016–0019).
- Skutki: Stripe działa w trybie testowym; klucze produkcyjne podaje właściciel.
- Kto: właściciel, Claude Code

## 2026-06-08: Retencja historii 90 dni
- Kontekst: historia treści to dane klientów (RODO).
- Decyzja: retencja 90 dni z opcją usunięcia (ADR 0012); hasła hashowane argon2id (ADR 0010).
- Skutki: zadanie czyszczące w Celery beat.
- Kto: właściciel, Claude Code

## 2026-06-07: Routing SPA i sesja w cookie httpOnly
- Kontekst: front bez routingu i bez sesji.
- Decyzja: react-router-dom v6, sesja w cookie httpOnly z globalną obsługą 401 (ADR 0007, 0009).
- Skutki: trasy konta za RequireAuth.
- Kto: właściciel, Claude Code

## 2026-06-05: JDG i Stripe Billing
- Kontekst: forma działalności i płatności.
- Decyzja: jednoosobowa działalność, Stripe Billing, faktury pod KSeF przez ifirma/inFakt (ADR 0006).
- Skutki: _Do uzupełnienia: czy JDG jest zarejestrowana._
- Kto: właściciel

## 2026-06-05: Tani model i cennik 49/149/399 zł
- Kontekst: koszt LLM i cennik.
- Decyzja: tani model jako opcja kosztowa, cennik Solo 49, Pro 149, Max 399 zł (ADR 0005).
- Skutki: każdy model inny niż Mistral wymaga oceny rezydencji UE przed produkcją.
- Kto: właściciel

## 2026-06-05: Hosting Hetzner Cloud w UE
- Kontekst: gdzie hostować.
- Decyzja: Hetzner Cloud VPS, region DE, wszystko w Dockerze (ADR 0004).
- Skutki: runbook w docs/deploy-hetzner.md.
- Kto: właściciel

## 2026-06-05: Mistral API jako subprocesor (RODO)
- Kontekst: przetwarzanie danych klientów przez LLM.
- Decyzja: Mistral API, siedziba i dane w UE, bez trenowania na danych (ADR 0003).
- Skutki: DPA z Mistral do podpisania przed produkcją.
- Kto: właściciel

## 2026-06-05: Stack FastAPI, PostgreSQL 16, Redis 7, React i Vite
- Kontekst: wybór architektury.
- Decyzja: Python 3.12 + FastAPI, PostgreSQL 16, Redis 7, React 18 + Vite, LLM za interfejsem LLMProvider (ADR 0002).
- Skutki: Azure-ready przez konteneryzację.
- Kto: właściciel

## 2026-06-05: MVP jako darmowy tool walidacyjny
- Kontekst: ryzyko zbudowania produktu bez popytu.
- Decyzja: darmowy generator i lista mailowa; bramka go/no-go 200 adresów z branży w 4 tygodnie (ADR 0001).
- Skutki: bramka niespełniona; 2026-10-27 zastąpiona celami do 23.12.
- Kto: właściciel
