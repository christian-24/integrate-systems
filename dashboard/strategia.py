"""Strategia marketingu projektu (Marketing → Strategia): zbiera z plików projektu, co już jest, bez nowych plików
i bez wymyślonych liczb.

Części (klucz → źródło, miejsce zapisu przy edycji w panelu):
  cel       pola kampanii „cel”, „miernik”, „cel liczbowy”, „wynik”           kampanie/<plik>.md (nagłówek)
  grupa     sekcja kampanii „Grupa docelowa” (bez niej: sekcja z KARTA.md)   kampanie/<plik>.md (sekcja)
  przekaz   sekcja kampanii „Przekaz” (bez niej: sekcja z KARTA.md)          kampanie/<plik>.md (sekcja)
  rytm      pole „rytm” i „kanały” kampanii                                   kampanie/<plik>.md (nagłówek)
  kierunek  marketing/recenzje.md: ostatnie oceny i odrzucone z powodem      marketing/recenzje.md (cały plik)
  wyglad    marketing/wyglad-grafik.md: skrót (pierwszy akapit) i link        marketing/wyglad-grafik.md
  dokument  marketing/STRATEGIA.md (strategia pisana w Rozmowie, gdy jest)   marketing/STRATEGIA.md
  wyniki    ostatnie 4 tygodnie: wyświetlenia, kliknięcia, rozmowy, koszt reklam (tylko odczyt; wyniki.py, liczniki
            z sekcji „Wyniki i wnioski” kampanii)

Każda część ma „wersja” (skrót treści pliku); zapis z inną wersją to konflikt (plik zmienił się od odczytu).
Brak pliku albo pola to puste miejsce (None albo ""), nie błąd."""
import datetime
import hashlib
import os
import re

CAMPAIGN_DIR = "kampanie"
REVIEW_FILE = "marketing/recenzje.md"
LOOK_FILE = "marketing/wyglad-grafik.md"
DOC_FILE = "marketing/STRATEGIA.md"
SECTIONS = {"grupa": "Grupa docelowa", "przekaz": "Przekaz"}
CARD_SECTIONS = {"grupa": re.compile(r"grupa docelowa|odbiorc|klienci|dla kogo", re.I),
                 "przekaz": re.compile(r"przekaz|komunikat|obietnica", re.I)}
META_FIELDS = {"cel": ("cel", "miernik", "cel liczbowy", "wynik"), "rytm": ("rytm", "kanały")}
FILES = {"kierunek": REVIEW_FILE, "wyglad": LOOK_FILE, "dokument": DOC_FILE}
MAX_TEXT = 60000            # znaków w jednym zapisie pliku
MAX_FIELD = 400             # znaków w polu kampanii
REVIEWS_SHOWN = 5           # ostatnie oceny w części „Kierunek”
WEEKS = 4
META = re.compile(r"^-\s+([^:]{1,30}):\s*(.*?)\s*$")
HEAD = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
COUNTER_LINE = re.compile(r"^-\s+(\d{4}-\d\d-\d\d)\s+·\s+(.+?)\s+·", re.U)


def version(text):
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:16]


