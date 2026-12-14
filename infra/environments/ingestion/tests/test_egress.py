import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("check_egress", Path(__file__).parents[1] / "check_egress.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


class EgressTests(unittest.TestCase):
    def test_matches_exact_public_host(self):
        self.assertTrue(guard.check_egress("8.8.8.8/32", "8.8.8.8\n"))

    def test_changed_host_fails_closed(self):
        with self.assertRaises(ValueError):
            guard.check_egress("8.8.8.8/32", "8.8.4.4")

    def test_private_and_wide_networks_rejected(self):
        for cidr in ["8.8.8.0/24", "0.0.0.0/0", "10.0.0.1/32", "224.0.0.1/32"]:
            with self.subTest(cidr=cidr), self.assertRaises(ValueError):
                guard.check_egress(cidr, "8.8.8.8")


if __name__ == "__main__":
    unittest.main()
