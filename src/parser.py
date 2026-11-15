# Jason Baffour
# Recursive descent parser
# Checks the tokens against the Turtle grammar and builds the AST
from ast_nodes import (
    Program,
    Number,
    Color,
    Variable,
    Unary,
    Binary,
    Forward,
    Turn,
    PenUp,
    PenDown,
    SetColor,
    Assignment,
    Repeat,
    Procedure,
    Call,
)

# Defines the error used when the parser finds invalid syntax
class ParseError(ValueError):
    pass


# Creates the parser that reads the tokens from the scanner
class Parser:

    # Initializes the parser with the token list
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # Gets the current token without moving to the next token
    def peek(self):
        return self.tokens[self.pos]

    # Checks if the current token matches any expected token types
    def check(self, *types):
        return self.peek()[0] in types

    # Checks and consumes the expected token
    def take(self, token_type):
        token = self.peek()

        # Reports a syntax error if the token type does not match
        if token[0] != token_type:
            raise ParseError(f'Syntax error on line {token[2]}: expected {token_type}, got {token[0]} ({token[1]!r})')

        # Moves to the next token and returns the consumed token
        self.pos += 1
        return token

    # Starts parsing the program until EOF
    def parse(self):
        stmts = self.statements('EOF')
        self.take('EOF')

        # Returns the program AST containing all statements
        return Program(stmts)

    # Collects statements until the expected ending token is found
    def statements(self, ending):
        result = []

        while not self.check(ending):

            # Reports an error if EOF happens before the expected ending
            if self.check('EOF'):
                token = self.peek()
                raise ParseError(f'Syntax error on line {token[2]}: expected {ending} before EOF')

            # Parses each statement and stores its AST node
            result.append(self.statement())

        return result

    # Determines which Turtle statement is being parsed
    def statement(self):
        kind, value, line = self.peek()

        # Parses a forward command and its expression
        if kind == 'FORWARD':
            self.take('FORWARD')
            return Forward(self.expression(), line)

        # Parses a turn command and its expression
        if kind == 'TURN':
            self.take('TURN')
            return Turn(self.expression(), line)

        # Parses a command that stops the Turtle pen
        if kind == 'PENUP':
            self.take('PENUP')
            return PenUp(line)

        # Parses a command that puts the Turtle pen down
        if kind == 'PENDOWN':
            self.take('PENDOWN')
            return PenDown(line)

        # Parses a color change command
        if kind == 'SET_COLOR':
            self.take('SET_COLOR')
            return SetColor(self.expression(), line)

        # Parses a variable assignment
        if kind == 'IDENTIFIER':
            name = self.take('IDENTIFIER')[1]
            self.take('ASSIGN')
            return Assignment(name, self.expression(), line)

        # Parses a repeat loop and the statements inside its brackets
        if kind == 'REPEAT':
            self.take('REPEAT')
            count = self.expression()
            self.take('LBRACKET')

            # Collects the statements inside the repeat loop
            body = self.statements('RBRACKET')
            self.take('RBRACKET')

            # Creates the repeat AST node
            return Repeat(count, body, line)

        # Parses a procedure definition
        if kind == 'TO':
            self.take('TO')
            name = self.take('IDENTIFIER')[1]
            self.take('LPAREN')
            params = []

            # Checks whether the procedure contains parameters
            if not self.check('RPAREN'):
                params.append(self.take('IDENTIFIER')[1])

                # Collects additional parameters separated by commas
                while self.check('COMMA'):
                    self.take('COMMA')
                    params.append(self.take('IDENTIFIER')[1])

            self.take('RPAREN')
            self.take('LBRACKET')

            # Collects the statements inside the procedure
            body = self.statements('RBRACKET')
            self.take('RBRACKET')

            # Creates the procedure AST node
            return Procedure(name, params, body, line)

        # Parses a procedure call
        if kind == 'CALL':
            self.take('CALL')
            name = self.take('IDENTIFIER')[1]
            self.take('LPAREN')
            args = []

            # Checks whether arguments were provided
            if not self.check('RPAREN'):
                args.append(self.expression())

                # Collects additional arguments separated by commas
                while self.check('COMMA'):
                    self.take('COMMA')
                    args.append(self.expression())

            self.take('RPAREN')

            # Creates the procedure call AST node
            return Call(name, args, line)

        # Reports an error if the token does not begin a valid statement
        raise ParseError(f'Syntax error on line {line}: unexpected token {kind} ({value!r})')

    # Parses addition and subtraction expressions
    def expression(self):
        left = self.term()

        # Continues while the current token is plus or minus
        while self.check('PLUS', 'MINUS'):
            _, op, line = self.peek()
            self.pos += 1

            # Creates a binary AST node using the left and right expressions
            left = Binary(left, op, self.term(), line)

        return left

    # Parses multiplication division and modulo expressions
    def term(self):
        left = self.factor()

        # Continues while the current token is an arithmetic operator
        while self.check('MULTIPLY', 'DIVIDE', 'MODULO'):
            _, op, line = self.peek()
            self.pos += 1

            # Creates a binary AST node using the left and right factors
            left = Binary(left, op, self.factor(), line)

        return left

    # Parses numbers colors variables parentheses and unary operators
    def factor(self):
        kind, value, line = self.peek()

        # Handles positive and negative expressions
        if kind in ('PLUS', 'MINUS'):
            self.pos += 1
            return Unary(value, self.factor(), line)

        # Converts a number token into a number AST node
        if kind == 'NUMBER':
            self.pos += 1
            return Number(float(value) if '.' in value else int(value), line)

        # Converts a color token into a color AST node
        if kind == 'COLOR':
            self.pos += 1
            return Color(value, line)

        # Converts an identifier into a variable AST node
        if kind == 'IDENTIFIER':
            self.pos += 1
            return Variable(value, line)

        # Parses an expression inside parentheses
        if kind == 'LPAREN':
            self.pos += 1
            result = self.expression()
            self.take('RPAREN')
            return result

        # Reports an error if the token cannot form a valid expression
        raise ParseError(f'Syntax error on line {line}: expected expression, got {kind} ({value!r})')


# Creates a parser object and returns the completed AST
def parse(tokens):
    return Parser(tokens).parse()
