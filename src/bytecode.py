from vm.opcodes import opcodes, Opcode, Address


class AssemblyError(Exception): #just have a custom error type for bad bytecode files
    pass

class Instruction:
    op: Opcode
    args: list
    line: int

    def __init__(self, op: Opcode, args: list[str], line_num: int):
        self.op = op
        self.args = args
        self.line = line_num


class Bytecode:
    def __init__(self, text: str):
        self.labels: dict[str, int] = {}
        self.code: list[Instruction] = []
        self.entry = 0
        self._assemble(text)

    def _assemble(self, text: str):
        raw_instructions = []
        # step 1: strip commands and labels, get all raw instructions
        for line_num, line in enumerate(text.splitlines(), start=1): #START at line 1 so error messages match what is seen in a given text editor
            line = line.split(";")[0].strip()
            if line == "": #line was only a comment or a blank line
                continue

            if line[-1] == ":": #label
                label = line[:-1].strip()
                if label in self.labels:
                    raise AssemblyError(f"Duplicate label {label} (line {line_num})")

                self.labels[label] = len(raw_instructions) #this is pointed at the next line, since this label line isn't added. this is key
                continue

            args = line.split()
            args[0] = args[0].lower() #convert the opcode to lowercase, for later steps
            raw_instructions.append((line_num, args))

        # step 2: convert operands and look up opcodes to determine if the instruction is valid
        for line_num, args in raw_instructions:
            opcode_name = args.pop(0)
            op = opcodes.get(opcode_name)

            if op is None:
                raise AssemblyError(f"Unknown opcode '{opcode_name}' (line {line_num})")

            if len(args) != len(op.operands): #quantity of operands does not match
                raise AssemblyError("{name} takes {num} operands, not {real}. (line {line_num})".format(
                    name = opcode_name,
                    real = len(args),
                    num = len(op.operands),
                    line_num = line_num,
                ))

            verified = []
            for type, value in zip(op.operands, args):
                if type is Address: #special case, for address: convert the label
                    verified.append(self._resolve(value, len(raw_instructions), line_num))
                    continue

                try:
                    verified.append(type(value))
                except ValueError: #verification failed
                    raise AssemblyError(f"{opcode_name.upper()} - {value} is not a valid {type.__name__} (line {line_num})")

            self.code.append(Instruction(op, verified, line_num))

        if "main" not in self.labels:
            raise AssemblyError("Program is missing the main label!")

        self.entry = self.labels["main"] #set entry point

    def _resolve(self, target: str, length: int, line_num: int) -> int:
        if target in self.labels: #if the label exists just convert to it.
            return self.labels[target]

        try:
            address = int(target)
        except ValueError: #if int conversion fails, it's an undefined label, error
            raise AssemblyError(f"Unknown label ({target}) (line {line_num})") from None

        if address < 0 or address >= length: #if address calls outside bytecode
            raise AssemblyError(f"Address {address} is out of bounds (line {line_num})")

        return address

    def __len__(self):
        return len(self.code)

    def __getitem__(self, pc: int) -> Instruction: #for iteration
        return self.code[pc]

    def listing(self) -> str: #for the report
        by_index: dict[int, list[str]] = {}
        for name, index in self.labels.items():
            # have as a list: several labels can go to the same line (hacky way to do this)
            by_index[index] = by_index.get(index, []) + [name]

        out = [f"Entrypoint(main): line {self.entry}"] #print entrypoint

        for i, instruction in enumerate(self.code): #dump all instructions with args and line number
            for name in by_index.get(i, []):
                out.append(f"{name}:")
            args = " ".join(str(a) for a in instruction.args)
            out.append(f"  {i:3}  {instruction.op.name} {args}".rstrip())

        for name in by_index.get(len(self.code), []):  #and jump the labels
            out.append(f"{name}:")

        return "\n".join(out)
