#!/usr/bin/env python3
"""Local, deterministic Geode build fixer.

No AI, API keys, or generated code. Only reviewed, exact-match repairs are
applied. Every repair is followed by a fresh configure + compile. Unknown
errors are reported and left untouched rather than guessed at.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports" / "autofix"
MAX_ATTEMPTS = 15

def fingerprint():
    digest = hashlib.sha256()
    candidates = [ROOT / "CMakeLists.txt", ROOT / "mod.json"]
    candidates += list((ROOT / "src").rglob("*")) if (ROOT / "src").exists() else []
    for path in sorted(p for p in candidates if p.is_file()):
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()

def run_build_command(args, log_path):
    print("\n$ " + " ".join(args), flush=True)
    proc = subprocess.run(args, cwd=ROOT, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output = proc.stdout or ""
    log_path.write_text(output)
    print(output[-18000:], flush=True)
    return proc.returncode, output

def replace_in_sources(old, new, description, expected=None):
    changed = []
    for path in sorted((ROOT / "src").rglob("*")):
        if not path.is_file() or path.suffix not in {".h", ".hpp", ".cpp", ".cc"}:
            continue
        before = path.read_text(errors="replace")
        count = before.count(old)
        if not count:
            continue
        if expected is not None and count != expected:
            print(f"REFUSED {description}: {path.relative_to(ROOT)} has {count} matches; expected {expected}")
            continue
        path.write_text(before.replace(old, new))
        changed.append(f"{path.relative_to(ROOT)}: {description}")
    return changed

def ensure_cxx23(output):
    if not re.search(r"c\+\+23|C\+\+23|requires.*c\+\+23", output, re.I):
        return []
    path = ROOT / "CMakeLists.txt"
    data = path.read_text()
    match = re.search(r"(?m)^set\(CMAKE_CXX_STANDARD\s+(\d+)\s*\)", data)
    if match and int(match.group(1)) >= 23:
        return []
    if match:
        updated = data[:match.start(1)] + "23" + data[match.end(1):]
    else:
        anchor = "cmake_minimum_required(VERSION 3.21)"
        if data.count(anchor) != 1:
            print("REFUSED C++23 patch: CMake insertion anchor is not unique")
            return []
        updated = data.replace(anchor, anchor + "\n\nset(CMAKE_CXX_STANDARD 23)\nset(CMAKE_CXX_STANDARD_REQUIRED ON)", 1)
    path.write_text(updated)
    return ["CMakeLists.txt: set required C++ standard to C++23"]

def ensure_modify_header(output):
    """Repair Geode's explicit modified-class header requirement."""
    if not re.search(r"Modified class not recognized.*include <Geode/modify/", output, re.I | re.S):
        return []

    source_files = sorted((ROOT / "src").rglob("*.cpp"))
    for path in source_files:
        data = path.read_text(errors="replace")
        match = re.search(r"class\\s+\\$modify\\s*\\(\\s*\\w+\\s*,\\s*(\\w+)\\s*\\)", data)
        if not match:
            continue

        base_class = match.group(1)
        required = f"#include <Geode/modify/{base_class}.hpp>"
        if required in data:
            continue

        geode_include = "#include <Geode/Geode.hpp>"
        if data.count(geode_include) != 1:
            print(f"REFUSED Geode header patch: {path.relative_to(ROOT)} has no unique Geode include anchor")
            continue

        path.write_text(data.replace(geode_include, geode_include + "\\n" + required, 1))
        return [f"{path.relative_to(ROOT)}: added required Geode modify header for {base_class}"]

    return []


def apply_known_repairs(output):
    changes = []
    changes += ensure_modify_header(output)
    # Argon v2 migration: this exact old include is known to be invalid.
    if re.search(r"(?:fatal )?error:.*(?:argon\.hpp|dankmeme\.argon).*file not found", output, re.I):
        changes += replace_in_sources(
            "#include <argon.hpp>",
            "#include <dankmeme.argon/argon.hpp>",
            "migrated Argon v1 header include to the documented Argon v2 path",
        )
    changes += ensure_cxx23(output)

    # Keep this list intentionally narrow. Unknown C++ API/type errors need a
    # verified migration, not a guessed textual substitution.
    return changes

def summarize(output):
    pattern = re.compile(r"(?:fatal error:| error:|undefined reference|FAILED:|CMake Error)", re.I)
    lines = [line.strip() for line in output.splitlines() if pattern.search(line)]
    return lines[-80:]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-attempts", type=int, default=MAX_ATTEMPTS)
    args = parser.parse_args()
    limit = min(max(args.max_attempts, 1), MAX_ATTEMPTS)
    REPORTS.mkdir(parents=True, exist_ok=True)
    seen = set()
    history = []

    for attempt in range(1, limit + 1):
        print(f"\n===== AUTHENTICATION TESTING BUILD {attempt}/{limit} =====", flush=True)
        configure_log = REPORTS / f"attempt-{attempt}-configure.log"
        code, configure_output = run_build_command(
            ["docker", "exec", "builder", "cmake", "--preset", "ios",
             "--presets-file", "/docker/CMakePresets.json",
             "-DCMAKE_CXX_SCAN_FOR_MODULES=OFF",
             "-DGEODE_DONT_USE_CCACHE=ON"],
            configure_log,
        )
        output = configure_output
        stage = "configure"

        if code == 0:
            build_log = REPORTS / f"attempt-{attempt}-build.log"
            code, output = run_build_command(
                ["docker", "exec", "builder", "cmake", "--build",
                 "--preset", "ios", "--presets-file",
                 "/docker/CMakePresets.json", "--parallel"],
                build_log,
            )
            stage = "compile"

        if code == 0:
            print("\nBUILD SUCCESS: the iOS Geode package has compiled.")
            (REPORTS / "autofix-summary.json").write_text(json.dumps({
                "success": True, "attempts_used": attempt,
                "max_attempts": limit, "history": history
            }, indent=2) + "\n")
            return 0

        before = fingerprint()
        changes = apply_known_repairs(output)
        after = fingerprint()
        history.append({
            "attempt": attempt, "stage": stage, "exit_code": code,
            "repairs": changes, "diagnostics": summarize(output)
        })

        if before == after or after in seen:
            print("\nAUTO-FIX STOPPED: no new reviewed local repair applies.")
            print("Unrecognized diagnostics were preserved in the attempt logs.")
            break
        seen.add(after)
        print("\nLOCAL REPAIRS APPLIED:")
        for change in changes:
            print("  - " + change)
        print("Reconfiguring and compiling the updated source...")

    (REPORTS / "autofix-summary.json").write_text(json.dumps({
        "success": False, "attempts_used": len(history),
        "max_attempts": limit, "history": history
    }, indent=2) + "\n")
    print(f"\nAUTO-FIX FAILED after {len(history)} build attempt(s).", file=sys.stderr)
    print("No speculative edits were made. See reports/autofix/ for full logs.", file=sys.stderr)
    return 1

if __name__ == "__main__":
    raise SystemExit(main())
