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

    def update(self, dt,walls):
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

        movement = direction * self.speed * dt

        # Horizontal movement
        self.position.x += movement.x
        self.rect.x = round(self.position.x)

        for wall in walls:

            if self.rect.colliderect(wall):

                if movement.x > 0:
                    self.rect.right = wall.left

                elif movement.x < 0:
                    self.rect.left = wall.right

                self.position.x = self.rect.x

        # Vertical movement
        self.position.y += movement.y
        self.rect.y = round(self.position.y)

        for wall in walls:

            if self.rect.colliderect(wall):

                if movement.y > 0:
                    self.rect.bottom = wall.top

                elif movement.y < 0:
                    self.rect.top = wall.bottom

                self.position.y = self.rect.y

        # Window boundaries
        self.rect.clamp_ip(
            pygame.Rect(0, 0, WIDTH, HEIGHT)
        )

        self.position.update(
            self.rect.x if self.rect.x in (0, WIDTH - PLAYER_SIZE)
            else self.position.x,
            self.rect.y if self.rect.y in (0, HEIGHT - PLAYER_SIZE)
            else self.position.y
        )

    def draw(self, screen):

        pygame.draw.rect(
            screen,
            PLAYER_COLOR,
            self.rect,
            border_radius=6
        )

        # Player visor
        pygame.draw.rect(
            screen,
            (11, 16, 25),
            (
                self.rect.x + 7,
                self.rect.y + 8,
                18,
                7
            ),
            border_radius=2
        )