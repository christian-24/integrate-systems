"""Duży zestaw testowy panelu w skali produkcji (dane syntetyczne, daty liczone od dziś).

Użycie:  python3 dashboard/przyklad-duzy/zbuduj.py <katalog>
Potem:   PANEL_REGISTRY=<katalog>/projekty.json PANEL_PORT=4803 python3 dashboard/server.py

Zawartość: 10 aktywnych projektów (nazwy z nawiasami i znakami „&”) i 3 zatrzymane (wstrzymany do daty, wstrzymany
bezterminowo, wyłączony; bez spraw dla Ciebie, więc liczby się nie zmieniają), 44 sprawy dla Ciebie, w tym 30 po terminie
(28 Twoich zadań i 2 zgody), 7 na dziś, 4 w ciągu 7 dni, 3 później; tytuły do 150 znaków; 12 publikacji w najbliższych
7 dniach; pytania z opcjami i propozycją, zgody, odbiory, zadania zablokowane, w toku i zrobione (postęp projektów).
Liczby są stałe (test_asystent_duzy.py je sprawdza): zmiana zestawu = zmiana testu.
Pliki każdego rodzaju do podglądu: shield/pakiety-do-auta/ (JSON, JSONL, Markdown z obrazem, CSV, TSV, log, kod,
HTML ze skryptem, PNG, SVG, PDF, WAV, MP4 gdy jest ffmpeg, plik nieznany, .env i klucz.pem, których panel nie pokazuje),
materiały pod ostatnim zadaniem właściciela w czesci (te same pliki) i pliki wyniku odbioru w erp.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys

TODAY = datetime.date.today()


def day(n):
    return (TODAY + datetime.timedelta(days=n)).isoformat()


LONG = [
    "Przygotuj i wyślij klientowi zestawienie zmian w umowie serwisowej wraz z harmonogramem wdrożenia i listą osób kontaktowych",
    "Sprawdź z księgowością rozliczenie faktur za trzeci kwartał, uzgodnij korekty i potwierdź terminy płatności z dostawcami",
    "Nagraj krótkie wideo z demonstracją nowego formularza zamówień dla zespołu sprzedaży, z napisami i wersją na telefon",
    "Uzgodnij z prawnikiem treść regulaminu promocji świątecznej, w tym zasady zwrotów, reklamacji i ochrony danych osobowych",
]
SHORT = ["Zatwierdź tekst na stronę główną", "Odpisz partnerowi w sprawie terminu", "Wybierz zdjęcie do wpisu",
         "Podpisz umowę z podwykonawcą", "Przejrzyj ofertę hostingu", "Zadzwoń do klienta w sprawie odbioru",
         "Uzupełnij dane do faktury", "Sprawdź wersję próbną aplikacji", "Wyślij materiały do drukarni",
         "Odpowiedz na pytania z ankiety", "Popraw opis produktu w sklepie", "Ustal termin spotkania z zespołem"]

PROJECTS = [
    # id, nazwa, faza, priorytet
    ("shield", "Shield & Silent (market research)", "budowa", 1),
    ("czesci", "Sklep z częściami (B2B, hurt)", "wdrozenie", 2),
    ("mobilna", "Aplikacja mobilna (iOS i Android)", "budowa", 2),
    ("firmowa", "Strona firmowa (nowa wersja 2027)", "marketing", 3),
    ("jesien", "Kampania jesienna (LinkedIn & newsletter)", "marketing", 3),
    ("portal", "Portal klienta (logowanie, faktury, zgłoszenia serwisowe)", "budowa", 3),
    ("erp", "Integracja ERP (zamówienia i stany magazynowe)", "wdrozenie", 4),
    ("wideo", "Kanał wideo (krótkie formy)", "marketing", 4),
    ("newsletter", "Newsletter (co tydzień)", "utrzymanie", 5),
    ("niemcy", "Badanie rynku (Niemcy, Austria)", "pomysl", 5),
]
# zatrzymane: id, nazwa, faza, priorytet, stan, wznowienie (dni od dziś albo None = bezterminowo)
QUIET = [
    ("magazyn", "Nowy magazyn (hala B, Wrocław)", "budowa", 4, "wstrzymany", 42),
    ("lojalnosc", "Program lojalnościowy (karty stałego klienta)", "pomysl", 5, "wstrzymany", None),
    ("sklep2019", "Stary sklep (wersja 2019)", "utrzymanie", 5, "wyłączony", None),
]
PHASE_OUT = {"pomysl": "pomysł", "budowa": "budowa", "wdrozenie": "wdrożenie", "marketing": "marketing",
             "utrzymanie": "utrzymanie"}

LEGEND = "> Zestaw testowy panelu (dashboard/przyklad-duzy). Dane syntetyczne.\n"


def karta(name, phase, prio, questions, stan="aktywny", resume=None):
    q = ""
    if questions:
        q = "\n## Pytania do właściciela\n" + "".join(questions)
    st = "- stan: %s\n" % stan + ("- wznowienie: %s\n" % day(resume) if resume is not None else "")
    return ("# Karta projektu: %s\n\n%s- faza: %s\n- priorytet: %d\n- klient: nie\n- próg: lekka\n"
            "- maszyna: chmura\n- założono: %s\n\n## Cel\nProjekt testowy panelu.\n\n## Zakres\n- Zadania i publikacje "
            "w skali produkcji.\n\n## Poza zakresem\n- Prawdziwe dane.\n\n## Definicja ukończenia\n- Wszystkie zadania "
            "zrobione.\n%s" % (name, st, PHASE_OUT[phase], prio, day(-60), q))


def question(n, text, date, options, proposal, effects=()):
    out = "%d. %s\n" % (n, text)
    if date is not None:
        out += "   termin: %s\n" % day(date)
    out += "".join("   opcja: %s\n" % o for o in options)
    if proposal:
        out += "   propozycja: %s\n" % proposal
    out += "".join("   skutek: %s\n" % e for e in effects)
    return out


# ---------- pliki każdego rodzaju do podglądu (zakładka Pliki, materiały, odbiór); bez zmiany liczby spraw ----------
def _png(w, h):
    """PNG z gradientem i ramką (zlib, bez bibliotek)."""
    import struct
    import zlib
    rows = b""
    for y in range(h):
        row = bytearray([0])
        for x in range(w):
            edge = x < 4 or y < 4 or x >= w - 4 or y >= h - 4
            row += bytes((30, 40, 60) if edge else (40 + 180 * x // w, 90 + 120 * y // h, 200 - 100 * x // w))
        rows += bytes(row)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def _pdf(pages):
    """Prosty PDF z kilkoma stronami tekstu (Helvetica), poprawne przesunięcia xref."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for i, text in enumerate(pages):
        stream = "BT /F1 28 Tf 72 720 Td (%s) Tj ET BT /F1 14 Tf 72 690 Td (Strona %d z %d) Tj ET" % (text, i + 1, len(pages))
        objs.append("<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream))
        objs.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> "
                    "/Contents %d 0 R >>" % len(objs))
        kids.append("%d 0 R" % len(objs))
    objs[1] = "<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join(kids), len(kids))
    out, offs = "%PDF-1.4\n", []
    for n, body in enumerate(objs, 1):
        offs.append(len(out.encode("latin-1")))
        out += "%d 0 obj\n%s\nendobj\n" % (n, body)
    xref = len(out.encode("latin-1"))
    out += "xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + "".join("%010d 00000 n \n" % o for o in offs)
    out += "trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    return out.encode("latin-1")


