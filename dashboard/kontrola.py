"""Kontrola jakości posta przed wysłaniem (okno publikacji na Osi czasu): twarda kontrola grafiki w kodzie
i wynik kontroli modelem z pliku kontrola.md w folderze posta. Tylko Pillow (bez numpy).

Twarda kontrola, osobno dla każdego miejsca publikacji z pola kanał: posta:
- rozdzielczość: post co najmniej 1080 px krótszego boku, story 1080×1920 (grafika-story.png);
- ostrość: wariancja Laplasjanu skali szarości w kafelkach 8×8 (obraz zmniejszony do 1080 px szerokości),
  bierzemy 90. percentyl kafelków, żeby duże gładkie tła memów nie zaniżały wyniku. Próg OSTROSC = 400 dobrany
  na grafikach z szkice/*/posty (30.11.2026): istniejące grafiki 547–3700, te same po rozmyciu Gaussa (promień 2)
  45–114, po zmniejszeniu do 1/3 i powiększeniu z powrotem (typowy „porozmazywany” obraz) 84–258;
- kadr: Facebook i Instagram w kanale pokazują obraz w proporcjach od 4:5 do 1,91:1; wyższy przycinają do 4:5.
  Pas, który zniknie, z dużą gęstością krawędzi (FIND_EDGES > 60 na więcej niż KRAWEDZ pikseli) to treść
  (napis, cena) przy krawędzi, którą kadr utnie. To przybliżenie: zdjęcie z drobną fakturą też ma krawędzie,
  dlatego wynik brzmi „może uciąć treść”, a dokładną ocenę robi kontrola modelem;
- story: kanał ze story albo Instagramem wymaga grafika-story.png 1080×1920 (bez niej Instagram pokaże post
  na tle, jak udostępnienie).

kontrola.md (zapisuje agent po „Sprawdź post”): pierwszy wiersz „ocena: ok” albo „ocena: do poprawy”,
potem punkty „- …”."""
import json
import os
import re

OSTROSC = 400.0
KRAWEDZ = 0.10
POST_MIN = 1080
STORY = (1080, 1920)
FEED = (0.8, 1.91)
_KERNEL = None


def _lap():
    global _KERNEL
    if _KERNEL is None:
        from PIL import ImageFilter
        _KERNEL = ImageFilter.Kernel((3, 3), [0, 1, 0, 1, -4, 1, 0, 1, 0], scale=1, offset=128)
    return _KERNEL


def sharpness(im):
    """90. percentyl wariancji Laplasjanu w kafelkach 8×8 (skala szarości, szerokość najwyżej 1080 px)."""
    from PIL import ImageStat
    g = im.convert("L")
    if g.width > 1080:
        g = g.resize((1080, max(1, round(g.height * 1080 / g.width))))
    lap = g.filter(_lap())
    w, h, n, vals = lap.width, lap.height, 8, []
    for i in range(n):
        for j in range(n):
            box = (i * w // n, j * h // n, (i + 1) * w // n, (j + 1) * h // n)
            if box[2] > box[0] and box[3] > box[1]:
                vals.append(ImageStat.Stat(lap.crop(box)).var[0])
    vals.sort()
    return vals[int(len(vals) * 0.9)] if vals else 0.0


def edge_density(im, box):
    """Udział pikseli silnej krawędzi w prostokącie (krawędzie liczone na całym obrazie)."""
    from PIL import ImageFilter, ImageStat
    e = im.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 60 else 0)
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = max(1, x0), max(1, y0), min(e.width - 1, x1), min(e.height - 1, y1)
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return ImageStat.Stat(e.crop((x0, y0, x1, y1))).mean[0] / 255


def feed_cut(im):
    """Pasy, które aplikacja utnie w kanale (obraz wyższy niż 4:5 albo szerszy niż 1,91:1): [(nazwa, gęstość)]."""
    w, h = im.size
    r = w / h
    out = []
    if r < FEED[0] - 0.005:
        cut = (h - round(w / FEED[0])) // 2
        out = [("góra", edge_density(im, (0, 0, w, cut))), ("dół", edge_density(im, (0, h - cut, w, h)))]
    elif r > FEED[1] + 0.005:
        cut = (w - round(h * FEED[1])) // 2
        out = [("lewa", edge_density(im, (0, 0, cut, h))), ("prawa", edge_density(im, (w - cut, 0, w, h)))]
    return out


