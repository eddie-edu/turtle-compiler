# Eddie Heller
# 11/2/2026
# Virtual Machine for the Turtle Language
# Outputs an .svg file

import sys
import math

from utils.SvgOutput import SvgOutput

class ArgStack:
    def __init__(self):
        self.stack = []

    def push(self, val):
        self.stack.append(val)

    def pop(self):
        if len(self.stack) == 0:
            raise ValueError("Empty argument stack")
        return self.stack.pop()

def run_bytecode(bytecode) -> SvgOutput:
    lines = bytecode.splitlines()
    arg_stack = ArgStack()
    variables = {}

    pen_down = False
    x = 0
    y = 0
    rotation = 0 #in RADIANS
    line_num = 0
    svg = SvgOutput()

    while line_num < len(lines): #opcode handling
        line = lines[line_num]
        line = line.split(";")[0].strip()  # remove all comments
        if line == "":
            lines.pop(line_num) #make sure the comment line is removed, no need to increment
            continue

        args = line.split()
        opcode = args.pop(0)

        match opcode.lower():
            case "jmp":
                address = int(args[0]) #make sure these are ints
                if address is None:
                    raise ValueError(f"Invalid address on JMP (line {line_num + 1})")
                elif address < 0 or address >= len(lines):
                    raise ValueError(f"Address out of bounds on JMP (line {line_num + 1})")

                line_num = address - 1  # subtract 1 as the loop will increment 1
            case "jz":
                address = int(args[0]) #make sure these are ints
                if address is None:
                    raise ValueError(f"Invalid address on JZ (line {line_num + 1})")
                elif address < 0 or address >= len(lines):
                    raise ValueError(f"Address out of bounds on JZ (line {line_num + 1})")

                value = arg_stack.pop()

                if value == 0:
                    line_num = address - 1  # subtract 1 as the loop will increment 1
            case "jle":
                address = int(args[0]) #make sure these are ints
                if address is None:
                    raise ValueError(f"Invalid address on JLE (line {line_num + 1})")
                elif address < 0 or address >= len(lines):
                    raise ValueError(f"Address out of bounds on JLE (line {line_num + 1})")

                value = arg_stack.pop()

                if value <= 0:
                    line_num = address - 1  # subtract 1 as the loop will increment 1
            case "push":
                arg = float(args[0])
                if arg is None:
                    raise ValueError(f"Invalid argument on PUSH (line {line_num + 1})")

                arg_stack.push(arg)
            case "store":
                var_name = str(args[0])
                if var_name is None:
                    raise ValueError(f"Invalid variable name on STORE (line {line_num + 1})")

                variables[var_name] = arg_stack.pop()
            case "load":
                var_name = str(args[0])
                if var_name is None:
                    raise ValueError(f"Invalid variable name on LOAD (line {line_num + 1})")
                elif var_name not in variables:
                    raise ValueError(f"Variable not found on LOAD (line {line_num + 1})")

                arg_stack.push(variables[var_name])
            case "halt":
                print("Program reached a breakpoint, exiting...")
                return svg

            #arithmetic
            case "add":
                n1 = float(arg_stack.pop())
                n2 = float(arg_stack.pop())
                arg_stack.push(n2 + n1)
            case "sub":
                n1 = float(arg_stack.pop())
                n2 = float(arg_stack.pop())
                arg_stack.push(n2 - n1)
            case "mul":
                n1 = float(arg_stack.pop())
                n2 = float(arg_stack.pop())
                arg_stack.push(n2 * n1)
            case "div":
                n1 = float(arg_stack.pop())
                n2 = float(arg_stack.pop())

                if n1 == 0:
                    raise RuntimeError("Runtime error: attempt to divide by zero")
                arg_stack.push(n2 / n1)

            #turtle specific
            case "pen_up":
                pen_down = False
            case "pen_down":
                pen_down = True
            case "turn":
                degrees = float(arg_stack.pop())
                rotation += math.radians(degrees)
            case "set_color":
                color_code = int(arg_stack.pop())
                if color_code < 0 or color_code > 0xFFFFFF:
                    raise ValueError(f"Runtime error: Invalid color code") #realistically, should never be called, as this will fail the regex check.
                color = color_code
            case "forward":
                steps = float(arg_stack.pop())
                x1 = x + math.sin(rotation) * steps
                y1 = y + math.cos(rotation) * steps
                
                if pen_down:
                    svg.draw_line(x, y, x1, y1, color) # TODO have this be the real color

                x = x1
                y = y1
            case _:
                raise ValueError(f"Invalid opcode {opcode}")

        print(line)
        line_num += 1 # increment line count
    print("Program fell off bottom with no breakpoint")
    return svg

if len(sys.argv) != 2:
    sys.exit("usage: python src/vm.py <file.tc>")

FILENAME = sys.argv[1]

with open(FILENAME, "r") as f:
    code = f.read()

svg = run_bytecode(code)

with open("output.svg", "w") as f:
    f.write(svg.svg())
print("Program exited")