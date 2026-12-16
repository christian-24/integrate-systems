"""Obserwacje konkurencji (moduł „rynek”): surowe dane z publicznych źródeł, walidacja, zbieranie modelem.

Zbieranie: headless `claude -p` z narzędziami wyłącznie do czytania stron (WebFetch, WebSearch); bez Bash, Edit,
Write, bez MCP (`--strict-mcp-config`), bez zapisu sesji, prompt na standardowym wejściu. Model, limit czasu,
środowisko i sprzątanie grupy procesów jak w orkiestratorze (te same funkcje). Silnik tylko czyta publiczne strony:
nie loguje się, nie komentuje, nie pisze do nikogo.

Wpis (rodzaj `konkurencja` w rejestrze, prefiks `o`), model w dashboard/marketing/UMOWA.md, „Runda 4” i „Runda 5”:
{"id","kiedy","firma","kanal","co","opis","surowe","link","liczby","ceny":[{"usluga","cena_od"}]|null,
"aktywna_od": kiedy|null,"zbieranie","zrodlo","uwagi"}.
Telefony w tekstach zamieniane na „[telefon]” (nie odrzucane). Pola z danymi osób odrzucane.

Decyzje szczegółowe:
- `kiedy` = dzień publikacji albo zdarzenia u konkurencji, gdy model go podał i nie jest w przyszłości; inaczej dzień
  zbierania.
- Firma z wyniku zbierania musi pasować do `profil.konkurenci[].nazwa` (porównanie bez wielkości liter i polskich
  znaków; pasuje też część nazwy rozdzielonej „/”, np. „Król Połysku”); w wpisie zostaje nazwa z listy.
- Duplikat: najnowsza obserwacja o tym samym kluczu, ta sama firma + link (po normalizacji adresu: bez www, końcowego
  „/”, kotwicy i parametrów utm/fbclid) albo ta sama firma + kanał + opis (małe litery, bez polskich znaków
  i interpunkcji), ma te same ceny. Porównanie tylko z najnowszą (chwila = późniejsza z `kiedy` i `zbieranie`, potem
  kolejność dopisania), więc powrót ceny po promocji jest nowym faktem. Sprawdza `zbierz` przed `Rejestr.dodaj`;
  duplikat nie trafia do rejestru, liczy się w `duplikaty`.
- Należność (runda 5): `priorytet` firmy `wysoki` = co 7 dni, `zwykly` (domyślny) = co 28 dni, licząc od ostatniej
  obserwacji ze zbierania albo ostatniej próby (udany przebieg z tą firmą w prompcie). Próby i brak dostępu (ściana
  logowania) leżą obok rejestru: `<katalog rejestru>/<pid>/konkurencja-proby.json` (0600), nie w rejestrze.
- Propozycje z rynku (runda 5): najwyżej 2 na przebieg, z odwołaniem do wiedzy; nigdy rabat ani gratis w odpowiedzi
  na promocję rywala (zasada właściciela): treść `co` nie zawiera słów rabatu ani promocji.
"""
import datetime
import json
import os
import re
import subprocess
import tempfile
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
MAX_CEN = 30
LIMIT_USLUGI = 120
PRIORYTETY = {"wysoki": 7, "zwykly": 28}           # dni między zbieraniami firmy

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
    """Lista obserwacji z wyniku zbierania; `blad` (tekst|None), `odrzucone` (liczba pominiętych pozycji),
    `brak_dostepu` ([{"firma","kanal","powod"}]: ściana logowania albo strona bez treści)."""
    blad = None
    odrzucone = 0
    brak_dostepu = ()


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


def _ceny(wartosc):
    if wartosc is None or wartosc == []:
        return None
    if not isinstance(wartosc, list):
        raise Blad("Ceny: lista {usluga, cena_od}.")
    if len(wartosc) > MAX_CEN:
        raise Blad("Ceny: najwyżej %d pozycji." % MAX_CEN)
    out = []
    for i, c in enumerate(wartosc, 1):
        if not isinstance(c, dict):
            raise Blad("Ceny, pozycja %d: obiekt {usluga, cena_od}." % i)
        usluga = _tekst(c.get("usluga"), "Ceny, pozycja %d: usługa" % i, True, LIMIT_USLUGI)
        cena = W.liczba(c.get("cena_od"))
        if cena is None or cena < 0:
            raise Blad("Ceny, pozycja %d: cena_od musi być liczbą nieujemną (zł)." % i)
        out.append({"usluga": usluga, "cena_od": int(cena) if cena == int(cena) else round(cena, 2)})
    return out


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
                "ceny": _ceny(w.get("ceny")),
                "aktywna_od": _kiedy(w.get("aktywna_od"), "Aktywna od"),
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


