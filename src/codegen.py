# Jason Baffour
# Converts the AST into bytecode instructions for the Turtle VM

# Imports the AST nodes needed for code generation
from ast_nodes import (
    Number,
    Color,
    Variable,
    Unary,
    Binary,
    Forward,
    Turn,
    SetColor,
    Assignment,
    Repeat,
    Procedure,
    Call,
    PenDown,
    PenUp
)

# Creates the code generator for the Turtle compiler
class CodeGenerator:

    # Initializes the lists and variables used for code generation
    def __init__(self):
        self.code = []
        self.procedures = []
        self.calls = []
        self.temp_index = 0

    # Adds a bytecode instruction to the code list
    def emit(self, opcode, *args):

        # Stores the position where the instruction will be added
        address = len(self.code)

        # Adds the opcode and its arguments as a tuple
        self.code.append((opcode, *args))

        # Returns the position of the instruction
        return address

    # Updates a previous jump instruction with its destination
    def patch(self, index, destination):

        # Keeps the opcode and replaces its destination
        self.code[index] = (self.code[index][0], destination)

    # Converts an expression AST node into bytecode instructions
    def expression(self, expr):

        # Pushes a number value onto the VM stack
        if isinstance(expr, Number):
            self.emit('PUSH', expr.value)

        # Pushes a color value onto the VM stack
        elif isinstance(expr, Color):
            self.emit('PUSH', expr.value)

        # Loads the value stored in a variable
        elif isinstance(expr, Variable):
            self.emit('LOAD', expr.name)

        # Handles an expression with a single operator
        elif isinstance(expr, Unary):

            # Generates bytecode for the operand first
            self.expression(expr.operand)

            # Negates the operand if the operator is minus
            if expr.op == '-':
                self.emit('NEG')

        # Handles an expression with two operands
        elif isinstance(expr, Binary):

            # Generates bytecode for the left expression
            self.expression(expr.left)

            # Generates bytecode for the right expression
            self.expression(expr.right)

            # Finds the bytecode instruction matching the operator
            self.emit({'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD'}[expr.op])

    # Converts Turtle statements into bytecode instructions
    def statements(self, statements):

        # Goes through each statement in the AST
        for stmt in statements:

            # Stores procedure definitions for later code generation
            if isinstance(stmt, Procedure):
                self.procedures.append(stmt)

            # Handles movement turning and color commands
            elif isinstance(stmt, (Forward, Turn, SetColor)):

                # Generates the instructions for the command value
                self.expression(stmt.value)

                # Selects the instruction based on the statement type
                self.emit({Forward: 'FORWARD', Turn: 'TURN', SetColor: 'SET_COLOR'}[type(stmt)])

            # Generates the instruction that lifts the pen
            elif isinstance(stmt, PenUp):
                self.emit('PEN_UP')

            # Generates the instruction that lowers the pen
            elif isinstance(stmt, PenDown):
                self.emit('PEN_DOWN')

            # Generates instructions for storing a variable value
            elif isinstance(stmt, Assignment):

                # Generates bytecode for the assigned expression
                self.expression(stmt.value)

                # Stores the result using the variable name
                self.emit('STORE', stmt.name)

            # Generates the instructions needed for a repeat loop
            elif isinstance(stmt, Repeat):

                # Creates a new number to distinguish each repeat counter
                self.temp_index += 1

                # Creates the name used to store the loop counter
                counter = f'$repeat_{self.temp_index}'

                # Generates the expression for the repeat count
                self.expression(stmt.count)

                # Stores the repeat count in the counter variable
                self.emit('STORE', counter)

                # Saves the position where the loop begins
                loop_start = len(self.code)

                # Loads the current repeat count onto the stack
                self.emit('LOAD', counter)

                # Adds a temporary jump destination
                # JLE exits the loop if the counter is zero or negative
                leave = self.emit('JLE', -1)

                # Generates bytecode for the statements inside the loop
                self.statements(stmt.body)

                # Loads the counter so it can be decreased
                self.emit('LOAD', counter)

                # Pushes one onto the stack
                self.emit('PUSH', 1)

                # Subtracts one from the counter
                self.emit('SUB')

                # Stores the updated counter value
                self.emit('STORE', counter)

                # Jumps back to the beginning of the loop
                self.emit('JMP', loop_start)

                # Replaces the temporary exit address with the position after the loop
                self.patch(leave, len(self.code))

            # Generates instructions for calling a procedure
            elif isinstance(stmt, Call):

                # Generates bytecode for each argument
                for expr in stmt.args:
                    self.expression(expr)

                # Adds the procedure call with its name and argument count
                idx = self.emit('CALL', stmt.name, len(stmt.args))

                # Saves the position so the call address can be updated later
                self.calls.append(idx)

            # Reports an error if the AST node is not supported
            else:
                raise ValueError(f'Unsupported node: {stmt!r}')

    # Generates the complete bytecode program from the AST
    def generate(self, program):

        # Generates instructions for the main program statements
        self.statements(program.statements)

        # Adds an instruction that stops execution of the main program
        self.emit('HALT')

        # Stores procedure names and their instruction positions
        addresses = {}

        # Places procedure instructions after the main program
        for proc in self.procedures:

            # Saves the starting position of the procedure
            addresses[proc.name] = len(self.code)

            # Adds the procedure definition and its parameters
            self.emit('PROC', proc.name, tuple(proc.params))

            # Generates bytecode for the procedure body
            self.statements(proc.body)

            # Returns execution to the caller
            self.emit('RET')

        # Updates procedure calls with their actual instruction addresses
        for index in self.calls:

            # Gets the procedure name and number of arguments
            _, name, argc = self.code[index]

            # Reports an error if the procedure does not exist
            if name not in addresses:
                raise ValueError(f'Code generation error: missing procedure {name}')

            # Replaces the procedure name with its instruction position
            self.code[index] = ('CALL', addresses[name], argc)

        # Returns the complete list of bytecode instructions
        return self.code


# Creates the code generator and returns the generated bytecode
def generate(program):
    return CodeGenerator().generate(program)

