import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "select-published.py")


class SelectPublishedTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name

    def composite(self, directory, *locations, extra=""):
        path = os.path.join(self.root, directory)
        os.makedirs(path, exist_ok=True)
        body = "".join(f"<child location='{loc}'/>" for loc in locations)
        with open(os.path.join(path, "compositeContent.xml"), "w") as f:
            f.write(f"<repository><children>{body}{extra}</children></repository>")

    def select(self, target):
        features = os.path.join(self.root, "new", target, "features")
        os.makedirs(features)
        open(os.path.join(features, f"org.testng.p2.feature_{target}.r1.jar"), "w").close()
        return subprocess.run(
            [sys.executable, SCRIPT, self.root, os.path.dirname(features)],
            capture_output=True, text=True)

    def publish(self, *versions, **kwargs):
        self.composite(".", *versions, **kwargs)
        for v in versions:
            self.composite(v, f"../updatesites/{v}.r0")

    def assertSelects(self, target, version):
        result = self.select(target)
        self.assertEqual(result.stdout.strip(), f"updatesites/{version}.r0", result.stderr)

    def assertFails(self, target, message):
        result = self.select(target)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)

    def test_new_version_ignores_order_and_compares_numbers(self):
        self.publish("7.13.0", "7.9.0", "7.12.0")
        self.assertSelects("7.14.0", "7.13.0")

    def test_rebuild(self):
        self.publish("7.12.0", "7.13.0")
        self.assertSelects("7.12.0", "7.12.0")

    def test_maintenance_release(self):
        self.publish("7.12.0", "7.13.0")
        self.assertSelects("7.12.1", "7.12.0")

    def test_commented_child(self):
        self.publish("7.13.0", extra="<!-- <child location='6.0.0'/> -->")
        self.assertSelects("7.14.0", "7.13.0")

    def test_nothing_older(self):
        self.publish("7.13.0")
        self.assertFails("7.12.0", "no published site")

    def test_ambiguous_site(self):
        self.publish("7.13.0")
        self.composite("7.13.0", "../updatesites/a", "../updatesites/b")
        self.assertFails("7.13.0", "exactly one child")


if __name__ == "__main__":
    unittest.main()
