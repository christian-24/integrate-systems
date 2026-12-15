"""Wyniki marketingu w panelu: dziennik klientów (klienci.py), odczyt postów i reklam, widok Marketing → Wyniki.

Wpięcie w server.py: get_wyniki() (jeden obiekt na proces), WRITES.update(get_wyniki().writes()),
GET przez get_wyniki().api_get(ścieżka, zapytanie), /api/data przez get_wyniki().annotate(out).
Tylko odczyt z Meta i Google Ads: panel nie tworzy, nie zmienia i nie wyłącza reklam ani postów.
Tokeny i klucze leżą w plikach 0600 poza repozytorium i nie trafiają do /api/data ani do odpowiedzi API.
"""
import datetime
import json
import os
import re
import threading
import urllib.parse

import klienci
import odbiorcy
import stan_projektu
import scenariusz
import kontrola
import wyniki_google as google
import wyniki_meta as meta
import publikacja
from publikacja import LI, LI_VERSION, PUBLIC_URL, ApiError, http as default_http

ORG_FAST_HOURS = 2          # odczyt postu co 2 h przez pierwsze 3 dni (prośba właściciela 15.12)
ORG_HOURS = (8, 23)         # te odczyty tylko od 8:00 do 23:00, w nocy przerwa (pierwszy odczyt zawsze)
ORG_FAST_DAYS = 3
ORG_DAYS = 30               # potem raz dziennie do 30 dni od publikacji
ORG_READS = 60              # najwyżej tyle odczytów w historii jednego kanału
TICK = 600                  # s: pętla w tle
META_HOUR = 6               # odczyt reklam raz dziennie od 6:00 (za wczoraj)
META_BACK = 30              # pierwszy odczyt: tyle dni wstecz (albo od startu kampanii, najwyżej META_MAX)
META_MAX = 90
META_TMP_DAYS = 60          # token z Graph API Explorer wygasa po 60 dniach
META_LIMITS = (60.0, 40.0, 3.0)   # „- meta progi: 60; 40; 3”: zł bez rozmów, zł za rozmowę (7 dni), częstotliwość (7 dni)
ALERT_DAYS = 7              # najwyżej jedno zadanie na reklamę na tydzień
GOOGLE_LIMITS = (150.0, None, 20.0)  # „- google progi: 150; 4; 20”: zł bez konwersji (7 dni), maks. średni CPC, zł za hasło bez konwersji
LI_REMIND_DAYS = 7          # przypomnienie o tokenie LinkedIn tyle dni przed wygaśnięciem
LI_STATES = ("nie złożony", "złożony", "przyznany")
AD_CACHE_HOURS = 6         # połączona reklama bez dziennych wierszy: odczyt z API najwyżej co 6 h
AD_ERROR_MIN = 30          # błąd odczytu takiej reklamy: ponowna próba najwcześniej po 30 min
AD_LIST = 50               # tyle ostatnich reklam konta w wyborze „Połącz z reklamą”


def _norm_metric(text):
    return re.sub(r"\s+", " ", klienci.norm(text))



def progress(prev, cur, age):
    """(przyrost wyświetleń, stan) między dwoma odczytami posta albo (None, ""): „rośnie” od 100 wyświetleń albo 10%,
    „stoi” bez przyrostu (post starszy niż doba: poniżej 5), inaczej „wolno”."""
    a, b = (prev or {}).get("wyswietlenia"), (cur or {}).get("wyswietlenia")
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return None, ""
    d = b - a
    if d >= 100 or (a > 0 and d >= 0.1 * a):
        return d, "rośnie"
    if d <= 0 or (age > datetime.timedelta(days=1) and d < 5):
        return d, "stoi"
    return d, "wolno"


def _transient(error):
    """Zapisany błąd odczytu był chwilowy (kod 1, 2 Graph API): stare wpisy „błąd 1: An unknown error…” z „stop”
    sprzed poprawki 4.12 też wracają do odczytu."""
    e = str(error or "")
    return e.startswith("chwilowy błąd") or bool(re.match(r"^błąd [12]: ", e))

