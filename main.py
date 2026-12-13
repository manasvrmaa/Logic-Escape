import pygame

from settings import *
from player import Player


def draw_grid(screen):
    grid_size = 40

    for x in range(0, WIDTH, grid_size):
        pygame.draw.line(
            screen, GRID_COLOR,
            (x, 0), (x, HEIGHT)
        )

    for y in range(0, HEIGHT, grid_size):
        pygame.draw.line(
            screen, GRID_COLOR,
            (0, y), (WIDTH, y)
        )


def main():

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 28, bold=True)

    player = Player(100, 100)

    running = True

    while running:

        #Time elapsed since the previous frame
        dt = clock.tick(FPS) / 1000

        #Event
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        #Update state
        player.update(dt)

        #Render game
        screen.fill(BACKGROUND)
        draw_grid(screen)
        player.draw(screen)
        title = font.render(
            "LOGIC ESCAPE", True, TEXT_COLOR
        )
        screen.blit(title, (20, 20))

        #Completed frame
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
