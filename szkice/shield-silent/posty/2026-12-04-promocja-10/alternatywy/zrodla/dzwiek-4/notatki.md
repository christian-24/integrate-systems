# „Prezent”, motyw dźwięku N = 4: „Korektor” (4.12.2026)

Pomysł: po obu stronach pudełka na podłożu stoją złote słupki korektora graficznego. Daleko od pudełka są wysokie i
nierówne (hałas z zewnątrz), bliżej coraz niższe, przy samym pudełku zostaje płaski półokrąg (cisza). Fala ze wstążki
usunięta, pozioma wstążka znów jest prostym pasem na korpusie. Pudełko, paleta, kroje i treść bez zmian.
Źródło: `zrob.py` (funkcja `korektor()`, stałe `SZER`, `SKOK`, `LEWE`, `PRAWE`) + `prezent.css`.

- iter-1: 8 cienkich słupków (18 px) na stronę, wysokie przy krawędzi, kropka przy pudełku; czytelne, ale słupki za cienkie, a prawa strona rosła równo jak wykres albo ikona zasięgu.
- iter-2: słupki z segmentów jak w korektorze LED; za dużo drobnych elementów, wyglądało jak monety i konkurowało z pudełkiem, prawa strona dotykała pudełka. Odrzucone.
- iter-3: wróciłem do pełnych słupków, 6 na stronę, 24 px (połowa wstążki), odstęp 32 px od pudełka; czysto, ale prawa strona nadal równa rampa.
- iter-4: nierówne wysokości w głośnej części po obu stronach, żeby czytało się jak dźwięk, nie jak wykres; kontrast głośno/cicho za słaby.
- iter-5: najwyższe słupki do 300–304 px, mocniejszy kontrast; sprawdzona wersja 4:5. Zaokrąglone dolne końce odklejały słupki od podłoża.
- iter-6: słupki stoją płasko na podłożu, zaokrąglony tylko górny koniec (jak koniec wstążki), przy pudełku płaski półokrąg 12 px. Wersja końcowa.

Kontrola iter-6: ostra, 1080×1920, ok; feed_cut góra 0.0, dół 0.0.
