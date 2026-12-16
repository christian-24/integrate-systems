"""Obserwacje konkurencji (moduł „rynek”): surowe dane z publicznych źródeł, walidacja, zbieranie modelem.

Zbieranie: headless `claude -p` z narzędziami wyłącznie do czytania stron (WebFetch, WebSearch); bez Bash, Edit,
Write, bez MCP (`--strict-mcp-config`), bez zapisu sesji, prompt na standardowym wejściu. Model, limit czasu,
środowisko i sprzątanie grupy procesów jak w orkiestratorze (te same funkcje). Silnik tylko czyta publiczne strony:
nie loguje się, nie komentuje, nie pisze do nikogo.

Wpis (rodzaj `konkurencja` w rejestrze, prefiks `k`), model w dashboard/marketing/UMOWA.md, „Runda 4”:
{"id","kiedy","firma","kanal","co","opis","surowe","link","liczby","zbieranie","zrodlo","uwagi"}.
Telefony w tekstach zamieniane na „[telefon]” (nie odrzucane). Pola z danymi osób odrzucane.

Decyzje szczegółowe:
- `kiedy` = dzień publikacji albo zdarzenia u konkurencji, gdy model go podał i nie jest w przyszłości; inaczej dzień
  zbierania.
- Firma z wyniku zbierania musi pasować do `profil.konkurenci[].nazwa` (porównanie bez wielkości liter i polskich
  znaków; pasuje też część nazwy rozdzielonej „/”, np. „Król Połysku”); w wpisie zostaje nazwa z listy.
- Duplikat: ta sama firma + link (po normalizacji adresu: bez www, końcowego „/”, kotwicy i parametrów utm/fbclid)
  albo ta sama firma + kanał + opis (małe litery, bez polskich znaków i interpunkcji). Sprawdza `zbierz` przed
  `Rejestr.dodaj`; duplikat nie trafia do rejestru, liczy się w `duplikaty`.
"""
import json
import re
import subprocess
import urllib.parse

from . import orkiestrator as O
from . import wspolne as W

KANALY = ("meta_reklamy", "facebook", "instagram", "tiktok", "youtube", "google", "strona", "inne")
CO = ("reklama", "post", "film", "oferta", "cena", "promocja", "usluga", "opinie", "inne")
LICZBY = ("reakcje", "komentarze", "udostepnienia", "wyswietlenia", "opinie", "ocena")
LIMIT_OPIS = 300
LIMIT_SUROWE = 4000
LIMIT_FIRMA = 120
LIMIT_LINK = 600
LIMIT_TEKSTU = 500
MAX_OBSERWACJI = 200                   # najwyżej tyle obserwacji z jednego zbierania
MAX_OSTATNICH = 80                     # tyle ostatnich obserwacji trafia do promptu (pomiń powtórki)
TIMEOUT = 1500                         # s: zbieranie przegląda kilkadziesiąt stron
NARZEDZIA = "WebFetch,WebSearch"       # jedyne narzędzia zbierania
ZAKAZANE_NARZEDZIA = ("Bash,BashOutput,KillShell,Edit,Write,MultiEdit,NotebookEdit,Read,Glob,Grep,Task,Agent,"
                      "TodoWrite,Skill,SlashCommand")
TELEFON_ZNAK = "[telefon]"

_ALIASY_KANALOW = {"meta": "meta_reklamy", "reklamy_meta": "meta_reklamy", "biblioteka_reklam": "meta_reklamy",
                   "ads_library": "meta_reklamy", "fb": "facebook", "ig": "instagram", "tt": "tiktok",
                   "yt": "youtube", "www": "strona", "web": "strona", "witryna": "strona", "wizytowka": "google",
                   "google_maps": "google", "mapy_google": "google", "opinie_google": "google"}
_ALIASY_CO = {"reklamy": "reklama", "rolka": "film", "reel": "film", "wideo": "film", "video": "film",
              "usluga_nowa": "usluga", "uslugi": "usluga", "ceny": "cena", "cennik": "cena", "opinia": "opinie",
              "ocena": "opinie", "oceny": "opinie"}


