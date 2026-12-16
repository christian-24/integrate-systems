"""Wykrywanie viralów (moduł „rynek”): własne publikacje i reklamy oraz obserwacje konkurencji z liczbami.

Viral = wartość ≥ `mnoznik` × mediana pozostałych punktów tej samej grupy z ostatnich `okno_dni` dni, przy co najmniej
`min_punktow` punktach w grupie (z kandydatem). Mniej punktów albo mediana 0 = brak wykrycia (nie zgadujemy).
Ustawienia: `kurs.viral` {"mnoznik": 3, "okno_dni": 30, "min_punktow": 5, "min_wartosc": 500}; brak pól = te wartości.
`min_wartosc`: najmniejszy zasięg albo liczba wyświetleń virala (mały profil: 26 przy medianie 5 to szum, nie viral).

Punkty:
- własne z migawek rejestru poziomu `post` i `reklama`: jeden punkt na obiekt (kanał, poziom, nazwa), migawka
  z największą wartością; czas = najwcześniejsze `od` obiektu; koszt reklamy = `wydane` tej migawki;
- własne z `posty/*/wyniki.json` w folderze projektu (gdy `folder` podany): jeden punkt na kanał publikacji (bez
  kanałów z błędem odczytu); czas z `wyslane.json` („czas”), inaczej z nazwy folderu; tytuł z pierwszego nagłówka
  `post.md`. Gdy kanał ma wyniki postów, migawki poziomu `post` tego kanału są pomijane (te same posty);
- konkurencja: obserwacje z liczbami; wartość = wyświetlenia, inaczej reakcje (obserwacje opinii pomijane).
Wartość własna = zasięg, inaczej wyświetlenia (zasięg 0 przy wyświetleniach > 0 = zasięg niezmierzony).
Grupa = (kto, firma, kanał, poziom, format, miara): porównujemy tylko to samo z tym samym (zasięg z zasięgiem, posty
z postami, reklamy z reklamami, rolki z rolkami, zdjęcia ze zdjęciami, jedna firma konkurencji z nią samą).
Format: `rolka` (rolka, film; `wyniki.json` kind reels/video), `zdjecie` (post, karuzela), inaczej None (osobna grupa).
`min_wartosc` dotyczy zasięgu i wyświetleń; reakcje konkurencji (inna skala) go nie mają.
Karta `jak`: {"format","temat","dlugosc_s","godzina","hak"} z danych publikacji (scenariusz.md: „Hak: …”, „Razem ok.
N s”; inaczej hak = pierwszy wiersz tekstu posta); brak danych = null.

Skutek własnego virala (okno 7 dni od jego czasu): leady z `pierwszy_kontakt` w oknie; reklama z kodem albo
kampanią = leady z tym kodem albo kampanią (także kampanią, która ma ten kod na liście `reklamy`), post = leady
z tego samego kanału. Bez dopasowanych leadów `przypisanie` = „brak” (przychód i wynik null, zdanie „Nie da się
przypisać leadów…”), chyba że reklama ma kod, a inne leady z okna mają kody: wtedy 0 to pomiar. Przychód = suma `wartosc` leadów na etapie zadatek albo klient (brak wartości u któregoś =
brak danych). Wynik = przychód minus koszt reklamy (bez kosztów pracy i materiałów); `zysk_szac` = przychód ×
marza_proc / 100 minus koszt reklamy, tylko gdy profil ma `marza_proc`. Publikacja organiczna ma koszt 0 zł, chyba
że w rejestrze jest kampania promowanego posta z tego samego dnia (wtedy koszt nieznany).
"""
import datetime
import hashlib
import json
import os
import re
import statistics

from . import wspolne as W

DOMYSLNE = {"mnoznik": 3, "okno_dni": 30, "min_punktow": 5, "min_wartosc": 500}
OKNO_SKUTKU = 7
ETAPY = ("zapytanie", "wycena", "termin", "ogledziny", "zadatek", "klient")
OPIS_WYNIKU = "przychód minus koszt reklamy (bez kosztów pracy i materiałów)"
BRAK_PRZYPISANIA = "Nie da się przypisać leadów do tego posta (brak kodu albo źródła)"
_NAZWY_KANALOW = {"meta": "Meta", "meta_reklamy": "reklamy Meta", "facebook": "Facebook", "instagram": "Instagram",
                  "tiktok": "TikTok", "youtube": "YouTube", "google": "Google", "strona": "strona",
                  "wizytowka": "wizytówka Google", "story": "relacja Instagram", "fbstory": "relacja Facebook"}