def check_image(path, story=False):
    """{"plik", "rozmiar", "ostrosc", "ostra", "rozmiarOk", "ok", "opis"} dla jednego pliku grafiki."""
    from PIL import Image
    with Image.open(path) as im:
        im.load()
        w, h = im.size
        s = sharpness(im)
    size_ok = (w >= STORY[0] and h >= STORY[1]) if story else min(w, h) >= POST_MIN
    sharp = s >= OSTROSC
    bad = [x for x, ok in (("rozmazana", sharp), ("za mała" if not story else "nie 1080×1920", size_ok)) if not ok]
    opis = "Grafika%s: %s, %d×%d" % (" story" if story else "", " i ".join(bad) if bad else "ostra", w, h)
    return {"plik": os.path.basename(path), "rozmiar": [w, h], "ostrosc": round(s, 1), "ostra": sharp,
            "rozmiarOk": size_ok, "ok": sharp and size_ok, "opis": opis}


def places(channel):
    """Miejsca publikacji z pola kanał: (facebook, instagram, story); bez kanału: facebook i instagram."""
    low = str(channel or "").lower()
    out = []
    if "facebook" in low or re.search(r"\bfb\b", low):
        out.append("facebook")
    if re.search(r"instagram(?!\s*story)", low) or "reels" in low:
        out.append("instagram")
    if "story" in low or "instagram" in low:
        out.append("story")
    return out or ["facebook", "instagram"]


def check_post(folder, channel=""):
    """Twarda kontrola grafiki posta po miejscach publikacji: [{"miejsce", "ok", "opis", …}]. Brak grafiki: []."""
    main = next((os.path.join(folder, n) for n in ("grafika.png", "grafika.jpg") if os.path.isfile(os.path.join(folder, n))), None)
    if not main:
        return []
    from PIL import Image
    out, info = [], check_image(main)
    where = places(channel)
    for m in where:
        if m == "story":
            st = os.path.join(folder, "grafika-story.png")
            if os.path.isfile(st):
                x = check_image(st, story=True)
                out.append(dict(x, miejsce="Story"))
            else:
                out.append({"miejsce": "Story", "ok": False, "plik": "", "opis": "Story: brak grafika-story.png (1080×1920)"})
            continue
        name = "Facebook" if m == "facebook" else "Instagram"
        x = dict(info, miejsce=name)
        if m == "instagram":                    # API Instagrama odrzuca 9:16: wariant 4:5 albo przycięty środek
            src, how = ig_source(folder, main)
            if how == "wariant":
                y = check_image(src)
                out.append(dict(y, miejsce=name, opis="%s: %s; %s" % (name, ig_note(folder, main), y["opis"])))
                continue
            if how == "przytnij":
                with Image.open(main) as im:
                    hit = [n for n, d in feed_cut(im) if d > KRAWEDZ]
                x.update(ok=info["ok"] and not hit,
                         opis="%s: %s%s; %s" % (name, ig_note(folder, main),
                                                " (może uciąć treść: %s)" % ", ".join(hit) if hit else "", info["opis"]))
                out.append(x)
                continue
        with Image.open(main) as im:
            cut = feed_cut(im)
        hit = [n for n, d in cut if d > KRAWEDZ]
        if hit:
            x.update(ok=False, opis="%s: kadr 4:5 może uciąć treść (%s)" % (name, ", ".join(hit)))
        else:
            x["opis"] = "%s: %s%s" % (name, info["opis"], " (aplikacja przytnie do 4:5)" if cut else "")
        out.append(x)
    return out


def read_review(folder):
    """Wynik kontroli modelem z kontrola.md: {"ocena": "ok"|"do poprawy", "punkty": [...], "at": mtime} albo None."""
    path = os.path.join(folder, "kontrola.md")
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            raw = f.read(20000)
        at = os.path.getmtime(path)
    except OSError:
        return None
    m = re.search(r"^\s*(?:\*\*)?ocena(?:\*\*)?\s*:\s*\**\s*(ok|do poprawy)", raw, re.I | re.M)
    pts = [re.sub(r"^\s*[-*]\s+", "", x).strip() for x in raw.splitlines() if re.match(r"^\s*[-*]\s+\S", x)]
    return {"ocena": m.group(1).lower() if m else "", "punkty": pts[:12], "at": int(at)}