def prompt_zbierania(profil, ostatnie, teraz=None, firmy=None):
    """Polecenie dla modelu po polsku: przejrzyj publiczne źródła konkurentów (wszystkich z profilu albo `firmy`)
    i zwróć wyłącznie JSON z obserwacjami i brakami dostępu. Bez danych osób; pomija to, co jest w `ostatnie`."""
    profil = profil if isinstance(profil, dict) else {}
    firma = profil.get("firma") or "projekt"
    konkurenci = lista_konkurentow(profil) if firmy is None else [k for k in firmy if isinstance(k, dict)]
    linie = []
    for i, k in enumerate(konkurenci, 1):
        adresy = ["%s: %s" % (pole, k[pole]) for pole in ("strona", "facebook", "instagram", "tiktok", "youtube",
                                                          "google") if isinstance(k.get(pole), str) and k[pole]]
        linie.append("%d. %s (usługi: %s%s). %s Biblioteka reklam Meta: %s" % (
            i, k["nazwa"].strip(), k.get("uslugi") or "brak danych",
            ", priorytet wysoki" if k.get("priorytet") == "wysoki" else "",
            ("Adresy: " + "; ".join(adresy) + ".") if adresy else "Adresy: brak, wyszukaj profile po nazwie.",
            _biblioteka_reklam(k["nazwa"].split("/")[0].strip())))
    nazwy_uslug = [c.get("usluga") for c in profil.get("cennik") or [] if isinstance(c, dict) and c.get("usluga")]
    ostatnie_linie = skrot_ostatnich([o for o in ostatnie or [] if isinstance(o, dict)
                                      and (firmy is None or dopasuj_firme(o.get("firma"), konkurenci))])
    dzis = teraz.strftime("%d.%m.%Y") if teraz is not None else None
    wiersze = [
        "Zbierasz publiczne informacje o konkurencji firmy „%s” (%s, %s)%s." % (
            _krotko(firma, 80), _krotko(profil.get("branza") or "branża nieznana", 80),
            _krotko(profil.get("miasto") or "miasto nieznane", 60), (", dziś " + dzis) if dzis else ""),
        "",
        "Zasady (bezwzględne):",
        "- Tylko czytasz publiczne strony (WebSearch, WebFetch). Nie logujesz się nigdzie, nie zakładasz kont,",
        "  nie komentujesz, nie reagujesz, nie obserwujesz profili i nie piszesz do nikogo.",
        "- Facebook, Instagram, TikTok i Biblioteka reklam Meta często pokazują ścianę logowania albo pustą stronę.",
        "  Wtedy nie zgaduj treści ani liczb: dopisz pozycję do listy brak_dostepu (firma, kanał, powód) i idź dalej.",
        "- Nie zapisujesz imion ani nazwisk osób (także autorów opinii i komentarzy) ani numerów telefonów:",
        "  piszesz „klient”, „autor opinii”; telefonów nie przepisujesz.",
        "- Nie zmyślasz. Liczby tylko widoczne na stronie (reakcje, komentarze, udostępnienia, wyświetlenia,",
        "  liczba opinii, ocena); brak liczby = null. Gdy strona się nie otwiera, pomiń ją.",
        "- Piszesz po polsku, rzeczowo, bez długich myślników (tylko zwykły łącznik -).",
        "",
        "Dla każdej firmy sprawdź: aktywne reklamy w Bibliotece reklam Meta (z datą „aktywna od”, jeśli widoczna),",
        "stronę www (oferta, ceny, promocje, nowe usługi), profile Facebook, Instagram, TikTok i YouTube (najnowsze",
        "posty i filmy z ostatnich 30 dni), oceny i liczbę opinii w Google. Zapisz tylko to, co nowe albo zmienione.",
        "Ceny: gdy strona podaje cennik, wpisz pozycje w polu ceny (cena „od” w zł). Gdy usługa jest tą samą co",
        "w naszym cenniku, użyj naszej nazwy: %s." % ("; ".join(_krotko(n, 60) for n in nazwy_uslug[:15]) or "brak"),
        "",
        "Konkurenci do sprawdzenia w tym przebiegu (nazwa w polu firma dokładnie jak niżej):",
    ] + (linie or ["brak listy"]) + [
        "",
        "Już zapisane obserwacje (firma | kanał | co | dzień | link | opis); nie zwracaj ich ponownie:",
    ] + (ostatnie_linie or ["brak"]) + [
        "",
        "Odpowiedz wyłącznie obiektem JSON, bez innego tekstu (najwyżej %d obserwacji):" % MAX_OBSERWACJI,
        '{"obserwacje": [{"firma": "nazwa z listy", "kanal": "%s", "co": "%s", '
        '"kiedy": "RRRR-MM-DD (dzień publikacji, gdy widoczny) albo null", '
        '"aktywna_od": "RRRR-MM-DD (start reklamy w Bibliotece reklam) albo null", "opis": "krótko, do %d znaków", '
        '"surowe": "tekst ze strony bez imion i telefonów, do %d znaków", "link": "https://... albo null", '
        '"liczby": {"reakcje": null, "komentarze": null, "udostepnienia": null, "wyswietlenia": null, '
        '"opinie": null, "ocena": null}, "ceny": [{"usluga": "nazwa", "cena_od": 0}] albo null}], '
        '"brak_dostepu": [{"firma": "nazwa z listy", "kanal": "facebook|instagram|tiktok|meta_reklamy|...", '
        '"powod": "np. wymaga logowania"}]}' % ("|".join(KANALY), "|".join(CO), LIMIT_OPIS, LIMIT_SUROWE),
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
    """(lista pozycji|None, błąd). Szuka obiektu z polem „obserwacje” albo listy obiektów (także w bloku ```json).
    Znaleziony obiekt (z polem brak_dostepu) zostaje w `_json_obserwacji.ostatni`."""
    _json_obserwacji.ostatni = None
    dekoder = json.JSONDecoder()
    lista = None
    for m in re.finditer(r"[\[{]", tekst):
        try:
            obj, _ = dekoder.raw_decode(tekst, m.start())
        except ValueError:
            continue
        if isinstance(obj, dict) and isinstance(obj.get("obserwacje"), list):
            _json_obserwacji.ostatni = obj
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


def _ceny_z_modelu(ceny):
    """Poprawne pozycje cen (zła pozycja odpada, reszta zostaje)."""
    out = []
    for c in ceny if isinstance(ceny, list) else []:
        try:
            out += _ceny([c]) or []
        except Blad:
            continue
    return out[:MAX_CEN] or None


def _aktywna_od(wartosc, teraz):
    dt = W.parse_kiedy(wartosc) if isinstance(wartosc, str) else None
    return W.kiedy_tekst(dt, W.sam_dzien(wartosc)) if dt is not None and dt <= teraz else None


def _brak_dostepu(lista, konkurenci):
    out = []
    for b in lista if isinstance(lista, list) else []:
        if not isinstance(b, dict):
            continue
        firma = dopasuj_firme(b.get("firma"), konkurenci) if isinstance(b.get("firma"), str) else None
        if firma is None:
            continue
        try:
            kanal = _wybor(b.get("kanal"), KANALY, _ALIASY_KANALOW, "Kanał", "inne")
        except Blad:
            kanal = "inne"
        powod = _krotko(re.sub(r"\s+", " ", czysc_telefony(W.bez_myslnikow(str(b.get("powod") or "")))), 160)
        out.append({"firma": firma, "kanal": kanal, "powod": powod or "brak dostępu bez logowania"})
    return out[:100]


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
        wynik.brak_dostepu = _brak_dostepu((_json_obserwacji.ostatni or {}).get("brak_dostepu"), konkurenci)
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
                      "ceny": _ceny_z_modelu(p.get("ceny")),
                      "aktywna_od": _aktywna_od(p.get("aktywna_od"), teraz),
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


def _sygnatura_cen(ceny):
    return tuple(sorted((_norm_opis(c.get("usluga")), W.liczba(c.get("cena_od")))
                        for c in ceny or [] if isinstance(c, dict)))


def chwila_obserwacji(o):
    """Chwila, od której obserwacja jest najnowszym faktem: późniejsza z `kiedy` i `zbieranie`."""
    czasy = [t for t in (W.parse_kiedy(o.get("kiedy")), W.parse_kiedy(o.get("zbieranie"))) if t is not None]
    return max(czasy) if czasy else datetime.datetime.min


def _zapamietaj(najnowsze, o, kolejnosc):
    """Dla każdego klucza bez cen zostaje najnowsza obserwacja (chwila, potem kolejność dopisania)."""
    stan = (chwila_obserwacji(o), kolejnosc, _sygnatura_cen(o.get("ceny")))
    for k in klucze(o):
        if k not in najnowsze or stan[:2] >= najnowsze[k][:2]:
            najnowsze[k] = stan


def _duplikat(najnowsze, o):
    """Duplikat = najnowsza obserwacja o tym samym kluczu (firma + link albo firma + kanał + opis) ma te same ceny.
    Porównanie tylko z najnowszą: powrót ceny (1590, promocja 1190, znowu 1590) to nowy fakt."""
    sygnatura = _sygnatura_cen(o.get("ceny"))
    return any(k in najnowsze and najnowsze[k][2] == sygnatura for k in klucze(o))


# ---------- należność i próby ----------

def priorytet(konkurent):
    """„wysoki” albo „zwykly” (domyślny)."""
    p = W.norm((konkurent or {}).get("priorytet") or "").replace("ł", "l")
    return "wysoki" if p == "wysoki" else "zwykly"


def plik_prob(rejestr, pid):
    """Ścieżka pliku prób obok rejestru projektu albo None (rejestr bez ścieżki, np. atrapa w testach)."""
    sciezka = getattr(rejestr, "sciezka", None)
    if not callable(sciezka):
        return None
    try:
        return os.path.join(os.path.dirname(sciezka(pid)), "konkurencja-proby.json")
    except Exception:
        return None


def proby(rejestr, pid):
    """{"firmy": {nazwa: {"proba": kiedy, "brak_dostepu": [{"kanal","powod"}]}}}; pusty, gdy brak pliku."""
    sciezka = plik_prob(rejestr, pid)
    if not sciezka:
        return {"firmy": {}}
    try:
        with open(sciezka, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) and isinstance(d.get("firmy"), dict) else {"firmy": {}}
    except (OSError, ValueError):
        return {"firmy": {}}


def _zapisz_proby(rejestr, pid, dane):
    sciezka = plik_prob(rejestr, pid)
    if not sciezka:
        return
    katalog = os.path.dirname(sciezka)
    os.makedirs(katalog, mode=0o700, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".proby-", suffix=".tmp", dir=katalog)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(dane, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, sciezka)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def ostatnie_sprawdzenia(dane, proby_dane=None):
    """{klucz firmy: datetime} najpóźniejszej obserwacji ze zbierania albo próby."""
    out = {}

    def dopisz(firma, t):
        k = _klucz_firmy(firma)
        if k and t is not None and (k not in out or t > out[k]):
            out[k] = t

    for o in (dane or {}).get("konkurencja") or []:
        if isinstance(o, dict) and o.get("zbieranie"):
            dopisz(o.get("firma"), W.parse_kiedy(o["zbieranie"]))
    for firma, s in ((proby_dane or {}).get("firmy") or {}).items():
        if isinstance(s, dict):
            dopisz(firma, W.parse_kiedy(s.get("proba")))
    return out


def nalezne(profil, dane, teraz, proby_dane=None):
    """Konkurenci należni w tym przebiegu: `wysoki` po 7 dniach, `zwykly` po 28 dniach od ostatniej obserwacji ze
    zbierania albo próby (z zapasem 12 h na przesunięcie godziny); firmy bez historii zawsze."""
    ostatnie = ostatnie_sprawdzenia(dane, proby_dane)
    out = []
    for k in lista_konkurentow(profil):
        t = ostatnie.get(_klucz_firmy(k["nazwa"]))
        dni = PRIORYTETY[priorytet(k)]
        if t is None or teraz - t >= datetime.timedelta(days=dni) - datetime.timedelta(hours=12):
            out.append(k)
    out.sort(key=lambda k: (priorytet(k) != "wysoki", ostatnie.get(_klucz_firmy(k["nazwa"])) or datetime.datetime.min))
    return out


# ---------- zbieranie ----------

def zbierz(pid, profil, rejestr, teraz, uruchom=None, wybor=None, konf=None, limity_stan=None, agenci=None,
           timeout=TIMEOUT, wszystkie=False):
    """{"nowe": n, "duplikaty": n, "odrzucone": n, "blad": tekst|None, "model": id|None, "wpisy": [id], "dlaczego",
    "firmy": [nazwy sprawdzane], "brak_dostepu": [{"firma","kanal","powod"}]}. Nigdy nie rzuca.
    Sprawdza tylko firmy należne (`nalezne`), chyba że `wszystkie`; bez należnych nie uruchamia modelu.
    uruchom(args, wejscie, timeout) -> (kod, stdout[, stderr]) do testów (domyślnie proces jak w orkiestratorze:
    osobna grupa, limit czasu, killpg). wybor: gotowy wybór modelu (domyślnie orkiestrator.wybierz_model)."""
    wynik = {"nowe": 0, "duplikaty": 0, "odrzucone": 0, "blad": None, "model": None, "wpisy": [], "dlaczego": "",
             "firmy": [], "brak_dostepu": []}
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
        stan_prob = proby(rejestr, pid)
        firmy = konkurenci if wszystkie else nalezne(profil, dane, teraz, stan_prob)
        wynik["firmy"] = [k["nazwa"] for k in firmy]
        if not firmy:
            wynik["dlaczego"] = "Żadna firma nie jest należna (wysoki priorytet co 7 dni, zwykły co 28 dni)."
            return wynik
        if wybor is None:
            wybor = O.wybierz_model(konf or O.modele(),
                                    limity_stan if limity_stan is not None else O.limity(agenci))
        wynik["dlaczego"] = wybor.get("dlaczego") or ""
        if not wybor.get("model"):
            wynik["blad"] = "Zbieranie bez modelu: %s" % (wybor.get("dlaczego") or "brak dostępnego modelu.")
            return wynik
        wynik["model"] = wybor["model"]
        tresc = prompt_zbierania(profil, obecne, teraz, firmy=firmy)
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
        profil_przebiegu = dict(profil, konkurenci=firmy)        # odpowiedź tylko o firmach z tego przebiegu
        obserwacje = parsuj_wynik(stdout, profil_przebiegu, teraz)
        wynik["odrzucone"] = obserwacje.odrzucone
        if obserwacje.blad:
            powod = O._blad_powod("%s %s" % (obserwacje.blad, stderr or ""))
            wynik["blad"] = "%s (%s): %s" % (powod, wybor.get("nazwa") or wybor["model"],
                                             _krotko(obserwacje.blad or stderr or "kod %s" % kod, 300))
            return wynik
        wynik["brak_dostepu"] = list(obserwacje.brak_dostepu)
        najnowsze = {}                    # klucz bez cen -> (chwila, kolejność, sygnatura cen) najnowszej obserwacji
        for i, o in enumerate(obecne):
            _zapamietaj(najnowsze, o, i)
        ids_przed = {o.get("id") for o in obecne}
        bledy, dopisane = [], 0
        for o in obserwacje:
            if _duplikat(najnowsze, o):
                wynik["duplikaty"] += 1
                continue
            o = dict(o, zrodlo=_krotko("%s, model %s" % (o.get("zrodlo") or "zbieranie konkurencji",
                                                         wybor["model"]), LIMIT_TEKSTU))
            kod_d, blad_d, wpis = rejestr.dodaj(pid, "konkurencja", o)
            if kod_d != 200 or not isinstance(wpis, dict):
                bledy.append(blad_d or "kod %s" % kod_d)
                continue
            dopisane += 1
            _zapamietaj(najnowsze, o, len(obecne) + dopisane)
            if wpis.get("id") in ids_przed or wpis.get("duplikat"):
                wynik["duplikaty"] += 1               # rejestr sam rozpoznał duplikat i oddał istniejący wpis
                continue
            wynik["nowe"] += 1
            wynik["wpisy"].append(wpis.get("id"))
        try:                                          # próba = udany przebieg z firmą w prompcie
            chwila = W.kiedy_tekst(teraz)
            stan = proby(rejestr, pid)
            for k in firmy:
                stan["firmy"][k["nazwa"]] = {"proba": chwila, "brak_dostepu": [
                    {"kanal": b["kanal"], "powod": b["powod"]} for b in wynik["brak_dostepu"]
                    if b["firma"] == k["nazwa"]]}
            _zapisz_proby(rejestr, pid, stan)
        except OSError:
            pass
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


# ---------- ceny ----------

_SLOWA_POMIJANE = {"od", "do", "za", "i", "w", "z", "na", "szt", "zl", "pln", "cena", "ceny", "usluga", "uslugi"}


def _slowa_uslugi(nazwa):
    return frozenset(s for s in _norm_opis(nazwa).split() if s not in _SLOWA_POMIJANE and not s.isdigit())


def _dopasuj_usluge(nazwa, nasze):
    """Indeks naszej usługi pasującej do nazwy konkurenta albo None: te same słowa, a gdy nie ma takiej, najbliższa
    usługa, której słowa zawierają słowa konkurenta (albo odwrotnie, przy co najmniej 2 słowach)."""
    s = _slowa_uslugi(nazwa)
    if not s:
        return None
    najlepszy = None
    for i, (_, o) in enumerate(nasze):
        if not o:
            continue
        if s == o:
            return i
        if (len(s) >= 2 and s <= o) or (len(o) >= 2 and o <= s):
            roznica = len(s ^ o)
            if najlepszy is None or roznica < najlepszy[0]:
                najlepszy = (roznica, i)
    return najlepszy[1] if najlepszy else None


def porownanie_cen(dane, profil):
    """[{"usluga","nasza_cena","konkurenci":[{"firma","cena_od","kiedy","usluga_konkurenta","link"}]}]: ostatnia cena
    każdej firmy dla usługi. Usługi z naszego cennika najpierw (kolejność cennika), potem usługi konkurentów bez
    odpowiednika u nas (nasza_cena null). Ceny tylko z obserwacji (pole `ceny`), nic nie jest szacowane."""
    profil = profil if isinstance(profil, dict) else {}
    nasze = [(c.get("usluga"), _slowa_uslugi(c.get("usluga"))) for c in profil.get("cennik") or []
             if isinstance(c, dict) and c.get("usluga")]
    ceny_nasze = [W.liczba(c.get("cena_od")) for c in profil.get("cennik") or []
                  if isinstance(c, dict) and c.get("usluga")]
    ostatnie = {}                                   # (wiersz, firma) -> pozycja
    obce = {}                                       # klucz usługi spoza cennika -> nazwa
    obs = [(chwila_obserwacji(o), i, o) for i, o in enumerate((dane or {}).get("konkurencja") or [])
           if isinstance(o, dict) and o.get("ceny")]
    for _, _, o in sorted(obs, key=lambda x: x[:2]):              # najnowsza cena firmy nadpisuje starsze
        for c in o["ceny"]:
            if not isinstance(c, dict) or W.liczba(c.get("cena_od")) is None:
                continue
            i = _dopasuj_usluge(c.get("usluga"), nasze)
            if i is None:
                kl = _slowa_uslugi(c.get("usluga"))
                if not kl:
                    continue
                obce.setdefault(kl, c.get("usluga"))
                wiersz = ("obca", kl)
            else:
                wiersz = ("nasza", i)
            ostatnie[(wiersz, o.get("firma"))] = {"firma": o.get("firma"), "cena_od": W.liczba(c["cena_od"]),
                                                  "kiedy": o.get("kiedy"), "usluga_konkurenta": c.get("usluga"),
                                                  "link": o.get("link")}
    out = []
    for i, (nazwa, _) in enumerate(nasze):
        konk = sorted([v for (w, _), v in ostatnie.items() if w == ("nasza", i)], key=lambda v: v["cena_od"])
        out.append({"usluga": nazwa, "nasza_cena": ceny_nasze[i], "konkurenci": konk})
    for kl, nazwa in obce.items():
        konk = sorted([v for (w, _), v in ostatnie.items() if w == ("obca", kl)], key=lambda v: v["cena_od"])
        out.append({"usluga": nazwa, "nasza_cena": None, "konkurenci": konk})
    return out


# ---------- propozycje z rynku ----------

MAX_PROPOZYCJI = 2
PROG_TANSZY = 15                       # %: cena rywala o tyle niższa od naszej daje propozycję
ODSTEP_DNI = 30                        # przyjęta albo odrzucona propozycja o tym kluczu nie wraca przez 30 dni
_PROMO = re.compile(r"rabat|znizk|upust|gratis|darmow|za darmo|bezplatn|promocj|wyprzedaz|okazj|taniej"
                    r"|(?<![\w%])-\s?\d+(?:[.,]\d+)?\s?%")
TEORIA = {
    "promocja": ("wiedza/zasady-sprzedaz.md, sekcja 2.3 (równanie wartości, gwarancja zamiast obniżki); "
                 "wiedza/zasady-meta.md, sekcja 2.3 (przy marce premium widełki, nie promocja); zasady właściciela."),
    "cena": ("wiedza/zasady-sprzedaz.md, reguła 10 i sekcja 2.3 (3 pakiety, wartość zamiast ceny); "
             "wiedza/zasady-rynku.md, zasada 12 (cena „od” filtruje)."),
    "usluga": ("wiedza/zasady-rynku.md, Jak mniejszy budżet wygrywa, pkt 1 i 3 (nisza, dowód w kreacji); "
               "wiedza/zasady-meta.md, reguła 20 (nisza i szybkość, nie aukcja)."),
    "reklama": ("wiedza/zasady-meta.md, reguły 4 i 9 (kreacja jest targetowaniem, różne koncepty); "
                "wiedza/zasady-rynku.md, Jak mniejszy budżet wygrywa, pkt 3 (pokaż to, czego nikt nie pokazuje)."),
}
EFEKT = {
    "promocja": "Liczba rozmów w tygodniu po starcie oferty rywala bez spadku i bez obniżki naszych cen.",
    "cena": "Mniej rozmów kończonych na samej cenie; więcej oględzin z tych samych zapytań.",
    "usluga": "Wyróżnik studia widoczny w reklamach mimo nowej usługi rywala.",
    "reklama": "Nasza kreacja odróżniona od rywala; koszt rozmowy bez wzrostu.",
}
MIERNIK = {"promocja": "kontakty", "cena": "ogledziny", "usluga": "kontakty", "reklama": "koszt_kontaktu"}
_KOLEJNOSC = {"promocja": 0, "cena": 1, "usluga": 2, "reklama": 3}


def _rodzaj(o):
    tekst = W.norm("%s %s" % (o.get("opis") or "", o.get("surowe") or ""))
    if o.get("co") == "promocja" or (o.get("co") in ("reklama", "oferta", "post", "film") and _PROMO.search(tekst)):
        return "promocja"
    if o.get("co") == "cena" or o.get("ceny"):
        return "cena"
    if o.get("co") in ("usluga", "oferta"):
        return "usluga"
    if o.get("co") == "reklama":
        return "reklama"
    return None


def _w_okresie(o, granica):
    if granica is None:
        return True
    if o.get("zbieranie"):
        t = W.parse_kiedy(o["zbieranie"])
        return t is not None and t.date() >= granica.date()
    t = W.parse_kiedy(o.get("kiedy"))
    return t is not None and t >= granica


def _liczby_tekst(liczby):
    if not isinstance(liczby, dict):
        return ""
    nazwy = (("wyswietlenia", "wyświetleń"), ("reakcje", "reakcji"), ("komentarze", "komentarzy"),
             ("udostepnienia", "udostępnień"))
    czesci = ["%s %s" % (W._num_pl(liczby[k], 0), n) for k, n in nazwy if isinstance(liczby.get(k), (int, float))]
    return ", ".join(czesci)


def _zablokowany(dane, klucz, teraz):
    for p in (dane or {}).get("propozycje") or []:
        if not isinstance(p, dict) or (p.get("klucz") or "").lower() != klucz:
            continue
        if p.get("stan") in ("czeka", "kolejka"):
            return True
        t = W.parse_kiedy(p.get("odpowiedz_kiedy") or p.get("kiedy"))
        if p.get("stan") in ("przyjeta", "odrzucona") and t is not None and teraz - t < datetime.timedelta(
                days=ODSTEP_DNI):
            return True
    return False


def _bez_promocji(tekst):
    """Treść propozycji bez słów rabatu i promocji (zasada właściciela: propozycja nie może wyglądać na obniżkę)."""
    return not _PROMO.search(W.norm(tekst))


def _klucz_propozycji(regula, obiekt):
    return ("%s|%s" % (W.norm(regula or ""), W.klucz_nazwy(obiekt) if obiekt else "")).lower()[:LIMIT_TEKSTU]


def propozycje_z_rynku(dane, profil, kurs, teraz, od):
    """Najwyżej 2 propozycje (bez id, kształt jak propozycje kontroli, `zrodlo_prop` „konkurencja”) z obserwacji
    od chwili `od` (jak `zmiany`): promocja rywala (odpowiedź dowodem i gwarancją, nigdy obniżką), cena rywala niższa
    o co najmniej 15% od naszej (pokaż zakres i pakiety), nowa usługa, nowa reklama (tylko firmy o priorytecie
    wysokim). Kolejność: priorytet firmy, rodzaj (promocja, cena, usługa, reklama), najnowsze. Pomija klucze, które
    czekają albo dostały odpowiedź w ostatnich 30 dniach. `kurs` zarezerwowany (martwe okresy w harmonogramie)."""
    granica = W.parse_kiedy(od) if od is not None else None
    konkurenci = {_klucz_firmy(k["nazwa"]): k for k in lista_konkurentow(profil)}
    porownanie = {r["usluga"]: r for r in porownanie_cen(dane, profil) if r["nasza_cena"] is not None}
    kandydaci = []
    for o in (dane or {}).get("konkurencja") or []:
        if not isinstance(o, dict) or not o.get("firma") or not _w_okresie(o, granica):
            continue
        rodzaj = _rodzaj(o)
        k = konkurenci.get(_klucz_firmy(o["firma"])) or {}
        wysoki = priorytet(k) == "wysoki"
        if rodzaj is None or (rodzaj == "reklama" and not wysoki):
            continue
        kandydaci.append((not wysoki, _KOLEJNOSC[rodzaj], str(o.get("kiedy") or ""), rodzaj, o, k))
    kandydaci.sort(key=lambda x: x[2], reverse=True)                  # najnowsze najpierw…
    kandydaci.sort(key=lambda x: (x[0], x[1]))                        # …w ramach priorytetu i rodzaju (sort stabilny)
    out, klucze_out = [], set()
    for _, _, _, rodzaj, o, k in kandydaci:
        p = _propozycja_rynku(rodzaj, o, k, porownanie, teraz)
        if p is None or p["klucz"] in klucze_out or _zablokowany(dane, p["klucz"], teraz):
            continue
        klucze_out.add(p["klucz"])
        out.append(p)
        if len(out) >= MAX_PROPOZYCJI:
            break
    return out


def _propozycja_rynku(rodzaj, o, k, porownanie, teraz):
    firma = o["firma"]
    kanal = _NAZWY_KANALOW.get(o.get("kanal"), o.get("kanal") or "inne")
    opis = _krotko(o.get("opis") or "", 160)
    dzien = W.dzien_pl(o.get("aktywna_od") or o.get("kiedy")) or "brak daty"
    liczby = _liczby_tekst(o.get("liczby"))
    wyroznik = " (%s)" % ("wygłuszanie, priorytet wysoki" if priorytet(k) == "wysoki" else "priorytet zwykły")
    rynek = "%s%s, %s, %s %s: „%s”%s." % (firma, wyroznik, kanal, "aktywna od" if o.get("aktywna_od") else "z dnia",
                                         dzien, opis, ("; " + liczby) if liczby else "")
    if rodzaj == "promocja":
        co = ("Odpowiedz na ruch %s dowodem, nie ceną: w najbliższej rolce albo reklamie pokaż pomiar dB albo "
              "nagranie przed i po oraz gwarancję na piśmie; ceny i pakiety bez zmian." % firma)
    elif rodzaj == "cena":
        roznice = []
        for c in o.get("ceny") or []:
            for r in porownanie.values():
                for x in r["konkurenci"]:
                    if x["firma"] == firma and x["usluga_konkurenta"] == c.get("usluga") and r["nasza_cena"] and \
                            x["cena_od"] <= r["nasza_cena"] * (1 - PROG_TANSZY / 100.0):
                        roznice.append((r, x))
        if not roznice:
            return None
        r, x = max(roznice, key=lambda rx: 1 - rx[1]["cena_od"] / rx[0]["nasza_cena"])
        proc = round(100 * (1 - x["cena_od"] / r["nasza_cena"]))
        co = ("Przy usłudze „%s” pokaż w odpowiedziach i na stronie, co jest w cenie (zakres, materiał, gwarancja, "
              "pomiar) i trzy pakiety od najwyższego; bez obniżki." % r["usluga"])
        rynek = "%s%s: „%s” od %s (%s), nasza cena od %s, rywal niżej o %d%%." % (
            firma, wyroznik, x["usluga_konkurenta"], W.zl(x["cena_od"]), W.dzien_pl(x["kiedy"]) or "brak daty",
            W.zl(r["nasza_cena"]), proc)
    elif rodzaj == "usluga":
        co = ("Sprawdź nową usługę %s i w kolejnym koncepcie reklamy pokaż nasz wyróżnik, którego rywal nie pokazuje "
              "(pomiar dB, dźwięk przed i po, odbiór auta)." % firma)
    else:
        co = ("Porównaj nową reklamę %s z naszymi: przy tym samym kącie przygotuj inny koncept (inny format, osoba "
              "albo dowód), bez zmian w budżecie." % firma)
    if not _bez_promocji(co):
        return None
    p = {"kiedy": W.kiedy_tekst(teraz), "zrodlo_prop": "konkurencja", "regula": "rynek_%s" % rodzaj, "obiekt": firma,
         "klucz": _klucz_propozycji("rynek_%s" % rodzaj, firma), "co": W.bez_myslnikow(co, " - "),
         "dlaczego_teoria": TEORIA[rodzaj], "dlaczego_rynek": W.bez_myslnikow(_krotko(rynek, 480), " - "),
         "oczekiwany_efekt": EFEKT[rodzaj], "miernik": MIERNIK[rodzaj], "stan": "czeka", "odpowiedz_kiedy": None,
         "decyzja": None, "powod_odrzucenia": None,
         "zrodlo": "konkurencja %s, obserwacja %s" % (W.dzien_pl(teraz), o.get("id") or ""), "uwagi": None}
    try:
        import importlib
        rej = importlib.import_module("%s.rejestr" % (__package__ or "marketing"))
        w, blad = rej.waliduj("propozycje", p)
        return w if not blad else None
    except ImportError:
        return p


# ---------- ceny rynku z raportu i ranking (runda 6 D) ----------

PLIK_CEN_WZOR = re.compile(r"^ceny-rynku-(\d{4}-\d{2}-\d{2})\.json$")
PLIK_FIRM = os.path.join("marketing", "dokumenty", "rynek", "firmy.csv")
WERDYKTY = {"za_tanio": "za tanio", "ponizej": "poniżej mediany", "w_medianie": "w medianie",
            "powyzej": "powyżej mediany", "brak_ceny": "niewidoczni (brak ceny)"}
LIMIT_PLIKU_CEN = 512 * 1024


def ceny_rynku(folder):
    """Najnowszy plik marketing/ceny-rynku-RRRR-MM-DD.json projektu (słownik z polami stan, zrodlo, uslugi, slabe)
    albo None (brak pliku, zły JSON, zły układ)."""
    kat = os.path.join(folder or "", "marketing")
    try:
        pliki = sorted(n for n in os.listdir(kat) if PLIK_CEN_WZOR.match(n))
    except OSError:
        return None
    for nazwa in reversed(pliki):
        sciezka = os.path.join(kat, nazwa)
        try:
            if os.path.getsize(sciezka) > LIMIT_PLIKU_CEN:
                continue
            with open(sciezka, encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and isinstance(d.get("uslugi"), list):
            d.setdefault("stan", PLIK_CEN_WZOR.match(nazwa).group(1))
            d["plik"] = "marketing/" + nazwa
            return d
    return None


def zrodlo_raportu(ceny):
    """„raport rynku 15.12.2026” z pola stan pliku cen."""
    dt = W.parse_kiedy((ceny or {}).get("stan"))
    return "raport rynku %d.%02d.%d" % (dt.day, dt.month, dt.year) if dt else "raport rynku"


def _zl(x):
    x = round(float(x))
    return "{:,}".format(int(x)).replace(",", " ") + " zł"


def _ceny_uslugi(u):
    """{firma: cena brutto} z listy cen usługi w pliku (pozycje bez liczby pominięte)."""
    out = {}
    for c in u.get("ceny") or []:
        if not isinstance(c, dict) or not isinstance(c.get("firma"), str):
            continue
        cena = W.liczba(c.get("cena_od"))
        if cena is not None and cena > 0:
            out.setdefault(c["firma"].strip(), cena)
    return out


def _nowsze_ceny(dane, uslugi, od):
    """Ceny z obserwacji późniejszych niż raport: {indeks usługi: {firma: cena}} (najnowsza cena firmy)."""
    nazwy = [(u.get("usluga"), _slowa_uslugi(u.get("usluga"))) for u in uslugi]
    out = {}
    obs = [(chwila_obserwacji(o), i, o) for i, o in enumerate((dane or {}).get("konkurencja") or [])
           if isinstance(o, dict) and o.get("ceny") and isinstance(o.get("firma"), str)]
    for t, _, o in sorted(obs, key=lambda x: x[:2]):
        if od is not None and t <= od:
            continue
        for c in o["ceny"]:
            cena = W.liczba(c.get("cena_od")) if isinstance(c, dict) else None
            i = _dopasuj_usluge(c.get("usluga"), nazwy) if cena else None
            if i is not None:
                out.setdefault(i, {})[o["firma"].strip()] = cena
    return out


def _mediana(lista):
    s = sorted(lista)
    n = len(s)
    return None if not n else s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2.0


def werdykt(nasza, mediana):
    """za_tanio (< 0,8 mediany), ponizej, w_medianie (±10%), powyzej, brak_ceny (nasza cena nieznana)."""
    if nasza is None:
        return "brak_ceny"
    if not mediana:
        return "w_medianie"
    r = nasza / mediana
    return "za_tanio" if r < 0.8 else "ponizej" if r < 0.9 else "w_medianie" if r <= 1.1 else "powyzej"


def ranking(dane, profil, ceny=None):
    """Ranking cen per usługa z pliku cen rynku (i nowszych obserwacji z cenami):
    [{"usluga","nasza_cena","nasza_uwaga","mediana","min","max","n","miejsce","z","werdykt","zdanie","ceny":[{"firma","cena"}]}].
    Mediana, min i max z raportu (pole rynek), inaczej z listy cen. Miejsce: pozycja naszej ceny od najtańszej
    wśród cen podanych wprost („3. najtańszy z 4”). Bez pliku cen: []."""
    if not isinstance(ceny, dict):
        return []
    uslugi = [u for u in ceny.get("uslugi") or [] if isinstance(u, dict) and u.get("usluga")]
    nowsze = _nowsze_ceny(dane, uslugi, W.parse_kiedy(ceny.get("stan")))
    cennik = [(c.get("usluga"), _slowa_uslugi(c.get("usluga")), W.liczba(c.get("cena_od")))
              for c in (profil or {}).get("cennik") or [] if isinstance(c, dict) and c.get("usluga")]
    out = []
    for i, u in enumerate(uslugi):
        firmy = _ceny_uslugi(u)
        firmy.update(nowsze.get(i) or {})
        nasza = W.liczba(u.get("nasza_cena"))
        if nasza is None and "nasza_cena" not in u:
            j = _dopasuj_usluge(u["usluga"], [(n, s) for n, s, _ in cennik])
            nasza = cennik[j][2] if j is not None else None
        wartosci = sorted(firmy.values())
        rynek = u.get("rynek") if isinstance(u.get("rynek"), dict) else {}
        med = W.liczba(rynek.get("mediana")) or _mediana(wartosci)
        mn = W.liczba(rynek.get("min")) or (wartosci[0] if wartosci else None)
        mx = W.liczba(rynek.get("max")) or (wartosci[-1] if wartosci else None)
        n = int(W.liczba(rynek.get("n")) or len(wartosci))
        w = werdykt(nasza, med)
        miejsce = z = None
        if nasza is not None and wartosci:
            miejsce, z = sum(1 for x in wartosci if x < nasza) + 1, len(wartosci) + 1
        if nasza is None:
            zdanie = "%s: brak naszej ceny, klient jej nie widzi" % u["usluga"]
            if med:
                zdanie += "; rynek od %s, mediana %s" % (_zl(mn), _zl(med))
        else:
            zdanie = "%s: %s" % (u["usluga"], _zl(nasza))
            if med:
                roz = (nasza / med - 1) * 100
                zdanie += ", mediana %s (%d %s): %s, %s" % (
                    _zl(med), n, "firma" if n == 1 else "firmy" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14)
                    else "firm", "%d%% %s" % (abs(round(roz)), "poniżej" if roz < 0 else "powyżej") if round(roz) else
                    "tyle samo", WERDYKTY[w])
            if miejsce:
                zdanie += "; %d. najtańszy z %d" % (miejsce, z)
        out.append({"usluga": u["usluga"], "nasza_cena": nasza, "nasza_uwaga": u.get("nasza_uwaga") or None,
                    "mediana": med, "min": mn, "max": mx, "n": n, "miejsce": miejsce, "z": z, "werdykt": w,
                    "zdanie": zdanie + ".",
                    "ceny": [{"firma": f, "cena": c} for f, c in sorted(firmy.items(), key=lambda x: x[1])]})
    return out


def slabe(ceny):
    """„Co u nas słabe” z pliku cen: [{"obszar","my","rynek","zrodlo"}]."""
    out = []
    for s in (ceny or {}).get("slabe") or []:
        if isinstance(s, dict) and s.get("obszar"):
            out.append({k: str(s.get(k) or "") for k in ("obszar", "my", "rynek", "zrodlo")})
    return out


def obserwacje_z_raportu(ceny):
    """Obserwacje `konkurencja` z pliku cen: jedna na firmę (co: cena, zbieranie: null, ceny brutto z raportu)."""
    zr = zrodlo_raportu(ceny)
    stan = W.parse_kiedy((ceny or {}).get("stan"))
    kiedy = stan.strftime("%Y-%m-%d") if stan else None
    po_firmie = {}
    for u in (ceny or {}).get("uslugi") or []:
        if not isinstance(u, dict) or not u.get("usluga"):
            continue
        for firma, cena in _ceny_uslugi(u).items():
            po_firmie.setdefault(firma, []).append({"usluga": u["usluga"][:LIMIT_USLUGI],
                                                    "cena_od": int(cena) if cena == int(cena) else cena})
    out = []
    for firma, lista in po_firmie.items():
        opis = "Ceny z raportu rynku: " + "; ".join("%s od %s" % (c["usluga"], _zl(c["cena_od"])) for c in lista)
        out.append({"kiedy": kiedy, "firma": firma[:LIMIT_FIRMA], "kanal": "inne", "co": "cena",
                    "opis": opis[:LIMIT_OPIS - 1] + "…" if len(opis) > LIMIT_OPIS else opis,
                    "ceny": lista[:MAX_CEN], "zbieranie": None, "zrodlo": zr, "uwagi": None})
    return out


def firmy_z_csv(folder):
    """[{"nazwa","strona","uwagi"}] z marketing/dokumenty/rynek/firmy.csv (średnik, nagłówek); brak pliku: []."""
    import csv
    try:
        with open(os.path.join(folder or "", PLIK_FIRM), encoding="utf-8", newline="") as f:
            wiersze = list(csv.DictReader(f, delimiter=";"))
    except (OSError, ValueError, csv.Error):
        return []
    out = []
    for w in wiersze:
        nazwa = (w.get("nazwa") or "").strip()
        if not nazwa or TELEFON_ZNAK in nazwa:
            continue
        strona = (w.get("strona") or "").strip().split(" ")[0]
        out.append({"nazwa": nazwa[:LIMIT_FIRMA],
                    "strona": ("https://" + strona) if re.match(r"^[a-z0-9.-]+\.[a-z]{2,}(/\S*)?$", strona) else None,
                    "uwagi": ("%s; %s" % ((w.get("lokalizacja") or "").strip(), (w.get("uslugi") or "").strip())).strip("; ")[:200]
                    or None})
    return out


def import_raportu(dane, profil, ceny, firmy=None):
    """(obserwacje do dopisania, konkurenci do dopisania w profilu). Jednorazowo: gdy w rejestrze jest już
    obserwacja ze źródłem tego raportu, obserwacji nie ma. Konkurenci: firmy z firmy.csv i z cen raportu, których
    nie ma w profil.konkurenci (priorytet zwykly)."""
    if not isinstance(ceny, dict):
        return [], []
    zr = zrodlo_raportu(ceny)
    juz = any(isinstance(o, dict) and o.get("zrodlo") == zr for o in (dane or {}).get("konkurencja") or [])
    obs = [] if juz else obserwacje_z_raportu(ceny)
    lista = list(lista_konkurentow(profil))
    nowi = []
    kandydaci = list(firmy or []) + [{"nazwa": o["firma"]} for o in obserwacje_z_raportu(ceny)]
    for f in kandydaci:
        if dopasuj_firme(f["nazwa"], lista + nowi) is not None:
            continue
        nowi.append({"nazwa": f["nazwa"], "strona": f.get("strona"), "facebook": None, "instagram": None,
                     "tiktok": None, "youtube": None, "google": None, "uslugi": None, "uwagi": f.get("uwagi"),
                     "priorytet": "zwykly"})
    return obs, nowi
