import pygame

from settings import (
    WIDTH, HEIGHT, PLAYER_SIZE,
    PLAYER_SPEED, PLAYER_COLOR
)


class Player:

    def __init__(self, x, y):
        self.position = pygame.Vector2(x, y)

        self.rect = pygame.Rect(
            x, y, PLAYER_SIZE, PLAYER_SIZE
        )

        self.speed = PLAYER_SPEED

    def update(self, dt):
        keys = pygame.key.get_pressed()

        direction = pygame.Vector2(0, 0)

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            direction.y -= 1

        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            direction.y += 1

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            direction.x -= 1

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            direction.x += 1

        #Prevent faster diagonal movement
        if direction.length() > 0:
            direction = direction.normalize()

        self.position += direction * self.speed * dt

        #Player inside the window
        self.position.x = max(
            0, min(self.position.x, WIDTH - PLAYER_SIZE)
        )

        self.position.y = max(
            0, min(self.position.y, HEIGHT - PLAYER_SIZE)
        )

        self.rect.topleft = (
            round(self.position.x),
            round(self.position.y)
        )

    def draw(self, screen):
        pygame.draw.rect(
            screen,
            PLAYER_COLOR,
            self.rect,
            border_radius=6
        )
