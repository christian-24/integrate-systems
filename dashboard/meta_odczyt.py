"""Analiza Meta na serwerze (wariant B): liczby z Graph API tylko do odczytu, wiersze wskazniki.csv, plik wejściowy
dla agenta i harmonogram 8:00, 14:00, 20:00 (Europe/Warsaw). Kontrakt magazynu: meta_analiza.py (wariant A).

Zasady:
- Klient HTTP `pobierz` przyjmuje wyłącznie metodę GET, bez treści żądania, tylko adresy Graph API (FB) i tylko
  krawędzie z KRAWEDZIE. Przekierowania są odrzucane. Moduł niczego w Meta nie zmienia i niczego nie wysyła.
- Token: ten sam co etap 3 wyników (Marketing → Kanały publikacji → Konto reklamowe Meta, wyniki.connect_meta):
  <PANEL_PUBLIKACJA_DIR>/meta-reklamy.json, pole „token”. Plik musi być zwykłym plikiem użytkownika panelu
  z prawami 0600; inaczej odmowa. Konto reklamowe projektu: polaczenia.json (metaAct), strona: facebook.json.
- Token nie trafia do plików, komunikatów błędów ani do agenta. Agent dostaje wejscie.json z gotowymi liczbami.
- Leady z formularzy: tylko imię i auto. Rozmowy: liczba, czas i strona ostatniej wiadomości, imię; tekst tylko
  ostatniej wiadomości klienta (najwyżej 300 znaków, telefony i e-maile zamaskowane).
- Bez tokenu `cykl` nic nie robi i niczego nie zapisuje.
"""
import datetime
import grp
import hashlib
import json
import os
import pwd
import re
import shutil
import stat
import subprocess
import tempfile
import threading
import urllib.error
import urllib.parse
import urllib.request

try:
    from zoneinfo import ZoneInfo
    STREFA = ZoneInfo("Europe/Warsaw")
except Exception:  # noqa: BLE001  (brak bazy stref: czas lokalny serwera)
    STREFA = None

FB = "https://graph.facebook.com/v26.0"        # jak publikacja.FB (bez importu klienta publikacji)
PROJEKTY = ("shield-silent",)
PORY = (("rano", 8), ("poludnie", 14), ("wieczor", 20))
NAGLOWEK = ("data;pora;kanal;nazwa;wydane_zl;wyswietlenia;zasieg;klikniecia;rozmowy;zgloszenia_formularz;"
            "koszt_kontaktu_zl;uwagi")
STALE = ("NAJNOWSZY.md", "leady.md", "wskazniki.csv")
KRAWEDZIE = frozenset(("", "insights", "campaigns", "adsets", "activities", "accounts", "published_posts", "media",
                       "conversations", "leadgen_forms", "leads"))
OBIEKT_RE = re.compile(r"^(me|act_\d{3,25}|\d{1,40}(?:_\d{1,40})?)$")
PID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
ROZMOWA = "onsite_conversion.messaging_conversation_started_7d"
LEADY_AKCJE = ("lead", "onsite_conversion.lead_grouped", "leadgen_grouped", "onsite_conversion.lead")
FB_METRYKI = ("post_media_view", "post_impressions", "post_total_media_view_unique", "post_impressions_unique",
              "post_clicks")
IG_METRYKI = ("reach", "views", "likes", "comments", "shares", "saved", "total_interactions")
KOD_RE = re.compile(r"^\s*([A-Za-z]{1,3}\d{1,3})(?=\s|·|-|–|:|\||$)")
STUDIO_TEL = {"793189230"}
TEL_RE = re.compile(r"(?<![\d.,])(?:\+?48[ -]?)?(\d{3})[ -]?(\d{3})[ -]?(\d{3})(?![\d])")
MAIL_RE = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")
MAIL_OK = ("shieldnsilent.pl",)
AUTO_RE = re.compile(r"auto|samoch|marka|model|pojazd|car|vehicle", re.I)
KONTAKT_RE = re.compile(r"phone|telefon|tel\b|numer|mail|nazwisk|last_name|surname|adres|address|city|miasto|zip|"
                        r"kod_poczt|post_code|nip|pesel", re.I)
MAX_ODP = 5_000_000
MAX_TEKST = 300
MAX_PLIK = 300_000
DNI_WPISOW, DNI_LEADOW, DNI_ROZMOW = 14, 30, 3
LIMIT_AGENTA = 30 * 60
MAX_CZEKANIA = 3 * 3600         # uruchomienie „w kolejce” dłużej niż tyle: raport z tego, co jest
OGON_CSV = 200
NARZEDZIA_AGENTA = "Read,Write,Edit"
ZAKAZ_AGENTA = ("Agent,Task,Workflow,SendMessage,TaskStop,Monitor,CronCreate,CronDelete,ScheduleWakeup,RemoteTrigger,"
                "PushNotification,Bash,WebFetch,WebSearch,NotebookEdit")
POLECENIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "meta_analiza_agent.md")
NA_ZYWO = ("queued", "running")


class BladMeta(Exception):
    """Błąd odczytu z Meta; komunikat po polsku, bez tokenu."""


class BladTokenu(BladMeta):
    """Token wygasł, unieważniony albo bez uprawnień do konta."""


class BladUprawnien(BladMeta):
    pass


class TylkoOdczyt(BladMeta):
    """Próba wywołania innego niż odczyt (inna metoda, treść żądania, adres spoza Graph API)."""


class ZlyPlikTokenu(BladMeta):
    """Plik tokenu czytelny dla grupy albo innych, cudzy albo nie zwykły plik."""


# ---------------------------------------------------------------- maskowanie
def maskuj(text, token=None):
    """Tekst bez tokenu: access_token=… oraz sam token (gdy podany) zastąpione gwiazdkami."""
    s = str(text if text is not None else "")
    s = re.sub(r"(access_token=)[^&\s\"'<>]+", r"\1***", s)
    if token:
        s = s.replace(token, "***")
    return s


def bez_kontaktow(text):
    """Telefony (poza numerem studia) -> [tel], e-maile (poza domeną studia) -> [mail]."""
    def tel(m):
        return m.group(0) if "".join(m.groups()) in STUDIO_TEL else "[tel]"

    def mail(m):
        return m.group(0) if m.group(1).lower() in MAIL_OK else "[mail]"

    return MAIL_RE.sub(mail, TEL_RE.sub(tel, str(text or "")))


