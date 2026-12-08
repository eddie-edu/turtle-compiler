# Eddie Heller
# Checks and validates the completed AST for semantic errors
from collections import Counter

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

NUMBER = "number"
COLOR = "color"

# RULES TABLE (fixed): the type each built-in statement's expression must have
# the statement's expression is stmt.value, except Repeat, where it is stmt.count
built_ins = {
    Forward: [NUMBER],
    Turn: [NUMBER],
    Repeat: [NUMBER],
    SetColor: [COLOR],
    PenUp: [],
    PenDown: [],
}

# keyword names, for error messages ("forward requires a number, not a color")
statement_names = {
    Forward: "forward",
    Turn: "turn",
    Repeat: "repeat",
    SetColor: "set_color",
    PenUp: "penup",
    PenDown: "pendown",
}

# the type of each literal expression node
literal_types = {
    Number: NUMBER,
    Color: COLOR,
}

# arithmetic operators (Binary.op and Unary.op): operand type -> result type
# every operator only works on numbers and always gives a number
operators = {
    "+": (NUMBER, NUMBER),
    "-": (NUMBER, NUMBER),
    "*": (NUMBER, NUMBER),
    "/": (NUMBER, NUMBER),
    "%": (NUMBER, NUMBER),
}

# SYMBOL TABLE (filled while walking the AST, starts empty for every program)
# procedures: name -> {"params": [param names], "line": line defined on}
#   e.g. {"poly": {"params": ["sides", "len"], "line": 3}}
# scopes: stack of {variable name -> type}; scopes[0] is global, scopes[-1] is the current one
#   e.g. inside poly: [{"size": NUMBER}, {"sides": NUMBER, "len": NUMBER}]
#   push a new dict when entering a procedure body, pop it when leaving
# create these inside analyse() so each program starts with a fresh table:
#   procedures = {}
#   scopes = [{}]


class Scope():
    def __init__(self, parent_scope = None, parent_procedures = None):
        self.scope = parent_scope if parent_scope is not None else {} #initate with parent scope
        self.procedures = parent_procedures if parent_procedures is not None else {}
        self.errors = []

    def type_of(self, node) -> str:
        if node.__class__ in literal_types: #Color, Number
            return literal_types[node.__class__]

        if isinstance(node, Variable):
            if node.name not in self.scope:
                self.errors.append(f"line {node.line}: undefined variable '{node.name}'")
                return "unknown"
            return self.scope[node.name]

        if isinstance(node, Unary): # -x, +x
            operand, result = operators[node.op]
            self.check_operand(self.type_of(node.operand), operand, node.line)
            return result

        if isinstance(node, Binary): # a + b, a * b ...
            operand, result = operators[node.op]
            # check both sides, even if the left is wrong, so errors in the right side are still found
            left = self.type_of(node.left)
            right = self.type_of(node.right)
            self.check_operand(left, operand, node.line)
            self.check_operand(right, operand, node.line)
            return result

        raise TypeError(f"Internal error: not an expression node: {node!r}") #should never get here

    def check_operand(self, actual: str, expected: str, line: int):
        # "unknown" means an error was already reported for it (e.g. undefined variable), so don't report a second one
        if actual != expected and actual != "unknown":
            self.errors.append(f"line {line}: arithmetic requires {expected}s, not a {actual}")




    def check_node(self, node):
        # to handle inconsistent field names
        value = getattr(node, "value", getattr(node, "count", None))
        body = getattr(node, "body", getattr(node, "statements", []))

        if isinstance(node, Assignment):
            self.scope[node.name] = self.type_of(node.value)
            return #return early
        elif isinstance(node, Procedure):
            if node.name  in self.procedures:
                self.errors.append(
                    f"line {node.line}: procedure '{node.name}' is already defined on line {self.procedures[node.name].line}")
                return  # do not scan this function for errors, just skip it

            elif len(node.params) > 1 and Counter(node.params).most_common(1)[0][1] > 1: #check for duplicate parameters
                self.errors.append(f"line {node.line}: duplicate parameter '{Counter(node.params).most_common(1)[0][0]}' in procedure '{node.name}'")
                return

            node._scope = {**self.scope, **{p: NUMBER for p in node.params}} # a COPY of the current scope + the params
            self.procedures[node.name] = node
            node._procedures = self.procedures #cache the scope and procedures, to mimic python's static scope

        elif isinstance(node, Call):
            if node.name not in self.procedures:
                self.errors.append(f"line {node.line}: call to undefined procedure '{node.name}'")
                return

            procedure = self.procedures[node.name]

            if len(node.args) != len(procedure.params): #invalid # of params
                self.errors.append(f"line {node.line}: procedure '{node.name}' expects {len(procedure.params)} argument{'' if len(procedure.params) == 1 else 's'}, got {len(node.args)}")

            for i, arg in enumerate(node.args, start=1): #type check every argument (all params are numbers)
                actual = self.type_of(arg)
                if actual != NUMBER and actual != "unknown":
                    self.errors.append(f"line {node.line}: argument {i} of '{node.name}' must be a number, not a {actual}")


        if value is not None and node.__class__ in built_ins: #if we can validate type

            # if a built-in needs more than one argument, this needs to be rewritten
            expected = built_ins[node.__class__][0] #usually number
            actual = self.type_of(value)
            if actual != expected and actual != "unknown": # "unknown" was already reported
                self.errors.append(f"line {node.line}: {statement_names[node.__class__]} requires a {expected}, not a {actual}")

        if body:
            child_scope = Scope(self.scope, self.procedures)

            if node.__class__ == Procedure:
                child_scope.scope = node._scope

            for child in body:
                child_scope.check_node(child)
            self.errors.extend(child_scope.errors) #inherit errors


def analyse(ast: Program):
    scope = Scope()
    scope.check_node(ast)
    if scope.errors:
        raise Exception("\n".join("Semantic error: " + e for e in scope.errors))