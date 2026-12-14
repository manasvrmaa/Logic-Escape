class LogicGate:

    @staticmethod
    def evaluate(gate_type, inputs):

        gate_type = gate_type.upper()

        if gate_type == "NOT":
            if len(inputs) != 1:
                raise ValueError("NOT requires one input")

            return int(not inputs[0])

        if gate_type not in (
            "AND", "OR", "XOR",
            "NAND", "NOR", "XNOR"
        ):
            raise ValueError("Unknown gate type")

        if len(inputs) < 2:
            raise ValueError("Gate requires at least two inputs")

        if gate_type == "AND":
            return int(all(inputs))
        if gate_type == "OR":
            return int(any(inputs))
        if gate_type == "XOR":
            return sum(inputs) % 2
        if gate_type == "NAND":
            return int(not all(inputs))
        if gate_type == "NOR":
            return int(not any(inputs))
        if gate_type == "XNOR":
            return int(sum(inputs) % 2 == 0) #used for XOR

class Circuit:

    def __init__(self):
        self.switches = {}
        self.gates = {}

    def add_switch(self, name, value=0):
        if name in self.switches or name in self.gates:
            raise ValueError("Duplicate component name")
        self.switches[name] = int(bool(value))

    def toggle_switch(self, name):
        self.switches[name] ^= 1

    def add_gate(self, name, gate_type, inputs):
        if name in self.switches or name in self.gates:
            raise ValueError("Duplicate component name")

        self.gates[name] = {
            "type": gate_type,
            "inputs": inputs
        }

    def evaluate(self, name, visiting=None):
        if visiting is None:
            visiting = set()
        if name in self.switches:
            return self.switches[name]
        if name in visiting:
            raise ValueError("Circular circuit detected")
        if name not in self.gates:
            raise ValueError(f"Unknown component: {name}")

        visiting.add(name)

        gate = self.gates[name]
        values = [
            self.evaluate(source, visiting)
            for source in gate["inputs"]
        ]

        visiting.remove(name)
        return LogicGate.evaluate(
            gate["type"],
            values
        )

    def replace_gate(self, name, gate_type):
        self.gates[name]["type"] = gate_type

    def reconnect(self, name, port, source):
        self.gates[name]["inputs"][port] = source

    def check_tests(self, tests):
        saved = self.switches.copy()
        passed = 0

        try:
            for inputs, outputs in tests:
                self.switches.update(inputs)
                correct = True

                for name, expected in outputs.items():
                    if self.evaluate(name) != expected:
                        correct = False

                if correct:
                    passed += 1
        finally:
            self.switches = saved

        return passed
