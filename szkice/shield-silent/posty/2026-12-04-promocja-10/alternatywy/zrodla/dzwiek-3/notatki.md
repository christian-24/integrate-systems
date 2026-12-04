# „Prezent”, motyw dźwięku 3: „Pudełko pochłania hałas” (4.12.2026)

Źródło: `zrob.py` (generuje `dzwiek-3-9x16.html` i `dzwiek-3-4x5.html`) + `prezent.css` bez zmian. Pudełko, paleta, kroje
i treść jak w „Prezencie”; fali ze wstążki nie ma, pozioma wstążka znów jest prosta. Parametry łuków w `LUKI` w `zrob.py`.

Pomysł: z obu stron nadchodzą łuki fal z niewidocznego źródła za krawędzią kadru. Są wypukłe w stronę pudełka (fala
idzie DO pudełka), przy krawędzi grube i pełne, coraz cieńsze i bledsze, i gasną przed pudełkiem. Wokół pudełka zostaje
pusty pas, czyli strefa ciszy.

- iter-1: 5 łuków w tuszu z każdej strony, źródło blisko krawędzi; za ciężkie i za ciemne, zewnętrzne łuki ucięte krawędzią kadru, kształt jak nawiasy.
- iter-2: łuki płaskie (źródło daleko), cieńsze, tusz z krycie 0.6 do 0.1, w całości w kadrze; spokojniej, ale szare i najmniejsze łuki przy pudełku, czyli układ jak przy dźwięku wychodzącym z pudełka.
- iter-3: złoto ciemniejsze (#D9A928) zamiast tuszu, ciepłe i spójne ze wstążką; nadal łuki maleją w stronę pudełka, co podpowiada „pudełko gra”.
- iter-4: odwrócony przyrost: źródło tuż za krawędzią, łuki rosną i spłaszczają się w drodze do pudełka, jak fala od zewnętrznego źródła; kierunek czytelny, ale mocno zakrzywione łuki wyglądały jak ikony wi-fi.
- iter-5: źródło dalej (x = −300), łagodniejsza krzywizna, zewnętrzny łuk od x = 100, w linii z podłożem; równowaga między falą a ikoną.
- iter-6: wygaszanie po krzywej (t^1.6): łuki trzymają grubość i kolor dłużej, a gasną dopiero przy pudełku, pas ciszy ok. 80 px; sprawdzona też wersja 4:5. Wersja końcowa.

Kontrola iter-6 (9:16): ostra, 1080×1920, ok; feed_cut góra 0.0, dół 0.0.