class Blad(ValueError):
    """Błąd walidacji obserwacji (komunikat po polsku)."""


class Obserwacje(list):
    """Lista obserwacji z wyniku zbierania; `blad` (tekst|None) i `odrzucone` (liczba pominiętych pozycji)."""
    blad = None
    odrzucone = 0


# ---------- teksty ----------

def czysc_telefony(tekst):
    """Numery telefonów na „[telefon]”; daty, godziny i kwoty w zł zostają (jak wspolne.ma_telefon)."""
    s = "" if tekst is None else str(tekst)
    schowane = []

    def schowaj(m):
        schowane.append(m.group(0))
        return chr(0xE000 + len(schowane) - 1)

    daty = getattr(W, "_DATY", None)
    if daty is not None:
        s = daty.sub(schowaj, s)

    def zamien(m):
        koncowka = re.search(r"\D*$", m.group(0)).group(0)     # separatory po ostatniej cyfrze zostają
        return TELEFON_ZNAK + koncowka

    s = W.TELEFON.sub(zamien, s)
    for i, oryginal in enumerate(schowane):
        s = s.replace(chr(0xE000 + i), oryginal)
    return s


def _krotko(tekst, limit):
    tekst = str(tekst or "").strip()
    return tekst if len(tekst) <= limit else tekst[:limit - 1].rstrip() + "…"


def _tekst(wartosc, etykieta, wymagany=False, limit=LIMIT_TEKSTU, wiersze=False):
    if wartosc is None or (isinstance(wartosc, str) and not wartosc.strip()):
        if wymagany:
            raise Blad("%s: pole wymagane." % etykieta)
        return None
    if isinstance(wartosc, bool) or not isinstance(wartosc, (str, int, float)):
        raise Blad("%s: oczekiwany tekst." % etykieta)
    s = str(wartosc).replace("\r\n", "\n").replace("\r", "\n")
    if wiersze:
        s = "\n".join(re.sub(r"[ \t]+", " ", w).strip() for w in s.split("\n"))
        s = re.sub(r"\n{3,}", "\n\n", s).strip()
    else:
        s = re.sub(r"\s+", " ", s).strip()
    s = czysc_telefony(W.bez_myslnikow(s))
    if len(s) > limit:
        raise Blad("%s: najwyżej %d znaków." % (etykieta, limit))
    return s


def _wybor(wartosc, dozwolone, aliasy, etykieta, domyslna):
    if wartosc is None or (isinstance(wartosc, str) and not wartosc.strip()):
        return domyslna
    if not isinstance(wartosc, str):
        raise Blad("%s: jedno z: %s." % (etykieta, ", ".join(dozwolone)))
    n = re.sub(r"[\s-]+", "_", W.norm(wartosc))
    n = aliasy.get(n, n)
    if n in dozwolone:
        return n
    raise Blad("%s: jedno z: %s." % (etykieta, ", ".join(dozwolone)))


def _link(wartosc):
    if wartosc is None or (isinstance(wartosc, str) and not wartosc.strip()):
        return None
    if not isinstance(wartosc, str):
        raise Blad("Link: oczekiwany adres http(s).")
    s = wartosc.strip()
    if re.search(r"\s", s) or len(s) > LIMIT_LINK:
        raise Blad("Link: adres bez spacji, do %d znaków." % LIMIT_LINK)
    if not re.match(r"^https?://[^/\s]+\.[^/\s]+", s, re.I):
        raise Blad("Link: tylko publiczny adres http(s).")
    return s


def _liczby(wartosc):
    if wartosc is None:
        return None
    if not isinstance(wartosc, dict):
        raise Blad("Liczby: obiekt {reakcje, komentarze, udostepnienia, wyswietlenia, opinie, ocena}.")
    out, jest = {}, False
    for k in LICZBY:
        v = wartosc.get(k)
        if v is None or (isinstance(v, str) and not v.strip()):
            out[k] = None
            continue
        x = W.liczba(v)
        if x is None or x < 0:
            raise Blad("Liczby.%s: oczekiwana liczba nieujemna." % k)
        if k == "ocena":
            if x > 5:
                raise Blad("Liczby.ocena: od 0 do 5.")
            out[k] = round(x, 2)
        else:
            out[k] = int(round(x))
        jest = True
    return out if jest else None


