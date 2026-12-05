"""Odbiorcy i polecana pora publikacji (zlecenie właściciela 5.12).

Pierwsza grupa odbiorców Facebooka i Instagrama musi być aktywna, gdy post wychodzi: Meta pokazuje go najpierw części
obserwujących i dopiero przy zainteresowaniu kolejnym. Panel bierze więc godziny obserwujących danego konta i własne
wyniki projektu, nie ogólne porady.

1. read_account: odczyt z Graph API (tylko GET), raz na dobę na projekt z połączoną stroną (wyniki.Wyniki.audience_tick).
   Instagram: online_followers (godziny, ostatnie 30 dni), follower_demographics (wiek, płeć, miasto),
   engaged_audience_demographics (wiek, opcjonalnie), followers_count, dzienny zasięg konta (reach).
   Facebook: followers_count, page_follows, dzienny zasięg strony (page_total_media_view_unique).
   Godzin i demografii fanów strony API już nie podaje (page_fans_online, page_fans_gender_age, page_fans_city wycofane).
2. own_stats: własne publikacje projektu wg pory (wyslane.json, wyniki.json): zasięg ok. 24 h po publikacji.
3. recommend: polecana pora na dzień tygodnia i rodzaj (post, reels, story). Bez danych 19:00; co 5. publikacja
   „test pory” z inną godziną, żeby panel poznał wyniki o innych porach.
"""
import datetime
import json
import os
import statistics
import tempfile

try:
    import zoneinfo
except ImportError:  # pragma: no cover
    zoneinfo = None

import wyniki_meta as meta
from publikacja import ApiError

SOURCE = "Meta, ostatnie 30 dni"
# online_followers: klucze godzin 0–23 w czasie pacyficznym (dzień kończy end_time); panel liczy je na czas lokalny
ONLINE_TZ = "America/Los_Angeles"
LOCAL_TZ = os.environ.get("PANEL_TZ", "").strip() or "Europe/Warsaw"
HOURS = tuple(range(7, 23))         # pory publikacji brane pod uwagę: 7:00–22:00
DEFAULT_HOUR = 19                   # bez danych (właściciel: „z reguły koło 18–20”)
OWN_K = 3                           # waga własnych wyników w godzinie: n / (n + OWN_K)
OWN_SAY = 3                         # powód „Twoje posty…” dopiero od tylu publikacji o tej godzinie
TEST_EVERY = 5                      # co tyle publikacji „test pory”
TEST_GAP = 3                        # test pory: co najmniej tyle godzin od polecanej
MIN_FOLLOWERS = 100                 # Meta podaje godziny i demografię od 100 obserwujących
KINDS = ("post", "reels", "story")
KIND_NAMES = {"post": "posty", "reels": "Reels", "story": "story"}
DAYS = ("pn", "wt", "śr", "cz", "pt", "sb", "nd")
FB_GONE = ("Facebook: godzin aktywności i wieku, płci i miast fanów strony API Meta już nie podaje "
           "(page_fans_online, page_fans_gender_age, page_fans_city wycofane); panel bierze godziny z Instagrama "
           "i z wyników Twoich postów.")
GENDER = {"F": "kobiety", "M": "mężczyźni", "U": "nieokreślona"}


def _tz(name):
    try:
        return zoneinfo.ZoneInfo(name) if zoneinfo else None
    except Exception:  # noqa: BLE001
        return None


# ---------- 1. odczyt z Meta ----------
def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def online_grid(data, now=None):
    """Odpowiedź online_followers -> (siatka 7×24 średnich na czas lokalny, liczba dni z danymi).
    Dzień tygodnia 0 = poniedziałek. Wartości z końcem end_time: dzień pacyficzny przed end_time."""
    src, dst = _tz(ONLINE_TZ), _tz(LOCAL_TZ)
    total = [[0.0] * 24 for _ in range(7)]
    count = [[0] * 24 for _ in range(7)]
    days = 0
    for row in (data or {}).get("data") or []:
        if row.get("name") != "online_followers":
            continue
        for v in row.get("values") or []:
            val = v.get("value")
            if not isinstance(val, dict) or not val:
                continue
            try:
                end = datetime.datetime.strptime(str(v.get("end_time") or "")[:19], "%Y-%m-%dT%H:%M:%S")
            except ValueError:
                continue
            end = end.replace(tzinfo=datetime.timezone.utc)
            day = (end.astimezone(src) if src else end) - datetime.timedelta(hours=1)
            used = False
            for h, n in val.items():
                try:
                    h = int(h)
                except (TypeError, ValueError):
                    continue
                if not 0 <= h <= 23 or _num(n) is None:
                    continue
                at = day.replace(hour=h, minute=0, second=0, microsecond=0)
                loc = at.astimezone(dst) if dst else at
                total[loc.weekday()][loc.hour] += n
                count[loc.weekday()][loc.hour] += 1
                used = True
            days += used
    grid = [[round(total[d][h] / count[d][h]) if count[d][h] else 0 for h in range(24)] for d in range(7)]
    return grid, days