class Wyniki:
    def __init__(self, load_projects, write_lock, projekt, post_folder=None, notify=None, publisher=None,
                 klienci_dir=None, ads_dir=None, http_call=None, now=None):
        self.load_projects, self.write_lock, self.projekt = load_projects, write_lock, projekt
        self.post_folder = post_folder
        self.notify = notify or (lambda text, link="#marketing": None)
        self.publisher = publisher
        self.now = now or datetime.datetime.now
        self.klienci = klienci.Klienci(klienci_dir, now=self.now)
        self.ads_dir = os.path.expanduser(ads_dir or os.environ.get("PANEL_REKLAMY_DIR", "").strip() or "~/dane/reklamy")
        self.http = http_call
        self.konta = None           # konta.Konta (logowania OAuth); ustawia server.py
        self.lock = threading.Lock()
        self._stop = threading.Event()
        self._pora = {}             # polecana pora: {"at": czas liczenia, "data": {pid: …}}

    # ---------- pliki (0600, katalogi 0700) ----------
    @staticmethod
    def _read_json(path, default):
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, type(default)) else default
        except (OSError, ValueError):
            return default

    @staticmethod
    def _write_json(path, data, private=True):
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        tmp = path + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600 if private else 0o644)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, path)

    def _ads_path(self, name):
        return os.path.join(self.ads_dir, re.sub(r"[^a-z0-9_.-]", "_", name.lower()))

    def state(self):
        return self._read_json(self._ads_path("stan-wynikow.json"), {})

    def _save_state(self, st):
        self._write_json(self._ads_path("stan-wynikow.json"), st)

    def _pub(self):
        return self.publisher() if callable(self.publisher) else self.publisher

    # ---------- pętla w tle ----------
    def start(self):
        threading.Thread(target=self._loop, daemon=True).start()

    def shutdown(self):
        self._stop.set()

    def _loop(self):
        while not self._stop.wait(TICK):
            try:
                self.tick()
            except Exception:  # noqa: BLE001  (wątek w tle nie może zatrzymać panelu)
                pass

    def tick(self):
        data, index = self.load_projects()
        self.organic_tick(data, index)
        self.meta_tick(data, index)
        self.google_tick(data, index)
        self.linkedin_remind(data, index)
        self.auto_tick(data, index)
        self.audience_tick(data, index)

    # ---------- etap 5: LinkedIn ----------
    def read_linkedin(self, token, org, link):
        """Statystyki posta strony firmowej (Community Management API, organizationalEntityShareStatistics)."""
        m = re.search(r"urn:li:(share|ugcPost):(\d+)", urllib.parse.unquote(link or ""))
        if not m:
            raise ApiError("link LinkedIn bez identyfikatora posta (urn:li:share albo urn:li:ugcPost)")
        urn = "urn:li:%s:%s" % (m.group(1), m.group(2))
        q = "q=organizationalEntity&organizationalEntity=%s&%s=List(%s)" % (
            urllib.parse.quote("urn:li:organization:%s" % org, safe=""), "shares" if m.group(1) == "share" else "ugcPosts",
            urllib.parse.quote(urn, safe=""))
        status, _, raw = (self.http or default_http)("GET", LI + "/rest/organizationalEntityShareStatistics?" + q,
                                                     {"Authorization": "Bearer " + token, "LinkedIn-Version": LI_VERSION,
                                                      "X-Restli-Protocol-Version": "2.0.0"})
        if status in (401, 403):
            raise meta.PermError("LinkedIn: brak dostępu (Community Management API, r_organization_social)")
        try:
            d = json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, UnicodeDecodeError):
            d = {}
        if status >= 400:
            raise ApiError("LinkedIn: błąd %d" % status)
        tot = ((d.get("elements") or [{}])[0] or {}).get("totalShareStatistics") or {}
        nums = {"wyswietlenia": tot.get("impressionCount"), "zasieg": tot.get("uniqueImpressionsCount"),
                "klikniecia": tot.get("clickCount"), "reakcje": tot.get("likeCount"), "komentarze": tot.get("commentCount"),
                "udostepnienia": tot.get("shareCount")}
        vals = [nums[k] for k in ("reakcje", "komentarze", "udostepnienia") if isinstance(nums[k], (int, float))]
        if vals:
            nums["interakcje"] = sum(vals)
        return {"kind": "post", "id": urn}, {k: v for k, v in nums.items() if v is not None}

    def linkedin_remind(self, data, index):
        """Token LinkedIn wygasa za 7 dni albo mniej: zadanie „kto: ty” w projektach z połączeniem LinkedIn (raz)."""
        pub = self._pub()
        li = pub._read("linkedin.json", {}) if pub else {}
        exp = str(li.get("expiresAt") or "")
        if not exp:
            return []
        try:
            left = datetime.datetime.fromisoformat(exp) - self.now()
        except ValueError:
            return []
        if left > datetime.timedelta(days=LI_REMIND_DAYS):
            return []
        st = self.state()
        if st.get("liReminded") == exp:
            return []
        made = []
        title = "Odnów token LinkedIn (wygasa %s.%s)" % (exp[8:10], exp[5:7])
        for pid, c in self.connections().items():
            if (c.get("linkedin") or {}).get("rodzaj") and pid in index and self.owner_task(
                    pid, index[pid], data, title, "token LinkedIn panelu wygasa %s; wygeneruj nowy i wklej w Kanałach publikacji"
                    % exp[:10], minutes=5):
                made.append(pid)
        st["liReminded"] = exp
        self._save_state(st)
        return made

    # ---------- etap 5: połączenia projektu i Google Ads ----------
    def save_connection(self, body):
        """{"project", "linkedin": {"rodzaj", "organizacja", "wniosek", "reklamy"}?, "googleKlient"?}."""
        p, folder = self._project(body.get("project"))
        if not p:
            return 404, "Nie ma takiego projektu."
        conns = self.connections()
        c = conns.setdefault(p["id"], {})
        new_kinds = []
        if isinstance(body.get("linkedin"), dict):
            b = body["linkedin"]
            rodzaj = str(b.get("rodzaj") or "")
            if rodzaj not in ("", "organizacja", "profil"):
                return 400, "LinkedIn: strona firmowa (organizacja) albo profil prywatny."
            org = re.sub(r"\D", "", str(b.get("organizacja") or ""))[:20]
            if rodzaj == "organizacja" and not org:
                return 400, "Podaj identyfikator strony firmowej LinkedIn (liczba z adresu linkedin.com/company/…/admin)."
            wniosek = str(b.get("wniosek") or "nie złożony")
            if wniosek not in LI_STATES:
                return 400, "Stan wniosku: nie złożony, złożony albo przyznany."
            if rodzaj and not (c.get("linkedin") or {}).get("rodzaj"):
                new_kinds.append("linkedin")
            c["linkedin"] = {"rodzaj": rodzaj, "organizacja": org if rodzaj == "organizacja" else "",
                             "wniosek": wniosek, "reklamy": bool(b.get("reklamy"))}
        if "kanaly" in body:                       # kanały projektu wybrane przez właściciela (puste: wszystkie jak dotąd)
            ks = body.get("kanaly") if isinstance(body.get("kanaly"), list) else []
            c["kanaly"] = [k for k in CHANNELS if k in ks]
        if "googleKlient" in body:
            raw = str(body.get("googleKlient") or "").strip()
            cust = google.customer_ok(raw)
            if raw and not cust:
                return 400, "Identyfikator klienta Google Ads: 10 cyfr, np. 434-771-1860."
            g = c.setdefault("google", {})
            if cust and google.digits(cust) != google.digits(g.get("klient")):
                g.pop("keyHash", None)              # inne konto: stary klucz przestaje działać
                new_kinds.append("google")
            g["klient"] = cust
        self._save_connections(conns)
        for kind in new_kinds:
            self.owner_tasks(p["id"], kind)
        return 200, ""

    def google_key(self, body):
        """Nowy klucz projektu (unieważnia poprzedni) i skrypt do wklejenia; klucz widać tylko w tej odpowiedzi."""
        p, _ = self._project(body.get("project"))
        if not p:
            return 404, "Nie ma takiego projektu."
        conns = self.connections()
        g = (conns.get(p["id"]) or {}).get("google") or {}
        if not g.get("klient"):
            return 409, "Najpierw wpisz identyfikator klienta Google Ads."
        base = (os.environ.get("PANEL_PUBLIC_URL", "").strip() or PUBLIC_URL).rstrip("/")
        if not base:
            return 409, "Skrypt wymaga publicznego adresu panelu (PANEL_PUBLIC_URL w ustawieniach serwera)."
        key = google.new_key()
        try:
            text = google.script(p.get("name") or p["id"], g["klient"], base + google.INGEST_PATH, key)
        except ValueError:
            return 409, "Publiczny adres panelu ma niedozwolone znaki."
        g.update(keyHash=google.key_hash(key), keyAt=self.now().isoformat(timespec="seconds"))
        conns.setdefault(p["id"], {})["google"] = g
        self._save_connections(conns)
        return 200, "", {"skrypt": text}

    def google_revoke(self, body):
        p, _ = self._project(body.get("project"))
        if not p:
            return 404, "Nie ma takiego projektu."
        conns = self.connections()
        g = (conns.get(p["id"]) or {}).get("google") or {}
        g.pop("keyHash", None)
        g.pop("keyAt", None)
        self._save_connections(conns)
        return 200, ""

    def google_ingest(self, key, raw):
        """POST /api/wyniki/google-ads od skryptu (bez sesji panelu): (kod, tekst). Zły klucz: 403 bez szczegółów."""
        conns = self.connections() if self._pub() else {}
        pid = google.find_project(conns, key)
        if not pid:
            return 403, "Odmowa."
        cust = (conns[pid].get("google") or {}).get("klient") or ""
        try:
            body = json.loads(raw.decode("utf-8"))
            day, rows, terms = google.parse(body, cust)
        except (ValueError, UnicodeDecodeError, AttributeError) as e:
            return 400, "Złe dane: %s." % (str(e)[:80] or "format")
        with self.lock:
            whole = google.store(self.ads(pid), cust, day, rows, terms, self.now())
            self._write_json(self.ads_file(pid), whole)
        data, index = self.load_projects(resolve=False)
        if pid in index:
            self.google_alerts(pid, index[pid], data)
        return 200, "Przyjęto %s: %d wierszy, %d haseł." % (day, len(rows), len(terms))

    def google_alerts(self, pid, folder, data):
        """Zadania właściciela z progów karty „- google progi: 150; 4; 20” (raz w tygodniu na kampanię i na hasło)."""
        whole = self.ads(pid)
        g = whole.get("google") or {}
        t1, t2, t3 = self.limits(self.card_meta(folder).get("google progi"), GOOGLE_LIMITS)
        today = self.now().date()
        week = (today - datetime.timedelta(days=7)).isoformat()
        sent = whole.setdefault("alerty", {})
        fresh = lambda k: (sent.get(k) or "") > (today - datetime.timedelta(days=ALERT_DAYS)).isoformat()
        made = []
        by = {}
        for r in g.get("rows") or []:
            if r["data"] >= week:
                by.setdefault(google_code(r), []).append(r)
        for code, L in sorted(by.items()):
            cost, conv, clicks = sum(r["koszt"] for r in L), sum(r["konwersje"] for r in L), sum(r["klikniecia"] for r in L)
            key = "google|" + code
            if fresh(key):
                continue
            title = None
            if t1 is not None and cost > t1 and conv == 0:
                title, goal = "Sprawdź kampanię %s: %s zł bez konwersji w 7 dni" % (code, fmt(cost)), \
                    "kampania wydała %s zł w 7 dni bez konwersji (próg %s zł); sprawdź hasła i stronę docelową" % (fmt(cost), fmt(t1))
            elif t2 is not None and clicks and cost / clicks > t2:
                title, goal = "Obniż stawki w %s: średni CPC %s zł" % (code, fmt(cost / clicks)), \
                    "średni koszt kliknięcia %s zł w 7 dni, limit z karty %s zł" % (fmt(cost / clicks), fmt(t2))
            if title and self.owner_task(pid, folder, data, title, goal):
                sent[key] = today.isoformat()
                made.append(title)
        terms = {}
        for r in g.get("terms") or []:
            if r["data"] >= week:
                t = terms.setdefault((r["haslo"].lower(), r["kampania"]), [r["haslo"], 0.0, 0.0])
                t[1] += r["koszt"]
                t[2] += r["konwersje"]
        for (low, camp), (term, cost, conv) in sorted(terms.items()):
            key = "google|haslo|%s|%s" % (camp, low)
            if t3 is None or cost <= t3 or conv or fresh(key):
                continue
            title = "Wyklucz hasło „%s” w G · %s" % (term[:60], camp[:40])
            goal = "hasło kosztowało %s zł w 7 dni bez konwersji (próg %s zł); propozycja: dodaj je jako wykluczające" % (
                fmt(cost), fmt(t3))
            if self.owner_task(pid, folder, data, title, goal, minutes=3):
                sent[key] = today.isoformat()
                made.append(title)
        self._write_json(self.ads_file(pid), whole)
        return made

    # ---------- konta z logowań (konta.py): wybór konta w projekcie, odczyt Google Ads przez API ----------
    def assign_account(self, body):
        """{"project", "provider", "login", "account"}: konto z logowania dla projektu ("" w account odłącza)."""
        p, _ = self._project(body.get("project"))
        if not p:
            return 404, "Nie ma takiego projektu."
        prov, lid, acc = (str(body.get(k) or "").strip() for k in ("provider", "login", "account"))
        if prov not in ("meta", "google", "linkedin", "tiktok") or not self.konta:
            return 400, "Nieznany serwis."
        rec = self.konta.login(prov, lid) if lid else None
        if lid and not rec:
            return 404, "Nie ma takiego logowania. Zaloguj się jeszcze raz."
        if acc and not (rec and any(a.get("id") == acc for a in rec.get("accounts") or [])):
            return 409, "To logowanie nie widzi tego konta."
        conns = self.connections()
        if prov == "meta" and acc:
            other = next((k for k, v in conns.items() if k != p["id"] and v.get("metaAct") == acc), None)
            if other:
                return 409, "To konto reklamowe jest już przypisane do innego projektu."
        c = conns.setdefault(p["id"], {})
        if prov == "meta":
            c["metaAct"], c["metaLogin"] = acc, lid if acc else ""
        elif prov == "tiktok":
            c["tiktok"] = {"login": lid, "konto": acc} if acc else {}
        elif prov == "google":
            g = c.setdefault("google", {})
            if acc and google.digits(acc) != google.digits(g.get("klient")):
                g.pop("keyHash", None)
            g["klient"], g["login"], g["blad"] = acc, lid if acc else "", ""
        else:
            old = c.get("linkedin") or {}
            c["linkedin"] = {"rodzaj": "organizacja" if acc else ("profil" if lid else ""), "organizacja": acc,
                             "wniosek": "przyznany" if acc else old.get("wniosek", "nie złożony"),
                             "reklamy": bool(old.get("reklamy")), "login": lid}
        self._save_connections(conns)
        return 200, ""

    GADS_ROWS = ("SELECT campaign.name, ad_group.name, metrics.impressions, metrics.clicks, metrics.cost_micros, "
                 "metrics.conversions FROM ad_group WHERE segments.date = '%s' AND metrics.impressions > 0")
    GADS_CONV = ("SELECT campaign.name, ad_group.name, segments.conversion_action_name, segments.conversion_action_category, "
                 "metrics.conversions FROM ad_group WHERE segments.date = '%s' AND metrics.conversions > 0")
    GADS_TERMS = ("SELECT search_term_view.search_term, campaign.name, ad_group.name, metrics.cost_micros, metrics.clicks, "
                  "metrics.conversions FROM search_term_view WHERE segments.date = '%s' AND metrics.cost_micros > 0")

    def google_day(self, rec, customer, day, via=""):
        """Jeden dzień z Google Ads API w formacie skryptu ({konto, dzien, wiersze, hasla})."""
        num = lambda v: float(v or 0)
        rows, by = [], {}
        for r in self.konta.gads_search(rec, customer, self.GADS_ROWS % day, via):
            c, a, m = r.get("campaign") or {}, r.get("adGroup") or {}, r.get("metrics") or {}
            w = {"kampania": c.get("name", ""), "grupa": a.get("name", ""), "wyswietlenia": num(m.get("impressions")),
                 "klikniecia": num(m.get("clicks")), "koszt": num(m.get("costMicros")) / 1e6,
                 "konwersje": num(m.get("conversions")), "telefony": 0}
            by[(w["kampania"], w["grupa"])] = w
            rows.append(w)
        for r in self.konta.gads_search(rec, customer, self.GADS_CONV % day, via):
            w = by.get(((r.get("campaign") or {}).get("name", ""), (r.get("adGroup") or {}).get("name", "")))
            sg = r.get("segments") or {}
            if w and (re.search(r"telefon|połącz|call", str(sg.get("conversionActionName") or ""), re.I)
                      or "PHONE_CALL" in str(sg.get("conversionActionCategory") or "")):
                w["telefony"] += num((r.get("metrics") or {}).get("conversions"))
        terms = [{"haslo": (r.get("searchTermView") or {}).get("searchTerm", ""), "kampania": (r.get("campaign") or {}).get("name", ""),
                  "grupa": (r.get("adGroup") or {}).get("name", ""), "koszt": num((r.get("metrics") or {}).get("costMicros")) / 1e6,
                  "klikniecia": num((r.get("metrics") or {}).get("clicks")), "konwersje": num((r.get("metrics") or {}).get("conversions"))}
                 for r in self.konta.gads_search(rec, customer, self.GADS_TERMS % day, via)]
        return {"konto": customer, "dzien": day, "wiersze": rows, "hasla": terms}

    def google_tick(self, data, index, force=False):
        """Raz dziennie od 6:00: wyniki Google Ads przez API dla projektów z kontem z logowania (pierwszy raz 30 dni)."""
        if not self.konta or not self._pub():
            return
        now = self.now()
        today = now.date().isoformat()
        st = self.state()
        if not force and (now.hour < META_HOUR or st.get("googleDay") == today):
            return
        conns = self.connections()
        for pid, c in conns.items():
            g = c.get("google") or {}
            rec = self.konta.login("google", g.get("login")) if g.get("login") else None
            if not rec or not g.get("klient") or pid not in index:
                continue
            acc = next((a for a in rec.get("accounts") or [] if a.get("id") == g["klient"]), {})
            have = sorted({r["data"] for r in (self.ads(pid).get("google") or {}).get("rows") or []})
            first = now.date() - datetime.timedelta(days=META_BACK)
            if have:
                first = max(first, datetime.date.fromisoformat(have[-1]) + datetime.timedelta(days=1))
            day, err = first, ""
            while day < now.date():
                try:
                    body = self.google_day(rec, g["klient"], day.isoformat(), acc.get("via", ""))
                    d, rows, terms = google.parse(body, g["klient"])
                except (ApiError, ValueError) as e:
                    err = str(e)[:200]
                    break
                with self.lock:
                    whole = google.store(self.ads(pid), g["klient"], d, rows, terms, now)
                    self._write_json(self.ads_file(pid), whole)
                day += datetime.timedelta(days=1)
            conns = self.connections()
            gg = (conns.get(pid) or {}).get("google")
            if isinstance(gg, dict) and gg.get("blad", "") != err:
                if err and not gg.get("blad"):
                    self.notify("Nie odczytano Google Ads (%s): %s" % (pid, err[:160]), "#marketing")
                gg["blad"] = err
                self._save_connections(conns)
            if not err:
                self.google_alerts(pid, index[pid], data)
        st = self.state()
        st["googleDay"] = today
        self._save_state(st)

    # ---------- połączenia projektów (polaczenia.json obok tokenów publikacji; bez sekretów) ----------
    def connections(self):
        pub = self._pub()
        return pub._read("polaczenia.json", {}) if pub else {}

    def _save_connections(self, c):
        self._pub()._write("polaczenia.json", c)

    def card_meta(self, folder):
        """Pola karty projektu (KARTA.md) jako słownik; pola wyników: meta progi, google progi."""
        text = self.projekt.read(os.path.join(folder, "KARTA.md")) if folder else None
        if not text:
            return {}
        return self.projekt.meta_of(self.projekt.parse_doc(text)[1])

    @staticmethod
    def limits(value, default):
        """„60; 40; 3” -> (60.0, 40.0, 3.0); brakujące albo złe wartości z default (None = próg wyłączony)."""
        parts = [x.strip() for x in str(value or "").split(";")]
        out = []
        for i, d in enumerate(default):
            try:
                out.append(float(parts[i].replace(",", ".").replace("zł", "").strip()) if i < len(parts) and parts[i] else d)
            except ValueError:
                out.append(d)
        return tuple(out)

    def ads_file(self, pid):
        return self._ads_path("%s.json" % pid)

    def ads(self, pid):
        return self._read_json(self.ads_file(pid), {})

    # ---------- etap 3: reklamy Meta (Marketing API, tylko odczyt) ----------
    def meta_status(self):
        m = self._pub()._read("meta-reklamy.json", {}) if self._pub() else {}
        exp = m.get("expiresAt", "")
        return {"connected": bool(m.get("token")), "kind": m.get("rodzaj", ""), "expiresAt": exp,
                "expired": bool(exp and exp < self.now().isoformat()),
                "accounts": [{"id": a["id"], "name": a.get("name", "")} for a in m.get("accounts") or []]}

    def connect_meta(self, body):
        token, kind = str(body.get("token") or "").strip(), str(body.get("rodzaj") or "system")
        if len(token) < 30 or re.search(r"\s", token):
            return 400, "Wklej token użytkownika systemowego z Business Managera (ads_read)."
        if kind not in ("system", "tymczasowy"):
            return 400, "Rodzaj tokenu: system albo tymczasowy."
        try:
            accounts = meta.ad_accounts(token, self.http)
        except ApiError as e:
            return 409, "Meta nie przyjęła tokenu: %s" % e
        if not accounts:
            return 409, "Token nie widzi żadnego konta reklamowego. Daj użytkownikowi systemowemu dostęp do konta (ads_read)."
        exp = (self.now() + datetime.timedelta(days=META_TMP_DAYS)).isoformat(timespec="seconds") if kind == "tymczasowy" else ""
        self._pub()._write("meta-reklamy.json", {"token": token, "rodzaj": kind, "expiresAt": exp, "accounts": accounts,
                                                 "at": self.now().isoformat(timespec="seconds")})
        return 200, "", {"accounts": [{"id": a["id"], "name": a["name"]} for a in accounts], "expiresAt": exp}

    def disconnect_meta(self, body):
        try:
            os.remove(os.path.join(self._pub().dir, "meta-reklamy.json"))
        except OSError:
            pass
        return 200, ""

    def meta_assign(self, body):
        """{"project", "act"}: konto reklamowe projektu ("" odłącza). Jedno konto należy do jednego projektu."""
        p, _ = self._project(body.get("project"))
        if not p:
            return 404, "Nie ma takiego projektu."
        act = str(body.get("act") or "").strip()
        if act and not re.fullmatch(r"act_\d{3,20}", act):
            return 400, "Konto reklamowe w formacie act_123456789."
        st = self.meta_status()
        if act and st["connected"] and act not in [a["id"] for a in st["accounts"]]:
            return 409, "Token nie widzi tego konta reklamowego."
        conns = self.connections()
        other = next((k for k, v in conns.items() if k != p["id"] and act and v.get("metaAct") == act), None)
        if other:
            return 409, "To konto jest już przypisane do innego projektu."
        conns.setdefault(p["id"], {})["metaAct"] = act
        self._save_connections(conns)
        if act:
            self.owner_tasks(p["id"], "meta")
        return 200, ""

    def meta_tick(self, data, index, force=False):
        """Raz dziennie od 6:00: odczyt za wczoraj (i brakujące dni) dla projektów z kontem reklamowym, potem alerty."""
        now = self.now()
        today = now.date().isoformat()
        st = self.state()
        if not force and (now.hour < META_HOUR or st.get("metaDay") == today):
            return
        m = self._pub()._read("meta-reklamy.json", {}) if self._pub() else {}
        for pid, conn in self.connections().items():
            act = conn.get("metaAct")
            token = (self.konta.token_for("meta", conn.get("metaLogin"), act) if self.konta else None) or m.get("token")
            if act and token and pid in index:
                self.meta_sync(pid, act, token, data)
                self.meta_alerts(pid, index[pid], data)
        st = self.state()
        st["metaDay"] = today
        self._save_state(st)

    def meta_sync(self, pid, act, token, data):
        now = self.now()
        yesterday = (now.date() - datetime.timedelta(days=1)).isoformat()
        whole = self.ads(pid)
        rec = whole.get("meta") or {}
        if rec.get("act") != act:
            rec = {"act": act, "rows": []}
        days = sorted({r["data"] for r in rec.get("rows") or []})
        if days:
            since = (datetime.date.fromisoformat(days[-1]) + datetime.timedelta(days=1)).isoformat()
        else:
            start = self.campaign_start(data, pid) or (now.date() - datetime.timedelta(days=META_BACK)).isoformat()
            since = max(start, (now.date() - datetime.timedelta(days=META_MAX)).isoformat())
        try:
            if since <= yesterday:
                rows = [meta.ad_row(r) for r in meta.ads_insights(act, token, since, yesterday, self.http)]
                keep = [r for r in rec.get("rows") or [] if r["data"] < since]
                rec["rows"] = sorted(keep + [r for r in rows if r["data"]], key=lambda r: (r["data"], r["ad"]))
            week = (now.date() - datetime.timedelta(days=7)).isoformat()
            last7 = meta.ads_insights(act, token, week, yesterday, self.http, daily=False)
            rec["last7"] = {str(r.get("ad_id")): {"czestotliwosc": round(meta._num(r.get("frequency")), 2),
                                                  "zasieg": int(meta._num(r.get("reach")))} for r in last7}
            rec.update(syncedAt=now.isoformat(timespec="seconds"), error="")
        except ApiError as e:
            first = not rec.get("error")
            rec.update(error=str(e)[:300], errorAt=now.isoformat(timespec="seconds"))
            if first:
                self.notify("Nie odczytano reklam Meta (%s): %s" % (pid, str(e)[:160]), "#marketing")
        whole["meta"] = rec
        self._write_json(self.ads_file(pid), whole)

    def meta_alerts(self, pid, folder, data):
        """Zadania właściciela z progów karty (najwyżej jedno na reklamę na tydzień); zwraca tytuły nowych zadań."""
        whole = self.ads(pid)
        rows = (whole.get("meta") or {}).get("rows") or []
        if not rows:
            return []
        t1, t2, t3 = self.limits(self.card_meta(folder).get("meta progi"), META_LIMITS)
        today = self.now().date()
        week = (today - datetime.timedelta(days=7)).isoformat()
        last7 = (whole.get("meta") or {}).get("last7") or {}
        by = {}
        for r in rows:
            by.setdefault(r["kod"] or r["nazwa"], []).append(r)
        sent = whole.setdefault("alerty", {})
        made = []
        for code, L in sorted(by.items()):
            last = sent.get("meta|" + code)
            if last and last > (today - datetime.timedelta(days=ALERT_DAYS)).isoformat():
                continue
            spend, conv = sum(r["wydano"] for r in L), sum(r["rozmowy"] for r in L)
            W = [r for r in L if r["data"] >= week]
            s7, c7 = sum(r["wydano"] for r in W), sum(r["rozmowy"] for r in W)
            freq = max([last7.get(r["ad"], {}).get("czestotliwosc", 0) for r in W] or [0])
            title = None
            if t1 is not None and spend >= t1 and conv == 0:
                title, goal = "Wyłącz reklamę %s: 0 rozmów za %s zł" % (code, fmt(t1)), \
                    "reklama %s wydała %s zł i nie dała rozmowy; wyłącz ją w Menedżerze reklam" % (code, fmt(spend))
            elif t2 is not None and c7 and min(r["data"] for r in L) <= week and s7 / c7 > t2:
                title, goal = "Wymień reklamę %s" % code, \
                    "koszt rozmowy %s zł przez 7 dni (próg %s zł); przygotuj nową wersję" % (fmt(s7 / c7), fmt(t2))
            elif t3 is not None and freq > t3:
                title, goal = "Odśwież grafikę %s" % code, \
                    "częstotliwość %s w ostatnich 7 dniach (próg %s); ludzie widzą tę samą grafikę za często" % (fmt(freq), fmt(t3))
            if title and self.owner_task(pid, folder, data, title, goal):
                sent["meta|" + code] = today.isoformat()
                made.append(title)
        self._write_json(self.ads_file(pid), whole)
        return made

    def owner_task(self, pid, folder, data, title, goal, minutes=5):
        """Zadanie „kto: ty” na dziś w ZADANIA.md, przypisane polem kampania: do kampanii w toku. False przy błędzie.
        Projekt w projekt.QUIET_STATES (wstrzymany, wyłączony, backlog) i jego części: bez zadania (False; alert nie
        jest zapamiętany jako wysłany, wraca po wznowieniu)."""
        if pid in stan_projektu.quiet_ids(data.get("projects"), self.projekt.QUIET_STATES):
            return False
        camp = next((c for c in data.get("campaigns") or [] if c.get("project") == pid and c.get("state") == "active"), None)
        today = self.now().date().isoformat()
        try:
            with self.write_lock:
                read = lambda: self.projekt.read_project(folder, pid)["tasks"]
                if any(t["title"] == title and t["state"] not in ("done", "cancelled") for t in read()):
                    return False
                self.projekt.add_task(folder, title)
                t = next(x for x in read() if x["title"] == title and x["file"] == "ZADANIA.md")
                self.projekt.update_task(folder, t["file"], t["line"], title,
                                         {"executor": "ty", "date": today, "minutes": minutes})
                if camp:
                    path = os.path.join(folder, "ZADANIA.md")
                    lines = self.projekt.read(path).split("\n")
                    lines[t["line"] - 1] = lines[t["line"] - 1].rstrip() + " | kampania: " + camp["file"]
                    self.projekt.write_atomic(path, "\n".join(lines))
                self.projekt.set_detail(folder, t["file"], t["line"], title, "cel", goal[:300])
            return True
        except (ValueError, OSError, StopIteration):
            return False

    # ---------- etap 4: widok Wyniki ----------
    def period(self, data, pid, okres, kampania):
        """(od, do, kampania albo None) dla filtra: okres 7, 30 albo start; kampania zawęża do swoich dat."""
        today = self.now().date()
        until = today.isoformat()
        camp = next((c for c in data.get("campaigns") or [] if c.get("id") == kampania and c.get("project") == pid), None)
        if okres == "7":
            since = (today - datetime.timedelta(days=6)).isoformat()
        elif okres == "30":
            since = (today - datetime.timedelta(days=29)).isoformat()
        else:
            since = (camp or {}).get("start") or self.campaign_start(data, pid) or ""
        if camp:
            since = max(since, camp.get("start") or "")
            until = min(until, camp.get("end") or until)
        return since, until, camp

    def report(self, pid, okres="30", kampania="", data=None, index=None):
        """Wiersze widoku Wyniki: posty (etap 2), reklamy Meta (etap 3) i Google Ads (etap 5) z klientami (etap 1)."""
        if data is None:
            data, index = self.load_projects(resolve=False)
        since, until, camp = self.period(data, pid, okres, kampania)
        inr = lambda d: klienci.in_range(d or "", since, until)
        rows = {}

        def row(code, **kw):
            key = code.lower()
            r = rows.get(key)
            if not r:
                r = rows[key] = {"kod": code, "tytul": "", "data": "", "kanal": "", "rodzaj": "", "link": "", "zadanie": "",
                                 "miniatura": "", "zasieg": 0, "wyswietlenia": 0, "interakcje": 0, "wydano": 0.0,
                                 "rozmowy": 0, "zapytania": 0, "umowieni": 0, "wykonane": 0, "przychod": 0.0}
            for k, v in kw.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool) and k in r and isinstance(r[k], (int, float)):
                    r[k] += v
                elif v and not r.get(k):
                    r[k] = v
            return r

        for t in data.get("tasks") or []:
            day = str(t.get("date") or "")[:10]
            if t.get("project") != pid or t.get("kind") != "publikacja" or t.get("state") != "done" or not inr(day):
                continue
            if t.get("row") == "reklama":
                continue                      # reklama z harmonogramu: wynik z Meta albo Google Ads niżej, nie post
            if camp and t.get("campaign") != camp["id"]:
                continue
            rec = (self.organic_record(t, day, index or {}).get("kanaly") or {}) if index is not None else {}
            nums = [c.get("liczby") or {} for c in rec.values()]
            d = t.get("detail") or {}
            views = sum(n.get("wyswietlenia") or 0 for n in nums) or (d.get("views") or 0)
            pf = self.post_folder(pid, day, index, tid=t.get("id", "")) if self.post_folder and index is not None else None
            img = bool(pf and any(os.path.isfile(os.path.join(pf, n)) for n in ("grafika.png", "grafika.jpg")))
            row(post_code(t), tytul=t["title"], data=day, kanal=t.get("channel") or "", rodzaj="post",
                link=str(d.get("link") or "") or next((c.get("link") for c in rec.values() if c.get("link")), ""),
                zadanie=t.get("id", ""), miniatura="/api/post/grafika?project=%s&date=%s" % (pid, day) if img else "",
                zasieg=sum(n.get("zasieg") or 0 for n in nums), wyswietlenia=views,
                interakcje=sum(n.get("interakcje") or 0 for n in nums) or (d.get("clicks") or 0))
        ads = self.ads(pid)
        no_code = {}
        linked = self.linked_ads(pid, data)
        for r in (ads.get("meta") or {}).get("rows") or []:
            if not inr(r["data"]):
                continue
            lt = linked.get(str(r.get("ad") or ""))
            if lt:                            # pozycja osi połączona z tą reklamą: kod pozycji (albo nazwa reklamy)
                row(ad_task_code(lt) or "Meta · %s" % r["nazwa"][:60], tytul=r["nazwa"], data=r["data"], kanal="Meta",
                    rodzaj="reklama", zadanie=lt.get("id", ""), wydano=r["wydano"], rozmowy=r["rozmowy"], zasieg=r["zasieg"],
                    wyswietlenia=r["wyswietlenia"], interakcje=r["klikniecia"])
                continue
            if not r["kod"]:
                no_code[r["nazwa"]] = no_code.get(r["nazwa"], 0) + r["wydano"]
            row(r["kod"] or "Meta · bez kodu", tytul=r["nazwa"] if r["kod"] else "Reklamy bez kodu w nazwie", data=r["data"],
                kanal="Meta", rodzaj="reklama", wydano=r["wydano"], rozmowy=r["rozmowy"], zasieg=r["zasieg"],
                wyswietlenia=r["wyswietlenia"], interakcje=r["klikniecia"])
        for r in (ads.get("google") or {}).get("rows") or []:
            if inr(r["data"]):
                row(google_code(r), tytul=r.get("kampania", ""), data=r["data"], kanal="Google Ads", rodzaj="reklama",
                    wydano=r["koszt"], rozmowy=r["konwersje"], wyswietlenia=r["wyswietlenia"], interakcje=r["klikniecia"])
        # dzień wiersza: najwcześniejszy (row() zostawia pierwszą wartość, reklamy idą po dniach rosnąco)
        rest = {"zapytania": 0, "umowieni": 0, "wykonane": 0, "przychod": 0.0}
        google = [r for r in rows.values() if r["kanal"] == "Google Ads"]
        for e in self.klienci.entries(pid):
            if not inr(e.get("data")):
                continue
            key = (e.get("kod") or "").strip().lower()
            r = rows.get(key)
            if not r and e.get("zrodlo") == "Google Ads" and len(google) == 1:
                r = google[0]              # jedna kampania Google: klient z Google Ads bez kodu należy do niej
            target = r if r else rest
            target["zapytania"] += 1
            target["umowieni"] += 1 if e.get("umowiony") else 0
            target["wykonane"] += 1 if e.get("wykonane") else 0
            target["przychod"] += e.get("wykonane") or 0
        for r in rows.values():
            if r["rodzaj"] == "post":
                r["rozmowy"] = r["zapytania"]          # organiczne: rozmowy = zapytania z kodem posta
            derive(r)
        L = sorted(rows.values(), key=lambda r: (-r["przychod"], r["kosztKlienta"] if r["kosztKlienta"] is not None else 1e12,
                                                 r["data"]))
        total = {k: round(sum(r[k] for r in L) + rest.get(k, 0), 2) for k in ("wydano", "zapytania", "umowieni", "wykonane", "przychod")}
        total["rozmowy"] = sum(r["rozmowy"] for r in L)
        derive(total)
        conn = self.connections().get(pid, {}) if self._pub() else {}
        return {"since": since, "until": until, "campaign": camp["id"] if camp else "", "rows": L, "sum": total,
                "bezKodu": [{"nazwa": k, "wydano": round(v, 2)} for k, v in sorted(no_code.items())],
                "bezKoduKlienci": {k: round(v, 2) for k, v in rest.items()},
                "polaczenia": {"meta": bool(conn.get("metaAct")), "google": bool((conn.get("google") or {}).get("klient")),
                               "metaError": (ads.get("meta") or {}).get("error", ""),
                               "metaSync": (ads.get("meta") or {}).get("syncedAt", ""),
                               "googleAt": (ads.get("google") or {}).get("receivedAt", "")},
                "campaigns": [{"id": c["id"], "name": c["name"]} for c in data.get("campaigns") or [] if c.get("project") == pid]}

    def history(self, pid, code):
        """Dzienny wydatek i rozmowy reklamy (kod) z Meta i Google Ads."""
        ads, days = self.ads(pid), {}
        want = str(code or "").strip().lower()
        for r in (ads.get("meta") or {}).get("rows") or []:
            if (r["kod"] or "Meta · bez kodu").lower() == want:
                d = days.setdefault(r["data"], {"data": r["data"], "wydano": 0.0, "rozmowy": 0, "wyswietlenia": 0})
                d["wydano"] += r["wydano"]
                d["rozmowy"] += r["rozmowy"]
                d["wyswietlenia"] += int(r.get("wyswietlenia") or 0)
        for r in (ads.get("google") or {}).get("rows") or []:
            if google_code(r).lower() == want:
                d = days.setdefault(r["data"], {"data": r["data"], "wydano": 0.0, "rozmowy": 0, "wyswietlenia": 0})
                d["wydano"] += r["koszt"]
                d["rozmowy"] += r["konwersje"]
                d["wyswietlenia"] += int(r.get("wyswietlenia") or 0)
        return [dict(d, wydano=round(d["wydano"], 2)) for _, d in sorted(days.items())]

    def month(self, pid):
        """Przychód z marketingu w tym miesiącu i wydatek na reklamy (Meta + Google) — liczba na Przeglądzie."""
        first = self.now().date().replace(day=1).isoformat()
        rev = sum(e.get("wykonane") or 0 for e in self.klienci.entries(pid) if (e.get("data") or "") >= first)
        ads = self.ads(pid)
        spend = sum(r["wydano"] for r in (ads.get("meta") or {}).get("rows") or [] if r["data"] >= first) + \
            sum(r["koszt"] for r in (ads.get("google") or {}).get("rows") or [] if r["data"] >= first)
        return {"przychod": round(rev, 2), "wydatek": round(spend, 2)}

    def connection_status(self):
        """Połączenia projektów dla /api/data (bez kluczy i tokenów): konto reklamowe, ostatni odczyt, błąd."""
        out = {}
        for pid, c in (self.connections() if self._pub() else {}).items():
            ads = self.ads(pid) if c.get("metaAct") or c.get("google") else {}
            m, g = ads.get("meta") or {}, ads.get("google") or {}
            gc = c.get("google") or {}
            out[pid] = {"metaAct": c.get("metaAct", ""), "metaLogin": c.get("metaLogin", ""), "metaSync": m.get("syncedAt", ""), "metaError": m.get("error", ""),
                        "linkedin": c.get("linkedin") or {}, "tiktok": c.get("tiktok") or {}, "kanaly": c.get("kanaly") if isinstance(c.get("kanaly"), list) else None,
                        "google": {"klient": gc.get("klient", ""), "login": gc.get("login", ""),
                                   "blad": gc.get("blad", ""), "klucz": bool(gc.get("keyHash")),
                                   "kluczOd": gc.get("keyAt", ""), "ostatnio": g.get("receivedAt", "")}}
        return out

    OWNER_TASKS = {
        "meta": ("Meta: token użytkownika systemowego dla panelu",
                 "w Ustawieniach firmy dodaj użytkownika systemowego, daj mu dostęp do konta reklamowego i stron, "
                 "wygeneruj token (nie wygasa) z ads_read, read_insights, instagram_manage_insights i wklej w "
                 "Marketing → Kanały publikacji → Konto reklamowe Meta"),
        "linkedin": ("LinkedIn: wniosek o Community Management API",
                     "w portalu deweloperów LinkedIn (aplikacja panelu → Products) poproś o Community Management API; "
                     "po zgodzie ustaw w połączeniach projektu „przyznany”"),
        "google": ("Google Ads: wklej skrypt z panelu i ustaw „codziennie”",
                   "w połączeniach projektu „Pokaż skrypt”, w Google Ads Narzędzia → Działania zbiorcze → Skrypty → +, "
                   "wklej, autoryzuj, „Podgląd”, potem harmonogram codziennie"),
    }

    def owner_tasks(self, pid, kind):
        """Zadanie właściciela przy dodaniu połączenia (raz na projekt i rodzaj), gdy krok nie jest jeszcze zrobiony."""
        if kind == "meta" and self.meta_status()["connected"]:
            return False
        conns = self.connections()
        c = conns.setdefault(pid, {})
        if kind in (c.get("zadania") or []):
            return False
        data, index = self.load_projects(resolve=False)
        title, goal = self.OWNER_TASKS[kind]
        if pid in index and self.owner_task(pid, index[pid], data, title, goal, minutes=15):
            c.setdefault("zadania", []).append(kind)
            self._save_connections(conns)
            return True
        return False

    # ---------- etap 2: posty organiczne (Facebook, Instagram) ----------
    def organic_targets(self, data):
        """[(publikacja, dzień, {kanał: (link, opublikowano)})]: publikacje z linkiem z publikatora albo z pola link:."""
        pub = self._pub()
        st = pub._read("stan.json", {}) if pub else {}
        out = []
        for t in data.get("tasks") or []:
            if t.get("kind") != "publikacja" or t.get("state") == "cancelled":
                continue
            day = str(t.get("date") or "")[:10]
            if not re.match(r"^\d{4}-\d\d-\d\d$", day):
                continue
            links = {}
            for ch, v in publikacja.pub_state(st, t, data.get("tasks") or ()).items():
                if isinstance(v, dict) and v.get("ok") and str(v.get("link") or "").startswith("https://"):
                    name = "instagram" if ch == "instagram" else "facebook" if ch in ("facebook", "reels") else ""
                    if name and name not in links:
                        links[name] = (v["link"], str(v.get("at") or ""))
            link = str((t.get("detail") or {}).get("link") or "")
            if meta.ad_link_id(link):
                link = ""                                   # połączona reklama Meta: wyniki z Marketing API, nie z posta
            for name, host in (("facebook", "facebook.com/"), ("instagram", "instagram.com/"), ("linkedin", "linkedin.com/")):
                if name not in links and host in link:
                    links[name] = (link, "")
            if links:
                out.append((t, day, links))
        return out

    def _org_file(self, t, day, index):
        """(ścieżka, klucz): wyniki.json w folderze posta, a bez folderu plik projektu w katalogu reklam."""
        pf = self.post_folder(t["project"], day, index, tid=t.get("id", "")) if self.post_folder else None
        if pf:
            return os.path.join(pf, "wyniki.json"), None
        return self._ads_path("organiczne-%s.json" % t["project"]), "%s|%s" % (day, t["title"])

    def organic_record(self, t, day, index):
        path, key = self._org_file(t, day, index)
        d = self._read_json(path, {})
        return (d.get(key) if key else d) or {}

    def organic_tick(self, data, index, only=""):
        """Odczyt postów połączonych z API; only: id jednej publikacji (od razu po połączeniu, bez czekania na pętlę)."""
        pub = self._pub()
        if not pub:
            return
        fb = pub._read("facebook.json", {})
        li = pub._read("linkedin.json", {})
        conns = self.connections()
        now = self.now()
        st = self.state()
        bad = set(st.get("badMetrics") or [])
        perm = dict(st.get("perm") or {})
        for t, day, links in self.organic_targets(data):
            if only and t.get("id") != only:
                continue
            page = pub._page(t["project"])
            lic = (conns.get(t["project"]) or {}).get("linkedin") or {}
            li_ok = bool(li.get("token") and lic.get("rodzaj") == "organizacja" and lic.get("organizacja")
                         and lic.get("wniosek") == "przyznany")
            links = {ch: v for ch, v in links.items() if (page if ch != "linkedin" else li_ok)}
            used = (conns.get(t["project"]) or {}).get("kanaly")
            if isinstance(used, list) and used:
                links = {ch: v for ch, v in links.items() if ch in used}
            if not links:
                continue                      # bez połączenia: wpis ręczny jak dotąd
            path, key = self._org_file(t, day, index)
            whole = self._read_json(path, {})
            rec = (whole.get(key) if key else whole) or {}
            chans = rec.setdefault("kanaly", {})
            changed = False
            for ch, (link, at) in links.items():
                conn = str(li.get("expiresAt") or "") if ch == "linkedin" else str(fb.get("at") or "")
                try:
                    published = datetime.datetime.fromisoformat(at) if at else datetime.datetime.fromisoformat(day + "T09:00")
                except ValueError:
                    published = datetime.datetime.fromisoformat(day + "T09:00")
                age = now - published
                if age > datetime.timedelta(days=ORG_DAYS) or age < datetime.timedelta(0):
                    continue
                r = chans.setdefault(ch, {})
                if r.get("link") != link:
                    r.clear()
                    r["link"] = link
                if r.get("stop") and r.get("conn") == conn and not _transient(r.get("error")):
                    continue                                    # błąd: bez ponawiania do ponownego połączenia
                fast = age < datetime.timedelta(days=ORG_FAST_DAYS)
                if fast and r.get("at") and not r.get("stop") and not ORG_HOURS[0] <= now.hour < ORG_HOURS[1]:
                    continue                                    # noc: następny odczyt od 8:00
                every = datetime.timedelta(hours=ORG_FAST_HOURS if fast else 24)
                last = r.get("at")
                if last and not r.get("stop"):
                    try:
                        if now - datetime.datetime.fromisoformat(last) < every - datetime.timedelta(minutes=5):
                            continue
                    except ValueError:
                        pass
                stamp = now.isoformat(timespec="seconds")
                try:
                    if ch == "linkedin":
                        tok = (self.konta.token_for("linkedin", lic.get("login")) if self.konta and lic.get("login")
                               else None) or li["token"]
                        known, nums = self.read_linkedin(tok, lic["organizacja"], link)
                    else:
                        reader = meta.read_instagram if ch == "instagram" else meta.read_facebook
                        known, nums = reader(page, link, {"kind": r.get("kind"), "id": r.get("id"), "reels": r.get("reels")}
                                             if r.get("id") else {}, bad, self.http)
                    r.update(known)
                    r.update({"at": stamp, "liczby": nums, "error": "", "stop": False})
                    reads = r.setdefault("odczyty", [])
                    before = (r.get("postep") or {}).get("stan", "")
                    d, stan = progress(reads[-1] if reads else None, nums, age)
                    reads.append(dict(nums, at=stamp))
                    del r["odczyty"][:-ORG_READS]
                    if stan:
                        r["postep"] = {"przyrost": d, "stan": stan, "od": reads[-2]["at"] if len(reads) > 1 else ""}
                        if stan == "stoi" and before == "stoi" and age < datetime.timedelta(days=1) \
                                and not r.get("postepAlarm"):
                            r["postepAlarm"] = stamp            # jedno powiadomienie na kanał posta
                            self.notify("Post stoi: %s (%s): %s wyświetleń, bez przyrostu od ostatnich odczytów"
                                        % (t["title"], ch, nums.get("wyswietlenia")), "#marketing?z=" + t["id"])
                    perm.pop(ch, None)
                except ApiError as e:
                    if getattr(e, "transient", False):  # kod 1, 2: następny cykl spróbuje znowu, bez powiadomienia
                        r.update({"at": stamp, "error": str(e)[:300], "stop": False, "conn": conn})
                        changed = True
                        continue
                    first = not r.get("stop")
                    r.update({"at": stamp, "error": str(e)[:300], "stop": True, "conn": conn})
                    if isinstance(e, meta.PermError):
                        perm[ch] = str(e)[:200]
                    if first:
                        self.notify("Nie odczytano wyników: %s (%s): %s" % (t["title"], ch, str(e)[:160]),
                                    "#marketing?z=" + t["id"])
                changed = True
            if not changed:
                continue
            if key:
                whole[key] = rec
                self._write_json(path, whole)
            else:
                self._write_json(path, rec, private=False)
            self._write_counts(t, index, chans)
        st.update(badMetrics=sorted(bad), perm=perm)
        self._save_state(st)

    def _write_counts(self, t, index, chans):
        """Najnowsze liczby w wierszu publikacji: wyświetlenia (suma kanałów) i kliknięcia (Facebook)."""
        nums = [c.get("liczby") or {} for c in chans.values() if not c.get("error")]
        views = [n["wyswietlenia"] for n in nums if isinstance(n.get("wyswietlenia"), (int, float))]
        clicks = [n["klikniecia"] for n in nums if isinstance(n.get("klikniecia"), (int, float))]
        detail = t.get("detail") or {}
        folder = index.get(t["project"])
        if not folder:
            return
        with self.write_lock:
            for key, field, vals in (("wyświetlenia", "views", views), ("kliknięcia", "clicks", clicks)):
                if vals and detail.get(field) != int(sum(vals)):
                    self.projekt.set_detail(folder, t["file"], t["line"], t["title"], key, str(int(sum(vals))))

    # ---------- odbiorcy i polecana pora (odbiorcy.py) ----------
    def audience_file(self, pid):
        return self._ads_path("odbiorcy-%s.json" % pid)

    def audience(self, pid):
        return self._read_json(self.audience_file(pid), {})

    def audience_tick(self, data, index, force=False):
        """Raz na dobę od META_HOUR: odbiorcy każdego projektu ze stroną połączoną w publikacji (tylko odczyt).
        Błąd przejściowy (kod 1, 2): bez zapisu dnia, ponowna próba najwcześniej po godzinie. Brak uprawnienia:
        opis w pliku, następna próba jutro."""
        pub = self._pub()
        if not pub:
            return
        now = self.now()
        today = now.date().isoformat()
        if not force and now.hour < META_HOUR:
            return
        st = self.state()
        done = dict(st.get("odbiorcy") or {})
        changed = False
        for page in pub._read("facebook.json", {}).get("pages") or []:
            pid = page.get("project")
            if not pid or pid not in index or not page.get("token") or not page.get("id"):
                continue
            mark = str(done.get(pid) or "")
            if not force and (mark == today or (mark.startswith("ponow ") and mark[6:] > now.isoformat(timespec="seconds"))):
                continue
            old = self.audience(pid)
            try:
                rec = odbiorcy.read_account(page, self.http, now)
                done[pid] = today
            except Exception as e:  # noqa: BLE001  (odbiorcy nie mogą zatrzymać odczytu wyników)
                if not isinstance(e, ApiError):
                    e = ApiError("błąd odczytu: %s" % type(e).__name__)
                rec = dict(old, blad=str(e)[:200], bladAt=now.isoformat(timespec="seconds"))
                if getattr(e, "transient", False):
                    done[pid] = "ponow " + (now + datetime.timedelta(hours=1)).isoformat(timespec="seconds")
                else:
                    done[pid] = today
                    if isinstance(e, meta.PermError):
                        rec["uprawnienia"] = True
            try:
                odbiorcy.write_json(self.audience_file(pid), rec)
            except OSError:
                pass
            changed = True
        if changed:
            st = self.state()
            st["odbiorcy"] = done
            self._save_state(st)
            self._pora = {}

    def own_samples(self, pid, data, index):
        """(próbki publikacji projektu z godziną i zasięgiem po ok. 24 h, liczba wysłanych publikacji)."""
        import wyslane
        out, sent = [], 0
        for t in data.get("tasks") or []:
            if t.get("project") != pid or t.get("kind") != "publikacja" or t.get("state") == "cancelled":
                continue
            day = str(t.get("date") or "")[:10]
            pf = self.post_folder(pid, day, index, tid=t.get("id", "")) if self.post_folder else None
            w = wyslane.read(pf) if pf else None
            if not w:
                continue
            sent += 1
            s = odbiorcy.sample(w, self._read_json(os.path.join(pf, "wyniki.json"), {}))
            if s:
                out.append(dict(s, tytul=str(t.get("title") or "")[:120]))
        return out, sent

    def pora(self, data, index):
        """Polecana pora dla projektów z publikacjami: {pid: {"0".."6": {rodzaj: …}}}; liczona najwyżej co 10 min."""
        now = self.now()
        P = self._pora
        # plan, publikacja albo anulowanie zmienia wiersz: pora liczy się od nowa od razu (licznik testu pory)
        sig = tuple(sorted((str(t.get("id")), str((t.get("detail") or {}).get("scheduled") or ""), str(t.get("state")))
                           for t in data.get("tasks") or [] if t.get("kind") == "publikacja"))
        if (P.get("at") and now - P["at"] < datetime.timedelta(minutes=10) and P.get("day") == now.date()
                and P.get("sig") == sig):
            return P["data"]
        out = {}
        pids = sorted({t.get("project") for t in data.get("tasks") or [] if t.get("kind") == "publikacja"} - {None})
        for pid in pids:
            if pid not in index:
                continue
            samples, sent = self.own_samples(pid, data, index)
            out[pid] = odbiorcy.recommend(self.audience(pid), odbiorcy.own_stats(samples), sent)
        self._pora = {"at": now, "day": now.date(), "sig": sig, "data": out}
        return out

    def audience_view(self, pid, data, index):
        """GET /api/odbiorcy: odczyt z Meta, własne publikacje wg pory, polecane pory i 3 najlepsze."""
        pub = self._pub()
        page = pub._page(pid) if pub else None
        aud = self.audience(pid)
        samples, sent = self.own_samples(pid, data, index)
        own = odbiorcy.own_stats(samples)
        return {"polaczone": bool(page), "instagram": bool(page and (page.get("ig") or {}).get("id")),
                "strona": str((page or {}).get("name") or ""), "odbiorcy": aud, "wlasne": own,
                "polecane": odbiorcy.recommend(aud, own, sent), "najlepsze": odbiorcy.top_times(aud, own),
                "wyslane": sent, "testCo": odbiorcy.TEST_EVERY}

    # ---------- pomocnicze ----------
    def _project(self, pid):
        """(projekt z danych, folder) albo (None, None)."""
        data, index = self.load_projects(resolve=False)
        pid = str(pid or "")
        p = next((x for x in data.get("projects") or [] if x.get("id") == pid), None)
        return (p, index.get(pid)) if p and index.get(pid) else (None, None)

    @staticmethod
    def campaign_start(data, pid):
        """Start kampanii projektu: najwcześniejszy start: kampanii w toku albo zakończonej, inaczej ""."""
        days = [c.get("start") for c in data.get("campaigns") or []
                if c.get("project") == pid and c.get("start") and c.get("state") in ("active", "done")]
        return min(days) if days else ""

    # ---------- /api/data ----------
    def annotate(self, out):
        """Licznik kampanii z miernikiem „zapytania z reklam” z dziennika klientów (zamiast ręcznego licznika)."""
        cache = {}
        for c in out.get("campaigns") or []:
            if _norm_metric(c.get("metric")) != klienci.METRIC:
                continue
            pid = c.get("project")
            if pid not in cache:
                cache[pid] = self.klienci.entries(pid)
            n = klienci.ad_inquiries(cache[pid], c.get("start") or "", c.get("end") or "")
            c.setdefault("counters", {})[klienci.METRIC] = n
            c["counterMetric"] = klienci.METRIC
            manual = c.get("resultManual")
            c["result"] = n if manual is None else max(manual, n)
        st = self.state()
        out["wyniki"] = {"perm": st.get("perm") or {}, "meta": self.meta_status() if self._pub() else None,
                         "projects": self.connection_status(), "month": {},
                         "konta": self.konta.status() if self.konta and self._pub() else None}
        for p in out.get("projects") or []:
            pid = p.get("id")
            if pid and (os.path.isfile(self.klienci._path(pid)) or os.path.isfile(self.ads_file(pid))):
                out["wyniki"]["month"][pid] = self.month(pid)
        # publikacje z automatycznym odczytem: kiedy i czy z błędem (bez liczb: te są w wierszu publikacji)
        _, index = self.load_projects(resolve=False)
        for t, day, _links in self.organic_targets(out):
            rec = self.organic_record(t, day, index).get("kanaly") or {}
            if rec:
                t["auto"] = {ch: {"at": r.get("at", ""), "error": r.get("error", "")} for ch, r in rec.items()}
        try:
            out["pora"] = self.pora(out, index)
        except Exception:  # noqa: BLE001  (polecana pora nie może zatrzymać /api/data)
            out["pora"] = {}

    # ---------- API ----------
    def timeline(self, pid, data, index, fresh=""):
        """Oś publikacji (widok Marketing): odczyty postów z API po kanałach i wyniki reklam po kodzie.
        {"posty": {id zadania: {kanał: {link, error, liczby, odczyty}}}, "reklamy": {kod małymi: {sumy, dni}}}
        fresh: id pozycji właśnie połączonej z postem albo reklamą: jej wyniki panel czyta z API od razu (tylko odczyt)."""
        force = ""
        if fresh:
            t = next((x for x in data.get("tasks") or [] if x.get("id") == fresh and x.get("project") == pid), None)
            aid = meta.ad_link_id((t.get("detail") or {}).get("link")) if t else ""
            if aid:
                force = aid
            elif t and index is not None:
                try:
                    self.organic_tick(data, index, only=fresh)
                except ApiError:
                    pass
        posts = {}
        for t in data.get("tasks") or []:
            if t.get("project") != pid or t.get("kind") != "publikacja" or t.get("state") == "cancelled":
                continue
            day = str(t.get("date") or "")[:10]
            if not re.match(r"^\d{4}-\d\d-\d\d$", day):
                continue
            chans = (self.organic_record(t, day, index or {}).get("kanaly") or {}) if index is not None else {}
            if chans:
                posts[t.get("id", "")] = {ch: {"link": c.get("link", ""), "error": c.get("error", ""), "at": c.get("at", ""),
                                               "liczby": c.get("liczby") or {},
                                               "odczyty": [{"at": o.get("at", ""), "wyswietlenia": o.get("wyswietlenia")}
                                                           for o in c.get("odczyty") or []]}
                                          for ch, c in chans.items()}
        ads, out = self.ads(pid), {}
        for r in (ads.get("meta") or {}).get("rows") or []:
            if r.get("kod"):
                a = out.setdefault(r["kod"].lower(), {"zrodlo": "meta", "wyswietlenia": 0, "zasieg": 0, "wydano": 0.0, "rozmowy": 0})
                a["wyswietlenia"] += int(r.get("wyswietlenia") or 0)
                a["zasieg"] += int(r.get("zasieg") or 0)
                a["wydano"] += r.get("wydano") or 0
                a["rozmowy"] += r.get("rozmowy") or 0
        for r in (ads.get("google") or {}).get("rows") or []:
            k = google_code(r).lower()
            if k:
                a = out.setdefault(k, {"zrodlo": "google", "wyswietlenia": 0, "zasieg": 0, "wydano": 0.0, "rozmowy": 0})
                a["wyswietlenia"] += int(r.get("wyswietlenia") or 0)
                a["wydano"] += r.get("koszt") or 0
                a["rozmowy"] += r.get("konwersje") or 0
        for k, a in out.items():
            a["wydano"] = round(a["wydano"], 2)
            a["dni"] = [{"data": d["data"], "wyswietlenia": d.get("wyswietlenia", 0)} for d in self.history(pid, k)]
        cards = os.path.dirname(os.path.realpath(os.path.join(index[pid], "KARTA.md"))) if index and index.get(pid) else ""
        last = {}
        for r in kontrola.read_reviews(cards) if cards else []:
            last["%s|%s" % (r["dzien"], r["tytul"])] = r["ocena"]
        return {"posty": posts, "reklamy": out, "reklamyId": self.linked_stats(pid, data, ads, force),
                "auto": self.auto_links(), "recenzje": last, "noweZdjecia": self.new_photos(pid, data, index, cards)}

    def new_photos(self, pid, data, index, cards):
        """Oś czasu: {id publikacji: [zdjęcie z Drive]} nowych zdjęć, które indeks Drive (drive_indeks) dołożył do
        posta tej publikacji (znaczek „nowe zdjęcie”)."""
        import drive_indeks
        if not cards or not self.post_folder:
            return {}
        by_folder = drive_indeks.photos_by_folder(cards)
        if not by_folder:
            return {}
        out = {}
        for t in data.get("tasks") or []:
            if t.get("project") != pid or t.get("kind") != "publikacja" or t.get("state") == "cancelled":
                continue
            try:
                folder = self.post_folder(pid, str(t.get("date") or "")[:10], index, t["id"])
            except (OSError, ValueError):
                folder = None
            rel = os.path.relpath(folder, cards).replace(os.sep, "/") if folder else ""
            if rel in by_folder:
                out[t["id"]] = sorted(by_folder[rel])
        return out

    # ---------- połączenie pozycji osi z istniejącą reklamą Meta (link Menedżera reklam w polu link:) ----------
    def linked_ads(self, pid, data):
        """{id reklamy: zadanie}: pozycje osi projektu z linkiem do reklamy w polu link: (pierwsza wygrywa)."""
        out = {}
        for t in data.get("tasks") or []:
            if t.get("project") == pid and t.get("state") != "cancelled":
                aid = meta.ad_link_id((t.get("detail") or {}).get("link"))
                if aid and aid not in out:
                    out[aid] = t
        return out

    def _meta_token(self, pid):
        """(konto act_… projektu, token z ads_read albo None) jak przy codziennym odczycie reklam."""
        pub = self._pub()
        conn = self.connections().get(pid) or {} if pub else {}
        act = conn.get("metaAct") or ""
        if not act:
            return "", None
        m = pub._read("meta-reklamy.json", {})
        token = (self.konta.token_for("meta", conn.get("metaLogin"), act) if self.konta else None) or m.get("token")
        return act, token

    def linked_stats(self, pid, data, ads=None, force=""):
        """{id reklamy: {nazwa, wyświetlenia, zasięg, wydano, rozmowy, kliknięcia, dni}} dla połączonych reklam.
        Z dziennych wierszy odczytu Meta; bez wierszy: jeden odczyt reklamy z API (cache AD_CACHE_HOURS)."""
        linked = self.linked_ads(pid, data)
        if not linked:
            return {}
        ads = self.ads(pid) if ads is None else ads
        out = {}
        for r in (ads.get("meta") or {}).get("rows") or []:
            aid = str(r.get("ad") or "")
            if aid not in linked:
                continue
            a = out.setdefault(aid, {"zrodlo": "meta", "nazwa": r.get("nazwa", ""), "wyswietlenia": 0, "zasieg": 0,
                                     "wydano": 0.0, "rozmowy": 0, "klikniecia": 0, "dni": {}})
            for k in ("wyswietlenia", "zasieg", "rozmowy", "klikniecia"):
                a[k] += int(r.get(k) or 0)
            a["wydano"] += r.get("wydano") or 0
            a["dni"][r["data"]] = a["dni"].get(r["data"], 0) + int(r.get("wyswietlenia") or 0)
        for a in out.values():
            a["wydano"] = round(a["wydano"], 2)
            a["dni"] = [{"data": d, "wyswietlenia": v} for d, v in sorted(a["dni"].items())]
        missing = [aid for aid in linked if aid not in out or aid == force]
        if missing:
            extra = self._ad_cache(pid, missing, force)
            for aid, a in extra.items():
                if aid in out:                      # dzienne wiersze zostają; z odczytu tylko stan reklamy
                    out[aid]["stan"] = a.get("stan", "")
                else:
                    out[aid] = a
        return out

    def _ad_cache(self, pid, ids, force=""):
        """Wyniki reklam bez dziennych wierszy: odczyt GET /<id reklamy> z insights, zapamiętany na AD_CACHE_HOURS
        (błąd na AD_ERROR_MIN). force: id reklamy czytanej od razu, bez pamięci (zaraz po połączeniu)."""
        path = self._ads_path("reklamy-polaczone.json")
        cache, now, changed, out = self._read_json(path, {}), self.now(), False, {}
        act, token = None, None
        for aid in ids:
            c = cache.get(aid) or {}
            fresh = False
            keep = datetime.timedelta(minutes=AD_ERROR_MIN) if c.get("error") else datetime.timedelta(hours=AD_CACHE_HOURS)
            try:
                fresh = aid != force and now - datetime.datetime.fromisoformat(c.get("at", "")) < keep
            except ValueError:
                pass
            if not fresh:
                if act is None:
                    act, token = self._meta_token(pid)
                if not token:
                    continue
                try:
                    c = dict(meta.ad_totals(aid, token, self.http), error="")
                except ApiError as e:
                    c = {"error": str(e)[:200]}
                c["at"] = now.isoformat(timespec="seconds")
                cache[aid], changed = c, True
            if c.get("error"):
                out[aid] = {"zrodlo": "meta", "nazwa": "", "error": c["error"], "dni": []}
            elif "nazwa" in c:
                out[aid] = dict({k: v for k, v in c.items() if k not in ("at", "error", "stan")}, zrodlo="meta", dni=[],
                                stan=c.get("stan", ""))
        if changed:
            self._write_json(path, cache)
        return out

    def api_ads(self, pid, auto=True):
        """Ostatnie reklamy konta reklamowego projektu (GET /act_…/ads, ads_read) do połączenia pozycji osi z reklamą."""
        if not self._pub():
            return 409, {"ok": False, "error": "Reklamy Meta działają w panelu na serwerze."}
        act, token = self._meta_token(pid)
        if not act:
            return 409, {"ok": False, "error": "Projekt nie ma przypisanego konta reklamowego Meta (Połączenia projektu → Meta)."}
        if not token:
            return 409, {"ok": False, "error": "Brak logowania Meta z dostępem do konta %s (ads_read). Zaloguj się w Połączeniach → Meta." % act}
        try:
            items = meta.ad_list(act, token, self.http, AD_LIST)
        except meta.PermError as e:
            return 409, {"ok": False, "error": "Meta: brak dostępu do reklam konta %s (ads_read): %s" % (act, str(e)[:160])}
        except ApiError as e:
            return 502, {"ok": False, "error": "Meta: %s" % str(e)[:200]}
        data, _ = self.load_projects(resolve=False)
        used = {aid: t.get("title", "") for aid, t in self.linked_ads(pid, data).items()}
        if auto and self.auto_link_ads(pid, items):
            data, _ = self.load_projects(resolve=False)
            used = {aid: t.get("title", "") for aid, t in self.linked_ads(pid, data).items()}
        for x in items:
            x["polaczona"] = used.get(x["id"], "")
        return 200, {"ok": True, "konto": act, "reklamy": items}

    def api_posts(self, pid, auto=True):
        """Ostatnie posty strony Facebook i konta Instagram projektu z API (do połączenia publikacji z postem)."""
        pub = self._pub()
        page = pub._page(pid) if pub else None
        if not page or not page.get("token"):
            return 409, {"ok": False, "error": "Projekt nie ma połączonej strony Facebook (Marketing → Kanały i studio)."}
        token, items, errs = page["token"], [], []
        perm = ("Facebook: aplikacja Meta panelu nie ma uprawnienia do odczytu postów strony (pages_read_user_content). "
                "Wklej link do posta poniżej albo dodaj to uprawnienie w aplikacji Meta i połącz Facebook ponownie.")
        fb_err = None
        for edge in ("published_posts", "posts", "feed"):          # różne uprawnienia: pierwsza, która odpowie
            try:
                d = meta.graph("%s/%s" % (page["id"], edge), {"fields": "permalink_url,created_time,message,full_picture",
                                                              "limit": 30, "access_token": token}, self.http)
            except ApiError as e:
                fb_err = e
                continue
            for p in d.get("data") or []:
                items.append({"kanal": "facebook", "link": p.get("permalink_url", ""), "data": str(p.get("created_time") or "")[:10],
                              "tekst": str(p.get("message") or "")[:140], "miniatura": p.get("full_picture", ""), "film": False})
            fb_err = None
            break
        if fb_err is not None:
            low = str(fb_err).lower()
            errs.append(perm if ("permission" in low or "(#10)" in low or "uprawnie" in low)
                        else "Facebook: %s" % str(fb_err)[:160])
        try:
            d = meta.graph("%s/videos" % page["id"], {"fields": "permalink_url,created_time,description,picture",
                                                       "limit": 20, "access_token": token}, self.http)
            for p in d.get("data") or []:
                link = str(p.get("permalink_url") or "")
                link = link if link.startswith("http") else "https://www.facebook.com" + link
                if not any(i["link"] == link for i in items):
                    items.append({"kanal": "facebook", "link": link, "data": str(p.get("created_time") or "")[:10],
                                  "tekst": str(p.get("description") or "")[:140], "miniatura": p.get("picture", ""), "film": True})
        except ApiError as e:
            if fb_err is None:                                       # ten sam brak uprawnienia: jeden komunikat
                errs.append("Facebook (filmy): %s" % str(e)[:160])
        ig = (page.get("ig") or {}).get("id")
        if ig:
            try:
                d = meta.graph("%s/media" % ig, {"fields": "permalink,timestamp,caption,media_type,thumbnail_url,media_url",
                                                  "limit": 30, "access_token": token}, self.http)
                for p in d.get("data") or []:
                    film = p.get("media_type") == "VIDEO"
                    items.append({"kanal": "instagram", "link": p.get("permalink", ""), "data": str(p.get("timestamp") or "")[:10],
                                  "tekst": str(p.get("caption") or "")[:140], "film": film,
                                  "miniatura": p.get("thumbnail_url") if film else p.get("media_url", "")})
            except ApiError as e:
                errs.append("Instagram: %s" % str(e)[:160])
        items = [i for i in items if str(i.get("link") or "").startswith("https://")]
        items.sort(key=lambda i: i["data"], reverse=True)
        if auto:
            self.auto_link_posts(pid, items)
        return 200, {"ok": True, "posty": items[:60], "bledy": errs}

    # ---------- automatyczne połączenie publikacji z postem i reklamą (link: jak ręczne, zapis w stanie wyników) ----------
    def _set_link(self, t, folder, link):
        with self.write_lock:
            ok = self.projekt.set_detail(folder, t["file"], t["line"], t["title"], "link", link)
        if ok:
            st = self.state()
            st.setdefault("autoLinks", {})[t["id"]] = link
            self._save_state(st)
        return ok

    def auto_links(self, pid=None):
        """{id publikacji: link} połączeń zrobionych automatycznie (okno pokazuje „połączono automatycznie”)."""
        return dict(self.state().get("autoLinks") or {})

    def _post_starts(self, t, day, index):
        """Początki tekstów posta z post.md (sekcje Facebook, Instagram, Reels i cały tekst), znormalizowane."""
        pf = self.post_folder(t["project"], day, index, tid=t.get("id", "")) if self.post_folder else None
        if not pf:
            return []
        try:
            with open(os.path.join(pf, "post.md"), encoding="utf-8", errors="replace") as f:
                raw = f.read(20000)
        except OSError:
            return []
        parts = re.split(r"\n## ", "\n" + raw)
        out = []
        for sec in parts[1:]:
            name, _, body = sec.partition("\n")
            if name.strip().lower() in ("alt", "linkedin", "tiktok"):
                continue
            body = re.sub(r"^#+ .*$", "", body, flags=re.M).replace("**", "")
            n = norm_text(body)
            if len(n) >= MATCH_MIN:
                out.append(n)
        return out

    def auto_link_posts(self, pid, items, data=None, index=None):
        """Publikacje bez linku łączy z postem z API, gdy początek tekstu z post.md zgadza się z tekstem posta
        (opis filmu przy Reels) i dzień różni się najwyżej o AUTO_DAYS. Łączy tylko pary jednoznaczne: publikacja ma
        jeden pasujący post, a post pasuje do jednej publikacji (posty dnia o podobnym tekście nie dostają cudzego
        posta). Film bez pliku filmu w folderze nie dostaje połączenia. Zwraca liczbę połączeń."""
        if data is None:
            data, index = self.load_projects(resolve=False)
        done = 0
        used = {str((t.get("detail") or {}).get("link") or "") for t in data.get("tasks") or []}
        cands = []
        for t in data.get("tasks") or []:
            if t.get("project") != pid or t.get("kind") != "publikacja" or t.get("state") == "cancelled":
                continue
            if t.get("row") == "reklama" or str((t.get("detail") or {}).get("link") or "").strip():
                continue
            day = str(t.get("date") or "")[:10]
            if not re.match(r"^\d{4}-\d\d-\d\d$", day):
                continue
            if scenariusz.is_film(t) and not self._has_film(t, day, index):
                continue
            starts = self._post_starts(t, day, index)
            if not starts:
                continue
            d0 = datetime.date.fromisoformat(day)
            hits = []
            for x in items:
                try:
                    dx = datetime.date.fromisoformat(str(x.get("data") or "")[:10])
                except ValueError:
                    continue
                if abs((dx - d0).days) > AUTO_DAYS or x.get("link") in used:
                    continue
                n = norm_text(x.get("tekst"))
                if len(n) >= MATCH_MIN and any(a[:MATCH_LEN].startswith(n[:MATCH_LEN]) or n[:MATCH_LEN].startswith(a[:MATCH_LEN])
                                               for a in starts):
                    hits.append(x)
            cands.append((t, hits))
        count = {}
        for _, hits in cands:
            for x in hits:
                count[x.get("link")] = count.get(x.get("link"), 0) + 1
        for t, hits in cands:
            if len(hits) != 1 or count.get(hits[0].get("link")) != 1:
                continue
            if index.get(pid) and self._set_link(t, index[pid], hits[0]["link"]):
                used.add(hits[0]["link"])
                done += 1
        return done

    def _has_film(self, t, day, index):
        """Czy folder posta publikacji ma plik filmu (film.mp4 i inne nazwy z publikacja.FILM_NAMES)."""
        pf = self.post_folder(t["project"], day, index, tid=t.get("id", "")) if self.post_folder else None
        return bool(pf and any(os.path.isfile(os.path.join(pf, n)) for n in publikacja.FILM_NAMES))

    def auto_link_ads(self, pid, items, data=None, index=None):
        """Pozycje „reklama Meta” bez linku łączy z reklamą konta, gdy w nazwie reklamy jest kod pozycji (S4, B1)
        i jest dokładnie jedna taka reklama. Zwraca liczbę połączeń."""
        if data is None:
            data, index = self.load_projects(resolve=False)
        used = set(self.linked_ads(pid, data))
        done = 0
        for t in data.get("tasks") or []:
            if t.get("project") != pid or t.get("state") == "cancelled" or t.get("row") != "reklama":
                continue
            if "google" in str(t.get("channel") or "").lower() or str((t.get("detail") or {}).get("link") or "").strip():
                continue
            code = ad_task_code(t)
            if not code:
                continue
            hits = [x for x in items if x.get("id") not in used and code in CODE.findall(str(x.get("nazwa") or ""))]
            if len(hits) == 1 and index.get(pid) and self._set_link(t, index[pid], hits[0]["link"]):
                used.add(hits[0]["id"])
                done += 1
        return done

    def auto_tick(self, data, index):
        """Raz dziennie: odczyt postów i reklam projektów (tylko GET) i automatyczne połączenia."""
        st = self.state()
        today = self.now().date().isoformat()
        if st.get("autoDay") == today or not self._pub():
            return
        pub = self._pub()
        pst = pub._read("stan.json", {})
        now = self.now().date()
        posts, ads = set(), set()
        for t in data.get("tasks") or []:
            if t.get("state") == "cancelled" or str((t.get("detail") or {}).get("link") or "").strip():
                continue
            if t.get("row") == "reklama":
                if ad_task_code(t) and "google" not in str(t.get("channel") or "").lower():
                    ads.add(t.get("project"))
                continue
            if t.get("kind") != "publikacja":
                continue
            st_pub = publikacja.pub_state(pst, t, data.get("tasks") or ())
            if any(isinstance(v, dict) and v.get("ok") for v in st_pub.values()):
                continue                                 # opublikowane przez panel: link jest w stanie publikatora
            try:
                d = datetime.date.fromisoformat(str(t.get("date") or "")[:10])
            except ValueError:
                continue
            if -AUTO_DAYS <= (now - d).days <= ORG_DAYS:
                posts.add(t.get("project"))
        for pid in list(index):
            if pid not in posts and pid not in ads:
                continue                                 # nic do połączenia: bez zapytań do Meta
            try:
                if pid in posts:
                    code, out = self.api_posts(pid, auto=False)
                    if code == 200:
                        self.auto_link_posts(pid, out["posty"], data, index)
                if pid in ads and self._meta_token(pid)[1]:
                    code, out = self.api_ads(pid, auto=False)
                    if code == 200:
                        self.auto_link_ads(pid, out["reklamy"], data, index)
            except Exception:  # noqa: BLE001  (automatyczne łączenie nie może zatrzymać odczytów wyników)
                continue
        st = self.state()
        st["autoDay"] = today
        self._save_state(st)

    def sent_versions(self, pid, data, index):
        """Oś czasu: {id publikacji: {stan, czas, v}} wysłanych postów (wyslane.json); v: wersja grafiki do miniatury."""
        import miniatury
        import wyslane
        out = {}
        if not self.post_folder:
            return out
        for t in data.get("tasks") or []:
            if t.get("project") != pid or not wyslane.task_state(t)[0]:
                continue
            try:
                folder = self.post_folder(pid, str(t.get("date") or "")[:10], index, t["id"])
            except (OSError, ValueError):
                folder = None
            d = wyslane.read(folder) if folder else None
            if d:
                img = os.path.join(folder, d.get("grafika") or "grafika.png")
                out[t["id"]] = {"stan": d.get("stan", ""), "czas": d.get("czas", ""),
                                "v": miniatury.tag(img) if d.get("grafika") else ""}
        return out

    def api_get(self, path, query):
        """GET: (kod, obiekt) albo None, gdy ścieżka nie należy do wyników."""
        one = lambda k: (query.get(k) or [""])[0]
        if path in ("/api/wyniki/os", "/api/wyniki/posty-api", "/api/wyniki/reklamy-api"):
            p, _ = self._project(one("project"))
            if not p:
                return 404, {"ok": False, "error": "Nie ma takiego projektu."}
            if path == "/api/wyniki/posty-api":
                return self.api_posts(p["id"])
            if path == "/api/wyniki/reklamy-api":
                return self.api_ads(p["id"])
            data, index = self.load_projects(resolve=False)
            return 200, dict(self.timeline(p["id"], data, index, one("odswiez")), ok=True,
                             wyslane=self.sent_versions(p["id"], data, index))
        if path in ("/api/wyniki", "/api/wyniki/historia"):
            p, _ = self._project(one("project"))
            if not p:
                return 404, {"ok": False, "error": "Nie ma takiego projektu."}
            if path == "/api/wyniki/historia":
                return 200, {"ok": True, "days": self.history(p["id"], one("kod"))}
            data, index = self.load_projects(resolve=False)
            return 200, dict(self.report(p["id"], one("okres") or "30", one("kampania"), data, index), ok=True)
        if path == "/api/odbiorcy":
            p, _ = self._project(one("project"))
            if not p:
                return 404, {"ok": False, "error": "Nie ma takiego projektu."}
            data, index = self.load_projects(resolve=False)
            return 200, dict(self.audience_view(p["id"], data, index), ok=True)
        if path == "/api/klienci":
            p, folder = self._project(one("project"))
            if not p:
                return 404, {"ok": False, "error": "Nie ma takiego projektu."}
            data, _ = self.load_projects(resolve=False)
            out = self.klienci.view(p["id"], self.campaign_start(data, p["id"]))
            out["codes"] = self.codes(p["id"], data)
            return 200, dict(out, ok=True)
        return None

    def codes(self, pid, data):
        """Kody do wyboru w formularzu klienta: kody z tytułów publikacji projektu (np. S1) i opublikowane posty."""
        out = []
        for t in data.get("tasks") or []:
            if t.get("project") != pid or t.get("kind") != "publikacja":
                continue
            code = post_code(t)
            if code and code not in (x[0] for x in out):
                out.append((code, t.get("title", "")[:80]))
        return [{"kod": k, "opis": d} for k, d in out][:200]

    def _with_project(self, body, fn):
        p, _ = self._project(body.get("project"))
        if not p:
            return 404, "Nie ma takiego projektu."
        return fn(p["id"])

    def post(self, path, body):
        """POST z WRITE_PATHS: (kod, błąd[, dane])."""
        return self.writes()[path](body)

    def writes(self):
        """POST: ścieżka -> funkcja(body) -> (kod, błąd[, dane])."""
        return {
            "/api/klienci/dodaj": lambda b: self._with_project(b, lambda pid: self.klienci.add(pid, b)),
            "/api/klienci/zmien": lambda b: self._with_project(b, lambda pid: self.klienci.update(pid, b)),
            "/api/klienci/import": lambda b: self._with_project(b, lambda pid: self.klienci.import_csv(pid, b.get("csv"))),
            "/api/wyniki/meta": self.connect_meta,
            "/api/wyniki/meta/odlacz": self.disconnect_meta,
            "/api/wyniki/meta/konto": self.meta_assign,
            "/api/wyniki/polaczenie": self.save_connection,
            "/api/wyniki/google/klucz": self.google_key,
            "/api/wyniki/google/uniewaznij": self.google_revoke,
            "/api/konta/start": lambda b: self.konta.start(b),
            "/api/konta/aplikacja": lambda b: self.konta.save_app(b),
            "/api/konta/odlacz": lambda b: self.konta.logout(b),
            "/api/konta/odswiez": lambda b: self.konta.refresh(b),
            "/api/konta/przypisz": self.assign_account,
        }

    # rozmiar ciała żądania dla ścieżek większych niż domyślne 4 KB
    BODY_LIMITS = {"/api/klienci/import": klienci.MAX_CSV + 4096}