def _kiedy(wartosc, etykieta, wymagany=False, dzien=False):
    if wartosc is None or wartosc == "":
        if wymagany:
            raise Blad("%s: pole wymagane (RRRR-MM-DD albo RRRR-MM-DDTGG:MM)." % etykieta)
        return None
    dt = W.parse_kiedy(wartosc)
    if dt is None:
        raise Blad("%s: czas w formacie RRRR-MM-DD albo RRRR-MM-DDTGG:MM." % etykieta)
    return W.kiedy_tekst(dt, dzien or W.sam_dzien(wartosc))


def _sprawdz_prywatne(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if W.pole_prywatne(k):
                raise Blad("Bez danych osób: pole „%s” jest niedozwolone." % k)
            _sprawdz_prywatne(v)
    elif isinstance(obj, list):
        for v in obj:
            _sprawdz_prywatne(v)


# ---------- walidacja ----------

def waliduj_wpis(w, konkurenci=None):
    """(wpis znormalizowany, None) albo (None, błąd). Pola spoza modelu pomijane, pola z danymi osób odrzucane,
    telefony w tekstach zamieniane na „[telefon]”. Id nie jest nadawane (robi to rejestr); podane id tekstowe zostaje.
    konkurenci (opcjonalnie, lista z profilu): wpis ze zbierania (`zbieranie` nie null) musi mieć firmę z listy."""
    if not isinstance(w, dict):
        return None, "Wpis musi być obiektem."
    try:
        _sprawdz_prywatne(w)
        firma = _tekst(w.get("firma"), "Firma", True, LIMIT_FIRMA)
        if TELEFON_ZNAK in firma:
            raise Blad("Firma: bez numerów telefonów.")
        wpis = {"kiedy": _kiedy(w.get("kiedy"), "Kiedy", True),
                "firma": firma,
                "kanal": _wybor(w.get("kanal"), KANALY, _ALIASY_KANALOW, "Kanał", "inne"),
                "co": _wybor(w.get("co"), CO, _ALIASY_CO, "Co", "inne"),
                "opis": _tekst(w.get("opis"), "Opis", True, LIMIT_OPIS),
                "surowe": _tekst(w.get("surowe"), "Surowe", limit=LIMIT_SUROWE, wiersze=True),
                "link": _link(w.get("link")),
                "liczby": _liczby(w.get("liczby")),
                "zbieranie": _kiedy(w.get("zbieranie"), "Zbieranie", dzien=True),
                "zrodlo": _tekst(w.get("zrodlo"), "Źródło") or "",
                "uwagi": _tekst(w.get("uwagi"), "Uwagi")}
        if konkurenci is not None and wpis["zbieranie"] and dopasuj_firme(firma, konkurenci) is None:
            raise Blad("Firma „%s” nie jest na liście konkurentów w profilu." % firma)
    except Blad as e:
        return None, str(e)
    if isinstance(w.get("id"), str) and w["id"].strip():
        wpis = dict({"id": w["id"].strip()}, **wpis)
    return wpis, None


# ---------- lista konkurentów ----------

def lista_konkurentow(profil):
    """Pozycje profil.konkurenci z niepustą nazwą."""
    lista = (profil or {}).get("konkurenci") if isinstance(profil, dict) else None
    return [k for k in lista or [] if isinstance(k, dict) and isinstance(k.get("nazwa"), str) and k["nazwa"].strip()]


def _klucz_firmy(tekst):
    return re.sub(r"[^a-z0-9]+", " ", W.norm(tekst)).strip()


def dopasuj_firme(nazwa, konkurenci):
    """Nazwa z listy konkurentów pasująca do `nazwa` albo None. Pasuje pełna nazwa albo część rozdzielona „/”
    (bez wielkości liter, polskich znaków i interpunkcji)."""
    k = _klucz_firmy(nazwa)
    if not k:
        return None
    for poz in konkurenci or []:
        n = poz.get("nazwa") if isinstance(poz, dict) else poz
        if not isinstance(n, str):
            continue
        czesci = [_klucz_firmy(n)] + [_klucz_firmy(c) for c in n.split("/")]
        if k in [c for c in czesci if c]:
            return n.strip()
    return None


# ---------- prompt i polecenie ----------

def _biblioteka_reklam(nazwa):
    return ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=PL&q=" +
            urllib.parse.quote(nazwa))


