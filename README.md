# Turtle Compiler

**Jason Baffour and Eddie Heller**
CMPSC 470: Compiler Construction
Penn State Abington

## Overview

Turtle is a small programming language written in Python that allows users to create drawings using commands such as forward, turn, penup, and pendown. The language also supports arithmetic expressions, variables, hexadecimal colors, repeat blocks, and procedures with parameters.

The compiler performs scanning, parsing, semantic analysis, and code generation. The generated instructions are executed by a virtual machine to produce SVG drawings.

## Requirements

Python 3.10 or newer. No additional Python packages are required.

## Running a Turtle Program

Open Terminal in the main project folder and run:

`python3 run_turtle.py test/square.turtle`

This command compiles the source file, executes the generated instructions using the virtual machine, and creates `output.svg`.

To run a different program, replace `test/square.turtle` with the path to another Turtle source file.

## Running the Test Suite

Run:

`python3 run_tests.py`

The test suite automatically runs ten programs. Five valid programs test compilation and SVG generation, while five error programs test lexical, syntax, semantic, and runtime error handling.

**Expected result: 10/10 tests passed.**

## Test Programs

The `test/` folder contains the Turtle source programs, and `test/results/` contains their saved expected outputs.

| Test Program | Expected Result |
|---|---|
| square.turtle | Generates a square SVG drawing |
| two_squares.turtle | Generates two squares |
| procedure.turtle | Generates shapes using procedures |
| circle.turtle | Generates a circle-like drawing |
| negative_loops.turtle | Executes a negative repeat count without drawing the repeated lines |
| lexical_error.turtle | Lexical error |
| syntax_error.turtle | Syntax error |
| semantic_error_1.turtle | Semantic error |
| semantic_error_2.turtle | Semantic error |
| runtime_div_zero.turtle | Division-by-zero runtime error |

## Project Files

- `src/` — Compiler and virtual machine implementation.
- `test/` — Turtle test programs.
- `test/results/` — Saved SVG drawings and expected error outputs.
- `run_turtle.py` — Runs one Turtle program from source to SVG.
- `run_tests.py` — Executes the automated test suite.