# ---------------------------------------------------------------- klient: tylko odczyt
class _BezPrzekierowan(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None                         # 3xx kończy się błędem, adres docelowy nie jest odwiedzany


_OTWIERACZ = urllib.request.build_opener(_BezPrzekierowan)


def sprawdz_adres(url):
    """Adres Graph API z obiektem (me, act_…, id) i krawędzią z KRAWEDZIE; inaczej TylkoOdczyt."""
    u = urllib.parse.urlsplit(str(url))
    base = urllib.parse.urlsplit(FB)
    if u.scheme != "https" or u.netloc != base.netloc or not u.path.startswith(base.path + "/") or u.fragment:
        raise TylkoOdczyt("adres spoza Graph API")
    parts = u.path[len(base.path) + 1:].split("/")
    if not (1 <= len(parts) <= 2) or not OBIEKT_RE.match(parts[0]) or (parts[1] if len(parts) > 1 else "") not in KRAWEDZIE:
        raise TylkoOdczyt("krawędź Graph API spoza listy odczytu")
    return True


def pobierz(metoda, url, headers=None, body=None, timeout=60):
    """Jedyny klient sieci modułu: GET na sztywno. (status, nagłówki, treść). Inna metoda albo treść: TylkoOdczyt."""
    if metoda != "GET" or body is not None:
        raise TylkoOdczyt("odczyt Meta przyjmuje tylko GET")
    sprawdz_adres(url)
    req = urllib.request.Request(url, headers=dict(headers or {}), method="GET")
    if req.get_method() != "GET" or req.data is not None:
        raise TylkoOdczyt("odczyt Meta przyjmuje tylko GET")
    try:
        with _OTWIERACZ.open(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read(MAX_ODP)
    except urllib.error.HTTPError as e:
        try:
            raw = e.read(MAX_ODP)
        except OSError:
            raw = b""
        return e.code, {}, raw
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise BladMeta("brak połączenia z Meta (%s)" % maskuj(getattr(e, "reason", "") or type(e).__name__)) from None


def graph(path, params, token, http=None):
    """GET {FB}/{path}?params&access_token -> dict. path może być pełnym adresem następnej strony (paging.next)."""
    if str(path).startswith("https://"):
        url = str(path)
    else:
        q = dict(params or {})
        q["access_token"] = token
        url = "%s/%s?%s" % (FB, str(path).strip("/"), urllib.parse.urlencode(q))
    try:
        status, _, raw = (http or pobierz)("GET", url)
    except TylkoOdczyt:
        raise
    except BladMeta as e:
        raise BladMeta(maskuj(e, token)) from None
    try:
        data = json.loads((raw or b"{}").decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        data = {}
    if status < 400 and isinstance(data, dict) and not data.get("error"):
        return data
    err = (data.get("error") if isinstance(data, dict) else None) or {}
    code, msg = err.get("code"), maskuj(str(err.get("message") or "")[:200], token)
    if code == 190 or status == 401:
        raise BladTokenu("token wygasł albo został unieważniony")
    if code in (10, 200, 3) or (isinstance(code, int) and 200 <= code < 300) or "permission" in msg.lower():
        raise BladUprawnien("brak uprawnienia%s" % (": " + msg if msg else ""))
    raise BladMeta("błąd %s%s" % (code or status, ": " + msg if msg else ""))


def strony(path, params, token, http=None, limit_stron=10):
    """Wszystkie wiersze data z kolejnych stron (najwyżej limit_stron)."""
    d = graph(path, params, token, http)
    rows = list(d.get("data") or [])
    for _ in range(limit_stron - 1):
        nxt = (d.get("paging") or {}).get("next")
        if not nxt or not str(nxt).startswith(FB + "/"):
            break
        d = graph(nxt, {}, token, http)
        rows += d.get("data") or []
    return rows


# ---------------------------------------------------------------- konfiguracja i token
def katalog_publikacji(pub_dir=None):
    return os.path.expanduser(pub_dir or os.environ.get("PANEL_PUBLIKACJA_DIR", "").strip() or "~/dane/publikacja")


def katalog_meta(meta_dir=None):
    return os.path.expanduser(meta_dir or os.environ.get("PANEL_META_ANALIZA_DIR", "").strip() or "~/dane/meta-analiza")


def _json_pliku(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def czytaj_token(pub_dir=None):
    """Token z meta-reklamy.json albo None (brak pliku albo pola). ZlyPlikTokenu: prawa inne niż 0600, cudzy plik,
    dowiązanie albo nie zwykły plik."""
    path = os.path.join(katalog_publikacji(pub_dir), "meta-reklamy.json")
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        return None
    except OSError:
        raise ZlyPlikTokenu("nie można bezpiecznie otworzyć pliku tokenu (dowiązanie albo brak dostępu)") from None
    with os.fdopen(fd, "rb") as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode):
            raise ZlyPlikTokenu("plik tokenu nie jest zwykłym plikiem")
        if st.st_uid != os.getuid():
            raise ZlyPlikTokenu("plik tokenu należy do innego użytkownika")
        if st.st_mode & 0o077:
            raise ZlyPlikTokenu("plik tokenu ma prawa %s, wymagane 0600" % oct(st.st_mode & 0o777)[2:])
        raw = f.read(100_000)
    try:
        d = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    tok = str((d or {}).get("token") or "").strip() if isinstance(d, dict) else ""
    return tok if len(tok) >= 30 and not re.search(r"\s", tok) else None


def konfiguracja(pid, pub_dir=None):
    """{"konto": act_… projektu albo "", "strona": id strony Facebook projektu albo ""} (bez tokenów)."""
    base = katalog_publikacji(pub_dir)
    conn = _json_pliku(os.path.join(base, "polaczenia.json")).get(pid) or {}
    pages = _json_pliku(os.path.join(base, "facebook.json")).get("pages") or []
    page = next((p for p in pages if isinstance(p, dict) and p.get("project") == pid), {})
    act = str(conn.get("metaAct") or "")
    return {"konto": act if re.fullmatch(r"act_\d{3,25}", act) else "", "strona": str(page.get("id") or "")}


# ---------------------------------------------------------------- pomocnicze
def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _akcja(actions, kind):
    return sum(_num(a.get("value")) for a in actions or [] if isinstance(a, dict) and a.get("action_type") == kind)


def kod(name):
    m = KOD_RE.match(str(name or ""))
    return m.group(1).upper() if m else ""


def _teraz(teraz=None):
    if teraz is None:
        return datetime.datetime.now(STREFA) if STREFA else datetime.datetime.now()
    if teraz.tzinfo is None and STREFA:
        return teraz.replace(tzinfo=STREFA)
    return teraz.astimezone(STREFA) if STREFA else teraz


def pora_dla(teraz):
    """(pora, początek pory) dla chwili teraz (Warszawa) albo (None, None) przed 8:00."""
    t = _teraz(teraz)
    out = (None, None)
    for name, hour in PORY:
        start = t.replace(hour=hour, minute=0, second=0, microsecond=0)
        if t >= start:
            out = (name, start)
    return out


def _unix(t):
    return int(t.timestamp())


def _krotko(text, n=60):
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def _imie(name):
    s = re.sub(r"[^\w\s'-]", " ", str(name or ""), flags=re.UNICODE).split()
    return s[0][:30] if s else ""


def _range(since, until):
    return json.dumps({"since": since, "until": until})


# ---------------------------------------------------------------- odczyt
def _reklama(r):
    acts = r.get("actions")
    zgl = next((v for v in (_akcja(acts, k) for k in LEADY_AKCJE) if v), 0)
    link = int(_num(r.get("inline_link_clicks")) or _akcja(acts, "link_click"))
    imp = int(_num(r.get("impressions")))
    return {"id": str(r.get("ad_id") or ""), "nazwa": _krotko(r.get("ad_name"), 120), "kod": kod(r.get("ad_name")),
            "kampania": _krotko(r.get("campaign_name"), 120), "kampania_id": str(r.get("campaign_id") or ""),
            "zestaw": _krotko(r.get("adset_name"), 120), "wydane": round(_num(r.get("spend")), 2),
            "wyswietlenia": imp, "zasieg": int(_num(r.get("reach"))),
            "czestotliwosc": round(_num(r.get("frequency")), 2), "klikniecia_linku": link,
            "ctr_linku": round(100.0 * link / imp, 2) if imp else 0.0,
            "wyswietlenia_strony": int(_akcja(acts, "landing_page_view")),
            "rozmowy": int(_akcja(acts, ROZMOWA)), "zgloszenia": int(zgl)}


AD_FIELDS = ("ad_id,ad_name,adset_name,campaign_id,campaign_name,spend,impressions,reach,frequency,clicks,"
             "inline_link_clicks,actions")
CAMPAIGN_FIELDS = "campaign_id,campaign_name,spend,impressions,reach,frequency,inline_link_clicks,actions"
STANY = {"ACTIVE": "włączona", "PAUSED": "wyłączona", "CAMPAIGN_PAUSED": "kampania wyłączona",
         "ADSET_PAUSED": "zestaw wyłączony", "ARCHIVED": "zarchiwizowana",
         "IN_PROCESS": "w weryfikacji", "PENDING_REVIEW": "w weryfikacji", "WITH_ISSUES": "z problemami",
         "DISAPPROVED": "odrzucona"}


def _reklamy(act, token, since, until, http):
    rows = strony("%s/insights" % act, {"level": "ad", "fields": AD_FIELDS, "time_range": _range(since, until),
                                         "limit": 200}, token, http)
    return [_reklama(r) for r in rows]


def _kampanie(act, token, dzis, http):
    camps = strony("%s/campaigns" % act, {"fields": "id,name,objective,effective_status,daily_budget,lifetime_budget,"
                                                    "start_time,stop_time", "limit": 100}, token, http)
    sets = strony("%s/adsets" % act, {"fields": "campaign_id,effective_status,daily_budget", "limit": 200}, token, http)
    ins = strony("%s/insights" % act, {"level": "campaign", "fields": CAMPAIGN_FIELDS,
                                        "time_range": _range(dzis, dzis), "limit": 100}, token, http)
    by_ins = {str(r.get("campaign_id")): r for r in ins}
    out = []
    for c in camps:
        cid = str(c.get("id") or "")
        budget = _num(c.get("daily_budget"))
        if not budget:
            budget = sum(_num(s.get("daily_budget")) for s in sets
                         if str(s.get("campaign_id")) == cid and s.get("effective_status") == "ACTIVE")
        r = _reklama(dict(by_ins.get(cid) or {}, ad_name=c.get("name")))
        st = str(c.get("effective_status") or "")
        out.append({"id": cid, "nazwa": _krotko(c.get("name"), 120), "cel": str(c.get("objective") or ""),
                    "stan": STANY.get(st, st.lower().replace("_", " ")), "wlaczona": st == "ACTIVE",
                    "budzet_dzienny_zl": round(budget / 100.0, 2), "koniec": str(c.get("stop_time") or "")[:16],
                    "wydane_dzis": r["wydane"], "wyswietlenia_dzis": r["wyswietlenia"], "zasieg_dzis": r["zasieg"],
                    "klikniecia_linku_dzis": r["klikniecia_linku"], "rozmowy_dzis": r["rozmowy"],
                    "zgloszenia_dzis": r["zgloszenia"]})
    return out


def _zmiany(act, token, od, http):
    rows = strony("%s/activities" % act, {"fields": "event_time,event_type,translated_event_type,object_name,"
                                                    "object_type,extra_data", "since": _unix(od), "limit": 100},
                  token, http, limit_stron=3)
    return [{"czas": str(r.get("event_time") or "")[:19], "co": _krotko(r.get("translated_event_type") or
                                                                      r.get("event_type"), 80),
             "obiekt": _krotko(r.get("object_name"), 100), "rodzaj": str(r.get("object_type") or ""),
             "szczegoly": _krotko(bez_kontaktow(r.get("extra_data")), 300)} for r in rows]


def _strona(token, strona, http):
    """{"id", "nazwa", "token", "ig"} strony projektu z me/accounts (token strony tylko w pamięci) albo None."""
    pages = strony("me/accounts", {"fields": "id,name,access_token,instagram_business_account{id,username}",
                                   "limit": 50}, token, http, limit_stron=3)
    page = next((p for p in pages if str(p.get("id")) == strona), None) if strona else \
        (pages[0] if len(pages) == 1 else None)
    if not page or not page.get("access_token"):
        return None
    ig = page.get("instagram_business_account") or {}
    return {"id": str(page["id"]), "nazwa": str(page.get("name") or ""), "token": page["access_token"],
            "ig": str(ig.get("id") or "")}


def _metryki(obj, metrics, token, http, bad):
    """{metryka: liczba}; nieobsługiwane metryki (błąd #100) pomija i zapamiętuje w bad."""
    def ask(names):
        d = graph("%s/insights" % obj, {"metric": ",".join(names)}, token, http)
        out = {}
        for row in d.get("data") or []:
            vals = row.get("values") or []
            v = vals[-1].get("value") if vals else (row.get("total_value") or {}).get("value")
            if isinstance(v, dict):
                v = sum(x for x in v.values() if isinstance(x, (int, float)))
            if isinstance(v, (int, float)):
                out[row.get("name")] = v
        return out

    want = [m for m in metrics if m not in bad]
    if not want:
        return {}
    try:
        return ask(want)
    except (BladTokenu, TylkoOdczyt):
        raise
    except BladMeta:
        out = {}
        for m in want:
            try:
                out.update(ask([m]))
            except (BladTokenu, TylkoOdczyt):
                raise
            except BladMeta:
                bad.add(m)
        return out


def _pierwsza(d, names):
    return next((int(d[n]) for n in names if isinstance(d.get(n), (int, float))), None)


def _posty_fb(page, od, http, bad):
    rows = strony("%s/published_posts" % page["id"],
                  {"fields": "id,created_time,message,permalink_url,status_type,"
                             "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0),shares",
                   "since": _unix(od), "limit": 50}, page["token"], http, limit_stron=2)
    out = []
    for p in rows:
        m = _metryki(p["id"], FB_METRYKI, page["token"], http, bad) if p.get("id") else {}
        film = "video" in str(p.get("status_type") or "")
        out.append({"id": str(p.get("id") or ""), "data": str(p.get("created_time") or "")[:10],
                    "nazwa": _krotko(bez_kontaktow(p.get("message")), 60) or "(bez tekstu)", "film": film,
                    "link": str(p.get("permalink_url") or ""),
                    "wyswietlenia": _pierwsza(m, ("post_media_view", "post_impressions")),
                    "zasieg": _pierwsza(m, ("post_total_media_view_unique", "post_impressions_unique")),
                    "klikniecia": _pierwsza(m, ("post_clicks",)),
                    "reakcje": ((p.get("reactions") or {}).get("summary") or {}).get("total_count"),
                    "komentarze": ((p.get("comments") or {}).get("summary") or {}).get("total_count"),
                    "udostepnienia": (p.get("shares") or {}).get("count", 0)})
    return out


def _posty_ig(page, od, http, bad):
    rows = strony("%s/media" % page["ig"], {"fields": "id,caption,media_type,media_product_type,timestamp,permalink,"
                                                      "like_count,comments_count", "limit": 50},
                  page["token"], http, limit_stron=2)
    out = []
    for p in rows:
        ts = str(p.get("timestamp") or "")
        if ts[:10] < od.date().isoformat():
            continue
        m = _metryki(p["id"], IG_METRYKI, page["token"], http, bad) if p.get("id") else {}
        out.append({"id": str(p.get("id") or ""), "data": ts[:10], "nazwa": _krotko(bez_kontaktow(p.get("caption")), 60)
                    or "(bez tekstu)", "film": p.get("media_type") == "VIDEO" or p.get("media_product_type") == "REELS",
                    "link": str(p.get("permalink") or ""), "wyswietlenia": _pierwsza(m, ("views",)),
                    "zasieg": _pierwsza(m, ("reach",)), "reakcje": m.get("likes", p.get("like_count")),
                    "komentarze": m.get("comments", p.get("comments_count")), "udostepnienia": m.get("shares"),
                    "zapisy": m.get("saved"), "interakcje": m.get("total_interactions")})
    return out


def _obserwujacy(page, http):
    out = {}
    d = graph(page["id"], {"fields": "followers_count,fan_count"}, page["token"], http)
    out["fb"] = d.get("followers_count", d.get("fan_count"))
    if page.get("ig"):
        out["ig"] = graph(page["ig"], {"fields": "followers_count"}, page["token"], http).get("followers_count")
    return out


def _skrzynka(page, teraz, http, braki):
    """Liczby rozmów i krótki opis ostatnich (bez treści poza ostatnią wiadomością klienta)."""
    mine = {page["id"], page.get("ig") or "-"}
    rozmowy, liczby = [], {"rozmowy_dzis": 0, "rozmowy_3_dni": 0, "rozmowy_7_dni": 0, "czeka_na_studio": 0}
    dzis = teraz.date().isoformat()
    for platforma in ("messenger", "instagram"):
        try:
            rows = strony("%s/conversations" % page["id"],
                          {"platform": platforma, "fields": "id,updated_time,message_count,participants,"
                                                            "messages.limit(1){message,from,created_time}",
                           "limit": 50}, page["token"], http, limit_stron=2)
        except (BladTokenu, TylkoOdczyt):
            raise
        except BladMeta as e:
            braki.append("Skrzynka %s: %s" % ("Messenger" if platforma == "messenger" else "Instagram", e))
            continue
        for c in rows:
            upd = _czas(c.get("updated_time"))
            if not upd:
                continue
            wiek = (teraz - upd).total_seconds() / 86400.0
            if wiek > 7:
                continue
            last = ((c.get("messages") or {}).get("data") or [{}])[0]
            frm = last.get("from") or {}
            od_studia = str(frm.get("id") or "") in mine
            osoba = next((p for p in (c.get("participants") or {}).get("data") or []
                          if str(p.get("id") or "") not in mine), {})
            if platforma == "instagram":
                u = str(osoba.get("username") or frm.get("username") or "")
                imie = (u[:1].upper() + ".") if u else ""
            else:
                imie = _imie(osoba.get("name"))
            liczby["rozmowy_7_dni"] += 1
            if wiek <= DNI_ROZMOW:
                liczby["rozmowy_3_dni"] += 1
            if upd.date().isoformat() == dzis:
                liczby["rozmowy_dzis"] += 1
            if not od_studia:
                liczby["czeka_na_studio"] += 1
            if wiek <= DNI_ROZMOW or not od_studia:
                r = {"platforma": platforma, "imie": imie, "wiadomosci": c.get("message_count"),
                     "ostatnia_od": "studio" if od_studia else "klient",
                     "ostatnia_o": (_czas(last.get("created_time")) or upd).isoformat(timespec="minutes"),
                     "id": hashlib.sha256(str(c.get("id")).encode()).hexdigest()[:10]}
                if not od_studia:
                    r["tekst"] = _krotko(bez_kontaktow(last.get("message")), MAX_TEKST)
                rozmowy.append(r)
    rozmowy.sort(key=lambda r: r["ostatnia_o"], reverse=True)
    return dict(liczby, rozmowy=rozmowy[:40])


def _po(iso, start):
    """Czy czas iso (bez strefy: czas serwera) jest nie wcześniejszy niż start (ze strefą)."""
    try:
        w = datetime.datetime.fromisoformat(str(iso or ""))
    except ValueError:
        return False
    if w.tzinfo is None:
        w = w.astimezone()
    return w >= start


def _iso(s):
    """Czas ISO zapisany przez moduł (ze strefą) albo None."""
    try:
        w = datetime.datetime.fromisoformat(str(s or ""))
    except ValueError:
        return None
    return w if w.tzinfo else _teraz(w)


def _czas(s):
    s = str(s or "")
    try:
        t = datetime.datetime.strptime(s[:24].replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z")
    except ValueError:
        return None
    return t.astimezone(STREFA) if STREFA else t


def _leady(page, teraz, http, braki):
    od = _unix(teraz - datetime.timedelta(days=DNI_LEADOW))
    try:
        forms = strony("%s/leadgen_forms" % page["id"], {"fields": "id,name,status", "limit": 50}, page["token"], http,
                       limit_stron=2)
    except (BladTokenu, TylkoOdczyt):
        raise
    except BladMeta as e:
        braki.append("Formularze: %s" % e)
        return []
    out = []
    for f in forms:
        try:
            rows = strony("%s/leads" % f["id"], {"fields": "id,created_time,ad_name,campaign_name,field_data",
                                                 "filtering": json.dumps([{"field": "time_created",
                                                                           "operator": "GREATER_THAN", "value": od}]),
                                                 "limit": 100}, page["token"], http, limit_stron=3)
        except (BladTokenu, TylkoOdczyt):
            raise
        except BladMeta as e:
            braki.append("Leady formularza %s: %s" % (_krotko(f.get("name"), 40), e))
            continue
        for r in rows:
            out.append(dict(lead(r), formularz=_krotko(f.get("name"), 60)))
    out.sort(key=lambda x: x["data"], reverse=True)
    return out


def lead(r):
    """Lead z formularza bez danych kontaktowych: imię i auto (gdy formularz o nie pyta)."""
    imie, auto = "", ""
    for fd in r.get("field_data") or []:
        name = str(fd.get("name") or "")
        vals = [str(v) for v in fd.get("values") or [] if v is not None]
        val = vals[0] if vals else ""
        low = name.lower()
        if low in ("first_name", "imie", "imię"):
            imie = _imie(val)
        elif low in ("full_name", "imie_i_nazwisko", "imię_i_nazwisko") and not imie:
            imie = _imie(val)
        elif AUTO_RE.search(name) and not KONTAKT_RE.search(name) and not auto:
            auto = _krotko(bez_kontaktow(val), 80)
    return {"id": hashlib.sha256(str(r.get("id")).encode()).hexdigest()[:10],
            "data": str(r.get("created_time") or "")[:16], "kod": kod(r.get("ad_name")),
            "kampania": _krotko(r.get("campaign_name"), 80), "imie": imie, "auto": auto}


def zbierz(pid, teraz, http=None, token=None, pub_dir=None, od_zmian=None, pora=None):
    """Liczby z Meta dla projektu (bez tokenu w wyniku). None bez tokenu. BladTokenu, gdy Meta odrzuca token."""
    t = _teraz(teraz)
    if token is None:
        token = czytaj_token(pub_dir)
    if not token:
        return None
    cfg = konfiguracja(pid, pub_dir)
    dzis = t.date().isoformat()
    wczoraj = (t.date() - datetime.timedelta(days=1)).isoformat()
    tydz_od = (t.date() - datetime.timedelta(days=7)).isoformat()
    wcz_od = (t.date() - datetime.timedelta(days=14)).isoformat()
    wcz_do = (t.date() - datetime.timedelta(days=8)).isoformat()
    out = {"projekt": pid, "czas": t.isoformat(timespec="minutes"), "data": dzis, "pora": pora or pora_dla(t)[0] or "",
           "konto": cfg["konto"], "reklamy_dzis": [], "reklamy_wczoraj": [], "reklamy_7d": [],
           "reklamy_7d_wczesniej": [], "kampanie": [], "zmiany": [], "posty_fb": [], "posty_ig": [],
           "obserwujacy": {}, "skrzynka": None, "leady": [], "braki": []}
    braki = out["braki"]

    def czesc(nazwa, fn):
        try:
            return fn()
        except (BladTokenu, TylkoOdczyt):
            raise
        except BladMeta as e:
            braki.append("%s: %s" % (nazwa, maskuj(e, token)))
            return None

    if cfg["konto"]:
        act = cfg["konto"]
        out["reklamy_dzis"] = czesc("Reklamy dziś", lambda: _reklamy(act, token, dzis, dzis, http)) or []
        out["reklamy_wczoraj"] = czesc("Reklamy wczoraj", lambda: _reklamy(act, token, wczoraj, wczoraj, http)) or []
        out["reklamy_7d"] = czesc("Reklamy 7 dni", lambda: _reklamy(act, token, tydz_od, wczoraj, http)) or []
        out["reklamy_7d_wczesniej"] = czesc("Reklamy 7 dni wcześniej",
                                            lambda: _reklamy(act, token, wcz_od, wcz_do, http)) or []
        out["kampanie"] = czesc("Kampanie", lambda: _kampanie(act, token, dzis, http)) or []
        od = od_zmian or (t - datetime.timedelta(days=1))
        out["zmiany"] = czesc("Historia zmian", lambda: _zmiany(act, token, od, http)) or []
    else:
        braki.append("Projekt nie ma przypisanego konta reklamowego (Kanały publikacji → Konto reklamowe Meta)")
    page = czesc("Strona Facebook", lambda: _strona(token, cfg["strona"], http))
    if page:
        bad = set()
        od14 = t - datetime.timedelta(days=DNI_WPISOW)
        out["posty_fb"] = czesc("Posty Facebook", lambda: _posty_fb(page, od14, http, bad)) or []
        if page.get("ig"):
            out["posty_ig"] = czesc("Posty Instagram", lambda: _posty_ig(page, od14, http, bad)) or []
        else:
            braki.append("Strona nie ma połączonego konta Instagram")
        out["obserwujacy"] = czesc("Obserwujący", lambda: _obserwujacy(page, http)) or {}
        out["skrzynka"] = czesc("Skrzynka", lambda: _skrzynka(page, t, http, braki))
        out["leady"] = czesc("Leady", lambda: _leady(page, t, http, braki)) or []
    else:
        braki.append("Token nie widzi strony Facebook projektu (przypisz stronę użytkownikowi systemowemu)")
    return out


# ---------------------------------------------------------------- wiersze CSV
def _zl(v):
    return ("%.2f" % v).replace(".", ",") if isinstance(v, (int, float)) else ""


def _int(v):
    return str(int(v)) if isinstance(v, (int, float)) else ""


def _pole(s):
    s = re.sub(r"[;\r\n\t]+", " ", str(s or "")).strip()
    return s.lstrip("=+@") if s[:1] in "=+@" else s


def _koszt(wydane, kontakty):
    return _zl(wydane / kontakty) if kontakty and wydane else ""


def _wiersz(data, pora, kanal, nazwa, wydane=None, wysw=None, zasieg=None, klik=None, rozm=None, zgl=None, uwagi=""):
    kontakty = (rozm or 0) + (zgl or 0)
    return ";".join([data, pora, kanal, _pole(nazwa), _zl(wydane), _int(wysw), _int(zasieg), _int(klik), _int(rozm),
                     _int(zgl), _koszt(wydane or 0, kontakty), _pole(uwagi)])


def _uwagi_reklamy(r):
    parts = ["kampania %s" % r["kampania"]] if r.get("kampania") else []
    parts.append("czestotliwosc %s" % _zl(r["czestotliwosc"]))
    parts.append("CTR link %s%%" % _zl(r["ctr_linku"]))
    if r.get("wyswietlenia_strony"):
        parts.append("wyswietlenia strony %d" % r["wyswietlenia_strony"])
    return ", ".join(parts)


def _ostatni_obserwujacy(csv_text):
    """{"fb": n, "ig": n} z ostatniego wiersza obserwujacy (uwagi „FB 8 (+1), IG 41”)."""
    for line in reversed(str(csv_text or "").splitlines()):
        cols = line.split(";")
        if len(cols) >= 12 and cols[2] == "obserwujacy":
            out = {}
            for k in ("fb", "ig"):
                m = re.search(r"\b%s (\d+)" % k.upper(), cols[11])
                if m:
                    out[k] = int(m.group(1))
            return out
    return {}


def wiersze_csv(dane, poprzedni_csv="", z_wczoraj=True):
    """Wiersze wskazniki.csv (bez nagłówka) z wyniku zbierz: reklama_dzis, reklama_wczoraj, kampania_dzis, post_fb,
    post_ig, obserwujacy; jeden wiersz na reklamę."""
    d, p = dane["data"], dane["pora"]
    rows = []
    for r in dane.get("reklamy_dzis") or []:
        rows.append(_wiersz(d, p, "reklama_dzis", r["nazwa"], r["wydane"], r["wyswietlenia"], r["zasieg"],
                            r["klikniecia_linku"], r["rozmowy"], r["zgloszenia"], _uwagi_reklamy(r)))
    if z_wczoraj:
        for r in dane.get("reklamy_wczoraj") or []:
            rows.append(_wiersz(d, p, "reklama_wczoraj", r["nazwa"], r["wydane"], r["wyswietlenia"], r["zasieg"],
                                r["klikniecia_linku"], r["rozmowy"], r["zgloszenia"], _uwagi_reklamy(r)))
    for c in dane.get("kampanie") or []:
        if not (c["wlaczona"] or c["wydane_dzis"]):
            continue
        uw = "stan %s, budzet %s zl/dzien, cel %s" % (c["stan"], _zl(c["budzet_dzienny_zl"]), c["cel"] or "brak")
        if c.get("koniec"):
            uw += ", koniec %s" % c["koniec"][:10]
        rows.append(_wiersz(d, p, "kampania_dzis", c["nazwa"], c["wydane_dzis"], c["wyswietlenia_dzis"],
                            c["zasieg_dzis"], c["klikniecia_linku_dzis"], c["rozmowy_dzis"], c["zgloszenia_dzis"], uw))
    for kanal, key in (("post_fb", "posty_fb"), ("post_ig", "posty_ig")):
        for x in dane.get(key) or []:
            dd = x["data"][8:10] + "." + x["data"][5:7] if len(x["data"]) >= 10 else ""
            nazwa = "%s (%s %s)" % (x["nazwa"], "rolka" if x["film"] else "post", dd)
            uw = []
            inter = x.get("interakcje")
            if inter is None:
                vals = [x.get(k) for k in ("reakcje", "komentarze", "udostepnienia")]
                inter = sum(v for v in vals if isinstance(v, (int, float))) if any(
                    isinstance(v, (int, float)) for v in vals) else None
            if inter is not None:
                uw.append("%d interakcji" % inter)
            for k, label in (("komentarze", "komentarzy"), ("udostepnienia", "udostepnien"), ("zapisy", "zapisow")):
                if isinstance(x.get(k), (int, float)) and x[k]:
                    uw.append("%d %s" % (x[k], label))
            rows.append(_wiersz(d, p, kanal, nazwa, None, x.get("wyswietlenia"), x.get("zasieg"), x.get("klikniecia"),
                                uwagi=", ".join(uw)))
    obs = dane.get("obserwujacy") or {}
    if obs:
        prev = _ostatni_obserwujacy(poprzedni_csv)
        parts = []
        for k in ("fb", "ig"):
            if isinstance(obs.get(k), (int, float)):
                s = "%s %d" % (k.upper(), obs[k])
                if k in prev:
                    s += " (%+d)" % (obs[k] - prev[k])
                parts.append(s)
        rows.append(_wiersz(d, p, "obserwujacy", "FB i IG lacznie", uwagi=", ".join(parts)))
    return rows


# ---------------------------------------------------------------- magazyn (ten sam co wariant A)
def _zapisz(path, text, mode=0o600):
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _czytaj(path, limit=3_000_000):
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        return None
    with os.fdopen(fd, "rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            return None
        raw = f.read(limit + 1)
    if len(raw) > limit:
        return None
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None


def zapisz_magazyn(pid, pliki, meta_dir=None, magazyn=None, teraz=None):
    """{nazwa: tekst} (NAJNOWSZY.md, leady.md, wskazniki.csv, raporty/RRRR-MM-DD-pora.md) do magazynu, zrodlo
    „serwer”. magazyn: obiekt meta_analiza.MetaAnaliza (zapisz_pliki), inaczej zapis wprost w tym samym układzie."""
    if not PID_RE.match(pid or ""):
        raise BladMeta("zły identyfikator projektu")
    pliki = {k: bez_kontaktow(v) for k, v in pliki.items()}
    if magazyn is not None and hasattr(magazyn, "zapisz_pliki"):
        return magazyn.zapisz_pliki(pid, pliki, zrodlo="serwer")
    folder = os.path.join(katalog_meta(meta_dir), pid)
    for k, text in pliki.items():
        if k not in STALE and not re.fullmatch(r"raporty/\d{4}-\d\d-\d\d-(rano|poludnie|wieczor)\.md", k):
            raise BladMeta("nieznany plik %s" % k)
        _zapisz(os.path.join(folder, k), text)
    st = _json_pliku(os.path.join(folder, "stan.json"))
    st.update(wyslano=_teraz(teraz).replace(tzinfo=None).isoformat(timespec="seconds"), zrodlo="serwer", pakiet="")
    st.pop("blad", None)
    _zapisz(os.path.join(folder, "stan.json"), json.dumps(st, ensure_ascii=False))
    return None


def _stan_path(pid, meta_dir=None):
    return os.path.join(katalog_meta(meta_dir), ".serwer-%s.json" % pid)


def stan(pid, meta_dir=None):
    """Stan harmonogramu wariantu B: {ostatnia, rid, praca, klucz, od, blad, wynik}."""
    return _json_pliku(_stan_path(pid, meta_dir))


def _zapisz_stan(pid, st, meta_dir=None):
    _zapisz(_stan_path(pid, meta_dir), json.dumps(st, ensure_ascii=False))


# ---------------------------------------------------------------- agent
def _wspolna_grupa(agent_user):
    """gid grupy, do której należą użytkownik panelu i użytkownik agentów (np. projekty), albo None."""
    if not agent_user:
        return None
    try:
        me = pwd.getpwuid(os.getuid()).pw_name
        other = pwd.getpwnam(agent_user)
    except KeyError:
        return None
    mine = set(os.getgroups()) | {os.getgid()}
    for g in grp.getgrall():
        if g.gr_gid in mine and (agent_user in g.gr_mem or other.pw_gid == g.gr_gid) and (
                me in g.gr_mem or os.getgid() == g.gr_gid) and g.gr_name != me:
            return g.gr_gid
    return None


def _baza_sciezka():
    return os.path.abspath(os.path.expanduser(os.environ.get("PANEL_META_PRACA_DIR", "").strip() or
                                              os.path.join(tempfile.gettempdir(),
                                                           "meta-analiza-praca-%d" % os.getuid())))


def _acl(path, gid):
    """Domyślne ACL katalogu roboczego: pliki agenta czytelne dla grupy wspólnej także przy umask 077 (setfacl;
    bez niego zostają prawa z setgid i umask)."""
    try:
        name = grp.getgrgid(gid).gr_name
        subprocess.run(["setfacl", "-m", "g:%s:rwx,m::rwx" % name, "-d", "-m",
                        "u::rwx,g::rwx,g:%s:rwx,m::rwx,o::---" % name, path],
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
    except (KeyError, OSError, subprocess.SubprocessError):
        pass


def _katalog_bazowy(gid):
    base = _baza_sciezka()
    try:
        os.mkdir(base, 0o700)
    except FileExistsError:
        pass
    st = os.lstat(base)
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
        raise BladMeta("katalog roboczy analizy nie należy do panelu")
    if gid is not None:
        os.chown(base, -1, gid)
        os.chmod(base, 0o710)
    else:
        os.chmod(base, 0o700)
    return base


def przygotuj_prace(pid, dane, meta_dir=None, agent_user=""):
    """Katalog roboczy agenta: wejscie.json (bez tokenu), poprzedni-NAJNOWSZY.md, leady.md, wskazniki-koniec.csv."""
    gid = _wspolna_grupa(agent_user)
    base = _katalog_bazowy(gid)
    praca = tempfile.mkdtemp(prefix="%s-%s-%s-" % (pid, dane["data"], dane["pora"]), dir=base)
    fmode = 0o600
    if gid is not None:
        os.chown(praca, -1, gid)
        os.chmod(praca, 0o2770)
        _acl(praca, gid)
        fmode = 0o640
    else:
        os.chmod(praca, 0o700)
    folder = os.path.join(katalog_meta(meta_dir), pid)
    _zapisz(os.path.join(praca, "wejscie.json"), json.dumps(dane, ensure_ascii=False, indent=1), fmode)
    prev = _czytaj(os.path.join(folder, "NAJNOWSZY.md"), MAX_PLIK)
    if prev:
        _zapisz(os.path.join(praca, "poprzedni-NAJNOWSZY.md"), prev, fmode)
    leady = _czytaj(os.path.join(folder, "leady.md"), MAX_PLIK)
    _zapisz(os.path.join(praca, "leady.md"), leady or "# Leady Shield & Silent\n", fmode | (0o020 if gid else 0))
    csv_text = _czytaj(os.path.join(folder, "wskazniki.csv")) or NAGLOWEK + "\n"
    lines = csv_text.splitlines()
    _zapisz(os.path.join(praca, "wskazniki-koniec.csv"),
            "\n".join([NAGLOWEK] + [x for x in lines[1:] if x.strip()][-OGON_CSV:]) + "\n", fmode)
    if gid is not None:
        for name in os.listdir(praca):
            try:
                os.chown(os.path.join(praca, name), -1, gid)
            except OSError:
                pass
    return praca


def polecenie(dane):
    """Polecenie dla agenta: meta_analiza_agent.md z datą, porą i nazwą pliku raportu."""
    text = _czytaj(POLECENIE, 200_000) or ""
    return (text.replace("{{DATA}}", dane["data"]).replace("{{PORA}}", dane["pora"])
            .replace("{{RAPORT}}", "%s-%s.md" % (dane["data"], dane["pora"])))


def uruchom_agenta(manager, pid, praca, tekst, tytul, nazwa=""):
    """Claude bez okna przez zarządcę uruchomień panelu (agents.Manager): kolejka, limity, PANEL_AGENT_USER.
    (id uruchomienia, "") albo (None, powód)."""
    if manager is None:
        return None, "brak zarządcy agentów"
    path = manager.tool_path("claude")
    if not path:
        return None, "brak polecenia claude"
    if not manager.claude_free():
        return None, "Claude niedostępny (limit albo logowanie)"
    args = manager._claude_args(path, getattr(manager, "model", ""), [
        "--allowedTools", NARZEDZIA_AGENTA, "--disallowedTools", ZAKAZ_AGENTA, "--strict-mcp-config"])
    rec = manager._new("meta", "claude", tytul, project=pid, project_name=nazwa or pid)
    manager._enqueue(rec, {"args": args, "cwd": praca, "prompt": tekst, "limit": LIMIT_AGENTA})
    return rec["id"], ""


def raport_liczby(dane, powod):
    """Raport bez analizy agenta: same liczby z odczytu i powód."""
    lines = ["# Analiza Meta %s %s (serwer, bez analizy agenta)" % (dane["data"], dane["pora"]), "",
             "Powód: %s." % powod, "", "## Stan konta", "", "| Kampania | Stan | Budżet dzienny | Wydane dziś |",
             "|---|---|---|---|"]
    suma = 0.0
    for c in dane.get("kampanie") or []:
        if c["wlaczona"]:
            suma += c["budzet_dzienny_zl"]
            lines.append("| %s | %s | %s zł | %s zł |" % (c["nazwa"], c["stan"], _zl(c["budzet_dzienny_zl"]),
                                                       _zl(c["wydane_dzis"])))
    lines += ["", "Suma budżetu dziennego: %s zł." % _zl(suma), "", "## Reklamy dziś", "",
              "| Reklama | Wydane | Wyświetlenia | Kliknięcia linku | Rozmowy | Zgłoszenia | Koszt kontaktu |",
              "|---|---|---|---|---|---|---|"]
    for r in dane.get("reklamy_dzis") or []:
        lines.append("| %s | %s zł | %d | %d | %d | %d | %s |" % (
            r["nazwa"], _zl(r["wydane"]), r["wyswietlenia"], r["klikniecia_linku"], r["rozmowy"], r["zgloszenia"],
            _koszt(r["wydane"], r["rozmowy"] + r["zgloszenia"]) or "-"))
    sk = dane.get("skrzynka") or {}
    lines += ["", "## Skrzynka i leady", "",
              "Rozmowy dziś: %s, 3 dni: %s, czeka na studio: %s. Zgłoszenia z formularzy (30 dni): %d." % (
                  sk.get("rozmowy_dzis", "-"), sk.get("rozmowy_3_dni", "-"), sk.get("czeka_na_studio", "-"),
                  len(dane.get("leady") or []))]
    if dane.get("braki"):
        lines += ["", "## Nie odczytano", ""] + ["- %s" % b for b in dane["braki"]]
    return "\n".join(lines) + "\n"


def zakoncz(pid, st, manager=None, meta_dir=None, magazyn=None, teraz=None, powod=""):
    """Po uruchomieniu agenta: raport, NAJNOWSZY.md i leady.md z katalogu roboczego do magazynu, katalog roboczy
    usunięty. Bez raportu agenta: raport z samych liczb. False, gdy agent jeszcze pracuje."""
    rid, praca, klucz = st.get("rid"), st.get("praca") or "", st.get("klucz") or ""
    rec = manager.get(rid) if (manager is not None and rid) else None
    if rec and rec.get("state") in NA_ZYWO:
        od = _iso(st.get("od"))
        if od is None or (_teraz(teraz) - od).total_seconds() < MAX_CZEKANIA:
            return False
    stan_agenta = (rec or {}).get("state") or ("nie ruszył" if not rid else "nieznany")
    ok_praca = bool(praca) and os.path.isdir(praca) and not os.path.islink(praca) and \
        os.path.dirname(os.path.abspath(praca)) == _baza_sciezka()
    raport_name = "%s.md" % klucz
    czytaj = (lambda n: _czytaj(os.path.join(praca, n), MAX_PLIK)) if ok_praca else (lambda n: None)
    raport = czytaj(raport_name) or czytaj("NAJNOWSZY.md")
    leady = czytaj("leady.md")
    if not raport:
        wej = _czytaj(os.path.join(praca, "wejscie.json"), 20_000_000) if ok_praca else None
        try:
            dane = json.loads(wej) if wej else None
        except ValueError:
            dane = None
        why = powod or "agent nie zapisał raportu (stan: %s)" % stan_agenta
        raport = raport_liczby(dane, why) if dane else "# Analiza Meta %s\n\nPowód: %s.\n" % (klucz, why)
    pliki = {"NAJNOWSZY.md": raport}
    if re.fullmatch(r"\d{4}-\d\d-\d\d-(rano|poludnie|wieczor)", klucz):
        pliki["raporty/" + raport_name] = raport
    if leady and leady.strip():
        pliki["leady.md"] = leady
    try:
        zapisz_magazyn(pid, pliki, meta_dir, magazyn, teraz)
    finally:
        if ok_praca:
            shutil.rmtree(praca, ignore_errors=True)
        for k in ("rid", "praca", "klucz", "od"):
            st.pop(k, None)
        st["wynik"] = ("bez agenta: %s" % powod) if powod else "agent: %s" % stan_agenta
        _zapisz_stan(pid, st, meta_dir)
    return True


# ---------------------------------------------------------------- harmonogram
def cykl(teraz=None, pid=PROJEKTY[0], manager=None, http=None, pub_dir=None, meta_dir=None, magazyn=None,
         wymus=False):
    """Jeden krok harmonogramu (wątek co minutę). Bez tokenu nic nie robi. Najwyżej raz na porę rano/poludnie/wieczor
    (8:00, 14:00, 20:00 Warszawa). wymus=True („Odczytaj teraz”): odczyt od razu, także drugi raz w tej samej porze,
    po raporcie z Maca i przed 8:00 (wtedy pora „rano”). {"stan": …} opisuje, co się stało."""
    t = _teraz(teraz)
    if not PID_RE.match(pid or ""):
        return {"stan": "zły projekt"}
    if meta_dir is None and magazyn is not None and hasattr(magazyn, "root"):
        meta_dir = magazyn.root()               # ten sam katalog co wariant A (także dane przykładowe)
    if os.path.isfile(_stan_path(pid, meta_dir)):
        st = stan(pid, meta_dir)
        if st.get("rid") or st.get("praca"):
            return {"stan": "zakończono" if zakoncz(pid, st, manager, meta_dir, magazyn, t) else "trwa"}
    else:
        st = None
    try:
        token = czytaj_token(pub_dir)
    except ZlyPlikTokenu as e:
        st = st if st is not None else stan(pid, meta_dir)
        if st.get("blad") != str(e):
            st["blad"] = str(e)
            _zapisz_stan(pid, st, meta_dir)
        return {"stan": "odmowa", "blad": str(e)}
    if not token:
        return {"stan": "brak tokenu"}
    pora, start = pora_dla(t)
    if not pora and wymus:
        pora = "rano"
    if not pora:
        return {"stan": "przed 8:00"}
    klucz = "%s-%s" % (t.date().isoformat(), pora)
    st = st if st is not None else stan(pid, meta_dir)
    if st.get("ostatnia") == klucz and not wymus:
        return {"stan": "zrobione"}
    mag = _json_pliku(os.path.join(katalog_meta(meta_dir), pid, "stan.json"))
    if not wymus and start is not None and mag.get("zrodlo") == "mac" and _po(mag.get("wyslano"), start):
        st.update(ostatnia=klucz, wynik="raport z Maca w tej porze", proba=t.isoformat(timespec="seconds"))
        _zapisz_stan(pid, st, meta_dir)
        return {"stan": "z maca"}
    st["ostatnia"] = klucz
    st["proba"] = t.isoformat(timespec="seconds")
    od = _iso(st.get("odczyt")) or (t - datetime.timedelta(days=1))
    try:
        dane = zbierz(pid, t, http=http, token=token, pub_dir=pub_dir, od_zmian=od, pora=pora)
    except BladMeta as e:
        st["blad"] = maskuj(e, token)
        st["wynik"] = "błąd odczytu"
        _zapisz_stan(pid, st, meta_dir)
        return {"stan": "błąd", "blad": st["blad"]}
    st.pop("blad", None)
    st["odczyt"] = t.isoformat(timespec="seconds")
    st["braki"] = [maskuj(b, token)[:300] for b in (dane.get("braki") or [])][:12]
    st["reklam"] = len(dane.get("reklamy_dzis") or []) + len(dane.get("kampanie") or [])
    folder = os.path.join(katalog_meta(meta_dir), pid)
    csv_text = _czytaj(os.path.join(folder, "wskazniki.csv")) or ""
    if not csv_text.strip():
        csv_text = NAGLOWEK + "\n"
    z_wczoraj = pora == "rano" or not any(
        line.startswith(dane["data"] + ";") and ";reklama_wczoraj;" in line for line in csv_text.splitlines())
    rows = wiersze_csv(dane, csv_text, z_wczoraj)
    st["wierszy"] = len(rows)
    zapisz_magazyn(pid, {"wskazniki.csv": csv_text.rstrip("\n") + "\n" + "".join(r + "\n" for r in rows)},
                   meta_dir, magazyn, t)
    praca = przygotuj_prace(pid, dane, meta_dir, getattr(manager, "agent_user", "") if manager else "")
    tytul = "Analiza Meta %s %s" % (dane["data"], pora)
    try:
        rid, powod = uruchom_agenta(manager, pid, praca, polecenie(dane), tytul, "Shield & Silent")
    except Exception as e:  # noqa: BLE001  (start agenta nie może zatrzymać zapisu liczb)
        rid, powod = None, "nie udało się uruchomić agenta (%s)" % type(e).__name__
    if rid:
        st.update(rid=rid, praca=praca, klucz=klucz, od=t.isoformat(timespec="seconds"))
        _zapisz_stan(pid, st, meta_dir)
        return {"stan": "agent", "rid": rid, "wierszy": len(rows)}
    st.update(praca=praca, klucz=klucz)
    zakoncz(pid, st, None, meta_dir, magazyn, t, powod=powod)
    return {"stan": "bez agenta", "powod": powod, "wierszy": len(rows)}


_BIEG = {"agenci": None, "magazyn": None, "projekty": (), "wlaczony": False, "teraz": set()}
_CYKL_LOCK = threading.Lock()       # harmonogram i „Odczytaj teraz” nie czytają naraz


def _cykl_z(pid, wymus=False):
    agenci, magazyn = _BIEG["agenci"], _BIEG["magazyn"]
    m = agenci() if callable(agenci) else agenci
    g = magazyn() if callable(magazyn) else magazyn
    with _CYKL_LOCK:
        return cykl(None, pid, manager=m, magazyn=g, wymus=wymus)


def start(agenci=None, projekty=PROJEKTY, co=60, magazyn=None):
    """Wątek w tle: cykl co `co` s dla każdego projektu. agenci: agents.Manager albo funkcja, która go zwraca
    (get_agents w server.py); magazyn: meta_analiza.MetaAnaliza albo funkcja. Zwraca Event zatrzymania."""
    stop = threading.Event()
    _BIEG.update(agenci=agenci, magazyn=magazyn, projekty=tuple(projekty), wlaczony=True)

    def petla():
        while not stop.wait(co):
            for pid in projekty:
                if pid in _BIEG["teraz"]:
                    continue
                try:
                    _cykl_z(pid)
                except Exception:  # noqa: BLE001  (wątek w tle nie może zatrzymać panelu)
                    pass

    threading.Thread(target=petla, daemon=True, name="meta-odczyt").start()
    return stop


# ---------------------------------------------------------------- stan dla panelu i „Odczytaj teraz”
def odczytaj_teraz(pid):
    """Przycisk „Odczytaj teraz” (/api/meta-analiza/odczyt w server.py): odczyt w tle od razu. (kod, błąd)."""
    if not _BIEG["wlaczony"]:
        return 409, "Odczyt Meta nie działa na tym komputerze (tylko serwer; PANEL_META_ODCZYT)."
    if pid not in _BIEG["projekty"]:
        return 404, "Ten projekt nie ma odczytu Meta z serwera."
    if pid in _BIEG["teraz"]:
        return 409, "Odczyt już trwa."
    _BIEG["teraz"].add(pid)

    def bieg():
        try:
            wynik = _cykl_z(pid, wymus=True)
        except Exception as e:  # noqa: BLE001  (wynik trafia do stanu, nie do wyjątku wątku)
            wynik = {"stan": "błąd", "blad": "nieoczekiwany błąd (%s)" % type(e).__name__}
        finally:
            _BIEG["teraz"].discard(pid)
        if wynik.get("stan") in ("brak tokenu", "odmowa", "trwa"):
            g = _BIEG["magazyn"]
            g = g() if callable(g) else g
            md = g.root() if g is not None and hasattr(g, "root") else None
            st = stan(pid, md)
            st.update(proba=_teraz().isoformat(timespec="seconds"), wynik={
                "brak tokenu": "brak tokenu Meta", "odmowa": "odmowa: zły plik tokenu",
                "trwa": "poprzedni raport agenta jeszcze trwa"}[wynik["stan"]])
            _zapisz_stan(pid, st, md)

    threading.Thread(target=bieg, daemon=True, name="meta-odczyt-teraz").start()
    return 202, ""


def stan_odczytu(pid, pub_dir=None, meta_dir=None, teraz=None):
    """Stan odczytu dla panelu, bez tokenu: włączony, token (jest/brak/błąd pliku), konto i strona projektu,
    ostatnia próba, ostatni udany odczyt, wynik, błąd, braki, liczba wierszy, następna pora."""
    out = {"wlaczony": bool(_BIEG["wlaczony"] and pid in _BIEG["projekty"]), "trwa": pid in _BIEG["teraz"]}
    if not PID_RE.match(pid or "") or pid not in PROJEKTY:
        out["dotyczy"] = False
        return out
    out["dotyczy"] = True
    try:
        out["token"] = "jest" if czytaj_token(pub_dir) else "brak"
    except ZlyPlikTokenu as e:
        out["token"] = "zły plik"
        out["token_blad"] = str(e)
    cfg = konfiguracja(pid, pub_dir)
    out["konto"], out["strona"] = bool(cfg["konto"]), bool(cfg["strona"])
    if meta_dir is None:
        g = _BIEG["magazyn"]
        g = g() if callable(g) else g
        meta_dir = g.root() if g is not None and hasattr(g, "root") else None
    st = stan(pid, meta_dir)
    for k in ("ostatnia", "proba", "odczyt", "wynik", "blad", "wierszy", "reklam"):
        if st.get(k) not in (None, ""):
            out[k] = st[k]
    out["braki"] = list(st.get("braki") or [])[:12]
    out["agent"] = bool(st.get("rid") or st.get("praca"))
    t = _teraz(teraz)
    nast = next((t.replace(hour=h, minute=0, second=0, microsecond=0) for _, h in PORY
                 if t < t.replace(hour=h, minute=0, second=0, microsecond=0)), None)
    if nast is None:
        nast = (t + datetime.timedelta(days=1)).replace(hour=PORY[0][1], minute=0, second=0, microsecond=0)
    out["nastepna"] = nast.isoformat(timespec="minutes")
    return out
