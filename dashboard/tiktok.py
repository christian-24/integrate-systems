"""TikTok Content Posting API: logowanie (OAuth v2), odświeżanie tokenu i wysyłka filmu.

Dwa tryby (ustawienie aplikacji w konta.py, „direct”):
- skrzynka (domyślny, zakres video.upload): film trafia do skrzynki TikToka właściciela; TikTok wysyła powiadomienie
  w aplikacji, a właściciel dodaje dźwięk i publikuje sam. Działa bez audytu aplikacji.
- od razu (zakres video.publish, Direct Post): publikacja publiczna. Bez audytu aplikacji TikTok przyjmuje tylko
  posty prywatne (SELF_ONLY) na kontach prywatnych, więc ten tryb włącza się po audycie.

Film wysyła się w częściach (FILE_UPLOAD): część 10 MB, ostatnia bierze resztę (TikTok: 5–64 MB, ostatnia do 128 MB,
plik poniżej 5 MB w jednej części). Panel publikuje plik film-tiktok.mp4|mov z folderu posta (publikacja.TIKTOK_FILMS),
nie film.mp4: muzyka z Meta Sound Collection nie ma licencji na TikToka.
"""
import json
import os
import time
import urllib.parse

from publikacja import ApiError

AUTH = "https://www.tiktok.com/v2/auth/authorize/"
API = "https://open.tiktokapis.com/v2"
SCOPES_INBOX = "user.info.basic,video.upload"
SCOPES_DIRECT = "user.info.basic,video.upload,video.publish"
CHUNK = 10 * 1024 * 1024
MIN_CHUNK = 5 * 1024 * 1024
TITLE_MAX = 2200
STUDIO = "https://www.tiktok.com/tiktokstudio/content"


def authorize_url(client_key, redirect, state, direct=False):
    return AUTH + "?" + urllib.parse.urlencode({
        "client_key": client_key, "response_type": "code", "scope": SCOPES_DIRECT if direct else SCOPES_INBOX,
        "redirect_uri": redirect, "state": state})


def _load(status, raw, what):
    """Odpowiedź API v2: {"data": …, "error": {"code": "ok"}}; token: płaski obiekt albo {"error", "error_description"}."""
    try:
        d = json.loads(raw.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError, AttributeError):
        d = {}
    if not isinstance(d, dict):
        d = {}
    err = d.get("error")
    if isinstance(err, dict):
        code = str(err.get("code") or "ok")
        if code != "ok" or status >= 400:
            raise ApiError("%s: %s%s" % (what, code, (" (%s)" % str(err.get("message"))[:160]) if err.get("message") else ""))
        return d.get("data") or {}
    if status >= 400 or err:
        raise ApiError("%s: %s" % (what, str(d.get("error_description") or err or "błąd %d" % status)[:200]))
    return d


def _token(http, body, what):
    data = urllib.parse.urlencode(body).encode("utf-8")
    return _load(*http("POST", API + "/oauth/token/", {"Content-Type": "application/x-www-form-urlencoded"}, data)[::2],
                 what=what)


def exchange(http, client_key, secret, code, redirect):
    """Kod z powrotu -> {access_token, expires_in, refresh_token, refresh_expires_in, open_id, scope}."""
    return _token(http, {"client_key": client_key, "client_secret": secret, "code": code,
                         "grant_type": "authorization_code", "redirect_uri": redirect}, "Wymiana kodu")


def refresh(http, client_key, secret, refresh_token):
    """Nowy token dostępu; TikTok może wydać nowy refresh token (trzeba go zapisać)."""
    return _token(http, {"client_key": client_key, "client_secret": secret, "grant_type": "refresh_token",
                         "refresh_token": refresh_token}, "Odświeżenie dostępu TikTok")


def _hdr(token):
    return {"Authorization": "Bearer " + token, "Content-Type": "application/json; charset=UTF-8"}


