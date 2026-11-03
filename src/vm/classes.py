class ArgStack:
    def __init__(self):
        self.stack = []

    def push(self, val):
        self.stack.append(val)

    def pop(self):
        if len(self.stack) == 0:
            raise ValueError("Empty argument stack")
        return self.stack.pop()

    def __len__(self):
        return len(self.stack)

