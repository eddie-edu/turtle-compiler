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
        self.procedures = {}
        self.temp_index = 0
        self.current_procedure = None

    # Adds a bytecode instruction to the code list
    def emit(self, opcode, *args):
        # Stores the position where the instruction will be added
        address = len(self.code)
        # Adds the opcode and its arguments to the code list
        self.code.append((opcode, *args))
        # Returns the position of the instruction
        return address

    # Creates an internal variable name for a procedure parameter
    def variable_name(self, name):
        # Checks whether the code is currently generating a procedure
        if self.current_procedure is not None:
            proc = self.procedures[self.current_procedure]
            # Checks whether the variable is a parameter of that procedure
            if name in proc.params:
                # Gives the parameter its own variable name
                return f'$param_{self.current_procedure}_{name}'
        # Keeps the original name for other variables
        return name

    # Converts an expression AST node into bytecode instructions
    def expression(self, expr):
        # Pushes a number onto the stack
        if isinstance(expr, Number):
            self.emit('PUSH', expr.value)

        # Converts a color into a number before pushing it onto the stack
        elif isinstance(expr, Color):
            value = expr.value
            if isinstance(value, str) and value.startswith('#'):
                value = int(value[1:], 16)
            self.emit('PUSH', value)

        # Loads the value stored in a variable
        elif isinstance(expr, Variable):
            self.emit('LOAD', self.variable_name(expr.name))


        # Generates instructions for an expression with one operator
        elif isinstance(expr, Unary):
            if expr.op == '-':
                # Subtracts the operand from zero to make it negative
                self.emit('PUSH', 0)
                self.expression(expr.operand)
                self.emit('SUB')
            elif expr.op == '+':
                # Generates the operand without changing its value
                self.expression(expr.operand)
            else:
                raise ValueError(f'Unsupported unary operator: {expr.op}')

        # Generates instructions for an expression with two operands
        elif isinstance(expr, Binary):
            # Generates the instructions for the left expression
            self.expression(expr.left)
            # Generates the instructions for the right expression
            self.expression(expr.right)
            operations = {'+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD'}
            if expr.op not in operations:
                raise ValueError(f'Unsupported binary operator: {expr.op}')
            self.emit(operations[expr.op])

        else:
            raise ValueError(f'Unsupported expression: {expr!r}')

    # Converts Turtle statements into bytecode instructions
    def statements(self, statements):
        # Goes through each statement in the AST
        for stmt in statements:
            if isinstance(stmt, Procedure):
                # Skips procedure definitions because their code is generated later
                continue

            # Generates instructions for moving turning or changing color
            elif isinstance(stmt, (Forward, Turn, SetColor)):
                self.expression(stmt.value)
                self.emit({Forward: 'FORWARD',
                           Turn: 'TURN',
                           SetColor: 'SET_COLOR'
                           }[type(stmt)])

            # Lifts the pen so movement does not draw a line
            elif isinstance(stmt, PenUp):
                self.emit('PEN_UP')

            # Lowers the pen so movement draws a line
            elif isinstance(stmt, PenDown):
                self.emit('PEN_DOWN')

            # Stores the result of an expression in a variable
            elif isinstance(stmt, Assignment):
                self.expression(stmt.value)
                self.emit('STORE', self.variable_name(stmt.name))

            # Generates instructions for repeating a group of statements
            elif isinstance(stmt, Repeat):
                # Creates a new number for the repeat counter
                self.temp_index += 1
                # Creates a separate variable to track the remaining repeats
                counter = f'$repeat_{self.temp_index}'
                self.expression(stmt.count)
                self.emit('STORE', counter)

                # Creates labels for the beginning and end of the loop
                loop_start = f'loop_{self.temp_index}'
                loop_end = f'end_loop_{self.temp_index}'
                # Marks the beginning of the loop
                self.emit('LABEL', loop_start)
                self.emit('LOAD', counter)
                # Exits the loop when the counter reaches zero or becomes negative
                self.emit('JLE', loop_end)
                # Generates the statements inside the repeat loop
                self.statements(stmt.body)
                # Decreases the counter by one after each repeat
                self.emit('LOAD', counter)
                self.emit('PUSH', 1)
                self.emit('SUB')
                self.emit('STORE', counter)
                # Goes back to the beginning of the loop
                self.emit('JMP', loop_start)
                # Marks where execution continues after the loop
                self.emit('LABEL', loop_end)

            # Generates instructions for calling a procedure
            elif isinstance(stmt, Call):
                # Checks whether the procedure exists
                if stmt.name not in self.procedures:
                    raise ValueError(f'Code generation error: missing procedure {stmt.name}')

                proc = self.procedures[stmt.name]
                # Checks whether the call has the correct number of arguments
                if len(stmt.args) != len(proc.params):
                    raise ValueError(
                        f'Code generation error: {stmt.name} expects '
                        f'{len(proc.params)} arguments, got {len(stmt.args)}'
                    )

                # Pushes each argument onto the stack before calling the procedure
                for expr in stmt.args:
                    self.expression(expr)
                # Jumps to the procedure and saves where to return afterward
                self.emit('CALL', f'proc_{stmt.name}')

            else:
                raise ValueError(f'Unsupported node: {stmt!r}')

    # Converts the instruction list into assembly text
    def assembly(self):
        # Creates a list to store each line of assembly text
        lines = []
        # Goes through every generated instruction
        for instruction in self.code:
            opcode, *args = instruction
            # Writes labels using a colon
            if opcode == 'LABEL':
                lines.append(f'{args[0]}:')
            else:
                # Writes the opcode and its arguments on one line
                parts = [opcode.lower()] + [str(arg) for arg in args]
                lines.append(' '.join(parts))
        # Joins the lines into one assembly program
        return '\n'.join(lines) + '\n'

    # Generates the complete bytecode program from the AST
    def generate(self, program):
        # Stores the procedure definitions so calls can find them
        for stmt in program.statements:
            if isinstance(stmt, Procedure):
                if stmt.name in self.procedures:
                    raise ValueError(f'Code generation error: duplicate procedure {stmt.name}')
                self.procedures[stmt.name] = stmt

        # Marks where the main program begins
        self.emit('LABEL', 'main')
        self.statements(program.statements)
        self.emit('HALT')

        # Places procedures after HALT so they only run when called
        for proc in self.procedures.values():
            # Keeps track of the procedure currently being generated
            self.current_procedure = proc.name
            self.emit('LABEL', f'proc_{proc.name}')

            # Stores the arguments in reverse order to match their positions on the stack
            for param in reversed(proc.params):
                self.emit('STORE', self.variable_name(param))

            # Generates the statements inside the procedure
            self.statements(proc.body)
            # Returns to the instruction after the procedure call
            self.emit('RET')
            self.current_procedure = None

        # Returns the instructions as assembly text
        return self.assembly()


# Creates the code generator and returns the generated assembly text
def generate(program):
    return CodeGenerator().generate(program)