def _read(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


def campaign_files(cards):
    """kampanie/*.md karty (posortowane), bez plików pomocniczych zaczynających się od „.”."""
    base = os.path.join(cards, CAMPAIGN_DIR)
    try:
        names = sorted(n for n in os.listdir(base) if n.endswith(".md") and not n.startswith("."))
    except OSError:
        return []
    return ["%s/%s" % (CAMPAIGN_DIR, n) for n in names if os.path.isfile(os.path.join(base, n))]


def head_meta(text):
    """Pola „- klucz: wartość” przed pierwszą sekcją „## ” (nagłówek kampanii): {klucz małymi: wartość}."""
    out = {}
    for line in (text or "").split("\n"):
        if line.startswith("## "):
            break
        m = META.match(line.rstrip("\r"))
        if m:
            out[m.group(1).strip().lower()] = m.group(2)
    return out


def sections(text):
    """[(tytuł, poziom, numer wiersza nagłówka, treść)] sekcji ## i ### (treść bez nagłówka, przycięta)."""
    lines = (text or "").split("\n")
    heads = [(i, HEAD.match(l.rstrip("\r"))) for i, l in enumerate(lines)]
    heads = [(i, m) for i, m in heads if m and len(m.group(1)) in (2, 3)]
    out = []
    for k, (i, m) in enumerate(heads):
        level = len(m.group(1))
        end = next((j for j, n in heads[k + 1:] if len(n.group(1)) <= level), len(lines))
        out.append((m.group(2), level, i, "\n".join(lines[i + 1:end]).strip()))
    return out


def section_text(text, title):
    for name, level, _, body in sections(text):
        if level == 2 and name.strip().lower() == title.lower():
            return body
    return None


def card_section(card_text, key):
    """Sekcja KARTA.md pasująca do części (np. „Grupa docelowa”, „Odbiorcy”): (tytuł, treść) albo (None, None)."""
    for name, _, _, body in sections(card_text):
        if CARD_SECTIONS[key].search(name) and body:
            return name, body
    return None, None


def first_paragraph(text, limit=320):
    """Pierwszy akapit tekstu po tytule (skrót z linkiem w części „Wygląd”)."""
    for block in re.split(r"\n\s*\n", text or ""):
        b = block.strip()
        if b and not b.startswith("#"):
            b = re.sub(r"\s+", " ", b)
            return b if len(b) <= limit else b[:limit].rsplit(" ", 1)[0] + "…"
    return ""


def reviews(cards):
    """Kierunek z recenzji właściciela: ostatnie oceny i odrzucone z powodem (kontrola.read_reviews)."""
    import kontrola  # noqa: E402  (ten sam katalog)
    raw = _read(os.path.join(cards, REVIEW_FILE))
    rows = kontrola.read_reviews(cards) if raw is not None else []
    counts = {}
    for r in rows:
        counts[r["ocena"]] = counts.get(r["ocena"], 0) + 1
    return {"file": REVIEW_FILE, "exists": raw is not None, "text": raw or "", "wersja": version(raw or ""),
            "last": list(reversed(rows[-REVIEWS_SHOWN:])), "counts": counts,
            "rejected": [r for r in reversed(rows) if r["ocena"].startswith("odrzu")][:REVIEWS_SHOWN]}


def look(cards):
    raw = _read(os.path.join(cards, LOOK_FILE))
    return {"file": LOOK_FILE, "exists": raw is not None, "text": raw or "", "wersja": version(raw or ""),
            "summary": first_paragraph(raw) if raw else ""}


def document(cards):
    raw = _read(os.path.join(cards, DOC_FILE))
    return {"file": DOC_FILE, "exists": raw is not None, "text": raw or "", "wersja": version(raw or "")}


def campaign(cards, rel, card_text, parsed=None):
    """Jedna kampania: pola i sekcje z pliku, KARTA.md jako zapas dla grupy i przekazu."""
    raw = _read(os.path.join(cards, rel)) or ""
    meta = head_meta(raw)
    title = next((m.group(2) for m in map(HEAD.match, raw.split("\n")) if m and len(m.group(1)) == 1), rel)
    out = {"file": rel, "name": re.sub(r"^Kampania:\s*", "", title).strip(), "wersja": version(raw),
           "state": meta.get("stan", ""), "start": meta.get("start", ""), "end": meta.get("koniec", ""),
           "fields": {k: meta.get(k, "") for k in META_FIELDS["cel"] + META_FIELDS["rytm"]}}
    for key, sec in SECTIONS.items():
        body = section_text(raw, sec)
        if body:
            out[key] = {"text": body, "source": rel}
        else:
            name, body = card_section(card_text, key)
            out[key] = {"text": body or "", "source": "KARTA.md" if body else "", "cardSection": name or ""}
    if parsed:
        out["result"] = parsed.get("result")
        out["target"] = parsed.get("target")
        out["rhythm"] = parsed.get("rhythm")
        out["channels"] = parsed.get("channels") or []
        out["id"] = parsed.get("id", "")
    return out


def counters_by_day(raw):
    """Liczniki z sekcji „Wyniki i wnioski”: [(dzień, {licznik: liczba})], np. „- 2026-11-26 · linki 2 · …”."""
    body = section_text(raw or "", "Wyniki i wnioski") or ""
    out = []
    for line in body.split("\n"):
        m = COUNTER_LINE.match(line.strip())
        if not m:
            continue
        vals = {}
        for part in m.group(2).split(","):
            mm = re.match(r"^\s*([^\d]+?)\s+(\d+)\s*$", part)
            if mm:
                vals[mm.group(1).strip().lower()] = int(mm.group(2))
        if vals:
            out.append((m.group(1), vals))
    return out


def weeks(today, n=WEEKS):
    """[(od, do)] ostatnich n tygodni po 7 dni, najnowszy pierwszy (do = dziś)."""
    out = []
    for i in range(n):
        end = today - datetime.timedelta(days=7 * i)
        out.append(((end - datetime.timedelta(days=6)).isoformat(), end.isoformat()))
    return out


def results(pid, cards, data, today, ads=None, organic=None):
    """Wyniki ostatnich 4 tygodni z istniejących danych. ads: wyniki.Wyniki.ads(pid) ({"meta": {"rows"}, "google":
    {"rows"}}); organic(t, day) -> {kanał: {"liczby"}} z odczytów API. Bez danych w tygodniu: None w polu (nie 0).
    [{"od", "do", "wyswietlenia", "klikniecia", "rozmowy", "koszt", "posty"}], "zrodla": lista źródeł z danymi."""
    rows, sources = [], set()
    meta_rows = ((ads or {}).get("meta") or {}).get("rows") or []
    google_rows = ((ads or {}).get("google") or {}).get("rows") or []
    pubs = [t for t in data.get("tasks") or [] if t.get("project") == pid and t.get("kind") == "publikacja"
            and t.get("state") == "done" and t.get("row") != "reklama"]
    counters = []
    for rel in campaign_files(cards):
        counters += counters_by_day(_read(os.path.join(cards, rel)))
    for od, do in weeks(today):
        w = {"od": od, "do": do, "wyswietlenia": None, "klikniecia": None, "rozmowy": None, "koszt": None, "posty": 0}

        def add(key, v):
            if v is None:
                return
            w[key] = round((w[key] or 0) + v, 2)

        for t in pubs:
            day = str(t.get("date") or "")[:10]
            if not od <= day <= do:
                continue
            w["posty"] += 1
            d = t.get("detail") or {}
            nums = [c.get("liczby") or {} for c in (organic(t, day) if organic else {}).values()]
            views = sum(x.get("wyswietlenia") or 0 for x in nums) if nums else None
            if views is None and isinstance(d.get("views"), (int, float)):
                views = d["views"]
            if views is not None:
                add("wyswietlenia", views)
                sources.add("posty")
            if isinstance(d.get("clicks"), (int, float)):
                add("klikniecia", d["clicks"])
                sources.add("posty")
        for r in meta_rows:
            if od <= str(r.get("data") or "") <= do:
                add("wyswietlenia", int(r.get("wyswietlenia") or 0))
                add("klikniecia", int(r.get("klikniecia") or 0))
                add("rozmowy", int(r.get("rozmowy") or 0))
                add("koszt", float(r.get("wydano") or 0))
                sources.add("Meta Ads")
        for r in google_rows:
            if od <= str(r.get("data") or "") <= do:
                add("wyswietlenia", int(r.get("wyswietlenia") or 0))
                add("klikniecia", int(r.get("klikniecia") or 0))
                add("rozmowy", float(r.get("konwersje") or 0))
                add("koszt", float(r.get("koszt") or 0))
                sources.add("Google Ads")
        for day, vals in counters:
            if od <= day <= do and "rozmowy" in vals:
                add("rozmowy", vals["rozmowy"])
                sources.add("liczniki kampanii")
        rows.append(w)
    return {"weeks": rows, "zrodla": sorted(sources),
            "empty": all(all(w[k] is None for k in ("wyswietlenia", "klikniecia", "rozmowy", "koszt")) for w in rows)}


def read(pid, folder, data, today, ads=None, organic=None):
    """Strategia projektu: {"project", "campaigns": [...], "kierunek", "wyglad", "dokument", "wyniki"}."""
    cards = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
    card_text = _read(os.path.join(cards, "KARTA.md")) or ""
    parsed = {c.get("file"): c for c in data.get("campaigns") or [] if c.get("project") == pid}
    camps = [campaign(cards, rel, card_text, parsed.get(rel)) for rel in campaign_files(cards)]
    order = {"w toku": 0, "aktywna": 0, "plan": 1, "zaplanowana": 1}
    camps.sort(key=lambda c: (order.get(c["state"].lower(), 2), c["file"]))
    return {"project": pid, "campaigns": camps, "kierunek": reviews(cards), "wyglad": look(cards),
            "dokument": document(cards), "wyniki": results(pid, cards, data, today, ads, organic)}


# ---------- zapis ----------
def _clean_field(value):
    v = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(v) > MAX_FIELD:
        raise ValueError("pole najwyżej %d znaków" % MAX_FIELD)
    return v


def set_meta(text, values):
    """Zmienia (albo dopisuje po ostatnim polu nagłówka) wiersze „- klucz: wartość” przed pierwszą sekcją „## ”.
    Pusta wartość usuwa wiersz."""
    lines = text.split("\n")
    end = next((i for i, l in enumerate(lines) if l.startswith("## ")), len(lines))
    todo, out, last = dict(values), [], None
    for line in lines[:end]:
        m = META.match(line.rstrip("\r"))
        if m and m.group(1).strip().lower() in todo:
            key = m.group(1).strip().lower()
            v = todo.pop(key)
            if v:
                out.append("- %s: %s" % (key, v))
                last = len(out)
            continue
        out.append(line)
        if m:
            last = len(out)
    adds = ["- %s: %s" % (k, v) for k, v in todo.items() if v]
    if adds:
        if last is None:            # bez pól: pod tytułem (# …), oddzielone pustym wierszem
            at = next((i + 1 for i, l in enumerate(out) if l.startswith("# ")), 0)
            out[at:at] = ([""] if at else []) + adds
        else:
            out[last:last] = adds
    return "\n".join(out + lines[end:])


def set_section(text, title, body):
    """Treść sekcji „## title” (bez niej: nowa sekcja przed „## Harmonogram”, a bez tego na końcu)."""
    body = (body or "").strip()
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if l.rstrip("\r").strip().lower() == "## " + title.lower()), None)
    if start is not None:
        end = next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
        new = lines[:start + 1] + ([body] if body else []) + ([""] if end < len(lines) else []) + lines[end:]
        return "\n".join(new)
    at = next((i for i, l in enumerate(lines) if l.strip().lower() == "## harmonogram"), None)
    block = ["## " + title, body, ""]
    if at is None:
        return text.rstrip("\n") + "\n\n" + "\n".join(block)
    return "\n".join(lines[:at] + block + lines[at:])


