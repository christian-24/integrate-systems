# Animacje Oprogramowani

Krótkie animacje (15 s) w wyglądzie strony oprogramowani.com: pokazują jeden przebieg w programie zamiast karty
z hasłem. Źródłem jest `<folder>/animacja.json`, więc film zawsze można poprawić i wyrenderować od nowa.

- `przeplyw-zamowien/`: zamówienie wpada na platformie sprzedażowej i samo przechodzi do programu sprzedaży,
  potem rezerwacja, dokument i kolejne zamówienia; licznik „Przepisane ręcznie: 0”; plansza z hasłem.
- `cztery-excele/`: to samo zamówienie w czterech arkuszach (zamówienia, magazyn, wysyłki, faktury), w każdym inne dane;
  kursor klika sprzeczne komórki.
- `mail-erp/`: zamówienie przychodzi mailem i ktoś przepisuje je ręcznie do starego programu sprzedaży (wygląd
  programów z lat 2000, bez nazw i logo); zegar idzie, a na końcu przychodzi następny mail.
- `oferta-caly-system/`: mail z ofertą wdrożenia całego systemu, PDF na 14 stron, a to, o co firma pytała, jest jednym
  wierszem na ostatniej stronie.
- `zestawienie-piatek/`: piątek 15:40, zestawienie na poniedziałek sklejane ręcznie z eksportu i pliku z zamówieniami
  (kopiuj, wklej, cofnij, #N/D), zegar do 17:15.
  Animacje z oknami programów używają Tahomy i Arial z macOS: renderuj na Macu, nie na serwerze.
- `nagranie/scenariusz.md`: kartka na nagranie właściciela zza pleców (30% treści).

Render (Node w `~/.local/node/bin`; node_modules to dowiązanie do wzoru Shield & Silent, te same wersje Remotion):

```bash
cd ~/MarketingOprogramowani/animacje && PATH=~/.local/node/bin:$PATH node renderuj.mjs przeplyw-zamowien
```

Wynik: `wynik/animacja.mp4` (1080×1350), `wynik/animacja-story.mp4` (1080×1920), `wynik/okladka.jpg`.
Jedna klatka do podglądu: `node renderuj.mjs przeplyw-zamowien --klatka 120`.

Zasady jak przy grafikach (marketing/wyglad-grafik.md): Inter, kolory strony, bez nazw i logotypów cudzych programów
na ekranie („platforma sprzedażowa”, „program sprzedaży”), bez cen. Film bez dźwięku; muzykę dodaje się w Meta.
