#!/bin/bash
# Wdrożenie panelu z gałęzi rozwoj (kopia robocza agenta) na produkcję, jako root.
# Automat: wdroz-panel-auto.path (nowy commit na rozwoj) i wdroz-panel-auto.timer (co 5 min) uruchamiają
# „wdroz-panel --auto”: bez nowych commitów albo przy commicie, którego wdrożenie już się nie udało, kończy bez śladu.
# Ręcznie: przycisk w panelu (sudo systemctl start --no-block wdroz-panel.service), także ponowienie nieudanego.
# Kolejność: testy jako agent na sprawdzanym commicie → czekanie na koniec pracy agentów (najwyżej 30 min)
# → pull produkcji → scalenie → restart → kontrola strony
# → push do GitHuba. Błąd po scaleniu: produkcja wraca do poprzedniego commita (git reset --keep, zmiany kart
# na dysku zostają) i panel startuje ponownie. Stan dla panelu: $STAN (JSON), dziennik: $LOG.
# Postęp dla panelu: etap (stage: check, tests, agents, merge, restart, verify) z czasem startu, czasy zakończonych
# etapów (stages), testy „N z M, błędów K” (tests, co 5 s z testy_postep.py) i historia 10 ostatnich wdrożeń ($HIST)
# do szacunku „zostało ok. N min” (server.deploy_estimate).
# Instaluje uruchom/serwer/zainstaluj-rozwoj.sh; zmiany tylko w repozytorium.
set -u
PROD=${WDROZ_PROD:-/home/panel/IntegrateSystems}
DEV=${WDROZ_DEV:-/home/agent/rozwoj/IntegrateSystems}
GAL=${WDROZ_GALAZ:-rozwoj}
DIR=${WDROZ_STAN_DIR:-/home/panel/dane/wdrozenie}
STAN=$DIR/stan.json
LOG=$DIR/ostatnie.log
HIST=$DIR/historia.json
KLUCZ=/etc/integrate/lokalny.klucz
ENVF=/etc/integrate/panel.env
VENV_PY=/home/panel/narzedzia/film/bin/python
SPRAWDZ="$PROD/uruchom/serwer/sprawdz-panel.py"

AUTO=""; [ "${1:-}" = "--auto" ] && AUTO=1
as_panel() { runuser -u panel -- "$@"; }
as_agent() { runuser -u agent -- "$@"; }

# jedno wdrożenie naraz (automat i przycisk)
exec 9>/run/wdroz-panel.lock
flock -n 9 || { echo "wdrożenie już trwa"; exit 0; }
mkdir -p "$DIR" && chown panel:panel "$DIR" && chmod 750 "$DIR"

if [ -n "$AUTO" ]; then
  sleep "${WDROZ_ZWLOKA:-20}"     # agent kończy serię commitów
  SHA=$(as_agent git -C "$DEV" rev-parse --verify -q "$GAL^{commit}") || exit 0
  as_panel git -C "$PROD" fetch -q --no-tags --no-write-fetch-head "$DEV" "+$GAL:refs/rozwoj/kandydat" || exit 0
  as_panel git -C "$PROD" merge-base --is-ancestor "$SHA" HEAD && exit 0          # nic nowego
  if python3 - "$STAN" "$SHA" <<'PY'
import json, sys
try:
    st = json.load(open(sys.argv[1]))
except (OSError, ValueError):
    sys.exit(1)
sys.exit(0 if st.get("sha") == sys.argv[2] and st.get("state") in ("error", "rolledback") else 1)
PY
  then exit 0; fi                                                                   # ten commit już się nie udał
fi

: > "$LOG" && chown panel:panel "$LOG"
exec >>"$LOG" 2>&1
log() { echo "$(date '+%H:%M:%S') $*"; }
env_val() { sed -n "s/^$1=//p" "$ENVF" 2>/dev/null | tail -n1 | sed "s/^[\"']//; s/[\"']\$//"; }

