import pygame
from settings import *

def label(screen, font, text, rect, color=TEXT_COLOR):
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center=rect.center))

class Switch:
    def __init__(self, name, x, y, circuit):
        self.name = name
        self.circuit = circuit
        self.rect = pygame.Rect(x, y, 64, 44)

    def interact(self):
        self.circuit.toggle_switch(self.name)

    def is_near(self, player):
        return self.rect.inflate(48, 48).colliderect(player.rect)

    def draw(self, screen, font, player):
        value = self.circuit.evaluate(self.name)
        color = ACTIVE_COLOR if value else INACTIVE_COLOR
        pygame.draw.rect(screen, color if value else PANEL_COLOR, self.rect, border_radius=5)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, 2, border_radius=5)
        label(screen, font, f'{self.name}: {value}', self.rect, PANEL_COLOR if value else TEXT_COLOR)
        if self.is_near(player):
            label(screen, font, 'E', pygame.Rect(self.rect.right+3, self.rect.y, 22, 25))

class Gate:
    def __init__(self, name, gate_type, x, y, circuit):
        self.name, self.gate_type, self.circuit = name, gate_type, circuit
        self.rect = pygame.Rect(x, y, 90, 48)

    def draw(self, screen, font):
        value = self.circuit.evaluate(self.name)
        pygame.draw.rect(screen, PANEL_COLOR, self.rect, border_radius=5)
        pygame.draw.rect(screen, ACTIVE_COLOR if value else INACTIVE_COLOR, self.rect, 2, border_radius=5)
        label(screen, font, f'{self.gate_type}: {value}', self.rect)

class Door:
    def __init__(self, x, y, circuit, output, targets=None):
        self.rect = pygame.Rect(x, y, 20, 100)
        self.circuit = circuit
        self.targets = targets if targets is not None else {output: 1}

    def is_open(self):
        return all(self.circuit.evaluate(name) == value for name, value in self.targets.items())

    def draw(self, screen, font):
        opened = self.is_open()
        color = ACTIVE_COLOR if opened else ERROR_COLOR
        pygame.draw.rect(screen, color, self.rect, 2 if opened else 0, border_radius=3)
        if not opened:
            for y in range(self.rect.y+10, self.rect.bottom-6, 15):
                pygame.draw.line(screen, BACKGROUND, (self.rect.x+3,y), (self.rect.right-3,y+6), 2)
        label(screen, font, 'OPEN' if opened else 'LOCKED', pygame.Rect(self.rect.x-32,self.rect.y-27,84,24), color)
