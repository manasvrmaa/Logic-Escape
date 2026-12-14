import pygame
from settings import *

class Player:
    def __init__(self, x, y):
        self.position = pygame.Vector2(x, y)
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)

    def update(self, dt, walls):
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT]),
            int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP]))
        if direction.length_squared():
            direction = direction.normalize()
        movement = direction * PLAYER_SPEED * min(dt, 0.05)
        #Move one axis at a time
        for axis in ('x', 'y'):
            amount = getattr(movement, axis)
            setattr(self.position, axis, getattr(self.position, axis) + amount)
            setattr(self.rect, axis, round(getattr(self.position, axis)))
            for wall in walls:
                if self.rect.colliderect(wall):
                    if axis == 'x':
                        if amount > 0: self.rect.right = wall.left
                        elif amount < 0: self.rect.left = wall.right
                    else:
                        if amount > 0: self.rect.bottom = wall.top
                        elif amount < 0: self.rect.top = wall.bottom
                    setattr(self.position, axis, getattr(self.rect, axis))
        old = self.rect.topleft
        self.rect.clamp_ip(pygame.Rect(0, HUD_HEIGHT, PLAY_WIDTH, HEIGHT-HUD_HEIGHT))
        if old != self.rect.topleft:
            self.position.update(self.rect.topleft)

    def draw(self, screen):
        pygame.draw.rect(screen, TEXT_COLOR, self.rect.move(2, 3), border_radius=7)
        pygame.draw.rect(screen, PLAYER_COLOR, self.rect, border_radius=7)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, 2, border_radius=7)
        visor = pygame.Rect(self.rect.x+5, self.rect.y+6, 20, 10)
        pygame.draw.rect(screen, TEXT_COLOR, visor, border_radius=3)
        for x in (self.rect.x+11, self.rect.x+19):
            pygame.draw.circle(screen, BACKGROUND, (x, self.rect.y+11), 2)
