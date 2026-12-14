import pygame
from settings import *

class CircuitBoard:
    def __init__(self, level):
        self.level = level
        self.circuit = level.circuit
        self.nodes = {}
        self.depths = {}

        self.create_layout()

    def get_depth(self, name):
        if name in self.depths:
            return self.depths[name]

        if name in self.circuit.switches:
            self.depths[name] = 0
        else:
            inputs = self.circuit.gates[name]["inputs"]
            depths = []

            for source in inputs:
                depths.append(self.get_depth(source))

            self.depths[name] = max(depths) + 1

        return self.depths[name]

    def create_layout(self):
        self.nodes = {}
        self.depths = {}
        columns = {}

        names = list(self.circuit.switches) + list(self.circuit.gates)

        for name in names:
            depth = self.get_depth(name)

            if depth not in columns:
                columns[depth] = []

            columns[depth].append(name)

        max_depth = max(columns)

        #Arrange components
        for depth, names in columns.items():
            x = PLAY_WIDTH + 22 + depth * (PANEL_WIDTH - 125) // max(1, max_depth)
            spacing = 270 // (len(names) + 1)

            for i, name in enumerate(names):
                y = 135 + spacing * (i + 1)
                self.nodes[name] = pygame.Rect(x, y, 78, 46)

    def draw_wires(self, screen):
        for name, gate in self.circuit.gates.items():
            destination = self.nodes[name]
            inputs = gate["inputs"]

            for i, source in enumerate(inputs):
                start = self.nodes[source].midright
                end = (
                    destination.left,
                    destination.top + (i + 1) * destination.height // (len(inputs) + 1)
                )

                middle = (start[0] + end[0]) // 2
                points = [start, (middle, start[1]), (middle, end[1]), end]

                value = self.circuit.evaluate(source)
                color = ACTIVE_COLOR if value else (65, 78, 96)

                #Missing connection
                repair = self.level.repair
                if repair and not self.level.installed:
                    if repair["type"] == "wire" and repair["gate"] == name:
                        if repair["port"] == i:
                            pygame.draw.circle(screen, ERROR_COLOR, end, 5, 2)
                            continue

                pygame.draw.lines(screen, color, False, points, 3)
                pygame.draw.circle(screen, color, start, 4)
                pygame.draw.circle(screen, color, end, 4)

    def draw_nodes(self, screen, font):
        for name, rect in self.nodes.items():
            value = self.circuit.evaluate(name)
            color = ACTIVE_COLOR if value else INACTIVE_COLOR

            if name in self.circuit.switches:
                label = f"{name}: {value}"
            else:
                gate_type = self.circuit.gates[name]["type"]
                label = f"{gate_type}: {value}"

            repair = self.level.repair

            if repair and not self.level.installed:
                if repair["type"] == "gate" and repair["gate"] == name:
                    label = "?"
                    color = PURPLE

            pygame.draw.rect(screen, (24, 37, 51), rect, border_radius=5)
            pygame.draw.rect(screen, color, rect, 2, border_radius=5)

            text = font.render(label, True, color)
            screen.blit(text, text.get_rect(center=rect.center))

            if name in self.circuit.gates:
                tag = font.render(name, True, (150, 165, 180))
                screen.blit(tag, (rect.x, rect.y - 19))

    def write(self, screen, font, text, x, y, color=TEXT_COLOR):
        label = font.render(text, True, color)
        screen.blit(label, (x, y))

    def draw(self, screen, font):
        x = PLAY_WIDTH + 18
        small = pygame.font.Font(None, 21)

        panel = pygame.Rect(PLAY_WIDTH, HUD_HEIGHT, PANEL_WIDTH, HEIGHT - HUD_HEIGHT)
        pygame.draw.rect(screen, PANEL_COLOR, panel)
        pygame.draw.line(screen, WALL_COLOR, (PLAY_WIDTH, 60), (PLAY_WIDTH, HEIGHT), 3)

        self.write(screen, font, "CIRCUIT ANALYZER", x, 80)
        self.write(screen, small, "Configure the required outputs", x, 108)

        self.draw_wires(screen)
        self.draw_nodes(screen, small)

        pygame.draw.line(screen, WALL_COLOR, (x, 405), (WIDTH - 18, 405))

        #Objectives
        self.write(screen, font, "OBJECTIVES", x, 416)
        y = 444

        for name, target in self.level.targets.items():
            actual = self.circuit.evaluate(name)
            correct = actual == target
            color = ACTIVE_COLOR if correct else INACTIVE_COLOR

            status = "OK" if correct else "PENDING"
            text = f"{name}: {actual} / {target}  [{status}]"

            self.write(screen, small, text, x, y, color)
            y += 22

        self.write(screen, small, f"Switch moves: {self.level.moves}/{self.level.move_limit}", x, 515)

        if self.level.repair:
            repair = self.level.repair

            self.write(screen, font, "RECONSTRUCTION", x, 545, PURPLE)

            for i, choice in enumerate(repair["choices"]):
                available = repair["type"] == "wire" or choice in self.level.inventory
                color = PURPLE if available else (85, 95, 115)

                label = f"[{i + 1}] {choice}"
                self.write(screen, small, label, x + i * 145, 575, color)

            total = len(repair["tests"])
            passed = self.level.test_count

            self.write(screen, small, f"Verification: {passed}/{total} passed", x, 606)

            self.write(screen, small, self.level.message, x, 632, PURPLE)

            self.write(screen, small, "[V] View required test cases", x, 665)

        else:
            self.write(screen, small, self.level.message, x, 565, PURPLE)

        if self.level.show_tests:
            self.draw_tests(screen, small)

    def draw_tests(self, screen, font):
        rect = pygame.Rect(PLAY_WIDTH + 10, 130, PANEL_WIDTH - 20, 390)

        pygame.draw.rect(screen, (15, 23, 35), rect, border_radius=5)
        pygame.draw.rect(screen, PURPLE, rect, 2, border_radius=5)

        x = rect.x + 15
        y = rect.y + 18

        self.write(screen, font, "REQUIRED TEST CASES", x, y, PURPLE)
        y += 36

        for inputs, outputs in self.level.repair["tests"]:
            left = []
            right = []

            for name, value in inputs.items():
                left.append(f"{name}={value}")

            for name, value in outputs.items():
                right.append(f"{name}={value}")

            text = "  ".join(left) + "  ->  " + "  ".join(right)
            self.write(screen, font, text, x, y)
            y += 35

        self.write(screen, font, "[V] Close", x, rect.bottom - 30, PURPLE)
