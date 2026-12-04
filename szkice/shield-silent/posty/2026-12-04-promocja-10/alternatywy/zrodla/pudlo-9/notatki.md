# pudło-9: karta z −10% wychodzi z prezentu

Pomysł: z otwartego czerwonego pudła wysuwa się kremowa karta (jak kartka z życzeniami / bon) z podwójną złotą
obwódką; u góry cienki złoty głośnik w złotym medalionie z ornamentem, pod nim czerwone −10%, „na wygłuszenia”
(Playfair italic) i mały KOD ŚWIĘTA. Wieko z kokardą odrzucone w prawo, za kartą. Zawieszka i pianka usunięte.

- iter-1: układ (karta 330 px, wieko w prawo, wstążka na froncie); −10% wychodzi poza obwódkę, cień karty twardy.
- iter-2: −10% 108 px, miękki cień (feDropShadow), ornament z rombami; ciemny pas nad krawędzią brudzi KOD.
- iter-3: głośnik w podwójnym złotym kółku (medalion), treść wyżej, cień tylko na dole karty.
- iter-4: ikona wyśrodkowana optycznie, delikatna złota poświata za kartą, ciemniejsza krawędź frontu; 4:5 sprawdzone.
- iter-5: poświata słabsza, KOD ŚWIĘTA 17/24 px; kontrola ok, feed_cut góra/dół 0.0.
- iter-6: wstążka na wierzchu krawędzi frontu (złota krawędź); zbliżenie karty: czytelne, ostre.
- iter-7: render 9:16 i 4:5, kontrola ok.
- iter-8 (poprawka koordynatora): na karcie „na wszystkie wygłuszenia”, dolny wiersz usunięty, adres dosunięty pod
  linię podłoża; jeden wiersz 31 px wychodził poza obwódkę.
- iter-9: „na wszystkie / wygłuszenia” w dwóch wierszach (33 px), karta wyżej, blok treści przesunięty o 25 px w dół
  (wyważenie po usunięciu wiersza); kontrola ok w 9:16 i 4:5, feed_cut 0.0/0.0. Wynik.