def _breakdown(data):
    """total_value.breakdowns -> [{"k", "v"}] malejąco."""
    out = []
    for row in (data or {}).get("data") or []:
        for b in ((row.get("total_value") or {}).get("breakdowns") or []):
            for r in b.get("results") or []:
                k, v = (r.get("dimension_values") or [""])[0], _num(r.get("value"))
                if k and v is not None:
                    out.append({"k": str(k)[:60], "v": v})
    out.sort(key=lambda x: (-x["v"], x["k"]))
    return out


def _series(data):
    """Wartości dzienne metryki ([{"d", "v"}]) albo jedna liczba total_value ([{"d": "", "v"}])."""
    out = []
    for row in (data or {}).get("data") or []:
        for v in row.get("values") or []:
            if _num(v.get("value")) is not None:
                out.append({"d": str(v.get("end_time") or "")[:10], "v": v["value"]})
        tv = _num((row.get("total_value") or {}).get("value"))
        if tv is not None and not out:
            out.append({"d": "", "v": tv})
    return out


def read_account(page, http=None, now=None):
    """Odbiorcy jednej strony (i jej konta Instagram). -> zapis panelu; braki opisane w "braki".
    PermError z pierwszego zapytania przechodzi wyżej (token, uprawnienia); TransientError też."""
    now = now or datetime.datetime.now()
    token = page["token"]
    since = int((now - datetime.timedelta(days=29)).timestamp())
    until = int(now.timestamp())
    out = {"at": now.isoformat(timespec="seconds"), "zrodlo": SOURCE, "strona": str(page.get("name") or "")[:120],
           "instagram": None, "facebook": None, "braki": []}
    ig = (page.get("ig") or {}).get("id")
    if ig:
        f = meta.graph(str(ig), {"fields": "followers_count,username", "access_token": token}, http)
        I = {"konto": str(f.get("username") or "")[:60], "obserwujacy": _num(f.get("followers_count")),
             "godziny": None, "dniGodzin": 0, "wiek": [], "plec": [], "miasta": [], "wiekAktywnych": [], "zasieg": []}
        small = I["obserwujacy"] is not None and I["obserwujacy"] < MIN_FOLLOWERS
        try:
            d = meta.graph("%s/insights" % ig, {"metric": "online_followers", "period": "lifetime", "since": since,
                                                 "until": until, "access_token": token}, http)
            grid, days = online_grid(d, now)
            if days:
                I["godziny"], I["dniGodzin"] = grid, days
            else:
                out["braki"].append("Instagram: Meta nie podała godzin obserwujących online" +
                                    (" (konto ma %d obserwujących, Meta podaje je od %d)" % (I["obserwujacy"], MIN_FOLLOWERS)
                                     if small else " za ostatnie 30 dni") + ".")
        except meta.MetricError as e:
            out["braki"].append("Instagram: metryka online_followers niedostępna (%s)." % str(e)[:120])
        except meta.TransientError:
            raise
        except meta.PermError:
            raise
        except ApiError as e:
            out["braki"].append("Instagram: godziny obserwujących: %s." % str(e)[:120])
        for key, br in (("wiek", "age"), ("plec", "gender"), ("miasta", "city")):
            got = _demo(ig, "follower_demographics", br, token, http)
            if isinstance(got, str):
                if key == "wiek":
                    out["braki"].append("Instagram: wiek, płeć i miasta obserwujących: %s." % got
                                        if not small else "Instagram: demografia obserwujących od %d obserwujących." % MIN_FOLLOWERS)
                continue
            I[key] = got[:8] if key == "miasta" else got
        got = _demo(ig, "engaged_audience_demographics", "age", token, http)
        if not isinstance(got, str):
            I["wiekAktywnych"] = got
        I["plec"] = [{"k": GENDER.get(x["k"], x["k"]), "v": x["v"]} for x in I["plec"]]
        try:
            I["zasieg"] = _series(meta.graph("%s/insights" % ig, {"metric": "reach", "period": "day", "since": since,
                                                                    "until": until, "access_token": token}, http))[-30:]
        except meta.TransientError:
            raise
        except ApiError as e:
            out["braki"].append("Instagram: dzienny zasięg konta: %s." % str(e)[:120])
        out["instagram"] = I
    else:
        out["braki"].append("Instagram: strona nie ma połączonego konta Instagram, więc godzin obserwujących nie ma.")
    F = {"obserwujacy": None, "polubienia": None, "nowi": [], "zasieg": []}
    try:
        f = meta.graph(str(page["id"]), {"fields": "followers_count,fan_count", "access_token": token}, http)
        F["obserwujacy"], F["polubienia"] = _num(f.get("followers_count")), _num(f.get("fan_count"))
    except meta.TransientError:
        raise
    except ApiError as e:
        out["braki"].append("Facebook: liczba obserwujących: %s." % str(e)[:120])
    for key, names in (("zasieg", ("page_total_media_view_unique", "page_impressions_unique")),
                       ("nowi", ("page_daily_follows_unique", "page_follows"))):
        for name in names:
            try:
                F[key] = _series(meta.graph("%s/insights" % page["id"], {"metric": name, "period": "day", "since": since,
                                                                          "until": until, "access_token": token}, http))[-30:]
                break
            except meta.TransientError:
                raise
            except meta.MetricError:
                continue
            except ApiError as e:
                out["braki"].append("Facebook %s: %s." % (name, str(e)[:120]))
                break
    out["facebook"] = F
    out["braki"].append(FB_GONE)
    return out