def user(http, token):
    """{open_id, display_name} zalogowanego konta (user.info.basic)."""
    st, _, raw = http("GET", API + "/user/info/?fields=open_id,display_name", {"Authorization": "Bearer " + token})
    return (_load(st, raw, "Profil TikTok").get("user") or {})


def chunks(size):
    """(chunk_size, total_chunk_count) według zasad TikToka."""
    if size < MIN_CHUNK:
        return size, 1
    return CHUNK, max(1, size // CHUNK)


def upload(http, token, path, title="", direct=False, sleep=time.sleep, tries=60):
    """Wysyła film; (link, uwaga). Skrzynka: czeka na SEND_TO_USER_INBOX. Od razu: na PUBLISH_COMPLETE."""
    size = os.path.getsize(path)
    if not size:
        raise ApiError("TikTok: pusty plik filmu")
    csize, count = chunks(size)
    source = {"source": "FILE_UPLOAD", "video_size": size, "chunk_size": csize, "total_chunk_count": count}
    if direct:
        info = _load(*http("POST", API + "/post/publish/creator_info/query/", _hdr(token), b"{}")[::2],
                     what="TikTok: konto")
        opts = info.get("privacy_level_options") or []
        if "PUBLIC_TO_EVERYONE" not in opts:
            raise ApiError("TikTok nie pozwala tej aplikacji publikować publicznie (dostępne: %s). Bez audytu "
                           "aplikacji wybierz w danych aplikacji wysyłkę do skrzynki." % (", ".join(opts) or "brak"))
        body = {"post_info": {"title": str(title or "")[:TITLE_MAX], "privacy_level": "PUBLIC_TO_EVERYONE",
                              "disable_duet": False, "disable_comment": False, "disable_stitch": False},
                "source_info": source}
        init = API + "/post/publish/video/init/"
        user_name = str(info.get("creator_username") or "")
    else:
        body, init, user_name = {"source_info": source}, API + "/post/publish/inbox/video/init/", ""
    d = _load(*http("POST", init, _hdr(token), json.dumps(body).encode("utf-8"))[::2], what="TikTok: start wysyłki")
    pid, url = d["publish_id"], d["upload_url"]
    ctype = "video/quicktime" if path.lower().endswith(".mov") else "video/mp4"
    with open(path, "rb") as f:
        for i in range(count):
            first = i * csize
            last = size - 1 if i == count - 1 else first + csize - 1
            f.seek(first)
            part = f.read(last - first + 1)
            st, _, _ = http("PUT", url, {"Content-Type": ctype, "Content-Range": "bytes %d-%d/%d" % (first, last, size)},
                            part, 900)
            if st not in (200, 201, 206):
                raise ApiError("TikTok: wysyłka filmu, część %d z %d: błąd %d" % (i + 1, count, st))
    goal = "PUBLISH_COMPLETE" if direct else "SEND_TO_USER_INBOX"
    s = {}
    for n in range(tries):
        s = _load(*http("POST", API + "/post/publish/status/fetch/", _hdr(token),
                        json.dumps({"publish_id": pid}).encode("utf-8"))[::2], what="TikTok: stan")
        status = s.get("status")
        if status == "FAILED":
            raise ApiError("TikTok odrzucił film: %s" % (s.get("fail_reason") or "bez powodu"))
        if status == goal or (not direct and status == "PUBLISH_COMPLETE"):
            break
        if n < tries - 1:
            sleep(5)
    else:
        return STUDIO, "TikTok jeszcze przetwarza film; sprawdź w aplikacji TikTok"
    if not direct:
        return STUDIO, "w skrzynce TikToka: dodaj opis i dźwięk, opublikuj w aplikacji TikTok"
    ids = s.get("publicaly_available_post_id") or s.get("publicly_available_post_id") or []
    if ids and user_name:
        return "https://www.tiktok.com/@%s/video/%s" % (user_name, ids[0]), ""
    return STUDIO, ""
