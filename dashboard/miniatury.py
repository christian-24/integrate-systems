"""Zmniejszone podglądy grafik posta (okno publikacji, oś czasu, warianty): JPEG o szerokości 240, 540 albo 720 px.

Pełne PNG po 1–2 MB szły do okna przy każdym otwarciu (1.12: 4,7 MB na jedno okno). Podgląd leży w ukrytym
folderze .podglad/ obok pliku, nazwa zawiera czas zmiany i rozmiar oryginału, więc zmiana pliku robi nowy podgląd.
Pillow, a bez niego ffmpeg; bez obu (albo przy błędzie) None i panel podaje oryginał.
"""
import os
import shutil
import subprocess
import tempfile
import threading

WIDTHS = (240, 540, 720)
DIR = ".podglad"
QUALITY = 82
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")
_lock = threading.Lock()


def width(value):
    """Szerokość z parametru rozmiar= (najbliższa dozwolona nie mniejsza) albo 0 (oryginał)."""
    try:
        w = int(str(value or "0"))
    except ValueError:
        return 0
    if w <= 0:
        return 0
    return next((x for x in WIDTHS if x >= w), WIDTHS[-1])


def tag(path):
    """Wersja pliku do adresu i ETag: czas zmiany (ns) i rozmiar, szesnastkowo. "" gdy pliku nie ma."""
    try:
        st = os.stat(path)
    except OSError:
        return ""
    return "%x-%x" % (st.st_mtime_ns, st.st_size)


def _pillow(src, dst, w):
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return False
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        elif im.mode != "RGB":
            im = im.convert("RGB")
        if im.width > w:
            im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
        im.save(dst, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return True


def _ffmpeg(src, dst, w):
    exe = shutil.which("ffmpeg")
    if not exe:
        return False
    r = subprocess.run([exe, "-v", "error", "-y", "-i", src, "-vf", "scale='min(%d,iw)':-2" % w, "-frames:v", "1",
                        "-q:v", "4", "-f", "image2", "-c:v", "mjpeg", dst],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    return r.returncode == 0 and os.path.getsize(dst) > 0


def small(src, w):
    """Ścieżka zmniejszonego JPEG dla src (tworzy go, gdy trzeba) albo None (oryginał)."""
    if not w or os.path.splitext(src)[1].lower() not in IMAGE_EXT or not os.path.isfile(src):
        return None
    folder, name = os.path.split(src)
    cache = os.path.join(folder, DIR)
    stem = "%s-%d-" % (name, w)
    out = os.path.join(cache, stem + tag(src) + ".jpg")
    if os.path.isfile(out):
        return out
    with _lock:
        if os.path.isfile(out):
            return out
        try:
            os.makedirs(cache, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=cache, prefix=".tmp-", suffix=".jpg")
            os.close(fd)
        except OSError:
            return None
        try:
            ok = False
            try:
                ok = _pillow(src, tmp, w)
            except (OSError, ValueError):
                ok = False
            if not ok:
                ok = _ffmpeg(src, tmp, w)
            if not ok:
                return None
            os.chmod(tmp, 0o664)
            os.replace(tmp, out)
            for old in os.listdir(cache):       # starsze podglądy tego pliku w tej szerokości (to tylko pamięć podręczna)
                if old.startswith(stem) and old != os.path.basename(out):
                    try:
                        os.remove(os.path.join(cache, old))
                    except OSError:
                        pass
            return out
        except (OSError, subprocess.SubprocessError):
            return None
        finally:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
