# Jason Baffour and Eddie Heller - Turtle Compiler Test Suite

from pathlib import Path

import re
# subprocess starts main.py and run_vm.py as separate Python processes
import subprocess
# sys.executable uses the same Python interpreter as this test runner
import sys
# tempfile keeps generated .tc and .svg files out of the main project folder
import tempfile

# Find the project root (the folder containing this run_tests.py file)
ROOT = Path(__file__).resolve().parent
# Locate the test programs and the two existing entry points
TEST_DIR = ROOT / "test"
COMPILER = ROOT / "src" / "main.py"
VM = ROOT / "src" / "run_vm.py"

# Valid program --> Compiles and executes successfully --> PASS
# Invalid program --> Correctly detects the expected error --> PASS
# Valid program fails or invalid program isn't correctly rejected --> FAIL
# Define each test file and its expected outcome
# "valid" means compilation and VM execution should succeed
# If a test fails for the wrong reason, it must be reported as FAIL
# These expected outcomes are based on the test filenames
CASES = [
    ("square.turtle", "valid"),
    ("two_squares.turtle", "valid"),
    ("procedure.turtle", "valid"),
    ("circle.turtle", "valid"),
    ("negative_loops.turtle", "valid"),
    ("lexical_error.turtle", "lexical"),
    ("syntax_error.turtle", "syntax"),
    ("semantic_error_1.turtle", "semantic"),
    ("semantic_error_2.turtle", "semantic"),
    ("runtime_div_zero.turtle", "runtime"),
]

# Error prefixes are added by main.py to identify which compiler stage failed
ERROR_PREFIXES = {
    "lexical": r"\blexical error\s*:",
    "syntax": r"\bsyntax error\b",
    "semantic": r"\bsemantic error\s*:",
}


def run_script(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *(str(arg) for arg in args)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )


def output_of(result):
    # Combine ordinary output and error output into one message to inspect
    return (result.stdout + "\n" + result.stderr).strip()


def check_case(filename, expected, workdir):
    # Check one Turtle test file and return (passed?, explanation)
    # First, confirm the named .turtle test actually exists
    source = TEST_DIR / filename
    if not source.is_file():
        return False, "test file not found"

    # Give each test its own generated instruction and drawing file
    # This prevents tests from reusing an older output.tc or output.svg
    tc_file = workdir / f"{source.stem}.tc"
    svg_file = workdir / f"{source.stem}.svg"
    try:
        compiled = run_script(COMPILER, source, tc_file)
    except subprocess.TimeoutExpired:
        return False, "compiler timed out"
    compiler_output = output_of(compiled)

    if expected in ERROR_PREFIXES:
        matches = bool(re.search(ERROR_PREFIXES[expected], compiler_output, re.I))
        if compiled.returncode != 0 and matches:
            return True, f"expected {expected} error detected"
        return False, f"expected {expected} error; compiler exit={compiled.returncode}; output: {compiler_output[-250:]}"
    
    if compiled.returncode != 0 or not tc_file.is_file():
        return False, f"compilation failed or no .tc produced: {compiler_output[-250:]}"
    try:
        executed = run_script(VM, tc_file, svg_file)
    except subprocess.TimeoutExpired:
        return False, "VM timed out"
    vm_output = output_of(executed)

    if expected == "runtime":
        # For this test, compilation must succeed but VM execution must fail
        # Do not count an unrelated VM crash as a correct runtime-error test
        # Accept an exception or explicit runtime-error report ONLY if
        # the output also identifies a divide-by-zero condition.
        divide_by_zero = bool(re.search(
            r"(?:division|divide|dividing|divisor|zero\s*division).{0,35}zero|"
            r"zero.{0,35}(?:division|divide|divisor)",
            vm_output, re.I | re.S,
        ))
        reported_failure = executed.returncode != 0 or bool(re.search(r"runtime error", vm_output, re.I))
        if divide_by_zero and reported_failure:
            return True, "expected divide-by-zero runtime error detected"
        return False, f"expected divide-by-zero runtime failure; VM exit={executed.returncode}; output: {vm_output[-250:]}"

    # For a valid program, require successful VM exit and an SVG file
    if executed.returncode != 0:
        return False, f"VM failed: {vm_output[-250:]}"
    if not svg_file.is_file():
        return False, "VM did not produce an SVG"
    # Check that the output contains an SVG opening tag
    # This is a basic output check, NOT proof of a geometrically correct drawing
    if "<svg" not in svg_file.read_text(encoding="utf-8"):
        return False, "generated SVG is not valid-looking SVG text"
    return True, "compiled, executed, and generated SVG"

def main():
    # Before testing, make sure the compiler, VM driver, and tests folder exist
    missing = [p for p in (COMPILER, VM, TEST_DIR) if not p.exists()]
    if missing:
        for path in missing:
            print(f"Missing: {path}")
        return 1

    passed = 0
    with tempfile.TemporaryDirectory(prefix="turtle_tests_") as tmp:
        workspace = Path(tmp)
        for filename, expected in CASES:
            ok, detail = check_case(filename, expected, workspace)
            passed += ok
            print(f"{'PASS' if ok else 'FAIL'}  {filename} — {detail}")

    # Return exit code 0 only when every test passes; otherwise return 1
    print(f"\n{passed}/{len(CASES)} tests passed")
    return 0 if passed == len(CASES) else 1


# Run this suite only when run_tests.py is executed directly
if __name__ == "__main__":
    sys.exit(main())


