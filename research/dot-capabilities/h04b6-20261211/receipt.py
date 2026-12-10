"""H04-B6 benign fixtures. No service credentials, thread or product controls."""
from __future__ import annotations
import hashlib
import json
import subprocess
import sys
import time

def describe(value: str) -> dict:
    data = value.encode("utf-8")
    return {
        "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "crlf": value.count("\r\n"),
        "bare_lf": value.count("\n") - value.count("\r\n"),
        "tabs": value.count("\t"), "wide_spaces": value.count("\u3000"),
        "ascii_spaces": value.count(" "), "trailing_lf": value.endswith("\n")
    }

def compare(expected: str, observed: str | None, source: str) -> dict:
    return {
        "source": source,
        "result": "MISSING" if observed is None else
                  "MATCH" if expected.encode() == observed.encode() else "DIFFERENT",
        "expected": describe(expected),
        "observed": None if observed is None else describe(observed)
    }

def deadline(limit: float, worker_seconds: float) -> dict:
    # Actual local process only; does not control a service thread.
    started = time.monotonic_ns()
    child = subprocess.Popen([sys.executable, "-c",
        "import sys,time; print('started',flush=True); time.sleep(float(sys.argv[1])); print('finished',flush=True)",
        str(worker_seconds)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    signal_sent = False
    try:
        stdout, _ = child.communicate(timeout=limit)
        decision = "COMPLETED"
        decision_ns = time.monotonic_ns()
    except subprocess.TimeoutExpired:
        decision_ns = time.monotonic_ns()
        decision = "DEADLINE_REACHED"
        if child.poll() is None:
            child.kill()
            signal_sent = True
        stdout, _ = child.communicate(timeout=2)
    finished_ns = time.monotonic_ns()
    return {"clock":"monotonic_ns","planned_limit_s":limit,
            "decision":decision,"deadline_elapsed_ns":decision_ns-started,
            "process_observed_exit_elapsed_ns":finished_ns-started,
            "signal_sent":signal_sent,"returncode":child.returncode,
            "stdout_lines":stdout.splitlines(),"service_stop":"NOT_TESTED"}

if __name__ == "__main__":
    print(json.dumps({"early":deadline(0.80,0.015),"overdue":deadline(0.25,1.0)},indent=2))