def save(folder, body, write):
    """Edycja części strategii: {"part", "file"?, "wersja", "fields"?: {...}, "text"?}. write(path, text): zapis
    atomowy panelu. (kod, błąd, dodatki)."""
    part = str(body.get("part") or "")
    cards = os.path.dirname(os.path.realpath(os.path.join(folder, "KARTA.md")))
    if part in FILES:
        rel = FILES[part]
        text = body.get("text")
        if not isinstance(text, str) or len(text) > MAX_TEXT:
            return 400, "Tekst najwyżej %d znaków." % MAX_TEXT, {}
        path = os.path.join(cards, rel)
        old = _read(path)
        if str(body.get("wersja") or "") != version(old or ""):
            return 409, "Plik zmienił się od ostatniego odczytu. Odświeżam strategię.", {}
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write(path, text.rstrip("\n") + "\n" if text.strip() else "")
        return 200, "", {"file": rel}
    rel = str(body.get("file") or "")
    if rel not in campaign_files(cards):
        return 404, "Nie ma takiej kampanii.", {}
    path = os.path.join(cards, rel)
    old = _read(path)
    if old is None:
        return 404, "Nie ma takiej kampanii.", {}
    if str(body.get("wersja") or "") != version(old):
        return 409, "Plik zmienił się od ostatniego odczytu. Odświeżam strategię.", {}
    try:
        if part in META_FIELDS:
            fields = body.get("fields")
            if not isinstance(fields, dict) or not fields or any(k not in META_FIELDS[part] for k in fields):
                return 400, "Nieznane pole.", {}
            values = {k: _clean_field(v) for k, v in fields.items()}
            for k in ("cel liczbowy", "wynik"):
                if values.get(k) and not re.match(r"^\d+([.,]\d+)?$", values[k]):
                    return 400, "Pole „%s” to liczba." % k, {}
            new = set_meta(old, values)
        elif part in SECTIONS:
            text = body.get("text")
            if not isinstance(text, str) or len(text) > MAX_TEXT:
                return 400, "Tekst najwyżej %d znaków." % MAX_TEXT, {}
            if re.search(r"^##?\s", text, re.M):
                return 400, "Bez nagłówków # i ## w treści sekcji.", {}
            new = set_section(old, SECTIONS[part], text)
        else:
            return 400, "Nieznana część strategii.", {}
    except ValueError as e:
        return 400, "Nie zapisano: %s." % e, {}
    write(path, new)
    return 200, "", {"file": rel}