_MIARY = {"zasieg": "zasięg", "wyswietlenia": "wyświetlenia", "reakcje": "reakcje"}


# ---------- pomocnicze ----------

def ustawienia(kurs):
    """DOMYSLNE nadpisane przez kurs["viral"] (tylko liczby dodatnie)."""
    out = dict(DOMYSLNE)
    v = (kurs or {}).get("viral") if isinstance(kurs, dict) else None
    if isinstance(v, dict):
        for k in DOMYSLNE:
            x = W.liczba(v.get(k))
            if x is not None and x > 0:
                out[k] = x if k == "mnoznik" else int(x)
    return out


def _num(x):
    v = W.liczba(x)
    return v if v is not None and v >= 0 else None


def _l(x, miejsca=0):
    """Liczba po polsku („12 500”, „4,2”)."""
    return W._num_pl(x, miejsca)


def _odm(n, jeden, kilka, wiele):
    n = int(n)
    if n == 1:
        return "1 %s" % jeden
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "%d %s" % (n, kilka)
    return "%d %s" % (n, wiele)


def _krotko(tekst, limit):
    tekst = re.sub(r"\s+", " ", str(tekst or "")).strip()
    return tekst if len(tekst) <= limit else tekst[:limit - 1].rstrip() + "…"


def _czytaj_json(sciezka):
    try:
        with open(sciezka, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _marza(profil, folder):
    if not isinstance(profil, dict) and folder:
        profil = _czytaj_json(os.path.join(folder, "marketing", "profil.json"))
    v = W.liczba((profil or {}).get("marza_proc")) if isinstance(profil, dict) else None
    return v if v is not None and 0 < v <= 100 else None


# ---------- punkty ----------

def _wartosc_wlasna(zasieg, wyswietlenia):
    """(wartość, miara): zasięg, inaczej wyświetlenia; zasięg 0 przy wyświetleniach > 0 to brak pomiaru zasięgu."""
    if zasieg is not None and (zasieg > 0 or not wyswietlenia):
        return zasieg, "zasieg"
    if wyswietlenia is not None:
        return wyswietlenia, "wyswietlenia"
    return None, None


def _punkty_migawek(dane, pomin_kanaly):
    grupy = {}
    for m in (dane or {}).get("wskazniki") or []:
        if not isinstance(m, dict) or m.get("poziom") not in ("post", "reklama"):
            continue
        if m["poziom"] == "post" and m.get("kanal") in pomin_kanaly:
            continue
        od = W.parse_kiedy(m.get("od"))
        wartosc, miara = _wartosc_wlasna(_num(m.get("zasieg")), _num(m.get("wyswietlenia")))
        if od is None or wartosc is None:
            continue
        klucz = (m.get("kanal"), m["poziom"], W.klucz_nazwy(m.get("obiekt")))
        grupy.setdefault(klucz, []).append((m, od, wartosc, miara))
    punkty = []
    for (kanal, poziom, _), lista in grupy.items():
        z_zasiegiem = [x for x in lista if x[3] == "zasieg"]
        lista_miary = z_zasiegiem or lista
        m, _, wartosc, miara = max(lista_miary, key=lambda x: x[2])
        start = min(lista, key=lambda x: x[1])
        kod = m.get("kod") or next((x[0].get("kod") for x in lista if x[0].get("kod")), None)
        liczby = {k: m.get(k) for k in ("zasieg", "wyswietlenia", "klikniecia", "rozmowy", "zgloszenia", "wydane")
                  if m.get(k) is not None}
        koszt = _num(m.get("wydane"))
        if koszt is not None:
            koszt_opis = "wydatki z migawki do %s" % W.dzien_pl(m.get("do"))
        elif poziom == "post":                       # post bez wydatków: organiczny, chyba że promowany tego dnia
            koszt, koszt_opis = _koszt_organiczny(dane, start[1])
        else:
            koszt_opis = "brak danych o wydatkach"
        fmt = _format_z_nazwy(m.get("obiekt")) if poziom == "post" else None
        punkty.append({"kto": "my", "firma": None, "kiedy": start[1], "kiedy_txt": start[0].get("od"),
                       "gdzie": kanal, "poziom": poziom, "format": fmt, "co": m.get("obiekt"), "link": None,
                       "liczby": liczby, "wartosc": wartosc, "miara": miara, "koszt": koszt, "koszt_opis": koszt_opis,
                       "obiekt": m.get("obiekt") if poziom == "reklama" else None, "kod": kod,
                       "jak": _jak(fmt, m.get("obiekt"), None, start[0].get("od"), None),
                       "zrodlo": "rejestr, migawka %s" % (m.get("id") or "")})
    return punkty


_ROLKA = re.compile(r"\b(rolk\w*|reel\w*|film\w*|wideo|video)\b", re.I)
_ZDJECIE = re.compile(r"\b(zdjeci\w*|zdjęci\w*|post|karuzel\w*|grafik\w*|album)\b", re.I)


def _format_z_nazwy(nazwa):
    """„rolka”, „zdjecie” albo None z nazwy obiektu migawki („Post (rolka 13.12)”, „… (zdjecie 13.12)”)."""
    nawias = re.findall(r"\(([^()]*)\)", str(nazwa or ""))
    for tekst in nawias[::-1] + [str(nazwa or "")]:
        if _ROLKA.search(tekst):
            return "rolka"
        if _ZDJECIE.search(tekst):
            return "zdjecie"
    return None


def _format_kanalu(c, wyslane):
    kind = str(c.get("kind") or "").lower()
    if c.get("reels") is True or kind in ("reels", "reel", "video", "film", "rolka", "clip"):
        return "rolka"
    if kind in ("post", "image", "photo", "carousel", "carousel_album", "album", "karuzela", "zdjecie"):
        return "zdjecie"
    if kind in ("story", "stories", "relacja"):
        return "relacja"
    if isinstance(wyslane, dict) and wyslane.get("film"):
        return "rolka"
    if isinstance(wyslane, dict) and wyslane.get("grafika"):
        return "zdjecie"
    return None


def _godzina(kiedy_txt):
    if not isinstance(kiedy_txt, str) or W.sam_dzien(kiedy_txt):
        return None
    dt = W.parse_kiedy(kiedy_txt)
    return dt.strftime("%H:%M") if dt is not None and (dt.hour, dt.minute) != (0, 0) else None


def _jak(fmt, temat, dlugosc_s, kiedy_txt, hak):
    """Karta „jak” virala: format, temat, długość w sekundach, godzina publikacji, hak (null, gdy brak danych)."""
    return {"format": fmt, "temat": _krotko(temat, 120) if temat else None,
            "dlugosc_s": dlugosc_s, "godzina": _godzina(kiedy_txt), "hak": _krotko(hak, 160) if hak else None}


def _czytaj_tekst(sciezka):
    try:
        with open(sciezka, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def _dane_posta(katalog):
    """(pierwszy wiersz tekstu posta, hak ze scenariusza, długość w s ze scenariusza)."""
    post = _czytaj_tekst(os.path.join(katalog, "post.md"))
    pierwszy = None
    m = re.search(r"^## Post\s*\n(.*?)(?=^## |\Z)", post, re.M | re.S)
    for wiersz in (m.group(1) if m else "").splitlines():
        if wiersz.strip() and not wiersz.strip().startswith("#"):
            pierwszy = _pierwsze_zdanie(W.bez_myslnikow(wiersz.strip(), " - "))
            break
    scen = _czytaj_tekst(os.path.join(katalog, "scenariusz.md"))
    hak = re.search(r"^\s*-\s*(?:\[[ xX]\]\s*)?Hak:\s*(.+?)(?:\s+/\s*[\d,.]+\s*s)?\s*$", scen, re.M)
    dlugosc = re.search(r"Razem ok\.\s*(\d+(?:[.,]\d+)?)\s*s\b", scen)
    return (pierwszy, W.bez_myslnikow(hak.group(1).strip(), " - ") if hak else None,
            int(round(W.liczba(dlugosc.group(1)))) if dlugosc else None)


def _pierwsze_zdanie(tekst):
    """Pierwsze zdanie (do 120 znaków): hak posta to jego otwarcie, nie cały akapit."""
    m = re.match(r"(.+?[.!?…](?:\s|$))", tekst)
    return _krotko(m.group(1) if m else tekst, 120)


def _temat(tytul, pierwszy):
    """Tytuł bez przedrostka „Film · ”, „Post dnia · ”; gdy zostaje sama data, pierwszy wiersz tekstu posta."""
    t = re.sub(r"^[^·]{1,30}·\s*", "", str(tytul or "")).strip(" „”\"")
    if not t or re.fullmatch(r"[\d.\-\s]+", t):
        return pierwszy or tytul
    return t


def _tytul_posta(katalog, nazwa):
    try:
        with open(os.path.join(katalog, "post.md"), encoding="utf-8") as f:
            for wiersz in f:
                if wiersz.startswith("# "):
                    return _krotko(W.bez_myslnikow(wiersz[2:].strip(), " - "), 120)
    except OSError:
        pass
    return nazwa


def _promowany_tego_dnia(dane, dzien):
    for k in (dane or {}).get("kampanie") or []:
        if isinstance(k, dict) and k.get("typ") == "promowany_post":
            start = W.parse_kiedy(k.get("start"))
            if start is not None and start.date() == dzien:
                return k.get("nazwa") or "kampania promowanego posta"
    return None


def _koszt_organiczny(dane, kiedy):
    """(koszt, opis) publikacji bez wydatków: 0 zł, a przy kampanii promowanego posta z tego dnia koszt nieznany."""
    promowany = _promowany_tego_dnia(dane, kiedy.date())
    if promowany:
        return None, "koszt nieznany: tego dnia ruszyła kampania promowanego posta „%s”" % promowany
    return 0.0, "publikacja organiczna (bez promowania w rejestrze)"


def _punkty_postow(dane, folder):
    katalog = os.path.join(folder, "posty")
    try:
        nazwy = sorted(os.listdir(katalog))
    except OSError:
        return []
    punkty = []
    for nazwa in nazwy:
        k = os.path.join(katalog, nazwa)
        wyniki = _czytaj_json(os.path.join(k, "wyniki.json"))
        if not isinstance(wyniki, dict) or not isinstance(wyniki.get("kanaly"), dict):
            continue
        wyslane = _czytaj_json(os.path.join(k, "wyslane.json"))
        kiedy_txt = (wyslane or {}).get("czas") if isinstance(wyslane, dict) else None
        kiedy = W.parse_kiedy(kiedy_txt)
        if kiedy is None:
            m = re.match(r"(\d{4}-\d{2}-\d{2})", nazwa)
            kiedy_txt = m.group(1) if m else None
            kiedy = W.parse_kiedy(kiedy_txt)
        if kiedy is None:
            continue
        tytul = _tytul_posta(k, nazwa)
        pierwszy, hak, dlugosc = _dane_posta(k)
        koszt, koszt_opis = _koszt_organiczny(dane, kiedy)
        kiedy_out = W.kiedy_tekst(kiedy, W.sam_dzien(kiedy_txt))
        for kanal, c in wyniki["kanaly"].items():
            if not isinstance(c, dict) or c.get("error") or not isinstance(c.get("liczby"), dict):
                continue
            liczby = {x: v for x, v in c["liczby"].items() if _num(v) is not None}
            wartosc, miara = _wartosc_wlasna(_num(liczby.get("zasieg")), _num(liczby.get("wyswietlenia")))
            if wartosc is None:
                continue
            fmt = _format_kanalu(c, wyslane)
            punkty.append({"kto": "my", "firma": None, "kiedy": kiedy, "kiedy_txt": kiedy_out, "gdzie": kanal,
                           "poziom": "post", "format": fmt, "co": tytul,
                           "link": c.get("link") if isinstance(c.get("link"), str) else None, "liczby": liczby,
                           "wartosc": wartosc, "miara": miara, "koszt": koszt, "koszt_opis": koszt_opis,
                           "obiekt": None, "kod": None,
                           "jak": _jak(fmt, _temat(tytul, pierwszy), dlugosc if fmt == "rolka" else None,
                                       kiedy_out, hak or pierwszy),
                           "zrodlo": "posty/%s/wyniki.json" % nazwa})
    return punkty


def _punkty_konkurencji(dane):
    punkty = []
    for o in (dane or {}).get("konkurencja") or []:
        if not isinstance(o, dict) or o.get("co") == "opinie" or not isinstance(o.get("liczby"), dict):
            continue
        kiedy = W.parse_kiedy(o.get("kiedy"))
        wysw, reakcje = _num(o["liczby"].get("wyswietlenia")), _num(o["liczby"].get("reakcje"))
        wartosc, miara = (wysw, "wyswietlenia") if wysw is not None else (reakcje, "reakcje")
        if kiedy is None or wartosc is None:
            continue
        fmt = {"film": "rolka", "post": "zdjecie"}.get(o.get("co"))
        punkty.append({"kto": "konkurencja", "firma": o.get("firma"), "kiedy": kiedy, "kiedy_txt": o.get("kiedy"),
                       "gdzie": o.get("kanal") or "inne", "poziom": o.get("co") or "inne", "format": fmt,
                       "co": o.get("opis"), "link": o.get("link"),
                       "liczby": {k: v for k, v in o["liczby"].items() if v is not None},
                       "wartosc": wartosc, "miara": miara, "koszt": None, "koszt_opis": "", "obiekt": None,
                       "kod": None, "jak": _jak(fmt, o.get("opis"), None, o.get("kiedy"), None),
                       "zrodlo": "obserwacja %s" % (o.get("id") or "")})
    return punkty


def punkty(dane, folder=None):
    """Wszystkie punkty (własne i konkurencji) przed wyborem okna."""
    posty = _punkty_postow(dane, folder) if folder else []
    pomin = {p["gdzie"] for p in posty}
    return _punkty_migawek(dane, pomin) + posty + _punkty_konkurencji(dane)


# ---------- skutek ----------

def _osiagnal(lead, etap):
    prog = ETAPY.index(etap)
    etapy = [lead.get("etap")] + [e.get("etap") for e in lead.get("etapy") or [] if isinstance(e, dict)]
    return any(e in ETAPY and ETAPY.index(e) >= prog for e in etapy)


def _kampanie_kodu(dane, kod):
    if not kod:
        return set()
    k = W.klucz_nazwy(kod)
    return {W.klucz_nazwy(x.get("nazwa")) for x in (dane or {}).get("kampanie") or []
            if isinstance(x, dict) and k in {W.klucz_nazwy(r) for r in x.get("reklamy") or []}}


def skutek(dane, p, teraz, marza=None):
    """Skutek własnego punktu w oknie 7 dni od jego czasu (słownik jak w umowie, z polami opisowymi)."""
    start = p["kiedy"]
    koniec = start + datetime.timedelta(days=OKNO_SKUTKU)
    identyfikatory = p["poziom"] == "reklama" and (p.get("kod") or p.get("obiekt"))
    kampanie = _kampanie_kodu(dane, p.get("kod"))
    if p.get("obiekt"):
        kampanie.add(W.klucz_nazwy(p["obiekt"]))
    leady, w_oknie = [], []
    for l in (dane or {}).get("leady") or []:
        if not isinstance(l, dict):
            continue
        t = W.parse_kiedy(l.get("pierwszy_kontakt"))
        if t is None or t < start or t >= koniec:
            continue
        w_oknie.append(l)
        if identyfikatory:
            pasuje = (p.get("kod") and l.get("kod") and W.klucz_nazwy(l["kod"]) == W.klucz_nazwy(p["kod"])) or \
                     (l.get("kampania") and W.klucz_nazwy(l["kampania"]) in kampanie)
        else:
            pasuje = l.get("kanal") == p["gdzie"]
        if pasuje:
            leady.append(l)
    klienci = [l for l in leady if l.get("etap") in ("zadatek", "klient")]
    braki = [l.get("id") for l in klienci if _num(l.get("wartosc")) is None]
    przychod = None if braki else round(sum(_num(l.get("wartosc")) for l in klienci), 2)
    koszt = p.get("koszt")
    wynik = round(przychod - koszt, 2) if przychod is not None and koszt is not None else None
    zysk = round(przychod * marza / 100.0 - koszt, 2) if wynik is not None and marza else None
    if identyfikatory:
        dopasowanie = "leady z kodem %s albo kampanią reklamy" % p["kod"] if p.get("kod") else \
            "leady z kampanią %s" % p["obiekt"]
        przypisanie = "kod" if p.get("kod") else "kampania"
    else:
        dopasowanie = "leady z kanału %s" % _NAZWY_KANALOW.get(p["gdzie"], p["gdzie"])
        przypisanie = "kanal"
    if not leady and not (identyfikatory and any(l.get("kod") or l.get("kampania") for l in w_oknie)):
        # nic nie pasuje i nie ma po czym mierzyć (post bez kodu, leady bez kodów): nie udajemy 0 zł
        przypisanie, przychod, wynik, zysk = "brak", None, None, None
    opis_przypisania = (BRAK_PRZYPISANIA if p["poziom"] == "post" else BRAK_PRZYPISANIA.replace("tego posta",
                        "tej reklamy")) if przypisanie == "brak" else dopasowanie
    return {"przypisanie": przypisanie, "przypisanie_opis": opis_przypisania, "kontakty": len(leady), "leady": [l.get("id") for l in leady],
            "ogledziny": sum(1 for l in leady if _osiagnal(l, "ogledziny")),
            "klienci": len(klienci), "przychod": przychod, "koszt_reklamy": koszt, "wynik": wynik,
            "zysk_szac": zysk, "marza_proc": marza, "okno": "7 dni po", "okno_do": W.kiedy_tekst(koniec, False),
            "okno_trwa": koniec > teraz, "dopasowanie": dopasowanie, "koszt_opis": p.get("koszt_opis") or "",
            "przychod_opis": ("brak danych: brak wartości u %s" % ", ".join(str(x) for x in braki)) if braki
            else "suma wartości leadów na etapie zadatek albo klient",
            "wynik_opis": ("zysk szacunkowy przy marży %s%%; wynik: %s" % (_l(marza, 1), OPIS_WYNIKU)) if marza
            else OPIS_WYNIKU}


def _zdanie_skutku(s, teraz):
    okno = "7 dni po" + (" (okno trwa do %s)" % W.dzien_pl(s["okno_do"]) if s["okno_trwa"] else "")
    if s.get("przypisanie") == "brak":
        return "%s: %s." % (okno, s.get("przypisanie_opis") or BRAK_PRZYPISANIA)
    czesci = [_odm(s["kontakty"], "kontakt", "kontakty", "kontaktów")]
    if s["leady"]:
        czesci[0] += " (%s)" % ", ".join(str(x) for x in s["leady"][:5]) + (
            " i %d innych" % (len(s["leady"]) - 5) if len(s["leady"]) > 5 else "")
    czesci.append("oględziny: %d" % s["ogledziny"])
    czesci.append("klienci: %d" % s["klienci"])
    tekst = "%s: %s. Przychód %s, koszt reklamy %s. Wynik: %s." % (
        okno, ", ".join(czesci),
        W.zl(s["przychod"]) if s["przychod"] is not None else "brak danych",
        W.zl(s["koszt_reklamy"]) if s["koszt_reklamy"] is not None else "brak danych",
        ("%s, czyli %s" % (W.zl(s["wynik"]), OPIS_WYNIKU)) if s["wynik"] is not None else "brak danych")
    if s["zysk_szac"] is not None:
        tekst += " Zysk szacunkowy: %s (przy marży %s%%)." % (W.zl(s["zysk_szac"]), _l(s["marza_proc"], 1))
    return tekst


# ---------- wykrywanie ----------

def _id(p):
    surowe = "|".join(str(x) for x in (p["kto"], W.norm(p.get("firma") or ""), p["gdzie"], p["poziom"],
                                         p.get("link") or W.norm(p.get("co") or ""), p.get("kiedy_txt")))
    return "v" + hashlib.sha1(surowe.encode("utf-8")).hexdigest()[:10]


def wykryj(dane, kurs, teraz, folder=None, profil=None):
    """Lista viralów (najnowsze najpierw). Nigdy nie zgaduje: grupa z mniej niż `min_punktow` punktami w oknie albo
    z medianą 0 nie daje wykrycia. profil (opcjonalnie): do `marza_proc`; bez niego czytany z folderu projektu."""
    u = ustawienia(kurs)
    od = teraz - datetime.timedelta(days=u["okno_dni"])
    marza = _marza(profil, folder)
    grupy = {}
    for p in punkty(dane, folder):
        if od <= p["kiedy"] <= teraz:
            grupy.setdefault((p["kto"], W.norm(p.get("firma") or ""), p["gdzie"], p["poziom"], p.get("format"),
                              p["miara"]), []).append(p)
    virale = []
    for lista in grupy.values():
        if len(lista) < u["min_punktow"]:
            continue
        for i, p in enumerate(lista):
            inne = [x["wartosc"] for j, x in enumerate(lista) if j != i]
            mediana = statistics.median(inne)
            if mediana <= 0 or p["wartosc"] < u["mnoznik"] * mediana:
                continue
            if p["miara"] != "reakcje" and p["wartosc"] < u["min_wartosc"]:
                continue
            mnoznik = round(p["wartosc"] / mediana, 1)
            s = skutek(dane, p, teraz, marza) if p["kto"] == "my" else None
            kanal = _NAZWY_KANALOW.get(p["gdzie"], p["gdzie"])
            kto = ({"rolka": "Nasza rolka", "zdjecie": "Nasz post ze zdjęciem"}.get(p.get("format"), "Nasz post")
                   if p["poziom"] == "post" else "Nasza reklama") if p["kto"] == "my" else \
                "Konkurencja %s" % p.get("firma")
            zdanie = "%s, %s %s: „%s”. %s %s, %s× mediany %s (%s z %d dni)." % (
                kto, kanal, W.dzien_pl(p["kiedy_txt"]), _krotko(p.get("co") or "bez opisu", 100),
                _MIARY[p["miara"]].capitalize(), _l(p["wartosc"]), _l(mnoznik, 1), _l(mediana, 1),
                _odm(len(lista), "punkt", "punkty", "punktów"), u["okno_dni"])
            if s is not None:
                zdanie += " " + _zdanie_skutku(s, teraz)
            virale.append({"id": _id(p), "kto": p["kto"], "firma": p.get("firma"), "kiedy": p["kiedy_txt"],
                           "gdzie": p["gdzie"], "poziom": p["poziom"], "format": p.get("format"),
                           "jak": p.get("jak"), "co": p.get("co"), "link": p.get("link"),
                           "liczby": p["liczby"], "miara": p["miara"], "wartosc": p["wartosc"],
                           "mediana": mediana, "mnoznik": mnoznik, "punkty": len(lista), "skutek": s,
                           "zrodlo": p.get("zrodlo"), "zdanie": W.bez_myslnikow(zdanie, " - "),
                           "_t": p["kiedy"]})
    virale.sort(key=lambda v: v["_t"], reverse=True)
    for v in virale:
        del v["_t"]
    return virale


# ---------- propozycje ----------

MAX_PROPOZYCJI = 2
SWIEZE_DNI = 14                        # propozycje tylko z viralów z ostatnich 14 dni
TEORIA_ROLKA = ("wiedza/zasady-rynku.md, Jak mniejszy budżet wygrywa, pkt 3 i 8: dowód w kreacji, formaty bez "
                "konkurencji na kilku platformach; wiedza/zasady-meta.md, reguła 10: 9:16, hak w 3 s, 15-30 s.")
TEORIA_ZDJECIE = ("wiedza/meta-jak-to-dziala.md, sekcja 2 pkt 2 i 3: rolki trafiają do obcych, posty ze zdjęciem "
                  "głównie do obserwujących; wiedza/zasady-rynku.md, Czego nie robić 8.")
TEORIA_RYWAL = ("wiedza/zasady-rynku.md, Jak mniejszy budżet wygrywa, pkt 3 i 8: pokaż to, czego lokalnie nikt nie "
                "pokazuje (dźwięk, pomiar); wiedza/zasady-meta.md, reguła 11: człowiek i proces.")


def _klucz(regula, obiekt):
    return ("%s|%s" % (W.norm(regula or ""), W.klucz_nazwy(obiekt) if obiekt else "")).lower()


def _waliduj_propozycje(p):
    try:
        import importlib
        rej = importlib.import_module("%s.rejestr" % (__package__ or "marketing"))
    except ImportError:
        return p
    w, blad = rej.waliduj("propozycje", p)
    return w if not blad else None


def _propozycja(teraz, regula, obiekt, co, teoria, rynek, efekt, miernik, zrodlo):
    p = {"kiedy": W.kiedy_tekst(teraz), "zrodlo_prop": "viral", "regula": regula, "obiekt": obiekt,
         "klucz": _klucz(regula, obiekt), "co": W.bez_myslnikow(_krotko(co, 480), " - "),
         "dlaczego_teoria": W.bez_myslnikow(teoria, " - "), "dlaczego_rynek": W.bez_myslnikow(_krotko(rynek, 480), " - "),
         "oczekiwany_efekt": W.bez_myslnikow(efekt, " - "), "miernik": miernik, "stan": "czeka",
         "odpowiedz_kiedy": None, "decyzja": None, "powod_odrzucenia": None, "zrodlo": zrodlo, "uwagi": None}
    return _waliduj_propozycje(p)


# Słowa rabatu i promocji (jak decyzje._PROMO): w treści propozycji z viralów ich nie ma, bo propozycja nie może
# wyglądać na rabat (zasada właściciela); temat z takim słowem zastępuje odwołanie do publikacji.
_PROMO = re.compile(r"rabat|znizk|upust|gratis|darmow|za darmo|bezplatn|promocj|(?<![\w%])-\s?\d+(?:[.,]\d+)?\s?%")


def _temat_tekst(temat, v):
    if temat and not _PROMO.search(W.norm(temat)):
        return "„%s”" % _krotko(temat, 80)
    return "tej publikacji (%s %s)" % (_NAZWY_KANALOW.get(v["gdzie"], v["gdzie"]), W.dzien_pl(v["kiedy"]))


def _rynek_virala(v):
    s = v.get("skutek")
    tekst = "%s %s: %s %s, %s× mediany %s (%s)." % (
        _NAZWY_KANALOW.get(v["gdzie"], v["gdzie"]), W.dzien_pl(v["kiedy"]), _MIARY[v["miara"]], _l(v["wartosc"]),
        _l(v["mnoznik"], 1), _l(v["mediana"], 1), _odm(v["punkty"], "punkt", "punkty", "punktów"))
    if s and s.get("przypisanie") == "brak":
        tekst += " Leady: nie da się przypisać (brak kodu albo źródła)."
    elif s:
        tekst += " 7 dni po: %s, oględziny: %d." % (_odm(s["kontakty"], "kontakt", "kontakty", "kontaktów"),
                                                   s["ogledziny"])
    return tekst


def propozycje_z_viralow(virale, profil, teraz):
    """Najwyżej 2 propozycje (bez id, kształt jak propozycje kontroli, `zrodlo_prop` „viral”) z viralów
    z ostatnich 14 dni, od największego mnożnika. Własna rolka: następna w tym formacie (temat, długość, hak, godzina
    z karty `jak`); własny post ze zdjęciem: ten temat w rolce; rolka konkurencji: własna wersja tematu z dowodem.
    Reklamy pomijane (zasięg reklamy zależy głównie od budżetu). Jedna propozycja na klucz (kanał i format)."""
    kanaly = [str(k).lower() for k in ((profil or {}).get("kanaly") or [])] if isinstance(profil, dict) else []
    swieze = []
    for v in virale or []:
        t = W.parse_kiedy(v.get("kiedy"))
        if t is not None and teraz - datetime.timedelta(days=SWIEZE_DNI) <= t <= teraz and v.get("poziom") != "reklama":
            swieze.append(v)
    swieze.sort(key=lambda v: (-(v.get("mnoznik") or 0), v.get("kiedy") or ""))
    out, klucze = [], set()
    for v in swieze:
        jak = v.get("jak") or {}
        kanal = _NAZWY_KANALOW.get(v["gdzie"], v["gdzie"])
        zrodlo = "virale %s, %s" % (W.dzien_pl(teraz), v.get("id"))
        if v["kto"] == "my" and v.get("format") == "rolka":
            szczegoly = []
            if jak.get("temat"):
                szczegoly.append("temat %s" % _temat_tekst(jak["temat"], v))
            if jak.get("dlugosc_s"):
                szczegoly.append("ok. %d s" % jak["dlugosc_s"])
            if jak.get("hak") and not _PROMO.search(W.norm(jak["hak"])):
                szczegoly.append("hak jak w tej: „%s”" % _krotko(jak["hak"], 80))
            if jak.get("godzina"):
                szczegoly.append("publikacja ok. %s" % jak["godzina"])
            co = "Nagraj następną rolkę w tym formacie" + (" (%s)" % "; ".join(szczegoly) if szczegoly else "") + "."
            inne = [n for k, n in (("tiktok", "TikTok"), ("youtube", "YouTube Shorts")) if k in kanaly
                    and k != v["gdzie"]]
            if inne:
                co += " Ten sam pionowy plik także na %s." % " i ".join(inne)
            p = _propozycja(teraz, "viral_rolka", "%s rolka" % v["gdzie"], co, TEORIA_ROLKA, _rynek_virala(v),
                            "Zasięg kolejnej rolki co najmniej na poziomie mediany x2 w 7 dni.", "zasieg", zrodlo)
        elif v["kto"] == "my":
            co = "Zrób rolkę na temat %s: post ze zdjęciem przebił medianę %s×, a rolki docierają do obcych." % (
                _temat_tekst(jak.get("temat") or v.get("co"), v), _l(v["mnoznik"], 1))
            p = _propozycja(teraz, "viral_zdjecie", "%s zdjecie" % v["gdzie"], co, TEORIA_ZDJECIE,
                            _rynek_virala(v), "Rolka na ten temat z zasięgiem wyższym niż post ze zdjęciem.",
                            "zasieg", zrodlo)
        else:
            co = "Obejrzyj materiał %s (%s, %s× mediany firmy) i nagraj własną wersję tematu z dowodem (dźwięk albo " \
                 "pomiar), bez kopiowania." % (v.get("firma"), kanal, _l(v["mnoznik"], 1))
            rynek = "%s, %s: „%s”. %s" % (v.get("firma"), W.dzien_pl(v["kiedy"]), _krotko(v.get("co"), 120),
                                          _rynek_virala(v))
            p = _propozycja(teraz, "viral_konkurencja", v.get("firma"), co, TEORIA_RYWAL, rynek,
                            "Własna rolka na temat, który rynek już ogląda; zasięg powyżej mediany.", "zasieg", zrodlo)
        if p is None or p["klucz"] in klucze:
            continue
        klucze.add(p["klucz"])
        out.append(p)
        if len(out) >= MAX_PROPOZYCJI:
            break
    return out
