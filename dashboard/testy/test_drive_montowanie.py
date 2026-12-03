"""Montowanie Google Drive od nowa (dashboard/drive.py): po ponownym logowaniu konta, przyciskiem „Napraw połączenie”
i samoczynnie przy błędzie wejścia/wyjścia w punkcie montowania (stary token w procesie rclone). Na atrapie rclone
(atrapa_rclone.py), atrapie pomocnika drive-wlacz i atrapie odpinania (fusermount3 -uz).

Stan punktu montowania w plikach: „zamontowane” (jest punkt montowania), „token-ok” (rclone w punkcie odczytuje Drive).
Pomocnik montuje (tworzy „zamontowane”; nowy proces rclone bierze token z konfiguracji, więc bez błędu tokenu
w ATRAPA_RCLONE_BLAD tworzy też „token-ok”), odpinanie usuwa „zamontowane”. Bez „token-ok” odczyt folderu daje
błąd 5 jak rclone ze starym tokenem."""
import errno
import json
import os
import shutil
import stat
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import drive  # noqa: E402
from test_drive import ATRAPA, free_port  # noqa: E402

SECRET = "TAJNY-TOKEN"


class Montowanie(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.card = os.path.join(self.tmp, "szkice", "proj")
        self.mnt = os.path.join(self.card, "media", "drive")
        os.makedirs(self.mnt)
        self.rclone = os.path.join(self.tmp, "rclone")
        shutil.copy(ATRAPA, self.rclone)
        os.chmod(self.rclone, os.stat(self.rclone).st_mode | stat.S_IEXEC)
        self.port = free_port()
        os.environ["ATRAPA_RCLONE_PORT"] = str(self.port)
        os.environ.pop("ATRAPA_RCLONE_BLAD", None)
        self.log = os.path.join(self.tmp, "wywolania")
        self.mounted = os.path.join(self.tmp, "zamontowane")
        self.token_ok = os.path.join(self.tmp, "token-ok")
        self.helper_fail = os.path.join(self.tmp, "pomocnik-blad")
        helper = [sys.executable, "-c",
                  "import os, sys\n"
                  "open(%r, 'a').write('pomocnik ' + ' '.join(sys.argv[1:]) + '\\n')\n"
                  "if os.path.exists(%r):\n"
                  "    print('Job for drive@proj.service failed'); sys.exit(1)\n"
                  "if sys.argv[1] != '--wylacz':\n"
                  "    open(%r, 'w').close()\n"
                  "    if not os.environ.get('ATRAPA_RCLONE_BLAD'):\n"
                  "        open(%r, 'w').close()\n" % (self.log, self.helper_fail, self.mounted, self.token_ok)]
        unmount = [sys.executable, "-c",
                   "import os, sys\n"
                   "open(%r, 'a').write('odpiecie ' + sys.argv[-1] + '\\n')\n"
                   "os.path.exists(%r) and os.remove(%r)\n" % (self.log, self.mounted, self.mounted)]
        self.conf = os.path.join(self.tmp, "cfg", "rclone.conf")
        self.oauth = os.path.join(self.tmp, "google-oauth.json")
        self.d = drive.Drive(lambda pid: self.card if pid == "proj" else None, rclone=self.rclone, helper=helper,
                             conf=self.conf, data_dir=os.path.join(self.tmp, "dane"), port=self.port,
                             oauth_file=self.oauth, unmount=unmount)
        self.d.verify_wait = 0
        real_ismount = os.path.ismount
        self.patches = [
            mock.patch("drive.os.path.ismount",
                       lambda p: os.path.exists(self.mounted) if p == self.mnt else real_ismount(p)),
            mock.patch.object(drive.Drive, "_count", staticmethod(self.count)),
        ]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.d.cancel_account("proj")
        os.environ.pop("ATRAPA_RCLONE_PORT", None)
        os.environ.pop("ATRAPA_RCLONE_BLAD", None)
        shutil.rmtree(self.tmp)

    def count(self, mnt):
        if not os.path.exists(self.token_ok):
            raise OSError(errno.EIO, "Input/output error")
        return 3

    def calls(self):
        try:
            with open(self.log) as f:
                return f.read().splitlines()
        except OSError:
            return []

    def clear_calls(self):
        if os.path.exists(self.log):
            os.remove(self.log)

    def login(self, account=""):
        code, err, extra = self.d.start_account("Firma", account=account, project="proj")
        self.assertEqual((code, err), (200, ""), err)
        code, err, extra = self.d.finish_account("http://127.0.0.1:%d/?state=St4te-xyz&code=4/0Ab" % self.port,
                                                 project="proj")
        self.assertEqual((code, err), (200, ""), err)
        return extra["account"]

    def connected_whole(self):
        """Konto połączone, „Cały dysk” w projekcie, folder zamontowany i czytelny."""
        open(self.token_ok, "w").close()
        acc = self.login()
        self.assertEqual(self.d.choose("proj", acc, drive.WHOLE)[:2], (200, ""))
        self.assertEqual(self.d.status("proj")[2]["files"], 3)
        self.clear_calls()
        return acc

    def expire(self):
        """Google unieważnia token: proces rclone w punkcie montowania zwraca błąd 5, rclone z konfiguracji też."""
        os.remove(self.token_ok)
        os.environ["ATRAPA_RCLONE_BLAD"] = "oauth2: cannot fetch token: invalid_grant"

    def wait_heal(self):
        end = time.time() + 10
        while time.time() < end and self.d._heal.get("proj", {}).get("state") != "done":
            time.sleep(0.05)
        self.assertEqual(self.d._heal["proj"]["state"], "done")

    def set_account(self, acc, **values):
        meta = self.d._accounts_read()
        meta[acc].update(values)
        self.d._accounts_write(meta)

    def test_logowanie_montuje_od_nowa(self):
        acc = self.connected_whole()
        self.expire()
        self.assertRaises(OSError, self.count, self.mnt)
        # ponowne logowanie: nowy token tylko w konfiguracji; stary proces rclone trzeba odpiąć i uruchomić od nowa
        os.environ.pop("ATRAPA_RCLONE_BLAD")
        self.login(account=acc)
        self.assertEqual(self.calls(), ["odpiecie " + self.mnt, "pomocnik proj " + self.card])
        code, _, st = self.d.status("proj")
        self.assertEqual((code, st["files"], st.get("reason")), (200, 3, None))

    def test_blad_odczytu_sam_montuje_raz(self):
        self.connected_whole()
        os.remove(self.token_ok)                      # stary proces rclone; token w konfiguracji już dobry
        st = self.d.status("proj")[2]
        self.assertEqual((st["reason"], st["repair"]), (drive.HEALING, "wait"))
        self.wait_heal()
        self.assertEqual(self.calls(), ["odpiecie " + self.mnt, "pomocnik proj " + self.card])
        st = self.d.status("proj")[2]
        self.assertEqual((st["files"], st.get("reason")), (3, None))

    def test_odrzucony_token_po_jednym_restarcie(self):
        self.connected_whole()
        self.expire()
        st = self.d.status("proj")[2]
        self.assertEqual(st["repair"], "wait")
        self.wait_heal()
        st = self.d.status("proj")[2]
        self.assertEqual((st["reason"], st["repair"]), (drive.TOKEN_REJECTED, "reconnect"))
        self.d.status("proj")
        self.assertEqual(len([c for c in self.calls() if c.startswith("pomocnik")]), 1, self.calls())
        self.assertNotIn(SECRET, json.dumps(st))

    def test_napraw_polaczenie_restartuje(self):
        self.connected_whole()
        os.remove(self.token_ok)                      # stary proces rclone; token w konfiguracji dobry
        self.assertEqual(self.d.mount("proj")[:2], (200, ""))
        self.assertEqual(self.calls(), ["odpiecie " + self.mnt, "pomocnik proj " + self.card])
        self.assertEqual(self.d.status("proj")[2]["files"], 3)

    def test_napraw_polaczenie_odrzucony_token(self):
        acc = self.connected_whole()
        self.expire()
        code, err, extra = self.d.mount("proj")
        self.assertEqual((code, err, extra), (409, drive.TOKEN_REJECTED, {}))
        self.assertEqual(self.calls(), [])
        self.assertTrue(acc)

    def test_napraw_polaczenie_usluga_nie_wstala(self):
        self.connected_whole()
        os.remove(self.token_ok)
        open(self.helper_fail, "w").close()
        code, err, extra = self.d.mount("proj")
        self.assertEqual((code, err, extra), (500, "Usługa Drive się nie uruchomiła.", {"repair": "mount"}))
        st = self.d.status("proj")[2]
        self.assertEqual(st.get("files"), None)

    def test_tryb_testowy_google_cloud(self):
        acc = self.connected_whole()
        with open(self.oauth, "w") as f:                # własny klient OAuth właściciela
            json.dump({"client_id": "1-a.apps.googleusercontent.com", "client_secret": "s",
                       "redirect_uri": "https://x/api/drive/powrot"}, f)
        week = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 7 * 86400 - 600))
        self.set_account(acc, at=week, client="own")
        self.expire()
        self.assertEqual(self.d.mount("proj")[:2], (409, drive.TESTING_MODE))
        self.d.status("proj")
        self.wait_heal()
        self.assertEqual(self.d.status("proj")[2]["reason"], drive.TESTING_MODE)
        # konto z klientem rclone (bez trybu testowego) albo świeże logowanie: zwykła prośba o ponowne logowanie
        self.set_account(acc, client="rclone")
        self.assertEqual(self.d.mount("proj")[:2], (409, drive.TOKEN_REJECTED))
        self.set_account(acc, client="own", at=time.strftime("%Y-%m-%dT%H:%M:%S"))
        self.assertEqual(self.d.mount("proj")[:2], (409, drive.TOKEN_REJECTED))

    def test_panel_sam_sprawdza_montowania(self):
        self.connected_whole()
        self.d.check_mounts()                         # czytelny folder: nic do zrobienia
        self.assertEqual(self.calls(), [])
        os.remove(self.token_ok)
        self.d.check_mounts()
        self.wait_heal()
        self.d.check_mounts()                         # po naprawie folder znów czytelny
        self.assertEqual(self.calls(), ["odpiecie " + self.mnt, "pomocnik proj " + self.card])
        self.assertEqual(self.d.status("proj")[2]["files"], 3)

    def test_wybor_folderu_odpina_stary_punkt(self):
        acc = self.connected_whole()
        self.assertEqual(self.d.choose("proj", acc, "1CupraFolderId")[:2], (200, ""))
        self.assertEqual(self.calls(), ["odpiecie " + self.mnt, "pomocnik proj " + self.card])


class Pomocnik(unittest.TestCase):
    """drive-wlacz: działający punkt montowania jest zatrzymywany i odpinany przed chgrp/chmod i restartem."""

    def test_odpiecie_przed_chgrp(self):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "uruchom", "serwer",
                            "drive-wlacz.sh")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        stop, umount, chgrp, restart = (text.index(x) for x in (
            'systemctl stop "drive@$pid.service"', 'umount -l "$mnt"', 'chgrp projekty "$mnt"',
            'systemctl restart "drive@$pid.service"'))
        self.assertLess(stop, chgrp)
        self.assertLess(umount, chgrp)
        self.assertLess(chgrp, restart)


if __name__ == "__main__":
    unittest.main()