def chat_context(info, name=""):
    """Kontekst dla Rozmowy w projekcie (przycisk „Porozmawiaj o strategii”): krótko, z plikami do przeczytania."""
    out = ["Rozmowa o strategii marketingu projektu %s (Marketing → Strategia w panelu). Źródła: pliki kampanii "
           "w kampanie/, KARTA.md, %s, %s, %s. Zmiany zapisuj w tych plikach; nic nie publikuj; liczby tylko "
           "z plików i wyników." % (name or info.get("project", ""), REVIEW_FILE, LOOK_FILE, DOC_FILE)]
    for c in info.get("campaigns") or []:
        f = c["fields"]
        out.append("- Kampania %s (%s, %s): cel %s; miernik %s; cel liczbowy %s; wynik %s; rytm %s; kanały %s."
                   % (c["name"], c["file"], c["state"] or "bez stanu", f.get("cel") or "—", f.get("miernik") or "—",
                      f.get("cel liczbowy") or "—", f.get("wynik") or "—", f.get("rytm") or "—", f.get("kanały") or "—"))
    rej = (info.get("kierunek") or {}).get("rejected") or []
    if rej:
        out.append("- Odrzucone przez właściciela: " + "; ".join("%s (%s)" % (r["tytul"], r["dlaczego"]) for r in rej[:3]))
    res = info.get("wyniki") or {}
    if not res.get("empty"):
        w = res["weeks"][0]
        out.append("- Ostatni tydzień %s–%s: wyświetlenia %s, kliknięcia %s, rozmowy %s, koszt reklam %s."
                   % (w["od"], w["do"], *("—" if w[k] is None else w[k] for k in ("wyswietlenia", "klikniecia", "rozmowy", "koszt"))))
    return "\n".join(out)
