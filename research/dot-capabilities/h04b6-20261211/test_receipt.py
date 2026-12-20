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
        self.assertTrue(b["kill_call_returned"])
        self.assertEqual(b["stdout_lines"],["started"])
        self.assertEqual(b["service_stop"],"NOT_TESTED")

from unittest.mock import patch, Mock
import subprocess

class DeadlineBoundary(unittest.TestCase):
    def run_fixture(self, ticks, *, ret=0, timeout=False, never_reap=False, kill_race=False):
        child=Mock()
        child.returncode=ret
        child.poll.return_value=None
        if kill_race:
            child.kill.side_effect=ProcessLookupError
        ok=(b"started\nfinished\n", b"")
        partial=subprocess.TimeoutExpired("fixture", 1, output=b"started\n", stderr=None)
        child.communicate.side_effect=([partial, partial] if never_reap else [partial, ok]) if timeout else None
        child.communicate.return_value=ok
        with patch("receipt.time.monotonic_ns", side_effect=ticks), patch("receipt.subprocess.Popen", return_value=child) as spawn:
            actual=deadline(1, .01)
        return actual, child, spawn

    def test_spawn_cost_reduces_wait(self):
        r,c,_=self.run_fixture([0,0,400_000_000,500_000_000])
        self.assertAlmostEqual(c.communicate.call_args.kwargs["timeout"],.6)
        self.assertEqual(r["decision"],"COMPLETED")

    def test_pre_spawn_expiry_no_child(self):
        r,c,s=self.run_fixture([0,1_000_000_000])
        s.assert_not_called(); self.assertEqual(r["decision"],"DEADLINE_BEFORE_SPAWN")
        self.assertIsNone(r["process_observed_exit_elapsed_ns"])

    def test_spawn_exceeded_no_fresh_budget(self):
        r,c,_=self.run_fixture([0,0,1_200_000_000,1_200_000_001,1_200_000_002])
        c.communicate.assert_called_once_with(timeout=2)
        self.assertEqual(r["communication_budget_s"],0)
        self.assertEqual(r["decision"],"DEADLINE_REACHED")

    def test_at_deadline_not_success(self):
        r,_,_=self.run_fixture([0,0,0,1_000_000_000]); self.assertEqual(r["decision"],"COMPLETION_NOT_PROVEN_IN_TIME")

    def test_after_deadline_not_success(self):
        r,_,_=self.run_fixture([0,0,0,1_000_000_001]); self.assertEqual(r["decision"],"COMPLETION_NOT_PROVEN_IN_TIME")

    def test_nonzero_not_success(self):
        r,_,_=self.run_fixture([0,0,0,100_000_000],ret=2); self.assertEqual(r["decision"],"PROCESS_FAILED")

    def test_reap_timeout_not_empty_or_complete(self):
        r,c,_=self.run_fixture([0,0,0,1_000_000_000,1_000_000_001],ret=None,timeout=True,never_reap=True)
        self.assertEqual(c.kill.call_count,1); self.assertFalse(r["recovery_complete"])
        self.assertIsNone(r["process_observed_exit_elapsed_ns"])
        self.assertEqual(r["stderr"]["status"],"UNOBSERVED"); self.assertEqual(r["stdout"]["bytes"],8)

    def test_poll_kill_race_no_false_call_return(self):
        r,c,_=self.run_fixture([0,0,0,1_000_000_000,1_000_000_001,1_000_000_002],timeout=True,kill_race=True)
        self.assertFalse(r["kill_call_returned"]); self.assertTrue(r["recovery_complete"])

    def test_early_timeout_not_deadline(self):
        r,_,_=self.run_fixture([0,0,0,100_000_000,100_000_001,100_000_002],timeout=True)
        self.assertEqual(r["decision"],"TIMEOUT_BEFORE_DEADLINE")

    def test_invalid_inputs_no_spawn(self):
        for limit,worker in [(0,.01),(-1,.01),(float("inf"),.01),(float("nan"),.01),(True,.01),(1,-1),(1,6),(10**1000,.01)]:
            with self.subTest(limit=limit,worker=worker), patch("receipt.subprocess.Popen") as spawn:
                with self.assertRaises(ValueError): deadline(limit,worker)
                spawn.assert_not_called()

    def test_raw_bytes_and_empty_are_distinct(self):
        r,_,_=self.run_fixture([0,0,0,100_000_000])
        self.assertEqual(r["stdout"]["bytes"],17)
        self.assertEqual(r["stderr"]["bytes"],0)
        self.assertEqual(r["stderr"]["status"],"OBSERVED")

    def test_kill_return_does_not_prove_signal_delivery(self):
        r,c,_=self.run_fixture([0,0,0,1_000_000_000,1_000_000_001,1_000_000_002],timeout=True)
        self.assertTrue(r["kill_call_returned"]); self.assertEqual(r["returncode"],0)
        self.assertNotIn("signal_sent",r); self.assertEqual(c.kill.call_count,1)
