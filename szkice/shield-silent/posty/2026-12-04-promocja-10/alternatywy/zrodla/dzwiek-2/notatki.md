# „Prezent”, motyw dźwięku nr 2: „Tryb wyciszenia” (4.12.2026)

Pomysł: supeł kokardy to okrągły kremowy medalion w złotej obwódce ze znakiem wyciszenia (głośnik i ×, jak przycisk
„wycisz” w telefonie). Fali ze wstążki nie ma, pozioma wstążka jest prosta; reszta pudełka, paleta, kroje i treść bez zmian.

Źródło: `zrob.py` (generuje `dzwiek-2-9x16.html` i `dzwiek-2-4x5.html`) + `dzwiek-2.css`. Medalion: stałe `MX, MY, MR`,
znak w funkcji `wyciszenie()`.

- iter-1: usunąłem falę, supeł zastąpiłem medalionem z głośnikiem, dwoma łukami i przekreśleniem; znak był ciasny, przekreślenie dochodziło do obwódki.
- iter-2: jeden łuk i krótsze przekreślenie z przerwą w kolorze tła; czytelniej, ale przerwa cięła głośnik na trzy kawałki.
- iter-3: głośnik w całości i znak × obok, jak przycisk wyciszenia; czysto i czytelnie, ale medalion przytłaczał małe pętle i wyglądał jak rozeta.
- iter-4: pętle kokardy powiększone o 15 %, znak o 12 %; medalion czyta się jako supeł kokardy.
- iter-5: cienka ciemniejsza złota linia wokół medalionu oddziela go od pętli tego samego koloru; sprawdzona wersja 4:5.
- iter-6: medalion (promień 56), pętle (×1,25) i znak (×1,25) większe, żeby znak był czytelny na telefonie; strefy 9:16 puste. Wersja końcowa.