# ---------- recenzja właściciela (marketing/recenzje.md projektu) ----------
REVIEW_FILE = "marketing/recenzje.md"
OCENY = {"tak": "tak, w tę stronę", "popraw": "do poprawy", "odrzuc": "odrzucam"}
REVIEW_HEAD = ("# Recenzje postów\n\n"
               "Ocena właściciela w oknie publikacji (Marketing → Oś czasu): kierunek dla agentów, którzy przygotowują "
               "posty i plan publikacji. Wiersz: `- data recenzji | dzień publikacji | publikacja | ocena | dlaczego`, "
               "najnowsze na dole. Ocena: tak, w tę stronę / do poprawy / odrzucam.\n\n")
_LINE = re.compile(r"^- (\d{4}-\d\d-\d\d) \| (\d{4}-\d\d-\d\d|) \| (.*?) \| (tak, w tę stronę|do poprawy|odrzucam) \| ?(.*)$")


def _clean(text, n):
    return re.sub(r"\s+", " ", str(text or "").replace("|", "/")).strip()[:n]


def add_review(cards, day, title, ocena, why, today, write=None):
    """Dopisuje wiersz recenzji (plik tworzy, gdy go nie ma). write(path, text): zapis atomowy panelu."""
    path = os.path.join(cards, REVIEW_FILE)
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read()
    except FileNotFoundError:
        raw = REVIEW_HEAD
    line = "- %s | %s | %s | %s | %s" % (today, day, _clean(title, 160), OCENY[ocena], _clean(why, 300))
    raw = (raw if raw == REVIEW_HEAD else raw.rstrip("\n") + "\n") + line + "\n"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if write:
        write(path, raw)
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(raw)
    return line


def read_reviews(cards):
    """[{"data", "dzien", "tytul", "ocena", "dlaczego"}] z marketing/recenzje.md, w kolejności pliku."""
    try:
        with open(os.path.join(cards, REVIEW_FILE), encoding="utf-8", errors="replace") as f:
            raw = f.read(400000)
    except OSError:
        return []
    out = []
    for x in raw.splitlines():
        m = _LINE.match(x.strip())
        if m:
            out.append({"data": m.group(1), "dzien": m.group(2), "tytul": m.group(3), "ocena": m.group(4),
                        "dlaczego": m.group(5).strip()})
    return out


def reviews_of(cards, day, title):
    """Recenzje jednej publikacji (dzień i tytuł), najnowsza ostatnia."""
    t = _clean(title, 160)
    return [r for r in read_reviews(cards) if r["tytul"] == t and (not r["dzien"] or r["dzien"] == day)]


def add_decision(cards, day, title, why, today, write=None):
    """Wpis w DECYZJE.md (najnowsze na górze, pod tytułem pliku) przy „Odrzucam”."""
    path = os.path.join(cards, "DECYZJE.md")
    try:
        with open(path, encoding="utf-8") as f:
            raw = f.read()
    except FileNotFoundError:
        raw = "# Decyzje\n"
    entry = ("## %s: Odrzucony post „%s” (%s)\n\n- Kontekst: recenzja posta w oknie publikacji (Marketing → Oś czasu).\n"
             "- Decyzja: odrzucam. Dlaczego: %s\n- Skutki: agenci nie powtarzają tego kierunku (marketing/recenzje.md).\n"
             "- Kto: właściciel\n\n" % (today, _clean(title, 120), day, _clean(why, 300)))
    lines = raw.split("\n")
    i = next((n for n, x in enumerate(lines) if x.startswith("## ")), None)
    if i is None:
        new = raw.rstrip("\n") + "\n\n" + entry
    else:
        new = "\n".join(lines[:i]) + ("\n" if i else "") + entry + "\n".join(lines[i:])
    if write:
        write(path, new)
    else:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)


VARIANT = re.compile(r"^wariant-(\d{1,3})\.png$", re.I)