START=$(date -Iseconds)
SHA="" PREV="" NEW="" N=0
ETAP="" ETAP_T0=0 ETAPY="" TESTY=""
# etap klucz: koniec poprzedniego etapu (czas w ETAPY „klucz=sekundy …”) i start nowego
etap() {
  local now
  now=$(date +%s)
  [ -n "$ETAP" ] && ETAPY="$ETAPY $ETAP=$(( now - ETAP_T0 ))"
  ETAP=$1; ETAP_T0=$now
}
# postęp testów z pliku agenta (TESTY): tylko zwykły plik bez dowiązań, najwyżej 64 KB; tylko liczby i nazwy testów
PY_TESTY='
import json, os, re, stat
def testy(path):
    if not path:
        return None
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                return None
            raw = f.read(65537)
        d = json.loads(raw.decode("utf-8")) if len(raw) <= 65536 else None
    except (OSError, ValueError):
        return None
    if not isinstance(d, dict):
        return None
    num = lambda k: d.get(k) if isinstance(d.get(k), int) and 0 <= d.get(k) < 10**6 else 0
    ok = lambda v: isinstance(v, str) and re.match(r"^[A-Za-z0-9_.]{1,200}$", v)
    names = d.get("failedNames") if isinstance(d.get("failedNames"), list) else []
    return {"done": num("done"), "total": num("total"), "failed": num("failed"),
            "file": d.get("file") if ok(d.get("file")) else "", "failedNames": [x for x in names if ok(x)][:50]}
'
# stan state [opis]: zapis atomowy, czytelny dla panelu
stan() {
  local tmp
  tmp=$(mktemp "$DIR/.stan.XXXX")
  python3 - "$1" "${2:-}" "$START" "$SHA" "$PREV" "$NEW" "$N" "$ETAP" "$ETAP_T0" "$ETAPY" "$TESTY" >"$tmp" <<PY
$PY_TESTY
import datetime, sys
state, text, start, sha, prev, new, n, stage, stage_t0, stages, tests = sys.argv[1:12]
at = lambda s: datetime.datetime.fromtimestamp(int(s)).astimezone().isoformat(timespec="seconds")
done = [{"key": k, "s": int(v)} for k, _, v in (x.partition("=") for x in stages.split()) if v.isdigit()]
out = {"state": state, "text": text, "startedAt": start,
       "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
       "sha": sha, "prev": prev, "new": new, "commits": int(n or 0),
       "stage": stage, "stageAt": at(stage_t0) if stage and stage_t0.isdigit() and int(stage_t0) else "",
       "stages": done}
t = testy(tests)
if t:
    out["tests"] = t
print(json.dumps(out, ensure_ascii=False))
PY
  chown panel:panel "$tmp" && chmod 640 "$tmp" && mv -f "$tmp" "$STAN"
}
# historia wynik: wpis o tym wdrożeniu w $HIST (10 ostatnich): czas całości i etapów, liczba testów
historia() {
  local tmp now
  now=$(date +%s)
  [ -n "$ETAP" ] && ETAPY="$ETAPY $ETAP=$(( now - ETAP_T0 ))"
  ETAP=""
  tmp=$(mktemp "$DIR/.hist.XXXX")
  python3 - "$HIST" "$1" "$START" "$SHA" "$ETAPY" "$TESTY" >"$tmp" <<PY
$PY_TESTY
import datetime, sys
path, state, start, sha, stages, tests = sys.argv[1:7]
try:
    old = json.load(open(path, encoding="utf-8"))
    old = old if isinstance(old, list) else []
except (OSError, ValueError):
    old = []
st = {}
for k, _, v in (x.partition("=") for x in stages.split()):
    if v.isdigit():
        st[k] = st.get(k, 0) + int(v)
end = datetime.datetime.now().astimezone()
try:
    total = int((end - datetime.datetime.fromisoformat(start)).total_seconds())
except ValueError:
    total = sum(st.values())
t = testy(tests) or {}
old.append({"at": start, "end": end.isoformat(timespec="seconds"), "state": state, "sha": sha[:12],
            "total": total, "stages": st, "tests": t.get("total", 0)})
print(json.dumps(old[-10:], ensure_ascii=False))
PY
  chown panel:panel "$tmp" && chmod 640 "$tmp" && mv -f "$tmp" "$HIST"
}
powiadom() {
  local url pub
  url=$(env_val PANEL_NTFY_URL)
  pub=$(env_val PANEL_PUBLIC_URL)
  [ -n "$url" ] || return 0
  curl -s -m 10 -H "Content-Type: text/plain; charset=utf-8" ${pub:+-H "Click: ${pub%/}/#koszty"} --data-binary "$1" "$url" >/dev/null || true
}
TMP=""
sprzataj() { [ -n "$TMP" ] && as_agent git -C "$DEV" worktree remove --force "$TMP" >/dev/null 2>&1; true; }
trap sprzataj EXIT
blad() {   # błąd przed scaleniem: produkcja nietknięta
  log "BŁĄD: $1"
  historia error
  stan error "$1"
  powiadom "Wdrożenie panelu nieudane: $1. Produkcja bez zmian."
  exit 1
}
cofnij() { # błąd po scaleniu: powrót do $PREV
  log "BŁĄD: $1; wracam do ${PREV:0:7}"
  as_panel git -C "$PROD" reset -q --keep "$PREV" || log "reset --keep nieudany; sprawdź ręcznie"
  systemctl restart panel
  sleep 3
  historia rolledback
  stan rolledback "$1"
  powiadom "Wdrożenie panelu cofnięte: $1. Działa poprzednia wersja."
  exit 1
}

