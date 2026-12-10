import unittest
from receipt import describe, compare, deadline
class Test(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(describe("日\t A\u3000\r\n\n")["bytes"],12)
        self.assertEqual(describe("日\t A\u3000\r\n\n")["bare_lf"],1)
    def test_lf(self):
        self.assertEqual(compare("x\r\n","x\n","display")["result"],"DIFFERENT")
    def test_trailing(self):
        self.assertEqual(compare("x\n","x","display")["result"],"DIFFERENT")
    def test_space(self):
        self.assertEqual(compare("x\u3000","x ","display")["result"],"DIFFERENT")
    def test_missing(self):
        self.assertEqual(compare("x",None,"display")["result"],"MISSING")
    def test_equal(self):
        self.assertEqual(compare("あ\tＡ\n","あ\tＡ\n","display")["result"],"MATCH")
    def test_process(self):
        a=deadline(0.8,.01); b=deadline(.25,1)
        self.assertEqual(a["decision"],"COMPLETED")
        self.assertEqual(a["stdout_lines"],["started","finished"])
        self.assertTrue(b["signal_sent"])
        self.assertEqual(b["stdout_lines"],["started"])
        self.assertEqual(b["service_stop"],"NOT_TESTED")
