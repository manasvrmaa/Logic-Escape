import pygame
from settings import WALL_COLOR

class Level:

    def __init__(self):
        self.walls = [
            #Boundary
            pygame.Rect(0, 60, 1000, 20),
            pygame.Rect(0, 680, 1000, 20),
            pygame.Rect(0, 60, 20, 640),
            pygame.Rect(980, 60, 20, 640),

            #Internal walls
            pygame.Rect(250, 80, 20, 300),
            pygame.Rect(250, 480, 20, 200),

            pygame.Rect(500, 250, 20, 430),

            pygame.Rect(750, 80, 20, 350),
            pygame.Rect(750, 530, 20, 150)
        ]

    def draw(self, screen):
        for wall in self.walls:
            pygame.draw.rect(
                screen,
                WALL_COLOR,
                wall,
                border_radius=3
            )