def _demo(ig, metric, breakdown, token, http):
    """Demografia (metric_type=total_value) -> lista albo opis braku. Meta zmienia dozwolone timeframe: kolejne próby."""
    last = ""
    for extra in ({}, {"timeframe": "this_month"}, {"timeframe": "last_30_days"}):
        try:
            d = meta.graph("%s/insights" % ig, dict(extra, metric=metric, period="lifetime", metric_type="total_value",
                                                    breakdown=breakdown, access_token=token), http)
            got = _breakdown(d)
            return got if got else "brak danych"
        except meta.TransientError:
            raise
        except meta.PermError as e:
            return str(e)[:120]
        except ApiError as e:
            last = str(e)[:120]
    return last or "brak danych"


def write_json(path, data):
    """Zapis atomowy, 0660 i grupa katalogu (projekty), żeby panel i agenci w grupie mogli go czytać."""
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".odbiorcy-", suffix=".json", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        os.chmod(tmp, 0o660)
        try:
            import grp
            gid = grp.getgrnam("projekty").gr_gid
            if gid in os.getgroups():
                os.chown(tmp, -1, gid)
        except (ImportError, KeyError, OSError):
            pass
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ---------- 2. własne publikacje wg pory ----------
def kind_of(chans, reels=False):
    """Rodzaj publikacji z kanałów: Reels, story (same relacje) albo post."""
    chans = [str(c) for c in chans or ()]
    if reels or "reels" in chans:
        return "reels"
    if chans and all(c in ("story", "fbstory") for c in chans):
        return "story"
    return "post"


def _parse_at(s):
    """„RRRR-MM-DD GG:MM” albo ISO (bez strefy) -> datetime albo None."""
    try:
        return datetime.datetime.fromisoformat(str(s or "").strip()[:19].replace(" ", "T"))
    except ValueError:
        return None


def reading_24h(reads, published):
    """Odczyt najbliższy 24 h po publikacji, nie wcześniejszy niż 18 h; None, gdy post jeszcze „młody”."""
    best = None
    for r in reads or []:
        at = _parse_at(r.get("at"))
        if not at or at - published < datetime.timedelta(hours=18):
            continue
        dist = abs((at - published) - datetime.timedelta(hours=24))
        if best is None or dist < best[0]:
            best = (dist, r)
    return best[1] if best else None


