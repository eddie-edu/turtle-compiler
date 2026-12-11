# compile into bytecode: python3 main.py [filename].turtle [output (optional, default is output.tc)]
# to run vm on bytecode: python3 run_vm.py [output].tc [output.svg (optional)]
#
# runs every compile stage in order: scanner -> parser -> semantic -> codegen -> assembler check
# and writes the assembly (.tc) file. running it is kept separate, in run_vm.py

import sys

from scanner import scanner
from parser import parse
from semantic import analyse
from codegen import generate
from bytecode import Bytecode

if len(sys.argv) not in (2, 3): #invalid # of arguments, show help command
    sys.exit("usage: python3 src/main.py <file.turtle> [output.tc]")

FILENAME = sys.argv[1]
OUTPUT = sys.argv[2] if len(sys.argv) == 3 else "output.tc"

with open(FILENAME, "r") as f:
    source = f.read() #read the .turtle tile

# track what stages is running, for more helpful errors
stage = "Lexical"
try:
    tokens = scanner(source)
    print("\n=== TOKENS ===")
    for token in tokens:
        print(token)

    stage = "Syntax"
    tree = parse(tokens)

    print("\n=== AST ===")
    print(tree)

    stage = "Semantic"
    analyse(tree)
    print("\n=== SEMANTIC ANALYSIS ===")
    print("Semantic analysis passed.")

    stage = "Code generation"
    assembly = generate(tree)
    print("\n=== GENERATED INSTRUCTIONS ===")
    print(assembly)

    stage = "Assembly"
    Bytecode(assembly)  #catch any bad bytecode
    print("\n=== ASSEMBLY VALIDATION ===")
    print("Assembly validation passed.")

except Exception as e:
    message = str(e)
    if not message.startswith(f"{stage} error"):  #add prefix to the stages that don't add it already
        message = f"{stage} error: {message}"
    sys.exit(message)  #error here

with open(OUTPUT, "w") as f:
    f.write(f"; compiled from {FILENAME}\n") #completed
    f.write(assembly)

print(f"Compiled {FILENAME} -> {OUTPUT}")
