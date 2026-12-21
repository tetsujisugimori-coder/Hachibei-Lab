"""H04-B6 benign fixtures. No service credentials, thread or product controls."""
from __future__ import annotations
import base64
import hashlib
import math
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

def _seconds(value: float, *, positive: bool) -> float:
    # Bound this fixture, not arbitrary real service processes.
    if type(value) not in (int, float):
        raise ValueError("duration must be numeric")
    if not (0 <= value <= 5) or (positive and value == 0):
        raise ValueError("duration outside fixture budget")
    return float(value)


def _output(data: bytes | None) -> dict:
    if data is None:
        return {"status": "UNOBSERVED"}
    return {"status": "OBSERVED", "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "base64": base64.b64encode(data).decode("ascii")}


def deadline(limit: float, worker_seconds: float) -> dict:
    # Actual owned, bounded local fixture only; no real service control.
    limit = _seconds(limit, positive=True)
    worker_seconds = _seconds(worker_seconds, positive=False)
    budget_ns = math.ceil(limit * 1_000_000_000)
    started = time.monotonic_ns()
    due = started + budget_ns
    kill_call_returned = False
    stop_requested_ns = None
    exit_observed_ns = None
    returncode = None
    stdout = stderr = None
    recovery_complete = False
    communication_budget_s = None
    decision = "UNKNOWN"
    before_spawn = time.monotonic_ns()
    if before_spawn >= due:
        decision = "DEADLINE_BEFORE_SPAWN"
        decision_ns = before_spawn
        spawn_observed_ns = None
    else:
        child = subprocess.Popen([sys.executable, "-c",
            "import sys,time; print('started',flush=True); time.sleep(float(sys.argv[1])); print('finished',flush=True)",
            str(worker_seconds)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=False)
        spawn_observed_ns = time.monotonic_ns()
        remaining = due - spawn_observed_ns
        communication_budget_s = max(0, remaining) / 1_000_000_000
        try:
            if remaining <= 0:
                decision = "DEADLINE_REACHED"
                decision_ns = spawn_observed_ns
            else:
                stdout, stderr = child.communicate(timeout=communication_budget_s)
                decision_ns = time.monotonic_ns()
                returncode = child.returncode
                exit_observed_ns = decision_ns if returncode is not None else None
                recovery_complete = returncode is not None
                if decision_ns >= due:
                    # Exit may have preceded observation; do not assert timely completion.
                    decision = "COMPLETION_NOT_PROVEN_IN_TIME"
                elif returncode == 0:
                    decision = "COMPLETED"
                elif returncode is not None:
                    decision = "PROCESS_FAILED"
        except subprocess.TimeoutExpired as exc:
            decision_ns = time.monotonic_ns()
            decision = "DEADLINE_REACHED" if decision_ns >= due else "TIMEOUT_BEFORE_DEADLINE"
            stdout, stderr = exc.output, exc.stderr

        if not recovery_complete:
            if child.poll() is None:
                stop_requested_ns = time.monotonic_ns()
                try:
                    child.kill()
                    # A normal return does not prove actual signal delivery.
                    kill_call_returned = True
                except ProcessLookupError:
                    # Child exited in the poll/kill race. Reap and observe separately.
                    pass
            try:
                stdout, stderr = child.communicate(timeout=2)
                returncode = child.returncode
                exit_observed_ns = time.monotonic_ns() if returncode is not None else None
                recovery_complete = returncode is not None
            except subprocess.TimeoutExpired as exc:
                # Do not label partial/unknown output complete; no unbounded wait.
                stdout = exc.output if exc.output is not None else stdout
                stderr = exc.stderr if exc.stderr is not None else stderr
                returncode = child.poll()
                if returncode is not None:
                    exit_observed_ns = time.monotonic_ns()
    def elapsed(t: int | None) -> int | None:
        return None if t is None else t - started
    return {"clock": "monotonic_ns", "planned_limit_s": limit,
            "communication_budget_s": communication_budget_s,
            "spawn_observed_elapsed_ns": elapsed(spawn_observed_ns),
            "decision": decision, "deadline_elapsed_ns": elapsed(decision_ns),
            "stop_requested_elapsed_ns": elapsed(stop_requested_ns),
            "process_observed_exit_elapsed_ns": elapsed(exit_observed_ns),
            "kill_call_returned": kill_call_returned, "returncode": returncode,
            "recovery_complete": recovery_complete,
            "output_status": "COLLECTED" if recovery_complete else
                             "PARTIAL_OR_UNOBSERVED",
            "stdout": _output(stdout), "stderr": _output(stderr),
            "stdout_lines": None if stdout is None else stdout.decode("utf-8", errors="replace").splitlines(),
            "service_stop": "NOT_TESTED"}

if __name__ == "__main__":
    print(json.dumps({"early":deadline(0.80,0.015),"overdue":deadline(0.25,1.0)},indent=2))
