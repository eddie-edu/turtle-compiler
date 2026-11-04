from .classes import ArgStack
from bytecode import Bytecode, Instruction
from .opcodes import opcodes
import math

from .SvgOutput import SvgOutput


class Turtle:
    svg: SvgOutput
    x: float = 0
    y: float = 0
    rotation: float = 0 #radians
    color: int = 0 #black as default
    pen_down: bool = False

    def __init__(self, svg: SvgOutput):
        self.svg: SvgOutput = svg

    def forward(self, steps: int):
        x1 = self.x + math.sin(self.rotation) * steps
        y1 = self.y + math.cos(self.rotation) * steps

        if self.pen_down:
            self.svg.draw_line(self.x, self.y, x1, y1, self.color)  # TODO have this be the real color

        self.x = x1
        self.y = y1

class VM:
    def __init__(self, bytecode: Bytecode):
        self.bytecode = bytecode
        self.arg_stack = ArgStack()
        self.call_stack = ArgStack()
        self.svg = SvgOutput()
        self.turtle = Turtle(self.svg)
        self.variables = {}
        self.line_num = bytecode.entry
        self.ended = False


    def _execute_instruction(self, instruction: Instruction):
        if len(self.arg_stack) < instruction.op.pops:
            raise RuntimeError(f"Not enough values on the stack (line {instruction.line})")

        popped = [self.arg_stack.pop() for _ in range(instruction.op.pops)][::-1] #do in REVERSE ORDER, so functions make more sense(push order, not pop order)
        instruction.op.callback(self, *instruction.args, *popped)

    def step(self):
        instruction = self.bytecode[self.line_num]
        self.line_num += 1 #increment here - so jumps can overwrite it and won't bug out
        self._execute_instruction(instruction)

    def run(self):
        while not self.ended and self.line_num < len(self.bytecode):
            self.step()
        return self.svg