def skrot_ostatnich(ostatnie, limit=MAX_OSTATNICH):
    """Wiersze „firma | kanał | co | dzień | link | opis” z najnowszych obserwacji (do promptu)."""
    wpisy = [o for o in ostatnie or [] if isinstance(o, dict)]
    wpisy.sort(key=lambda o: str(o.get("kiedy") or ""))
    wiersze = []
    for o in wpisy[-limit:]:
        wiersze.append(" | ".join([str(o.get("firma") or ""), str(o.get("kanal") or ""), str(o.get("co") or ""),
                                   str(o.get("kiedy") or "")[:10], str(o.get("link") or "-"),
                                   _krotko(re.sub(r"\s+", " ", str(o.get("opis") or "")), 90)]))
    return wiersze


def prompt_zbierania(profil, ostatnie, teraz=None):
    """Polecenie dla modelu po polsku: przejrzyj publiczne źródła konkurentów z profilu i zwróć wyłącznie JSON
    z obserwacjami. Bez danych osób; pomija to, co jest w `ostatnie`."""
    profil = profil if isinstance(profil, dict) else {}
    firma = profil.get("firma") or "projekt"
    konkurenci = lista_konkurentow(profil)
    linie = []
    for i, k in enumerate(konkurenci, 1):
        adresy = ["%s: %s" % (pole, k[pole]) for pole in ("strona", "facebook", "instagram", "tiktok", "youtube",
                                                          "google") if isinstance(k.get(pole), str) and k[pole]]
        linie.append("%d. %s (usługi: %s). %s Biblioteka reklam Meta: %s" % (
            i, k["nazwa"].strip(), k.get("uslugi") or "brak danych",
            ("Adresy: " + "; ".join(adresy) + ".") if adresy else "Adresy: brak, wyszukaj profile po nazwie.",
            _biblioteka_reklam(k["nazwa"].split("/")[0].strip())))
    ostatnie_linie = skrot_ostatnich(ostatnie)
    dzis = teraz.strftime("%d.%m.%Y") if teraz is not None else None
    wiersze = [
        "Zbierasz publiczne informacje o konkurencji firmy „%s” (%s, %s)%s." % (
            _krotko(firma, 80), _krotko(profil.get("branza") or "branża nieznana", 80),
            _krotko(profil.get("miasto") or "miasto nieznane", 60), (", dziś " + dzis) if dzis else ""),
        "",
        "Zasady (bezwzględne):",
        "- Tylko czytasz publiczne strony (WebSearch, WebFetch). Nie logujesz się nigdzie, nie zakładasz kont,",
        "  nie komentujesz, nie reagujesz, nie obserwujesz profili i nie piszesz do nikogo.",
        "- Nie zapisujesz imion ani nazwisk osób (także autorów opinii i komentarzy) ani numerów telefonów:",
        "  piszesz „klient”, „autor opinii”; telefonów nie przepisujesz.",
        "- Nie zmyślasz. Liczby tylko widoczne na stronie (reakcje, komentarze, udostępnienia, wyświetlenia,",
        "  liczba opinii, ocena); brak liczby = null. Gdy strona się nie otwiera, pomiń ją.",
        "- Piszesz po polsku, rzeczowo, bez długich myślników (tylko zwykły łącznik -).",
        "",
        "Dla każdej firmy sprawdź: aktywne reklamy w Bibliotece reklam Meta, stronę www (oferta, ceny, promocje,",
        "nowe usługi), profile Facebook, Instagram, TikTok i YouTube (najnowsze posty i filmy z ostatnich 30 dni),",
        "oceny i liczbę opinii w Google. Zapisz tylko to, co nowe albo zmienione.",
        "",
        "Konkurenci (tylko te firmy, nazwa w polu firma dokładnie jak niżej):",
    ] + (linie or ["brak listy"]) + [
        "",
        "Już zapisane obserwacje (firma | kanał | co | dzień | link | opis); nie zwracaj ich ponownie:",
    ] + (ostatnie_linie or ["brak"]) + [
        "",
        "Odpowiedz wyłącznie obiektem JSON, bez innego tekstu (najwyżej %d obserwacji):" % MAX_OBSERWACJI,
        '{"obserwacje": [{"firma": "nazwa z listy", "kanal": "%s", "co": "%s", '
        '"kiedy": "RRRR-MM-DD (dzień publikacji, gdy widoczny) albo null", "opis": "krótko, do %d znaków", '
        '"surowe": "tekst ze strony bez imion i telefonów, do %d znaków", "link": "https://... albo null", '
        '"liczby": {"reakcje": null, "komentarze": null, "udostepnienia": null, "wyswietlenia": null, '
        '"opinie": null, "ocena": null}}]}' % ("|".join(KANALY), "|".join(CO), LIMIT_OPIS, LIMIT_SUROWE),
    ]
    return W.bez_myslnikow("\n".join(wiersze), " - ")