etap check
stan running "Sprawdzam gałąź $GAL"
log "Gałąź $GAL w $DEV${AUTO:+ (automat)}"
SHA=$(as_agent git -C "$DEV" rev-parse --verify -q "$GAL^{commit}") || blad "brak gałęzi $GAL w kopii roboczej"

etap tests
stan running "Testy"
TMP=$(as_agent mktemp -d /tmp/wdrozenie-XXXXXX) || blad "nie utworzono katalogu testów"
rmdir "$TMP"
as_agent git -C "$DEV" worktree add -q --detach "$TMP" "$SHA" || blad "nie przygotowano kopii do testów"
log "Testy na ${SHA:0:7}"
WYNIK=$(mktemp)
# bez renderowania filmów (ffmpeg trwa na serwerze kilkanaście minut); render: dashboard/testy/render_na_serwerze.sh
# testy_postep.py (z tego commita): to samo co unittest discover -q, plus plik postępu (N z M, błędy) co kilka sekund
RUNNER="$TMP/uruchom/serwer/testy_postep.py"
if [ -f "$RUNNER" ]; then
  TESTY="$TMP/.postep-testow.json"
  KOM=(python3 "$RUNNER" "$TESTY")
else
  KOM=(python3 -m unittest discover -q)
fi
(cd "$TMP/dashboard/testy" && timeout 1200 runuser -u agent -- env PANEL_TESTY_BEZ_RENDERU=1 "${KOM[@]}") >"$WYNIK" 2>&1 &
TPID=$!
while kill -0 "$TPID" 2>/dev/null; do
  sleep 5
  stan running "Testy"
done
wait "$TPID"
st=$?
tail -n 40 "$WYNIK"; rm -f "$WYNIK"
# postęp testów zostaje w stanie po usunięciu kopii: oczyszczona kopia w katalogu stanu
if [ -n "$TESTY" ]; then
  python3 - "$TESTY" >"$DIR/testy.json" <<PY
$PY_TESTY
import sys
print(json.dumps(testy(sys.argv[1]) or {}))
PY
  chown panel:panel "$DIR/testy.json"; chmod 640 "$DIR/testy.json"
  TESTY="$DIR/testy.json"
fi
[ "$st" = 0 ] || blad "testy nie przeszły (dziennik wdrożenia)"
sprzataj; TMP=""

# agenci w trakcie pracy: czekam, aż skończą (najwyżej WDROZ_CZEKAJ_AGENCI s, domyślnie 30 min); w tym czasie panel
# nie zaczyna nowych zadań (stan „waiting”). Potem wdrażam i tak: uruchomienie przeżywa restart (KillMode=process,
# panel-agenci.conf) albo panel po starcie je dokańcza (AGENCI.md, „Restart panelu”).
pracujacy() {
  python3 - "${WDROZ_URUCHOMIENIA:-$PROD/uruchomienia}" <<'PY'
import glob, json, os, sys
n = 0
for path in glob.glob(os.path.join(sys.argv[1], "*.json")):
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError):
        continue
    if isinstance(rec, dict) and rec.get("state") == "running" and rec.get("kind") in ("task", "pm"):
        n += 1