def sample(sent, record):
    """Jedna publikacja -> {"kind", "at", "wd", "h", "zasieg", "interakcje"} albo None (nie wyszła).
    sent: wyslane.json; record: wyniki.json (kanaly z odczytami)."""
    if not sent or sent.get("stan") != "opublikowane":
        return None
    at = _parse_at(sent.get("czas"))
    if not at:
        return None
    chans = sent.get("kanaly") or []
    kanaly = (record or {}).get("kanaly") or {}
    reels = any(isinstance(c, dict) and c.get("reels") for c in kanaly.values())
    out = {"kind": kind_of(chans, reels), "at": at.strftime("%Y-%m-%d %H:%M"), "wd": at.weekday(), "h": at.hour,
           "zasieg": None, "interakcje": None, "story": any(c in ("story", "fbstory") for c in chans)}
    reach, inter = [], []
    for c in kanaly.values():
        if not isinstance(c, dict):
            continue
        r = reading_24h(c.get("odczyty"), at)
        if not r:
            continue
        v = _num(r.get("zasieg"))
        if v is None:
            v = _num(r.get("wyswietlenia"))
        if v is not None:
            reach.append(v)
        if _num(r.get("interakcje")) is not None:
            inter.append(r["interakcje"])
    if reach:
        out["zasieg"] = sum(reach)
    if inter:
        out["interakcje"] = sum(inter)
    return out


def own_stats(samples):
    """Próbki -> {rodzaj: {"godziny": [{h, n, zasieg (mediana), interakcje, dni}], "publikacje", "zOdczytem"}}.
    Story liczone osobno (API nie czyta zasięgu relacji: tylko liczba i godziny)."""
    out = {}
    for kind in KINDS:
        rows = [s for s in samples if (s["kind"] == kind or (kind == "story" and s.get("story") and s["kind"] != "story"))]
        if kind == "story":
            rows = [dict(s, zasieg=None if s["kind"] != "story" else s["zasieg"], interakcje=None) for s in rows]
        hours = {}
        for s in rows:
            hours.setdefault(s["h"], []).append(s)
        table = []
        for h in sorted(hours):
            L = hours[h]
            z = [s["zasieg"] for s in L if s["zasieg"] is not None]
            i = [s["interakcje"] for s in L if s["interakcje"] is not None]
            cells = {}
            for s in L:
                cells[s["wd"]] = cells.get(s["wd"], 0) + 1
            table.append({"h": h, "n": len(L), "nZasieg": len(z), "zasieg": statistics.median(z) if z else None,
                          "interakcje": statistics.median(i) if i else None,
                          "dni": [{"wd": d, "n": n} for d, n in sorted(cells.items())]})
        out[kind] = {"godziny": table, "publikacje": len(rows), "zOdczytem": sum(1 for s in rows if s["zasieg"] is not None)}
    return out


# ---------- 3. polecana pora ----------
def _norm(vals):
    top = max(vals.values()) if vals else 0
    return {h: v / top for h, v in vals.items()} if top > 0 else {}


def _parts(grid_row, own_kind):
    """(A: {godzina: obserwujący online względem najlepszej godziny} albo None, O: {godzina: zasięg względem
    najlepszej}, n: {godzina: publikacje z zasięgiem}) dla HOURS."""
    A = _norm({h: grid_row[h] for h in HOURS}) if grid_row and any(grid_row[h] for h in HOURS) else None
    hours = {r["h"]: r for r in (own_kind or {}).get("godziny") or [] if r.get("zasieg") is not None and r["h"] in HOURS}
    return A, _norm({h: r["zasieg"] for h, r in hours.items()}), {h: r["nZasieg"] for h, r in hours.items()}


def scores(grid_row, own_kind):
    """{godzina: (wynik, waga własnych, n)} dla HOURS: (1 − w)·A + w·O, w = n / (n + OWN_K); bez obserwujących
    tylko w·O (od 2 publikacji z zasięgiem), bez niczego None."""
    A, O, N = _parts(grid_row, own_kind)
    n_all = sum(N.values())
    out = {}
    for h in HOURS:
        n = N.get(h, 0)
        w = n / (n + OWN_K) if n else 0.0
        if A is not None:
            s = (1 - w) * A.get(h, 0.0) + w * O.get(h, 0.0) if n else A.get(h, 0.0)
        elif n_all >= 2:
            s = w * O.get(h, 0.0)
        else:
            s = None
        out[h] = (s, w, n)
    return out