def check_variants(folder, channel=""):
    """Twarda kontrola każdego wariantu posta (wariant-N.png i wariant-N-story.png), tak jak grafiki po wyborze
    wariantu w oknie publikacji: [{"plik", "ok", "opis", …}]. Brak wariantów: []."""
    try:
        names = sorted((n for n in os.listdir(folder) if VARIANT.match(n)), key=lambda n: int(VARIANT.match(n).group(1)))
    except OSError:
        return []
    from PIL import Image
    story = "story" in places(channel)
    out = []
    for name in names:
        x = check_image(os.path.join(folder, name))
        with Image.open(os.path.join(folder, name)) as im:
            cut = feed_cut(im)
        hit = [n for n, d in cut if d > KRAWEDZ]
        if hit:
            x.update(ok=False, opis="%s: kadr 4:5 może uciąć treść (%s)" % (name, ", ".join(hit)))
        else:
            x["opis"] = "%s: %s" % (name, x["opis"])
        out.append(x)
        st = name[:-4] + "-story.png"
        if os.path.isfile(os.path.join(folder, st)):
            y = check_image(os.path.join(folder, st), story=True)
            out.append(dict(y, opis="%s: %s" % (st, y["opis"])))
        elif story:
            out.append({"plik": st, "ok": False, "opis": "%s: brak (story 1080×1920)" % st})
    return out


# ---------- Instagram: obraz w feedzie od 4:5 do 1,91:1 (9:16 API odrzuca) ----------
IG_FILES = ("grafika-4x5.png", "grafika-instagram.png")
_HEAD = re.compile(r"^###\s*Wariant\s+(\d{1,3})\s*(.*)$", re.I | re.M)


def _ratio(path):
    from PIL import Image
    with Image.open(path) as im:
        return im.size[0] / im.size[1]


def _feed_ok(r):
    return FEED[0] - 0.005 <= r <= FEED[1] + 0.005


def _variant_titles(folder):
    """{numer wariantu: tytuł bez numeru i bez dopisku w nawiasie} z „### Wariant N · … (…)” w post.md albo
    w warianty.md (archiwum wariantów po planie, wyslane.py)."""
    text = ""
    for n in ("post.md", "warianty.md"):
        try:
            with open(os.path.join(folder, n), encoding="utf-8", errors="replace") as f:
                text += f.read(40000) + "\n"
        except OSError:
            pass
    out = {}
    for m in _HEAD.finditer(text):
        t = re.sub(r"\([^)]*\)\s*$", "", m.group(2)).strip(" ·-—:").strip().lower()
        out[int(m.group(1))] = re.sub(r"\s+", " ", t)
    return out


def ig_source(folder, main):
    """Skąd Instagram weźmie obraz do feedu: (ścieżka, sposób). sposób: "" (grafika mieści się w 4:5–1,91:1),
    "wariant" (plik 4:5 z folderu: grafika-4x5.png, grafika-instagram.png albo wariant-N.png z tym samym tytułem
    w „## Warianty” co wariant równy grafice), "przytnij" (środek przycięty do 4:5 albo 1,91:1)."""
    try:
        if _feed_ok(_ratio(main)):
            return main, ""
    except OSError:
        return main, ""
    for n in IG_FILES:
        p = os.path.join(folder, n)
        try:
            if os.path.isfile(p) and _feed_ok(_ratio(p)):
                return p, "wariant"
        except OSError:
            pass
    try:
        with open(main, "rb") as f:
            raw = f.read()
    except OSError:
        return main, "przytnij"
    dirs = [folder]
    try:                                    # po planie warianty leżą w archiwum posta (wyslane.json: archiwum)
        with open(os.path.join(folder, "wyslane.json"), encoding="utf-8") as f:
            arch = str(json.load(f).get("archiwum") or "")
        if arch and os.path.isdir(os.path.join(folder, arch)):
            dirs.append(os.path.join(folder, arch))
    except (OSError, ValueError, AttributeError):
        pass
    for d in dirs:
        try:
            names = sorted((n for n in os.listdir(d) if VARIANT.match(n)), key=lambda n: int(VARIANT.match(n).group(1)))
        except OSError:
            continue
        same = []
        for n in names:
            try:
                with open(os.path.join(d, n), "rb") as f:
                    if f.read() == raw:
                        same.append(int(VARIANT.match(n).group(1)))
            except OSError:
                pass
        titles = _variant_titles(folder)
        if d != folder:
            titles.update(_variant_titles(d))
        want = {titles.get(k) for k in same if titles.get(k)}
        for n in names:
            k = int(VARIANT.match(n).group(1))
            if k in same or titles.get(k) not in want:
                continue
            try:
                if _feed_ok(_ratio(os.path.join(d, n))):
                    return os.path.join(d, n), "wariant"
            except OSError:
                pass
    return main, "przytnij"


