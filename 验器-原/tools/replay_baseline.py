#!/usr/bin/env python3
"""Replay five pinned inputs through externally supplied, original checkers.

Python only verifies file hashes, runs processes, and matches recorded diagnostics.
It does not implement a proof checker or establish the Riemann Hypothesis.
Requires Python 3.9+ and locally built nanoda_bin and con-leche executables.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone


REPO = Path(__file__).resolve().parent.parent
TIMEOUT_SECONDS = 30
CASE_NAMES = {
    "identity-good",
    "identity-bad-proof",
    "identity-unpermitted-axiom",
    "upstream-punit-prefix",
    "upstream-proj-from-prop",
}
RUST_POLICY = {
    "num_threads": 1,
    "permitted_axioms": [],
    "unpermitted_axiom_hard_error": True,
    "unsafe_permit_all_axioms": False,
    "nat_extension": False,
    "string_extension": False,
    "print_success_message": True,
    "pp_to_stdout": True,
    "print_axioms": True,
}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def repo_file(relative):
    """Accept only normalized relative paths whose resolved file stays in REPO."""
    if not isinstance(relative, str) or not relative or "\\" in relative or "\0" in relative:
        raise ValueError("fixture must be a nonempty repository-relative POSIX path")
    path = PurePosixPath(relative)
    if path.is_absolute() or any(part in ("", ".", "..") for part in relative.split("/")):
        raise ValueError(f"unsafe fixture path: {relative!r}")
    resolved = REPO.joinpath(*path.parts).resolve(strict=True)
    try:
        resolved.relative_to(REPO)
    except ValueError:
        raise ValueError(f"fixture resolves outside repository: {relative!r}") from None
    if not resolved.is_file():
        raise ValueError(f"fixture is not a regular file: {relative!r}")
    return resolved


def validate_expectation(value, label):
    if not isinstance(value, dict) or type(value.get("exit_code")) is not int:
        raise ValueError(f"{label}: expected exit_code must be an integer")
    if set(value) - {"exit_code", "stdout_contains", "stderr_contains"}:
        raise ValueError(f"{label}: unknown expectation field")
    result = {"exit_code": value["exit_code"]}
    for field in ("stdout_contains", "stderr_contains"):
        if field not in value:
            continue
        needles = value[field]
        if isinstance(needles, str):
            needles = [needles]
        if not isinstance(needles, list) or not needles or any(
            not isinstance(needle, str) or not needle.strip() for needle in needles
        ):
            raise ValueError(f"{label}: {field} must contain nonempty diagnostic strings")
        result[field] = needles
    if not any(field in result for field in ("stdout_contains", "stderr_contains")):
        raise ValueError(f"{label}: at least one diagnostic match is required")
    return result


def load_cases():
    manifest_path = repo_file("baseline/cases.json")
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("baseline/cases.json requires schema_version 1")
    cases = manifest.get("cases")
    if not isinstance(cases, list) or len(cases) != 5:
        raise ValueError("baseline must contain exactly the five recorded cases")
    validated = []
    names = set()
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError("each case must be an object")
        name = case.get("name")
        if not isinstance(name, str) or name not in CASE_NAMES or name in names:
            raise ValueError(f"unknown or duplicate baseline case: {name!r}")
        names.add(name)
        expected_hash = case.get("sha256")
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
            raise ValueError(f"{name}: sha256 must be 64 lowercase hexadecimal characters")
        data = repo_file(case.get("fixture")).read_bytes()
        actual_hash = digest(data)
        if actual_hash != expected_hash:
            raise ValueError(f"{name}: fixture SHA256 mismatch: {actual_hash}")
        expected = case.get("expected")
        if not isinstance(expected, dict) or set(expected) != {"rust", "lean"}:
            raise ValueError(f"{name}: both rust and lean expectations are required")
        validated.append({
            "name": name,
            "fixture": case["fixture"],
            "sha256": actual_hash,
            "data": data,
            "expected": {
                engine: validate_expectation(expected[engine], f"{name}/{engine}")
                for engine in ("rust", "lean")
            },
        })
    return manifest_bytes, validated


def executable_path(raw):
    path = Path(raw).expanduser().resolve(strict=True)
    if not path.is_file() or not os.access(path, os.X_OK):
        raise ValueError(f"not an executable file: {path}")
    return path


def stop_process(process):
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
    except ProcessLookupError:
        pass
    process.wait()


def run_case(case, engine, command, out):
    stem = f"{case['name']}.{engine}"
    stdout_path = out / "logs" / f"{stem}.stdout.log"
    stderr_path = out / "logs" / f"{stem}.stderr.log"
    overrides = {"LEAN_NUM_THREADS": "1", "TMPDIR": str(out / "tmp")}
    env = os.environ.copy()
    env.update(overrides)
    started = utc_now()
    monotonic_start = time.monotonic()
    return_code = None
    timed_out = False
    launch_error = None
    with stdout_path.open("xb") as stdout_file, stderr_path.open("xb") as stderr_file:
        try:
            process = subprocess.Popen(
                command, cwd=out, env=env, stdin=subprocess.DEVNULL,
                stdout=stdout_file, stderr=stderr_file, start_new_session=(os.name == "posix"),
            )
        except OSError as error:
            launch_error = str(error)
        else:
            try:
                return_code = process.wait(timeout=TIMEOUT_SECONDS)
            except subprocess.TimeoutExpired:
                timed_out = True
                stop_process(process)
                return_code = process.returncode
            except BaseException:
                stop_process(process)
                raise
    elapsed = round(time.monotonic() - monotonic_start, 6)
    stdout_bytes = stdout_path.read_bytes()
    stderr_bytes = stderr_path.read_bytes()
    output = {
        "stdout": stdout_bytes.decode("utf-8", errors="replace"),
        "stderr": stderr_bytes.decode("utf-8", errors="replace"),
    }
    expected = case["expected"][engine]
    diagnostic_checks = [
        {"stream": stream, "contains": needle, "matched": needle in output[stream]}
        for stream in ("stdout", "stderr")
        for needle in expected.get(f"{stream}_contains", [])
    ]
    exit_matches = return_code == expected["exit_code"]
    record = {
        "case": case["name"], "engine": engine,
        "fixture": case["fixture"], "fixture_sha256": case["sha256"],
        "input_snapshot": f"inputs/{case['name']}.jsonl",
        "command": command, "cwd": str(out), "environment_overrides": overrides,
        "started_utc": started, "ended_utc": utc_now(), "elapsed_seconds": elapsed,
        "timeout_seconds": TIMEOUT_SECONDS, "timed_out": timed_out,
        "exit_code": return_code, "launch_error": launch_error,
        "expected": expected, "exit_code_matches": exit_matches,
        "diagnostic_checks": diagnostic_checks,
        "matches_expected": not timed_out and launch_error is None and exit_matches
        and all(check["matched"] for check in diagnostic_checks),
        "stdout_path": stdout_path.relative_to(out).as_posix(),
        "stderr_path": stderr_path.relative_to(out).as_posix(),
        "stdout_sha256": digest(stdout_bytes), "stderr_sha256": digest(stderr_bytes),
        **output,
    }
    write_json(out / "logs" / f"{stem}.json", record)
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nanoda", required=True, metavar="PATH", help="locally built original nanoda_bin")
    parser.add_argument("--con-leche", required=True, metavar="PATH", help="locally built original con-leche")
    parser.add_argument("--out", metavar="PATH", help="new, nonexistent output directory (default: temporary directory)")
    args = parser.parse_args()
    try:
        binaries = {"rust": executable_path(args.nanoda), "lean": executable_path(args.con_leche)}
        manifest_bytes, cases = load_cases()
        if args.out:
            out = Path(args.out).expanduser().absolute()
            out.mkdir(mode=0o700, exist_ok=False)
            out = out.resolve()
        else:
            out = Path(tempfile.mkdtemp(prefix="dao-riemann-baseline-")).resolve()
        for directory in ("inputs", "configs", "logs", "tmp"):
            (out / directory).mkdir()
        (out / "cases.json").write_bytes(manifest_bytes)
        for case in cases:
            (out / "inputs" / f"{case['name']}.jsonl").write_bytes(case["data"])
        report = {
            "schema_version": 1,
            "scope": "Five shared small-input baseline cases; no Riemann Hypothesis proof is checked.",
            "interpretation": "Matches compare exit codes and diagnostics only. Lean exit 2 means declined/not implemented, not invalid.",
            "started_utc": utc_now(), "completed": False, "all_expected": False,
            "manifest": "baseline/cases.json", "manifest_sha256": digest(manifest_bytes),
            "host": {"system": platform.system(), "machine": platform.machine(), "python": platform.python_version()},
            "binaries": {
                engine: {"path": str(path), "sha256": digest(path.read_bytes()), "bytes": path.stat().st_size}
                for engine, path in binaries.items()
            },
            "policy": {"timeout_seconds_per_invocation": TIMEOUT_SECONDS, "sequential": True,
                       "rust": RUST_POLICY, "lean": ["--verified", "--jobs=1"]},
            "results": [],
        }
        write_json(out / "results.json", report)
        print(f"Results: {out}", flush=True)
        for case in cases:
            fixture = out / "inputs" / f"{case['name']}.jsonl"
            config = out / "configs" / f"{case['name']}.json"
            write_json(config, {"export_file_path": str(fixture), **RUST_POLICY})
            commands = {
                "rust": [str(binaries["rust"]), str(config)],
                "lean": [str(binaries["lean"]), "--verified", "--jobs=1", str(fixture)],
            }
            for engine in ("rust", "lean"):
                record = run_case(case, engine, commands[engine], out)
                report["results"].append(record)
                write_json(out / "results.json", report)
                status = "MATCH" if record["matches_expected"] else "MISMATCH"
                print(f"{case['name']} / {engine}: {status} (exit {record['exit_code']})", flush=True)
        report["completed"] = True
        report["ended_utc"] = utc_now()
        report["all_expected"] = all(record["matches_expected"] for record in report["results"])
        write_json(out / "results.json", report)
        return 0 if report["all_expected"] else 1
    except (OSError, ValueError) as error:
        print(f"Replay setup/recording error: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Replay interrupted; any partial results remain in the new output directory.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