WRITE_PATHS = ("/api/klienci/dodaj", "/api/klienci/zmien", "/api/klienci/import",
               "/api/wyniki/meta", "/api/wyniki/meta/odlacz", "/api/wyniki/meta/konto",
               "/api/wyniki/polaczenie", "/api/wyniki/google/klucz", "/api/wyniki/google/uniewaznij",
               "/api/konta/start", "/api/konta/aplikacja", "/api/konta/odlacz", "/api/konta/odswiez", "/api/konta/przypisz")


CHANNELS = ("facebook", "instagram", "linkedin", "tiktok")


def derive(r):
    """Koszt rozmowy, koszt klienta i przychód na 1 zł reklamy (None, gdy dzielnik 0)."""
    r["wydano"] = round(r["wydano"], 2)
    r["przychod"] = round(r["przychod"], 2)
    r["kosztRozmowy"] = round(r["wydano"] / r["rozmowy"], 2) if r["wydano"] and r["rozmowy"] else None
    r["kosztKlienta"] = round(r["wydano"] / r["wykonane"], 2) if r["wydano"] and r["wykonane"] else None
    r["zwrot"] = round(r["przychod"] / r["wydano"], 2) if r["wydano"] else None


def google_code(r):
    """Kod wiersza Google Ads: „G · <kampania>” (klient z dziennika z tym kodem łączy się z wydatkiem)."""
    return "G · %s" % (r.get("kampania") or "bez kampanii")