print(n)
PY
}
CZEKAJ=${WDROZ_CZEKAJ_AGENCI:-1800}
T0=$(date +%s)
while :; do
  ILE=$(pracujacy)
  [ "${ILE:-0}" -gt 0 ] 2>/dev/null || break
  [ "$ETAP" = agents ] || etap agents
  if [ $(( $(date +%s) - T0 )) -ge "$CZEKAJ" ]; then
    log "Agenci pracują dalej ($ILE) po $((CZEKAJ / 60)) min: wdrażam"
    break
  fi
  stan waiting "Czekam, aż agenci skończą pracę ($ILE)"
  [ $(( $(date +%s) - T0 )) -lt 25 ] && log "Agenci pracują ($ILE): czekam najwyżej $((CZEKAJ / 60)) min"
  sleep "${WDROZ_CZEKAJ_KROK:-20}"
done

etap merge
stan running "Scalam z produkcją"
[ "$(as_panel git -C "$PROD" branch --show-current)" = "main" ] || blad "produkcja nie jest na gałęzi main"
as_panel git -C "$PROD" pull -q --rebase --autostash || blad "git pull na produkcji nieudany"
PREV=$(as_panel git -C "$PROD" rev-parse HEAD)
as_panel git -C "$PROD" fetch -q --no-tags --no-write-fetch-head "$DEV" "+$GAL:refs/rozwoj/kandydat" || blad "nie pobrano gałęzi $GAL"
[ "$(as_panel git -C "$PROD" rev-parse refs/rozwoj/kandydat)" = "$SHA" ] || blad "gałąź $GAL zmieniła się w trakcie testów; wdróż ponownie"
N=$(as_panel git -C "$PROD" rev-list --count "HEAD..$SHA")
[ "$N" -gt 0 ] || { etap ""; ETAP=""; stan ok "Nic nowego do wdrożenia"; log "Brak nowych commitów"; exit 0; }
# tożsamość jak w zapis-kart.sh: bez niej scalenie z commitem scalającym kończy się błędem (panel nie ma user.email)
if ! as_panel git -C "$PROD" -c user.name="Serwer integrate" -c user.email="serwer@integrate.local" merge -q --no-edit -m "Wdrożenie z gałęzi $GAL (${SHA:0:7})" "$SHA"; then
  as_panel git -C "$PROD" merge --abort
  blad "konflikt przy scalaniu; połącz main z $GAL w kopii roboczej"
fi
NEW=$(as_panel git -C "$PROD" rev-parse HEAD)
log "Scalono $N commitów: ${PREV:0:7} → ${NEW:0:7}"

etap restart
stan running "Restart panelu"
systemctl restart panel
ok=""
for _ in $(seq 1 30); do
  sleep 2
  code=$(curl -s -o /dev/null -w '%{http_code}' -m 10 -H "X-Panel-Klucz: $(cat "$KLUCZ" 2>/dev/null)" http://127.0.0.1:4801/api/data)
  [ "$code" = "200" ] && { ok=1; break; }
done
[ -n "$ok" ] || cofnij "panel nie odpowiada po restarcie"
etap verify
stan running "Kontrola strony"
if [ -x "$VENV_PY" ] && [ -f "$SPRAWDZ" ]; then
  as_panel "$VENV_PY" "$SPRAWDZ" || cofnij "strona panelu nie działa (dziennik wdrożenia)"
else
  log "Brak Playwright: kontrola strony pominięta"
fi

PUSH_OK=""
as_panel git -C "$PROD" push -q origin HEAD:main && PUSH_OK=1
historia ok
if [ -n "$PUSH_OK" ]; then
  stan ok "Wdrożono $N $( [ "$N" = 1 ] && echo commit || echo commitów )"
else
  stan ok "Wdrożono, ale push do GitHuba nieudany (zapis kart spróbuje później)"
fi
log "Gotowe"
powiadom "Wdrożono panel: $N $( [ "$N" = 1 ] && echo zmiana || echo zmian ) z gałęzi $GAL."