def _wav(seconds=1.0, hz=440):
    import io
    import math
    import struct
    import wave
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(2 * math.pi * hz * i / 16000)))
                               for i in range(int(16000 * seconds))))
    return buf.getvalue()


KOSZYK = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Koszyk pakietów (przykład)</title>
<style>
body{font:16px/1.4 system-ui,sans-serif;margin:0;padding:16px;background:#f6f7f9;color:#1d2027}
h1{font-size:20px;margin:0 0 12px}.p{display:flex;justify-content:space-between;align-items:center;gap:12px;background:#fff;
border:1px solid #dde1e7;border-radius:8px;padding:12px;margin-bottom:8px}button{min-height:44px;min-width:44px;font-size:16px;
border-radius:8px;border:1px solid #2f6fde;background:#2f6fde;color:#fff}#suma{font-weight:700;font-size:18px;margin-top:12px}
</style></head><body>
<h1>Koszyk pakietów (dane przykładowe)</h1>
<div id="lista"></div><p id="suma">Razem: 0 zł</p><p id="siec"></p>
<script>
const P=[["Pakiet podstawowy",1290],["Pakiet rozszerzony",2190],["Pakiet pełny",3490]],K={};
function rysuj(){document.getElementById('lista').innerHTML=P.map((p,i)=>'<div class="p"><span>'+p[0]+' ('+p[1]+' zł)</span>'+
 '<span><button data-i="'+i+'" data-d="-1">−</button> '+(K[i]||0)+' <button data-i="'+i+'" data-d="1">+</button></span></div>').join('');
 document.getElementById('suma').textContent='Razem: '+P.reduce((s,p,i)=>s+p[1]*(K[i]||0),0)+' zł'}
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const i=+b.dataset.i;K[i]=Math.max(0,(K[i]||0)+(+b.dataset.d));rysuj()});
rysuj();
try{document.cookie;document.getElementById('siec').textContent='Ciasteczka: '+(document.cookie||'brak dostępu')}catch(e){document.getElementById('siec').textContent='Ciasteczka: brak dostępu'}
</script></body></html>
"""


def sample_files(folder):
    """Pliki każdego rodzaju w <folder>/pakiety-do-auta/ (i plik ukryty oraz sekret, których panel nie pokazuje)."""
    d = os.path.join(folder, "pakiety-do-auta")
    os.makedirs(os.path.join(d, "wizualizacje"), exist_ok=True)

    def put(name, data):
        mode = "wb" if isinstance(data, bytes) else "w"
        with open(os.path.join(d, name), mode, **({} if mode == "wb" else {"encoding": "utf-8"})) as f:
            f.write(data)
    put("BRIEF.md", "# Pakiety do auta: brief\n\n" + LEGEND + "\n## Cel\n\nTrzy pakiety z ceną i koszykiem na telefonie.\n\n"
        "## Warianty\n\n| Pakiet | Cena | Dla kogo |\n|---|---:|---|\n| Podstawowy | 1290 zł | auto miejskie |\n"
        "| Rozszerzony | 2190 zł | rodzina |\n| Pełny | 3490 zł | trasa i miasto |\n\n## Pliki\n\n"
        "- [Warianty w JSON](warianty.json)\n- [Oceny](oceny.csv) i [ceny rynku](ceny.tsv)\n- [Koszyk](koszyk.html)\n"
        "- Strona projektu: https://example.com/pakiety\n\n![Karta pakietu](karta.png)\n\n```\nkod: PAKIET-2026\n```\n")
    put("warianty.json", json.dumps({"projekt": "pakiety", "wersja": 3, "aktywny": True, "uwagi": None,
                                     "pakiety": [{"nazwa": n, "cena": c, "elementy": e, "zrodlo": "https://example.com/" + k}
                                                 for k, n, c, e in (("a", "Podstawowy", 1290, ["mata", "folia"]),
                                                                    ("b", "Rozszerzony", 2190, ["mata", "folia", "wygłuszenie drzwi"]),
                                                                    ("c", "Pełny", 3490, ["mata", "folia", "drzwi", "podłoga", "bagażnik"]))],
                                     "ceny_rynku": {"min": 990, "max": 4200, "mediana": 2300}}, ensure_ascii=False, indent=2))
    put("oceny.csv", "Nazwa;Ocena;Uwagi;Adres\nPodstawowy;7;krótki opis, dobra cena;https://example.com/a\n"
        "Rozszerzony;9;\"najlepszy wybór; rodziny\";https://example.com/b\nPełny;8;dla wymagających;biuro@example.com\n")
    put("ceny.tsv", "Sklep\tPakiet\tCena\tData\n" + "".join("Sklep %d\tPakiet %s\t%d\t%s\n" % (i, "ABC"[i % 3], 900 + 137 * i, day(-i))
                                                          for i in range(1, 40)))
    put("przebieg.jsonl", "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in (
        {"type": "system", "subtype": "init", "model": "claude", "cwd": "/praca"},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "Czytam BRIEF.md i warianty.json."}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Write", "input": {"file_path": "koszyk.html"}}]}},
        {"type": "result", "subtype": "success", "duration_ms": 81234, "result": "Gotowe: koszyk.html"})) + "to nie jest JSON\n")
    put("agent.log", "".join("2026-12-17 10:%02d:%02d INFO krok %d: %s\n" % (i // 60 % 60, i % 60, i,
                                                                            "bardzo długi wiersz dziennika " * (6 if i % 25 == 0 else 1))
                             for i in range(400)))
    put("konfig.yml", "pakiety:\n  - nazwa: Podstawowy\n    cena: 1290\n  - nazwa: Pełny\n    cena: 3490\nwaluta: PLN\n")
    put("licz.py", "def razem(koszyk):\n    \"\"\"Suma koszyka.\"\"\"\n    return sum(c * n for c, n in koszyk)\n\n\nprint(razem([(1290, 1), (2190, 2)]))\n")
    put("koszyk.html", KOSZYK)
    put("karta.png", _png(320, 200))
    put("wizualizacje/przod.png", _png(240, 160))
    put("logo.svg", '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80" viewBox="0 0 200 80">'
        '<rect width="200" height="80" rx="10" fill="#2f6fde"/><text x="100" y="50" font-size="28" text-anchor="middle" '
        'fill="#fff" font-family="sans-serif">PAKIET</text><script>alert(1)</script></svg>\n')
    put("oferta.pdf", _pdf(["Oferta pakietow", "Cennik", "Warunki"]))
    put("dzwiek.wav", _wav())
    put("archiwum.bin", bytes(range(256)) * 8)
    ff = shutil.which("ffmpeg")              # film tylko, gdy jest ffmpeg (testy go nie wymagają)
    if ff:
        subprocess.run([ff, "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=15:duration=2",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(d, "zapowiedz.mp4")],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=False)
    put(".env", "TOKEN=nie-pokazywac\n")
    put("klucz.pem", "-----BEGIN PRIVATE KEY-----\nprzyklad\n-----END PRIVATE KEY-----\n")


def build(root):
    os.makedirs(root, exist_ok=True)
    tasks = {pid: {"late": [], "now": [], "week": [], "later": [], "agent": [], "done": []} for pid, *_ in PROJECTS}
    ids = [p[0] for p in PROJECTS]
    # 28 Twoich zadań po terminie: po 3 w 8 projektach, po 2 w 2 projektach; co trzecie z długim tytułem
    k = 0
    for i, pid in enumerate(ids):
        for j in range(3 if i < 8 else 2):
            title = LONG[k % len(LONG)] if k % 3 == 0 else "%s (%s)" % (SHORT[k % len(SHORT)], j + 1)
            tasks[pid]["late"].append("- [ ] %s | kto: ty | kiedy: %s | czas: %d" % (title, day(-(k % 25) - 1), 30 + 15 * (k % 4)))
            k += 1
    # 2 zgody po terminie
    tasks["czesci"]["late"].append("- [ ] Wdróż nową wersję cennika hurtowego na produkcję | kto: claude | kiedy: %s | wymaga: zgoda" % day(-2))
    tasks["erp"]["late"].append("- [ ] Uruchom migrację stanów magazynowych z pliku z ostatniej inwentaryzacji | kto: codex | kiedy: %s | wymaga: zgoda" % day(-4))
    # dziś: 4 Twoje zadania, zgoda, odbiór (pytanie z terminem dziś jest w karcie)
    tasks["shield"]["now"].append("- [ ] %s | kto: ty | kiedy: %s | czas: 45" % (LONG[1], day(0)))
    tasks["mobilna"]["now"].append("- [ ] Przetestuj logowanie przez Apple na telefonie | kto: ty | kiedy: %s | czas: 20" % day(0))
    tasks["firmowa"]["now"].append("- [ ] Wybierz zdjęcia zespołu na stronę O nas | kto: ty | kiedy: %s | czas: 15" % day(0))
    tasks["newsletter"]["now"].append("- [ ] Przeczytaj szkic wydania i zgłoś uwagi | kto: ty | kiedy: %s" % day(0))
    tasks["portal"]["now"].append("- [ ] Włącz logowanie dwuskładnikowe dla wszystkich kont klientów portalu | kto: claude | kiedy: %s | wymaga: zgoda" % day(0))
    tasks["wideo"]["now"].append("- [ ] Zmontuj zapowiedź serii o kulisach produkcji | kto: claude | kiedy: %s | wymaga: odbiór\n  wynik: wideo/zapowiedz.mp4" % day(0))
    # 7 dni: 2 Twoje zadania, odbiór (pytanie z terminem +2 w karcie)
    tasks["jesien"]["week"].append("- [ ] Zatwierdź budżet reklam na listopad | kto: ty | kiedy: %s | czas: 20" % day(2))
    tasks["niemcy"]["week"].append("- [ ] Umów rozmowy z trzema dystrybutorami | kto: ty | kiedy: %s | czas: 60" % day(5))
    tasks["erp"]["week"].append("- [ ] Przygotuj raport różnic stanów między ERP a sklepem | kto: claude | kiedy: %s | wymaga: odbiór\n  wynik: raport-roznic.md, roznice.csv, roznice.json i podglad.html" % day(3))
    # później: 2 Twoje zadania (pytanie bez terminu w karcie)
    tasks["portal"]["later"].append("- [ ] Zdecyduj o dostawcy poczty transakcyjnej | kto: ty | kiedy: %s | czas: 30" % day(20))
    # ostatni wiersz pliku: materiały pod nim nie przesuwają numerów wierszy innych zadań (testy podają id)
    tasks["czesci"]["later"].append("- [ ] Spisz wymagania do programu lojalnościowego | kto: ty | czas: 60\n"
                                    "  materiał: pakiety-do-auta/BRIEF.md\n  materiał: pakiety-do-auta/warianty.json\n"
                                    "  materiał: pakiety-do-auta/koszyk.html\n  materiał: pakiety-do-auta/oferta.pdf")
    # agenci i zrobione: postęp różny w każdym projekcie
    for i, pid in enumerate(ids):
        for j in range(2 + i % 4):
            tasks[pid]["done"].append("- [x] Zadanie zrobione %d w projekcie | kto: claude" % (j + 1))
        tasks[pid]["agent"].append("- [ ] Opisz wyniki testów z ostatniego tygodnia | kto: claude | kiedy: %s" % day(1 + i % 5))
        if i % 3 == 0:
            tasks[pid]["agent"].append("- [~] Napraw testy formularza zamówień | kto: codex | kiedy: %s" % day(0))
        if i % 4 == 1:
            tasks[pid]["agent"].append("- [!] Podłącz bramkę płatności testowej | kto: codex | blokada: brak klucza testowego operatora")
    questions = {
        "shield": [question(1, "Czy w raporcie z badania pokazujemy nazwy konkurentów, czy tylko kategorie rynku?", 0,
                            ["nazwy konkurentów", "tylko kategorie"], "tylko kategorie",
                            ["kiedy: %s → Przygotuj raport końcowy" % day(4)])],
        "jesien": [question(1, "Który kanał dostaje większą część budżetu w listopadzie: LinkedIn czy newsletter?", 2,
                            ["LinkedIn", "newsletter", "po równo"], "LinkedIn")],
        "niemcy": [question(1, "Czy badanie obejmuje też Szwajcarię?", None, ["tak", "nie"], "")],
    }
    paths = []
    for i, (pid, name, phase, prio) in enumerate(PROJECTS):
        folder = os.path.join(root, pid)
        os.makedirs(os.path.join(folder, "kampanie"), exist_ok=True)
        T = tasks[pid]
        body = ["# Zadania: %s" % name, "", LEGEND]
        if i in (1, 4):      # etap po terminie bez Twoich zadań (ryzyko projektu, nie zmienia liczby spraw)
            body += ["## Etap: Poprzedni etap", "termin: %s" % day(-5), "",
                     "- [x] Zadanie zamknięte w poprzednim etapie | kto: claude",
                     "- [ ] Dokończ opis zmian z poprzedniego etapu | kto: claude | kiedy: %s" % day(-5), ""]
        body += ["## Etap: Bieżące sprawy", "termin: %s" % day(6), ""]
        body += T["done"][:2] + T["late"] + T["now"]
        body += ["", "## Etap: Następne kroki", "termin: %s" % day(14 + i), ""] + T["done"][2:] + T["week"] + T["agent"]
        body += ["", "## Do rozplanowania", ""] + T["later"] + [""]
        with open(os.path.join(folder, "ZADANIA.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(body))
        with open(os.path.join(folder, "KARTA.md"), "w", encoding="utf-8") as f:
            f.write(karta(name, phase, prio, questions.get(pid)))
        for doc in ("DECYZJE.md", "README.md"):
            with open(os.path.join(folder, doc), "w", encoding="utf-8") as f:
                f.write("# %s\n\n_Do uzupełnienia._\n" % doc[:-3].capitalize())
        if pid in ("shield", "czesci"):
            sample_files(folder)
        if pid == "erp":
            with open(os.path.join(folder, "raport-roznic.md"), "w", encoding="utf-8") as f:
                f.write("# Raport różnic\n\n" + LEGEND + "\n| Produkt | ERP | Sklep |\n|---|---:|---:|\n| Filtr | 12 | 10 |\n\n"
                        "Szczegóły: [roznice.csv](roznice.csv)\n")
            with open(os.path.join(folder, "roznice.csv"), "w", encoding="utf-8") as f:
                f.write("Produkt,ERP,Sklep\nFiltr,12,10\nPasek,4,4\nŚwieca,30,27\n")
            with open(os.path.join(folder, "roznice.json"), "w", encoding="utf-8") as f:
                json.dump({"roznice": [{"produkt": "Filtr", "erp": 12, "sklep": 10}, {"produkt": "Świeca", "erp": 30, "sklep": 27}]},
                          f, ensure_ascii=False, indent=2)
            with open(os.path.join(folder, "podglad.html"), "w", encoding="utf-8") as f:
                f.write("<!doctype html><meta charset=utf-8><title>Różnice</title><h1>Różnice stanów</h1>"
                        "<p id=x>skrypt nie działa</p><script>document.getElementById('x').textContent='skrypt działa'</script>")
        paths.append(folder)
    # zatrzymane: tylko zadania agentów (otwarte z datą w przyszłości) i zrobione; bez Twoich spraw i publikacji
    for i, (pid, name, phase, prio, stan, resume) in enumerate(QUIET):
        folder = os.path.join(root, pid)
        os.makedirs(folder, exist_ok=True)
        body = ["# Zadania: %s" % name, "", LEGEND, "## Etap: Prace wstrzymane", "termin: %s" % day(30 + i), "",
                "- [x] Zadanie zrobione przed wstrzymaniem | kto: claude",
                "- [ ] Dokończ opis wymagań | kto: claude | kiedy: %s" % day(8 + i),
                "- [ ] Przygotuj zestawienie kosztów | kto: codex | kiedy: %s" % day(10 + i), ""]
        with open(os.path.join(folder, "ZADANIA.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(body))
        with open(os.path.join(folder, "KARTA.md"), "w", encoding="utf-8") as f:
            f.write(karta(name, phase, prio, None, stan, resume))
        for doc in ("DECYZJE.md", "README.md"):
            with open(os.path.join(folder, doc), "w", encoding="utf-8") as f:
                f.write("# %s\n\n_Do uzupełnienia._\n" % doc[:-3].capitalize())
        paths.append(folder)
    # 12 publikacji w najbliższych 7 dniach (agenci, bez zgody: nie liczą się do spraw dla Ciebie)
    pubs = {
        "jesien": [(0, "LinkedIn", "Jak skrócić obsługę zamówień o połowę: przykład klienta z branży części zamiennych i wnioski po trzech miesiącach"),
                   (1, "newsletter", "Newsletter nr 4: zapowiedź webinaru"), (2, "LinkedIn", "Kulisy pracy zespołu wsparcia"),
                   (4, "LinkedIn", "Pięć pytań, które zadają nam klienci przed wdrożeniem"), (6, "newsletter", "Podsumowanie miesiąca")],
        "wideo": [(0, "YouTube", "Krótki film: nowy formularz zamówień w 30 sekund"), (2, "Instagram", "Zapowiedź serii o kulisach produkcji (odcinek 1 z 6)"),
                  (3, "YouTube", "Krótki film: pytania od widzów"), (5, "Instagram", "Relacja z targów branżowych w Poznaniu, część druga: rozmowy z wystawcami i nowości")],
        "firmowa": [(1, "LinkedIn", "Nowa strona firmowa: co się zmieniło"), (3, "X", "Wątek: trzy błędy przy wyborze dostawcy"),
                    (6, "LinkedIn", "Zespół: poznaj osoby od wdrożeń")],
    }
    for pid, items in pubs.items():
        lines = ["# Kampania: Publikacje testowe", "", "- stan: w toku", "- cel: Zestaw testowy", "- cel liczbowy: 100",
                 "- kanały: LinkedIn, newsletter", "- start: %s" % day(-10), "- koniec: %s" % day(30), "", "## Harmonogram"]
        lines.append("- [x] Wpis zrobiony wcześniej | kanał: LinkedIn | kiedy: %s | kto: claude" % day(-3))
        lines += ["- [ ] %s | kanał: %s | kiedy: %s | kto: claude" % (t, ch, day(d)) for d, ch, t in items]
        with open(os.path.join(root, pid, "kampanie", "publikacje-testowe.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    with open(os.path.join(root, "projekty.json"), "w", encoding="utf-8") as f:
        json.dump({"projekty": paths}, f, ensure_ascii=False, indent=2)
    return root


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Użycie: python3 dashboard/przyklad-duzy/zbuduj.py <katalog>")
    print(build(os.path.abspath(sys.argv[1])))