def polecenie_zbierania(wybor_modelu, prompt=None):
    """Lista argumentów (bez powłoki): claude -p z narzędziami tylko WebFetch i WebSearch, reszta zakazana wprost,
    bez MCP i bez zapisu sesji. Prompt idzie na standardowe wejście (podany tu trafia za -p, jak w orkiestratorze)."""
    w = wybor_modelu
    args = O._polecenie_bazowe(w["claude"]) + ["-p"]
    if prompt is not None:
        args.append(prompt)
    args += ["--output-format", "json", "--model", w["model"]]
    if w.get("effort"):
        args += ["--effort", w["effort"]]
    if w.get("zapas") and w["zapas"] != w["model"]:
        args += ["--fallback-model", w["zapas"]]
    args += ["--tools", NARZEDZIA, "--allowedTools", NARZEDZIA, "--disallowedTools", ZAKAZANE_NARZEDZIA,
             "--strict-mcp-config", "--no-session-persistence", "--permission-mode", "default"]
    if w.get("uzytkownik") and not O.WINDOWS:          # jak orkiestrator: logowanie użytkownika agentów
        args = ["sudo", "-n", "-u", w["uzytkownik"], "--"] + args
    return args


# ---------- odpowiedź modelu ----------

def _json_obserwacji(tekst):
    """(lista pozycji|None, błąd). Szuka obiektu z polem „obserwacje” albo listy obiektów (także w bloku ```json)."""
    dekoder = json.JSONDecoder()
    lista = None
    for m in re.finditer(r"[\[{]", tekst):
        try:
            obj, _ = dekoder.raw_decode(tekst, m.start())
        except ValueError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("obserwacje"), list):
            return obj["obserwacje"], ""
        if lista is None and isinstance(obj, list) and all(isinstance(x, dict) for x in obj):
            lista = obj
    if lista is not None:
        return lista, ""
    return None, "Odpowiedź bez JSON z polem obserwacje: %s" % _krotko(re.sub(r"\s+", " ", tekst), 200)


def _tekst_odpowiedzi(tekst):
    """(tekst modelu, błąd). Rozpakowuje wynik `--output-format json` ({"type":"result","result":"…"} albo listę)."""
    tekst = str(tekst or "").strip()
    if not tekst:
        return None, "Pusta odpowiedź polecenia claude."
    try:
        obj = json.loads(tekst)
    except ValueError:
        return tekst, ""
    if isinstance(obj, list) and any(isinstance(e, dict) and e.get("type") == "result" for e in obj):
        obj = [e for e in obj if isinstance(e, dict) and e.get("type") == "result"][-1]
    if isinstance(obj, dict) and ("result" in obj or obj.get("type") == "result") and "obserwacje" not in obj:
        if obj.get("is_error"):
            return None, _krotko(str(obj.get("result") or obj.get("subtype") or "Błąd polecenia claude."), 300)
        return str(obj.get("result") or ""), ""
    return tekst, ""


