# Eddie Heller
# Driver for the Turtle virtual machine: assembles a .tc file, runs it, writes an .svg file
# usage: python src/run_vm.py <file.tc> [output.svg]

import sys

from bytecode import Bytecode
from vm.vm import VM

if len(sys.argv) not in (2, 3):
    sys.exit("usage: python src/run_vm.py <file.tc> [output.svg]")

FILENAME = sys.argv[1]
OUTPUT = sys.argv[2] if len(sys.argv) == 3 else "output.svg"

with open(FILENAME, "r") as f:
    code = f.read()

bytecode = Bytecode(code)
runtime = VM(bytecode)
try:
    svg = runtime.run()
except RuntimeError as e:
    sys.exit(str(e))

with open(OUTPUT, "w") as f:
    f.write(svg.svg())
print("Program exited")
