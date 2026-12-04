# „Prezent”, motyw dźwięku 6: onomatopeje (4.12.2026)

Pomysł: z obu stron pudełka komiksowe napisy hałasu z auta (BRUM, SZSZSZ, STUK, BRZĘK, DUDUDU, WRRR; Inter SemiBold,
wersaliki). Najdalej od pudełka duże i pełne, z czerwonym przesuniętym cieniem i kreskami akcentu, bliżej coraz mniejsze
i bledsze, przy bokach pudełka na wysokości wstążki tylko „…”. Hałas jest na zewnątrz, przy pudełku cisza.
Źródło: `zrob.py` (lista `HALAS`, `KRESKI`, `CISZA`) + `prezent.css` bez zmian; pudełko, paleta, kroje i treść jak w „Prezencie”,
fala ze wstążki usunięta.

- iter-1: sześć napisów w dwóch pionowych kolumnach, krycie 1 / 0,55 / 0,3, „…” przy pudełku. Czyta się, ale sztywno, BRZĘK dotyka prawej krawędzi, a „…” wisi pod napisami bez związku z pudełkiem.
- iter-2: napisy schodzą ukośnie z górnych rogów ku wstążce, „…” na wysokości wstążki; największe dostały czerwony przesunięty cień (komiksowo). Kierunek „z zewnątrz do środka” wyraźny; prawa strona nadal ciasno przy krawędzi.
- iter-3: próba cienkiej czerwonej kreski przekreślającej mniejsze napisy. Za dużo środków naraz, małe napisy przestały być czytelne; odrzucone.
- iter-4: bez przekreśleń, same rozmiary i krycie (1 / 0,5 / 0,28), mniejsze największe napisy, odstęp od krawędzi. Czysto i uporządkowanie, ale trochę płasko.
- iter-5: krótkie kreski akcentu przy BRUM i BRZĘK od strony zewnętrznej (hałas przychodzi spoza kadru). Lewa kreska dotykała litery B, prawe za blisko krawędzi.
- iter-6: BRUM przesunięty w prawo, kreski przestawione. Lewa kolumna nie szła monotonicznie ku pudełku (SZSZSZ bardziej na zewnątrz niż BRUM).
- iter-7: SZSZSZ i DUDUDU przesunięte tak, że każda strona idzie stopniowo ku pudełku; sprawdzona wersja 4:5. Środkowa kreska przy BRZĘK prawie dotykała K.
- iter-8: kreski przy BRZĘK odsunięte (margines 50 px). Wersja końcowa, 9:16 i 4:5 z jednego źródła.

Kontrola iter-8: check_image ok (1080×1920, ostra), feed_cut góra 0,0 / dół 0,0.
