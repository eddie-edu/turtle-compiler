# Jason Baffour 
# Turtle Scanner
# Defines the keywords used in the Turtle language
keywords = {
    "forward": "FORWARD",
    "turn": "TURN",
    "penup": "PENUP",
    "pendown": "PENDOWN",
    "repeat": "REPEAT",
    "set_color": "SET_COLOR",
    "to": "TO",
    "call": "CALL"
}

# Defines the symbols used in Turtle
symbols = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "MULTIPLY",
    "/": "DIVIDE",
    "%": "MODULO",
    "=": "ASSIGN",
    "(": "LPAREN",
    ")": "RPAREN",
    "[": "LBRACKET",
    "]": "RBRACKET",
    ",": "COMMA"
}


# Reads the Turtle source code and identifies tokens
def scanner(source):
    tokens = []
    i = 0
    line = 1  # Tracks which line of the Turtle program we're reading

    # loops until we reach the end of source code
    while i < len(source):
        char = source[i]  # stores the character found at position i in the source code

        # Skips spaces and tabs
        if char in " \t":
            i += 1
            continue

        # Moves to the next line
        if char == "\n":
            line += 1
            i += 1
            continue

        # Skips comments until a new line is reached
        # i + 1 < len(source) meaning is there another character after it
        # if true it is // which starts a new comment
        if char == "/" and i + 1 < len(source) and source[i + 1] == "/":
            # Keep skipping characters until we reach a newline or the end of the source code
            while i < len(source) and source[i] != "\n":
                i += 1
            continue

        if char.isdigit():
            start = i  # stores curr position of num

            # Moves through the digits until a non digit is reached
            while i < len(source) and source[i].isdigit():
                i += 1  # move forward

            # Checks if the number contains a decimal point
            if i < len(source) and source[i] == ".":
                i += 1

                # Moves through the digits after the decimal point
                while i < len(source) and source[i].isdigit():
                    i += 1
            # Stores the complete number
            number = source[start:i]

            # Adds the number token to the list
            tokens.append(("NUMBER", number, line))
            continue

        # Checks if the character starts a keyword or identifier
        if char.isalpha() or char == "_":
            start = i

            # Moves through letters numbers and underscores
            while i < len(source) and (source[i].isalnum() or source[i] == "_"):
                i += 1

            word = source[start:i]
            token_type = keywords.get(word, "IDENTIFIER")
            tokens.append((token_type, word, line))
            continue

        # Checks if the character starts a hexadecimal color
        if char == "#":
            start = i
            i += 1

            # Moves through the characters in the color
            while i < len(source) and source[i].isalnum():
                i += 1
            # Extracts the characters between two positions
            # and stores them as a string for color
            color = source[start:i]
            hex_digits = "0123456789abcdefABCDEF"

            # Checks if the color has six valid hexadecimal digits
            if len(color) != 7 or any(c not in hex_digits for c in color[1:]):
                raise ValueError(f"Invalid color {color} at line {line}")

            tokens.append(("COLOR", color, line))
            continue

        # Checks if the character is a recognized symbol
        if char in symbols:
            tokens.append((symbols[char], char, line))
            i += 1
            continue

        # Reports an error if the character is not recognized
        raise ValueError(f"Invalid character {char} at line {line}")

    # Adds the end of file token
    tokens.append(("EOF", "", line))

    # Returns all recognized tokens
    return tokens

# Tests the scanner using Turtle source code
if __name__== "__main__":
    source = """pendown
repeat 4 [
    forward 100
    turn -90
]
penup"""

    for token in scanner(source):
        print(token)