def _best(sc):
    """Godzina z najwyższym wynikiem; remis: bliżej 19:00, potem wcześniejsza."""
    cand = [(s, -abs(h - DEFAULT_HOUR), -h, h) for h, (s, w, n) in sc.items() if s is not None and s > 0]
    return max(cand)[3] if cand else None


def publikacje(n):
    return "%d %s" % (n, "publikacja" if n == 1 else "publikacje" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14)
                      else "publikacji")


def pick(grid_row, own_kind, kind="post", test=False):
    """{"time", "why", "test", "zrodlo"} dla jednego dnia i rodzaju."""
    sc = scores(grid_row, own_kind)
    A, O, N = _parts(grid_row, own_kind)
    best = _best(sc)
    if best is None:
        res = {"time": "%02d:00" % DEFAULT_HOUR, "why": "brak danych o odbiorcach, domyślnie %d:00" % DEFAULT_HOUR,
               "test": False, "zrodlo": "domyślna"}
        h = DEFAULT_HOUR
    else:
        h, n = best, N.get(best, 0)
        own_top = n >= OWN_SAY and O.get(h) == 1
        aud_top = A is not None and A.get(h) == 1
        name = KIND_NAMES[kind]
        if own_top and (A is None or sc[h][1] >= 0.5 or not aud_top):
            res = {"why": "Twoje %s o tej porze mają najwyższy zasięg (%s)" % (name, publikacje(n)), "zrodlo": "wyniki"}
        elif aud_top or (A is not None and not n):
            res = {"why": "najwięcej obserwujących online" if aud_top else "dużo obserwujących online",
                   "zrodlo": "obserwujacy"}
        elif A is not None:
            res = {"why": "dużo obserwujących online i zasięg Twoich %s o tej porze (%s)" % ("Reels" if kind == "reels" else "postów",
                                                                                          publikacje(n)), "zrodlo": "obie"}
        else:
            res = {"why": "Twoje %s o tej porze mają najwyższy zasięg (%s)" % (name, publikacje(n)), "zrodlo": "wyniki"}
        res.update(time="%02d:00" % h, test=False)
    if test:
        alt = [x for x in HOURS if abs(x - h) >= TEST_GAP]
        # najmniej sprawdzona godzina (bez własnych próbek), potem więcej obserwujących, potem bliżej polecanej
        key = lambda x: (sc[x][2], -((grid_row or [0] * 24)[x]), abs(x - h), x)
        t = min(alt, key=key)
        res = {"time": "%02d:00" % t, "why": "test pory: co %d. publikacja inna godzina, żeby panel poznał wyniki "
                                             "(zwykle %02d:00)" % (TEST_EVERY, h),
               "test": True, "zrodlo": res["zrodlo"], "zwykle": "%02d:00" % h}
    return res


def recommend(audience, own, sent_count):
    """{"0".."6": {rodzaj: pick}}; sent_count: wysłane publikacje projektu (zaplanowane i opublikowane)."""
    grid = ((audience or {}).get("instagram") or {}).get("godziny")
    test = (sent_count + 1) % TEST_EVERY == 0
    out = {}
    for wd in range(7):
        row = grid[wd] if grid and len(grid) == 7 else None
        out[str(wd)] = {k: pick(row, (own or {}).get(k), k, test) for k in KINDS}
    return out


def top_times(audience, own, n=3):
    """3 najlepsze pory tygodnia dla postów: [{"wd", "dzien", "time", "why"}]."""
    grid = ((audience or {}).get("instagram") or {}).get("godziny")
    cand = []
    for wd in range(7):
        sc = scores(grid[wd] if grid else None, (own or {}).get("post"))
        for h, (s, w, k) in sc.items():
            if s is not None and s > 0:
                cand.append((s, -abs(h - DEFAULT_HOUR), -wd, h, wd, k, w))
    cand.sort(reverse=True)
    out, seen = [], set()
    for s, _, _, h, wd, k, w in cand:
        if (wd, h) in seen:
            continue
        seen.add((wd, h))
        out.append({"wd": wd, "dzien": DAYS[wd], "time": "%02d:00" % h,
                    "online": grid[wd][h] if grid else None, "n": k})
        if len(out) >= n:
            break
    return out