def _kiedy_obserwacji(wartosc, teraz):
    dt = W.parse_kiedy(wartosc) if isinstance(wartosc, str) else None
    if dt is None or dt > teraz:
        return W.kiedy_tekst(teraz, True)
    return W.kiedy_tekst(dt, W.sam_dzien(wartosc))


def parsuj_wynik(tekst, profil, teraz):
    """Obserwacje (lista `Obserwacje`) z odpowiedzi modelu. Nigdy nie rzuca: przy złym JSON pusta lista z `blad`.
    Odrzuca firmy spoza profil.konkurenci i pozycje, które nie przechodzą walidacji (liczba w `odrzucone`);
    przycina opis i surowe, czyści telefony, ustawia `zbieranie` na dzień `teraz`."""
    wynik = Obserwacje()
    try:
        tresc, blad = _tekst_odpowiedzi(tekst)
        if tresc is None:
            wynik.blad = blad
            return wynik
        pozycje, blad = _json_obserwacji(tresc)
        if pozycje is None:
            wynik.blad = blad
            return wynik
        konkurenci = lista_konkurentow(profil)
        dzien = W.kiedy_tekst(teraz, True)
        for p in pozycje:
            if len(wynik) >= MAX_OBSERWACJI:
                wynik.odrzucone += 1
                continue
            if not isinstance(p, dict):
                wynik.odrzucone += 1
                continue
            firma = dopasuj_firme(p.get("firma"), konkurenci) if isinstance(p.get("firma"), str) else None
            if firma is None:
                wynik.odrzucone += 1
                continue
            surowy = {"kiedy": _kiedy_obserwacji(p.get("kiedy"), teraz), "firma": firma,
                      "kanal": p.get("kanal"), "co": p.get("co"),
                      "opis": _krotko(re.sub(r"\s+", " ", czysc_telefony(W.bez_myslnikow(str(p.get("opis") or "")))),
                                      LIMIT_OPIS),
                      "surowe": _krotko(czysc_telefony(W.bez_myslnikow(str(p.get("surowe") or ""))), LIMIT_SUROWE)
                      or None,
                      "link": p.get("link") if isinstance(p.get("link"), str) else None,
                      "liczby": p.get("liczby") if isinstance(p.get("liczby"), dict) else None,
                      "zbieranie": dzien, "zrodlo": "zbieranie konkurencji %s" % dzien}
            for pole in ("kanal", "co"):            # nieznany kanał albo rodzaj: „inne”, nie odrzucenie
                try:
                    _wybor(surowy[pole], KANALY if pole == "kanal" else CO,
                           _ALIASY_KANALOW if pole == "kanal" else _ALIASY_CO, pole, "inne")
                except Blad:
                    surowy[pole] = "inne"
            try:
                _link(surowy["link"])
            except Blad:
                surowy["link"] = None
            try:
                _liczby(surowy["liczby"])
            except Blad:
                surowy["liczby"] = {k: v for k, v in surowy["liczby"].items()
                                    if k in LICZBY and W.liczba(v) is not None and W.liczba(v) >= 0
                                    and (k != "ocena" or W.liczba(v) <= 5)}
            w, blad = waliduj_wpis(surowy, konkurenci)
            if blad:
                wynik.odrzucone += 1
                continue
            wynik.append(w)
    except Exception as e:                          # nic z odpowiedzi modelu nie może wywrócić zbierania
        wynik.blad = "Błąd odczytu odpowiedzi (%s)." % e.__class__.__name__
    return wynik


# ---------- duplikaty ----------

