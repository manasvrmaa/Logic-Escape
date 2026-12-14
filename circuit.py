class LogicGate:
    @staticmethod
    def evaluate(gate_type, inputs):
        gate_type = gate_type.upper()
        if gate_type == 'NOT':
            if len(inputs) != 1:
                raise ValueError('NOT requires one input')
            return int(not inputs[0])
        if len(inputs) < 2:
            raise ValueError('Gate requires at least two inputs')
        results = {'AND': int(all(inputs)), 'OR': int(any(inputs)),
                   'XOR': sum(inputs) % 2, 'NAND': int(not all(inputs)),
                   'NOR': int(not any(inputs)), 'XNOR': int(sum(inputs) % 2 == 0)}
        if gate_type not in results:
            raise ValueError('Unknown gate type')
        return results[gate_type]

class Circuit:
    def __init__(self):
        self.switches = {}
        self.gates = {}

    def add_switch(self, name, value=0):
        if name in self.switches or name in self.gates:
            raise ValueError('Duplicate component')
        self.switches[name] = int(bool(value))

    def toggle_switch(self, name):
        self.switches[name] ^= 1

    def add_gate(self, name, gate_type, inputs):
        if name in self.switches or name in self.gates:
            raise ValueError('Duplicate component')
        self.gates[name] = {'type': gate_type, 'inputs': list(inputs)}

    def evaluate(self, name, visiting=None):
        if visiting is None:
            visiting = set()
        if name in self.switches:
            return self.switches[name]
        if name in visiting:
            raise ValueError('Circular circuit')
        if name not in self.gates:
            raise ValueError(f'Unknown component: {name}')
        visiting.add(name)
        gate = self.gates[name]
        try:
            values = [self.evaluate(source, visiting) for source in gate['inputs']]
            return LogicGate.evaluate(gate['type'], values)
        finally:
            visiting.remove(name)

    #Retained for future reconstruction puzzles
    def replace_gate(self, name, gate_type):
        self.gates[name]['type'] = gate_type

    def reconnect(self, name, port, source):
        self.gates[name]['inputs'][port] = source

    def check_tests(self, tests):
        saved = self.switches.copy()
        passed = 0
        try:
            for inputs, outputs in tests:
                self.switches.update(saved)
                self.switches.update(inputs)
                if all(self.evaluate(name) == value for name, value in outputs.items()):
                    passed += 1
        finally:
            self.switches.clear()
            self.switches.update(saved)
        return passed
