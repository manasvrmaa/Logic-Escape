import pygame

from settings import (
    WALL_COLOR,
    ACTIVE_COLOR,
    TEXT_COLOR
)
from circuit import Circuit
from components import Switch, Gate, Door


class Level:
    def __init__(self):
        self.completed = False
        self.hint_pending = False

        self.walls = [
            pygame.Rect(0, 60, 1000, 20),
            pygame.Rect(0, 680, 1000, 20),
            pygame.Rect(0, 60, 20, 640),
            pygame.Rect(980, 60, 20, 640),

            pygame.Rect(250, 80, 20, 300),
            pygame.Rect(250, 480, 20, 200),

            pygame.Rect(500, 250, 20, 430),

            pygame.Rect(750, 80, 20, 350),
            pygame.Rect(750, 530, 20, 150)
        ]

        self.circuit = Circuit()
        self.circuit.add_switch("A", 0)
        self.circuit.add_switch("B", 0)
        self.circuit.add_switch("C", 0)

        self.circuit.add_gate(
            "G1", "AND", ["A", "B"]
        )
        self.circuit.add_gate(
            "Y", "XOR", ["G1", "C"]
        )
        #Graphical
        self.switches = [
            Switch("A", 75, 180, self.circuit),
            Switch("B", 320, 150, self.circuit),
            Switch("C", 590, 350, self.circuit)
        ]
        self.gates = [
            Gate("G1", "AND", 340, 320, self.circuit),
            Gate("Y", "XOR", 600, 180, self.circuit)
        ]
        #Y -> Door
        self.door = Door(
            750, 430, self.circuit, "Y"
        )
        #Beyond door
        self.exit_zone = pygame.Rect(
            850, 440, 90, 80
        )
        #RickRoll Easter
        self.terminal = pygame.Rect(
            80, 580, 125, 45
        )
        #connections
        self.connections = [
            ("A", "G1"),
            ("B", "G1"),
            ("G1", "Y"),
            ("C", "Y"),
            ("Y", "DOOR")
        ]
        self.nodes = {}
        for obj in self.switches + self.gates:
            self.nodes[obj.name] = obj

        self.nodes["DOOR"] = self.door

    def get_walls(self):
        if self.door.is_open():
            return self.walls
        return self.walls + [self.door.rect]

    def interact(self, player):
        for switch in self.switches:
            if switch.is_near(player):
                switch.interact()
                return
        if self.terminal.inflate(70, 70).colliderect(
            player.rect
        ):
            self.hint_pending = True

    def update(self, player):
        if (
            self.door.is_open()
            and player.rect.colliderect(self.exit_zone)
        ):
            self.completed = True

    def draw_connections(self, screen):
        for source, destination in self.connections:

            start = self.nodes[source].rect.center
            end = self.nodes[destination].rect.center
            value = self.circuit.evaluate(source)
            color = (
                ACTIVE_COLOR if value
                else (55, 65, 81)
            )
            middle_x = (start[0] + end[0]) // 2
            points = [
                start,
                (middle_x, start[1]),
                (middle_x, end[1]),
                end
            ]
            pygame.draw.lines(
                screen, color, False, points, 3
            )

    def draw(self, screen, font, player):
        self.draw_connections(screen)
        #walls
        for wall in self.walls:
            pygame.draw.rect(
                screen, WALL_COLOR,
                wall, border_radius=3
            )

        # switches
        for switch in self.switches:
            switch.draw(screen, font, player)

        #gates
        for gate in self.gates:
            gate.draw(screen, font)

        #door
        self.door.draw(screen, font)

        #area
        pygame.draw.rect(
            screen, ACTIVE_COLOR,
            self.exit_zone, 2, border_radius=6
        )
        exit_text = font.render(
            "EXIT", True, ACTIVE_COLOR
        )
        screen.blit(
            exit_text,
            exit_text.get_rect(
                center=self.exit_zone.center
            )
        )

        #Mystery terminal
        pygame.draw.rect(
            screen, (45, 30, 65),
            self.terminal, border_radius=5
        )
        text = font.render(
            "SECRET ?", True, (192, 132, 252)
        )
        screen.blit(
            text,
            text.get_rect(
                center=self.terminal.center
            )
        )
        if self.terminal.inflate(70, 70).colliderect(
            player.rect
        ):
            hint = font.render(
                "[E] Reveal solution",
                True, TEXT_COLOR
            )

            screen.blit(
                hint,
                (self.terminal.x,
                 self.terminal.bottom + 8)
            )
