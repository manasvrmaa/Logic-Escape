import pygame

from settings import (
    ACTIVE_COLOR,
    INACTIVE_COLOR,
    TEXT_COLOR
)

class Switch:
    def __init__(self, name, x, y, circuit):
        self.name = name
        self.circuit = circuit
        self.rect = pygame.Rect(x, y, 64, 48)

    def interact(self):
        self.circuit.toggle_switch(self.name)

    def is_near(self, player):
        return self.rect.inflate(70, 70).colliderect(
            player.rect
        )

    def draw(self, screen, font, player):
        value = self.circuit.evaluate(self.name)

        color = ACTIVE_COLOR if value else INACTIVE_COLOR
        pygame.draw.rect(
            screen, (25, 35, 48),
            self.rect, border_radius=6
        )
        pygame.draw.rect(
            screen, color,
            self.rect, 2, border_radius=6
        )
        label = font.render(
            f"{self.name}: {value}", True, color
        )
        screen.blit(
            label,
            label.get_rect(center=self.rect.center)
        )

        if self.is_near(player):
            hint = font.render(
                "[E] Toggle", True, TEXT_COLOR
            )
            screen.blit(
                hint,
                (self.rect.x - 10, self.rect.bottom + 8)
            )

class Gate:
    def __init__(self, name, gate_type, x, y, circuit):

        self.name = name
        self.gate_type = gate_type
        self.circuit = circuit
        self.rect = pygame.Rect(x, y, 100, 64)

    def draw(self, screen, font):
        value = self.circuit.evaluate(self.name)

        color = ACTIVE_COLOR if value else INACTIVE_COLOR
        pygame.draw.rect(
            screen, (25, 35, 48),
            self.rect, border_radius=8
        )
        pygame.draw.rect(
            screen, color,
            self.rect, 2, border_radius=8
        )
        label = font.render(
            f"{self.gate_type}: {value}",
            True, color
        )
        screen.blit(
            label,
            label.get_rect(center=self.rect.center)
        )


class Door:
    def __init__(self, x, y, circuit, output):

        self.rect = pygame.Rect(x, y, 30, 100)
        self.circuit = circuit
        self.output = output

    def is_open(self):
        return self.circuit.evaluate(self.output) == 1

    def draw(self, screen, font):
        opened = self.is_open()

        color = (
            ACTIVE_COLOR if opened
            else (239, 68, 68)
        )
        pygame.draw.rect(
            screen, color,
            self.rect,
            2 if opened else 0,
            border_radius=4
        )
        label = font.render(
            "OPEN" if opened else "LOCKED",
            True, color
        )
        screen.blit(
            label,
            (self.rect.x - 20, self.rect.y - 25)
        )