def _norm_link(link):
    if not isinstance(link, str) or not link.strip():
        return None
    try:
        u = urllib.parse.urlsplit(link.strip())
    except ValueError:
        return link.strip().lower()
    host = (u.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if host.startswith("m."):
        host = host[2:]
    zapytanie = [(k, v) for k, v in urllib.parse.parse_qsl(u.query, keep_blank_values=True)
                 if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid", "igshid", "si")]
    sciezka = u.path.rstrip("/")
    return host + sciezka + ("?" + urllib.parse.urlencode(sorted(zapytanie)) if zapytanie else "")


def _norm_opis(opis):
    return re.sub(r"[^a-z0-9]+", " ", W.norm(str(opis or "").replace(TELEFON_ZNAK, " "))).strip()


def klucze(w):
    """Klucze duplikatu obserwacji: (firma, link) i (firma, kanał, opis) po normalizacji."""
    firma = _klucz_firmy(w.get("firma"))
    out = []
    link = _norm_link(w.get("link"))
    if link:
        out.append(("link", firma, link))
    opis = _norm_opis(w.get("opis"))
    if opis:
        out.append(("opis", firma, w.get("kanal") or "inne", opis))
    return out


# ---------- zbieranie ----------

def zbierz(pid, profil, rejestr, teraz, uruchom=None, wybor=None, konf=None, limity_stan=None, agenci=None,
           timeout=TIMEOUT):
    """{"nowe": n, "duplikaty": n, "odrzucone": n, "blad": tekst|None, "model": id|None, "wpisy": [id], "dlaczego"}.
    Nigdy nie rzuca. uruchom(args, wejscie, timeout) -> (kod, stdout[, stderr]) do testów (domyślnie proces jak
    w orkiestratorze: osobna grupa, limit czasu, killpg). wybor: gotowy wybór modelu (domyślnie
    orkiestrator.wybierz_model z listą modeli i limitami panelu)."""
    wynik = {"nowe": 0, "duplikaty": 0, "odrzucone": 0, "blad": None, "model": None, "wpisy": [], "dlaczego": ""}
    try:
        konkurenci = lista_konkurentow(profil)
        if not konkurenci:
            wynik["blad"] = "Brak listy konkurentów w profilu (profil.konkurenci)."
            return wynik
        dane = rejestr.wczytaj(pid)
        if dane.get("_blad"):
            wynik["blad"] = str(dane["_blad"])
            return wynik
        obecne = [o for o in dane.get("konkurencja") or [] if isinstance(o, dict)]
        if wybor is None:
            wybor = O.wybierz_model(konf or O.modele(),
                                    limity_stan if limity_stan is not None else O.limity(agenci))
        wynik["dlaczego"] = wybor.get("dlaczego") or ""
        if not wybor.get("model"):
            wynik["blad"] = "Zbieranie bez modelu: %s" % (wybor.get("dlaczego") or "brak dostępnego modelu.")
            return wynik
        wynik["model"] = wybor["model"]
        tresc = prompt_zbierania(profil, obecne, teraz)
        try:
            odp = (uruchom or O._uruchom)(polecenie_zbierania(wybor), tresc, timeout)
        except subprocess.TimeoutExpired:
            wynik["blad"] = "Przekroczony czas zbierania (%d s, %s)." % (timeout, wybor.get("nazwa") or wybor["model"])
            return wynik
        except OSError as e:
            wynik["blad"] = "Nie udało się uruchomić claude (%s)." % (e.strerror or e.__class__.__name__)
            return wynik
        kod, stdout = odp[0], odp[1]
        stderr = odp[2] if len(odp) > 2 else ""
        obserwacje = parsuj_wynik(stdout, profil, teraz)
        wynik["odrzucone"] = obserwacje.odrzucone
        if obserwacje.blad:
            powod = O._blad_powod("%s %s" % (obserwacje.blad, stderr or ""))
            wynik["blad"] = "%s (%s): %s" % (powod, wybor.get("nazwa") or wybor["model"],
                                             _krotko(obserwacje.blad or stderr or "kod %s" % kod, 300))
            return wynik
        znane = set()
        for o in obecne:
            znane.update(klucze(o))
        ids_przed = {o.get("id") for o in obecne}
        bledy = []
        for o in obserwacje:
            ks = klucze(o)
            if any(k in znane for k in ks):
                wynik["duplikaty"] += 1
                continue
            o = dict(o, zrodlo=_krotko("%s, model %s" % (o.get("zrodlo") or "zbieranie konkurencji",
                                                         wybor["model"]), LIMIT_TEKSTU))
            kod_d, blad_d, wpis = rejestr.dodaj(pid, "konkurencja", o)
            if kod_d != 200 or not isinstance(wpis, dict):
                bledy.append(blad_d or "kod %s" % kod_d)
                continue
            znane.update(ks)
            if wpis.get("id") in ids_przed or wpis.get("duplikat"):
                wynik["duplikaty"] += 1               # rejestr sam rozpoznał duplikat i oddał istniejący wpis
                continue
            wynik["nowe"] += 1
            wynik["wpisy"].append(wpis.get("id"))
        if bledy:
            wynik["blad"] = "Nie zapisano %d obserwacji: %s" % (len(bledy), _krotko(bledy[0], 200))
    except Exception as e:
        wynik["blad"] = "Błąd zbierania (%s)." % e.__class__.__name__
    return wynik


# ---------- co nowego ----------

def _odmiana(n):
    if n == 1:
        return "1 nowa obserwacja"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "%d nowe obserwacje" % n
    return "%d nowych obserwacji" % n


_NAZWY_KANALOW = {"meta_reklamy": "reklamy Meta", "facebook": "Facebook", "instagram": "Instagram",
                  "tiktok": "TikTok", "youtube": "YouTube", "google": "Google", "strona": "strona", "inne": "inne"}
_NAZWY_CO = {"usluga": "usługa", "udostepnienia": "udostępnienia"}


def zmiany(dane, od):
    """Co nowego u konkurencji od chwili `od` (tekst czasu, datetime albo None = wszystko):
    [{"firma","wpisy":[id],"zdanie"}], firmy z największą liczbą nowych obserwacji najpierw.
    Obserwacja ze zbierania liczy się dniem `zbieranie` (od dnia `od`), ręczna chwilą `kiedy`."""
    granica = W.parse_kiedy(od) if od is not None else None
    grupy = {}
    for o in (dane or {}).get("konkurencja") or []:
        if not isinstance(o, dict) or not o.get("firma"):
            continue
        if granica is not None:
            if o.get("zbieranie"):
                t = W.parse_kiedy(o["zbieranie"])
                if t is None or t.date() < granica.date():
                    continue
            else:
                t = W.parse_kiedy(o.get("kiedy"))
                if t is None or t < granica:
                    continue
        grupy.setdefault(o["firma"], []).append(o)
    out = []
    for firma, wpisy in grupy.items():
        wpisy.sort(key=lambda o: str(o.get("kiedy") or ""), reverse=True)
        rodzaje = []
        for o in wpisy:
            r = "%s %s" % (_NAZWY_CO.get(o.get("co"), o.get("co") or "inne"),
                           _NAZWY_KANALOW.get(o.get("kanal"), o.get("kanal") or "inne"))
            if r not in rodzaje:
                rodzaje.append(r)
        if len(rodzaje) > 3:
            rodzaje = rodzaje[:3] + ["i %d innych" % (len(rodzaje) - 3)]
        naj = wpisy[0]
        zdanie = "%s: %s (%s). Najnowsza z %s: %s" % (
            firma, _odmiana(len(wpisy)), ", ".join(rodzaje), W.dzien_pl(naj.get("kiedy")) or "brak daty",
            _krotko(naj.get("opis") or "", 160))
        out.append({"firma": firma, "wpisy": [o.get("id") for o in wpisy],
                    "zdanie": W.bez_myslnikow(zdanie)})
    out.sort(key=lambda z: (-len(z["wpisy"]), W.norm(z["firma"])))
    return out
