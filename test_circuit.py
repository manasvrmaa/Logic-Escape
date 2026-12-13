from circuit import Circuit

circuit = Circuit()

circuit.add_switch("A", 0)
circuit.add_switch("B", 0)
circuit.add_switch("C", 0)
circuit.add_gate("G1", "AND", ["A", "B"])
circuit.add_gate("Y", "XOR", ["G1", "C"])

print("A B C | Y")
print("----------")

for a in range(2):
    for b in range(2):
        for c in range(2):

            circuit.switches["A"] = a
            circuit.switches["B"] = b
            circuit.switches["C"] = c

            result = circuit.evaluate("Y")

            expected = (a & b) ^ c

            assert result == expected

            print(a, b, c, "|", result)

print("All tests passed!")