def feed_crop(im):
    """Środek obrazu w proporcjach feedu: wyższy niż 4:5 do 4:5 (1080×1920 -> 1080×1350, bez górnych i dolnych
    285 px), szerszy niż 1,91:1 do 1,91:1. Inny obraz bez zmian."""
    w, h = im.size
    r = w / h
    if r < FEED[0] - 0.005:
        nh = round(w / FEED[0])
        top = (h - nh) // 2
        return im.crop((0, top, w, top + nh))
    if r > FEED[1] + 0.005:
        nw = round(h * FEED[1])
        left = (w - nw) // 2
        return im.crop((left, 0, left + nw, h))
    return im


def ig_jpeg(folder, main, out):
    """JPEG dla Instagrama (API przyjmuje tylko JPEG) z obrazu z ig_source; przycięty środek, gdy nie ma wariantu.
    -> (ścieżka JPEG, sposób)."""
    from PIL import Image
    src, how = ig_source(folder, main)
    with Image.open(src) as im:
        feed_crop(im.convert("RGB")).save(out, "JPEG", quality=92)
    return out, how


STORY_FILE = "grafika-story.png"


def story_problem(folder):
    """Czy grafika story nadaje się do publikacji przez API: "" albo powód. Wymaga grafika-story.png 9:16,
    co najmniej 1080×1920 (większa zostaje zmniejszona do 1080×1920)."""
    path = os.path.join(folder or "", STORY_FILE)
    if not folder or not os.path.isfile(path) or os.path.islink(path):
        return "Story: brak grafika-story.png (1080×1920)"
    try:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
    except ImportError:
        return "Story: na serwerze nie ma biblioteki Pillow (python3-pil)"
    except OSError:
        return "Story: nie da się odczytać grafika-story.png"
    if w * STORY[1] != h * STORY[0] or w < STORY[0]:
        return "Story: grafika-story.png ma %d×%d, potrzebne 1080×1920" % (w, h)
    return ""


def story_jpeg(folder, out):
    """JPEG 1080×1920 z grafika-story.png (Instagram przyjmuje tylko JPEG) -> ścieżka."""
    from PIL import Image
    with Image.open(os.path.join(folder, STORY_FILE)) as im:
        im = im.convert("RGB")
        if im.size != STORY:
            im = im.resize(STORY, Image.LANCZOS)
        im.save(out, "JPEG", quality=92)
    return out


def ig_note(folder, main):
    """Opis kontroli dla Instagrama, gdy grafika nie mieści się w kadrze feedu: "" albo „… użyję wariant-2.png (4:5)”."""
    src, how = ig_source(folder, main)
    if how == "wariant":
        from PIL import Image
        with Image.open(src) as im:
            w, h = im.size
        return "grafika poza 4:5–1,91:1, wyślę %s (%d×%d)" % (os.path.basename(src), w, h)
    if how == "przytnij":
        return "grafika poza 4:5–1,91:1, wyślę przycięty środek %s" % ("4:5" if _ratio(main) < 1 else "1,91:1")
    return ""


def main(argv):
    """python3 kontrola.py <folder posta> [kanał] [--warianty]: twarda kontrola grafiki (z --warianty: każdego
    wariantu); kod 1, gdy coś nie przechodzi."""
    variants = "--warianty" in argv
    argv = [a for a in argv if a != "--warianty"]
    if not argv:
        print("Użycie: python3 kontrola.py <folder posta> [kanał, np. \"instagram, facebook, instagram story\"] "
              "[--warianty]")
        return 2
    if variants:
        res = check_variants(argv[0], " ".join(argv[1:]))
        if not res:
            print("Brak wariant-N.png w folderze posta.")
            return 1
        for r in res:
            print(("OK    " if r["ok"] else "UWAGA ") + r["opis"]
                  + ("" if "ostrosc" not in r else " (ostrość %s, próg %d)" % (r["ostrosc"], OSTROSC)))
        return 0 if all(r["ok"] for r in res) else 1
    res = check_post(argv[0], " ".join(argv[1:]))
    if not res:
        print("Brak grafika.png w folderze posta.")
        return 1
    for r in res:
        print(("OK    " if r["ok"] else "UWAGA ") + r["opis"] + ("" if "ostrosc" not in r else " (ostrość %s, próg %d)" % (r["ostrosc"], OSTROSC)))
    return 0 if all(r["ok"] for r in res) else 1


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
