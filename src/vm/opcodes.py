import inspect
import math

MAX_CALL_STACK = 1000

class Address(int): #basically all this is is a placeholder for the label conversion step
    pass

class Opcode:
    def __init__(self, name, callback, operands, pops):
        self.name = name
        self.callback = callback
        self.operands = operands
        self.pops = pops

opcodes: dict[str, Opcode] = {}

#DECORATOR FUNCTION
def opcode(operands: int = 0):
    def reg(callback):
        params = list(inspect.signature(callback).parameters.values())[1:]  # skip the vm, which is also required in the arguments
        for p in params:
            if p.annotation is inspect.Parameter.empty: #no annotation type, raise an error, need it for type validation
                raise TypeError(f"{callback.__name__}: parameter '{p.name}' needs a type annotation")
        types = [p.annotation for p in params[:operands]] #list of all types
        opcodes[callback.__name__] = Opcode(callback.__name__, callback, types, len(params) - operands) #all to opcode lookup
        return callback
    return reg

#jumps
@opcode(1)
def jmp(vm, address: Address):
    vm.line_num = address

@opcode(1)
def jz(vm, address: Address, value: float):
    if value == 0:
        vm.line_num = address

@opcode(1)
def jle(vm, address: Address, value: float):
    if value <= 0:
        vm.line_num = address

#arg stack/variables
@opcode(1)
def push(vm, arg: float):
    vm.arg_stack.push(arg)

@opcode(1)
def store(vm, var_name: str, value: float):
    vm.variables[var_name] = value

@opcode(1)
def load(vm, var_name: str):
    if var_name not in vm.variables:
        raise ValueError(f"Runtime error: variable '{var_name}' not found")

    vm.arg_stack.push(vm.variables[var_name])

@opcode()
def halt(vm):
    print("Program reached a breakpoint, exiting...")
    vm.ended = True

#arithmetic
@opcode()
def add(vm, n1: float, n2: float):
    vm.arg_stack.push(n1 + n2)

@opcode()
def sub(vm, n1: float, n2: float):
    vm.arg_stack.push(n1 - n2)

@opcode()
def mul(vm, n1: float, n2: float):
    vm.arg_stack.push(n1 * n2)

@opcode()
def div(vm, n1: float, n2: float):
    if n2 == 0:
        raise RuntimeError("Runtime error: attempt to divide by zero")
    vm.arg_stack.push(n1 / n2)

@opcode()
def mod(vm, n1: float, n2: float):
    # Checks if the divisor is zero before performing modulo
    if n2 == 0:
        raise RuntimeError("Runtime error: attempt to divide by zero")
    vm.arg_stack.push(n1 % n2)

#turtle specific
@opcode()
def pen_up(vm):
    vm.turtle.pen_down = False

@opcode()
def pen_down(vm):
    vm.turtle.pen_down = True

@opcode()
def turn(vm, degrees: float):
    vm.turtle.rotation += math.radians(degrees)

@opcode()
def set_color(vm, color_code: float):
    vm.turtle.color = int(color_code) #color is stored as an int (0xRRGGBB), see the code generator

@opcode()
def forward(vm, steps: float):
    vm.turtle.forward(steps)

# procedures
@opcode(1)
def call(vm, address: Address): #basically a jump, but it puts the current line in the call stack for RET
    if len(vm.call_stack) >= MAX_CALL_STACK: #hardcoded, can move to a variable in VM later
        raise RuntimeError(f"Runtime error: callstack is full! (>={MAX_CALL_STACK})")
    vm.call_stack.push(vm.line_num)
    jmp(vm, address) #call this function directly, in case we make changes to jmp this is done automatically

@opcode()
def ret(vm): #just jumps to the latest value in call stack
    jmp(vm, vm.call_stack.pop()) #just returns to the latest argument
