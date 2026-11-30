"""„Cały dysk” w Google Drive projektu (dashboard/drive.py): wybór montuje korzeń konta, jednorazowa migracja dla
projektów przypisanych 25.11 bez folderu, pusty folder dalej znaczy „bez folderu”, pliki z Drive w Media stronami.
Na atrapie rclone (atrapa_rclone.py)."""
import os
import shutil
import stat
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import drive  # noqa: E402
from test_drive import ATRAPA, free_port  # noqa: E402

PIDS = ("shield-silent", "detailing-kepno", "company-audits", "shield-www", "inny")


class CalyDysk(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.cards = {}
        for pid in PIDS:
            self.cards[pid] = os.path.join(self.tmp, "szkice", pid)
            os.makedirs(self.cards[pid])
        self.rclone = os.path.join(self.tmp, "rclone")
        shutil.copy(ATRAPA, self.rclone)
        os.chmod(self.rclone, os.stat(self.rclone).st_mode | stat.S_IEXEC)
        self.port = free_port()
        os.environ["ATRAPA_RCLONE_PORT"] = str(self.port)
        os.environ.pop("ATRAPA_RCLONE_BLAD", None)
        self.log = os.path.join(self.tmp, "pomocnik")
        helper = [sys.executable, "-c", "import sys; open(%r, 'a').write(' '.join(sys.argv[1:]) + '\\n')" % self.log]
        self.conf = os.path.join(self.tmp, "cfg", "rclone.conf")
        self.d = drive.Drive(self.cards.get, rclone=self.rclone, helper=helper, conf=self.conf,
                             data_dir=os.path.join(self.tmp, "dane"), port=self.port,
                             oauth_file=os.path.join(self.tmp, "brak.json"),
                             parts=lambda pid: ["shield-www"] if pid == "shield-silent" else [])

    def tearDown(self):
        self.d.cancel_account("shield-silent")
        os.environ.pop("ATRAPA_RCLONE_PORT", None)
        shutil.rmtree(self.tmp)

    def connect(self):
        code, err, _ = self.d.start_account("Konto Google", project="shield-silent")
        self.assertEqual((code, err), (200, ""))
        code, err, extra = self.d.finish_account("http://127.0.0.1:%d/?state=St4te-xyz&code=4/0Ab&scope=x" % self.port,
                                                 project="shield-silent")
        self.assertEqual((code, err), (200, ""), err)
        return extra["account"]

    def calls(self):
        try:
            with open(self.log) as f:
                return f.read().splitlines()
        except OSError:
            return []

    def aliases(self):
        try:
            with open(self.conf + ".alias") as f:
                return f.read().splitlines()
        except OSError:
            return []

    def test_caly_dysk_montuje_korzen_konta(self):
        acc = self.connect()
        self.assertEqual(self.d.choose("shield-silent", acc, "/", path="cokolwiek")[:2], (200, ""))
        self.assertEqual(self.aliases(), ["drive-shield-silent remote=gdrive-%s:" % acc])
        self.assertEqual(self.calls()[-1], "shield-silent " + self.cards["shield-silent"])
        side = self.d._side_read("shield-silent")
        self.assertEqual((side["account"], side["folder"], side["path"]), (acc, drive.WHOLE, ""))
        st = self.d.status("shield-silent")[2]
        self.assertEqual((st["folder"], st["whole"], st["connected"]), ("/", True, True))
        mnt = os.path.join(self.cards["shield-silent"], "media", "drive")
        with mock.patch("os.path.ismount", lambda p: p == mnt):
            self.assertEqual(self.d.mount_path("shield-silent"), mnt)
            self.assertTrue(self.d.status("shield-silent")[2]["mounted"] is not None)
        # zmiana na zwykły folder: alias z root_folder_id, „whole” znika
        self.d.folders(acc, project="shield-silent")
        self.assertEqual(self.d.choose("shield-silent", acc, "1CupraFolderId")[:2], (200, ""))
        self.assertEqual(self.aliases()[-1], "drive-shield-silent remote=gdrive-%s,root_folder_id=1CupraFolderId:" % acc)
        self.assertFalse(self.d.status("shield-silent")[2]["whole"])
        # naprawa montowania odtwarza alias korzenia
        self.assertEqual(self.d._alias_target(acc, drive.WHOLE), "gdrive-%s:" % acc)

    def test_pusty_folder_to_bez_folderu(self):
        acc = self.connect()
        for bad in ("", "  ", None):
            self.assertEqual(self.d.choose("shield-silent", acc, bad)[0], 400)
        self.assertEqual(self.d._alias_target(acc, ""), "")
        self.assertEqual(self.d._side_read("shield-silent"), {})
        self.d._side_write("shield-silent", {"account": acc, "folder": "", "path": ""})
        with mock.patch("os.path.ismount", return_value=True):
            self.assertEqual(self.d.mount_path("shield-silent"), "")
        st = self.d.status("shield-silent")[2]
        self.assertEqual((st["folder"], st["whole"], st["mounted"]), ("", False, False))

    def test_migracja_tylko_projekty_z_kontem_i_bez_folderu(self):
        acc = self.connect()
        # stan sprzed migracji 25.11: konto bez listy projektów; company-audits miało folder (do odłączenia),
        # detailing-kepno wybrany folder (zostaje), shield-silent i jego część bez folderu
        self.d._accounts_write({acc: {"label": "Konto Google", "at": "2026-11-25T10:00:00"}})
        cupra = {"account": acc, "folder": "1CupraFolderId", "path": "Marketing/Cupra"}
        for pid in ("detailing-kepno", "company-audits"):
            self.d._side_write(pid, cupra)
            self.assertTrue(self.d._write_alias(pid, self.d._alias_target(acc, cupra["folder"])))
        self.d.migrate_accounts()
        meta = self.d._accounts_read()[acc]
        self.assertEqual(meta["projects"], ["detailing-kepno", "shield-silent", "shield-www"])
        self.assertEqual(meta["migration"]["whole"], ["shield-silent"])
        self.assertEqual(self.d._side_read("shield-silent")["folder"], drive.WHOLE)
        self.assertIn("drive-shield-silent remote=gdrive-%s:" % acc, self.aliases())
        self.assertIn("shield-silent " + self.cards["shield-silent"], self.calls())
        self.assertEqual(self.d._side_read("detailing-kepno"), cupra)             # wybrany folder bez zmian
        self.assertEqual(self.d._side_read("shield-www"), {})                    # część projektu bez zmian
        self.assertEqual(self.d._side_read("company-audits"), {})                # odłączone przez migrację
        self.assertEqual(self.d._side_read("inny"), {})                          # bez konta
        st = self.d.accounts()[2]["accounts"][0]
        self.assertEqual(st["folders"], {"detailing-kepno": "Marketing/Cupra", "shield-silent": "Cały dysk"})
        # jednorazowo: odłączony przez właściciela folder nie wraca po kolejnym starcie
        self.assertEqual(self.d.disconnect("shield-silent")[:2], (200, ""))
        self.d.migrate_accounts()
        self.assertEqual(self.d._side_read("shield-silent"), {})
        # projekt przypisany później i bez folderu też bez zmian
        self.assertEqual(self.d.assign_account("inny", acc, True)[0], 200)
        self.d.migrate_accounts()
        self.assertEqual(self.d._side_read("inny"), {})

    def test_migracja_wczesniejsza_bez_znacznika(self):
        """Konto już po migracji (raport bez „whole”, jak na serwerze): przy starcie cały dysk dla obu projektów."""
        acc = self.connect()
        self.d._accounts_write({acc: {"label": "Konto Google", "at": "2026-11-25T10:00:00",
                                      "projects": ["detailing-kepno", "shield-silent", "shield-www"],
                                      "migration": {"before": [], "after": ["detailing-kepno", "shield-silent",
                                                                            "shield-www"], "pending": []}}})
        self.d.migrate_accounts()
        self.assertEqual(self.d._accounts_read()[acc]["migration"]["whole"], ["detailing-kepno", "shield-silent"])
        for pid in ("detailing-kepno", "shield-silent"):
            self.assertEqual(self.d.status(pid)[2]["folder"], "/")
        self.assertEqual(self.d._side_read("shield-www"), {})


class MediaDrive(unittest.TestCase):
    def setUp(self):
        from wspolne import server
        self.server = server
        self.tmp = tempfile.mkdtemp()
        self.card = os.path.join(self.tmp, "karta")
        self.mnt = os.path.join(self.card, "media", "drive")
        for i in range(7):
            sub = os.path.join(self.mnt, "Cupra" if i % 2 else "Polo")
            os.makedirs(sub, exist_ok=True)
            p = os.path.join(sub, "z%d.jpg" % i)
            with open(p, "wb") as f:
                f.write(b"x")
            os.utime(p, (1000 + i, 1000 + i))
        with open(os.path.join(self.mnt, "opis.txt"), "w") as f:
            f.write("x")
        self.fake = mock.Mock()
        self.fake.mount_path.side_effect = lambda pid: self.mnt if pid == "shield-silent" else ""
        self.fake.choice.return_value = ("/", "t")
        server._drive_scan.clear()

    def tearDown(self):
        self.server._drive_scan.clear()
        shutil.rmtree(self.tmp)

    def test_strony_i_folder_w_podpisie(self):
        s = self.server
        with mock.patch.object(s, "get_drive", return_value=self.fake), \
                mock.patch.object(s, "card_dir", return_value=self.card):
            code, _, page = s.drive_media_page("shield-silent", 0, 3)
            self.assertEqual((code, page["total"], page["truncated"]), (200, 7, False))
            self.assertEqual([x["name"] for x in page["items"]], ["z6.jpg", "z5.jpg", "z4.jpg"])
            self.assertEqual((page["items"][0]["folder"], page["items"][1]["folder"]), ("Polo", "Cupra"))
            self.assertEqual(page["items"][0]["path"], "media/drive/Polo/z6.jpg")
            self.assertEqual(page["items"][0]["source"], "drive")
            self.assertEqual([x["name"] for x in s.drive_media_page("shield-silent", 6, 3)[2]["items"]], ["z0.jpg"])
            self.assertEqual(s.drive_media_page("shield-silent", "x", 3)[0], 400)
            with mock.patch.object(s, "DRIVE_SCAN_FILES", 2):
                s._drive_scan.clear()
                self.assertTrue(s.drive_media("shield-silent")["truncated"])
            s._drive_scan.clear()
            self.assertEqual(s.drive_media("inny"), {"items": [], "truncated": False})


if __name__ == "__main__":
    unittest.main()
