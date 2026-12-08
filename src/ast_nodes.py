# Jason Baffour 
# Defines the AST nodes for the Turtle programming language
# Each node stores the information needed for the program and its line number

from dataclasses import dataclass
from typing import Any


# Stores the entire program and its statements
@dataclass
class Program:
    statements: list
    line: int = 1


# Stores a number and the line where it appeared
@dataclass
class Number:
    value: Any
    line: int


# Stores the color value and its line number
@dataclass
class Color:
    value: str
    line: int


# Stores a variable name and its line number
@dataclass
class Variable:
    name: str
    line: int


# Stores a positive or negative expression
@dataclass
class Unary:
    op: str
    operand: Any
    line: int


# Stores two expressions and the operator between them
@dataclass
class Binary:
    left: Any
    op: str
    right: Any
    line: int


# Stores the distance the Turtle moves forward
@dataclass
class Forward:
    value: Any
    line: int


# Stores the angle the Turtle turns
@dataclass
class Turn:
    value: Any
    line: int


# Stores the command that lifts the pen to stop drawing
@dataclass
class PenUp:
    line: int


# Stores the command that lowers the pen to start drawing
@dataclass
class PenDown:
    line: int


# Stores the color used when the Turtle draws
@dataclass
class SetColor:
    value: Any
    line: int


# Stores the variable name and the value assigned to it
@dataclass
class Assignment:
    name: str
    value: Any
    line: int


# Stores the repeat count and the statements inside the loop
@dataclass
class Repeat:
    count: Any
    body: list
    line: int


# Stores the procedure name parameters and statements
@dataclass
class Procedure:
    name: str
    params: list
    body: list
    line: int


# Stores the procedure name and the arguments passed to it
@dataclass
class Call:
    name: str
    args: list
    line: int
    