def fmt(v):
    """Liczba po polsku: 60 -> „60”, 41.5 -> „41,5”."""
    v = round(float(v), 2)
    return ("%d" % v if v == int(v) else ("%.2f" % v).rstrip("0")).replace(".", ",")

CODE = re.compile(r"(?<![A-Za-z0-9])([A-Z]{1,2}\d{1,2})(?![A-Za-z0-9])")
AUTO_DAYS = 2          # automatyczne połączenie z postem: dzień publikacji ±2
MATCH_MIN = 20         # najkrótszy porównywany początek tekstu (znaki po normalizacji)
MATCH_LEN = 60         # tyle znaków początku tekstu porównujemy


def norm_text(text):
    """Tekst do porównania: małe litery, bez znaków spoza liter i cyfr, pojedyncze spacje."""
    t = re.sub(r"[^\w]+", " ", str(text or "").lower(), flags=re.U)
    return re.sub(r"\s+", " ", t.replace("_", " ")).strip()


def ad_task_code(t):
    """Kod pozycji osi z tytułu (np. „Przygotuj reklamę S1 …” -> "S1") albo ""."""
    m = CODE.search(str((t or {}).get("title") or ""))
    return m.group(1) if m else ""


def post_code(t):
    """Kod publikacji: kod z tytułu (np. „Opublikuj post S1 „Drzwi””) albo „post DD.MM” z dnia publikacji."""
    m = CODE.search(str(t.get("title") or ""))
    if m:
        return m.group(1)
    day = str(t.get("date") or "")[:10]
    return "post %s.%s" % (day[8:10], day[5:7]) if re.match(r"^\d{4}-\d\d-\d\d$", day) else ""
