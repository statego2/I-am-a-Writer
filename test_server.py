import tempfile, unittest, os
from pathlib import Path
from unittest.mock import patch
import server

def project(title="Test"):
    return {"version":3,"title":title,"vision":"","world":[],"scenes":[],"chapters":[],"conversation":[]}

class Storage(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.old=server.DATA,server.RELEASES
        server.DATA=Path(self.temp.name)/"Data"
        server.RELEASES=Path(self.temp.name)/"Releases"
        server.init()
    def tearDown(self):
        server.DATA,server.RELEASES=self.old
        self.temp.cleanup()
    def test_persistence_history_and_conflict(self):
        first=server.store(project(),0)
        second=server.store(project("Changed"),first)
        with server.connect() as db:
            self.assertEqual(server.current(db),(second,project("Changed")))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0],2)
        with self.assertRaises(server.Conflict): server.store(project("Stale"),first)
        self.assertEqual(server.store(project("Changed"),second),second)
        backup=server.backup("test")
        self.assertTrue((server.DATA/"Backups"/backup).is_file())
    def test_invalid_project_does_not_replace(self):
        rev=server.store(project(),0)
        with self.assertRaises(ValueError): server.store({"version":4},rev)
        with server.connect() as db: self.assertEqual(server.current(db),(rev,project()))
    def test_failed_release_does_not_replace_data(self):
        rev=server.store(project(),0)
        with patch.object(server,"git",side_effect=RuntimeError("network")):
            with self.assertRaises(RuntimeError): server.update(rev)
        with server.connect() as db: self.assertEqual(server.current(db),(rev,project()))
    def test_atomic_write(self):
        target=server.DATA/"atomic.json"
        server.atomic(target,b"old")
        with patch.object(os,"replace",side_effect=OSError("interrupted")):
            with self.assertRaises(OSError): server.atomic(target,b"new")
        self.assertEqual(target.read_bytes(),b"old")

if __name__=="__main__": unittest.main()
