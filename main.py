import pygame
import webbrowser

from settings import *
from player import Player
from level import Level
# XD
RICKROLL_URL = (
    "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
)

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


def draw_hud(screen, font, level):

    output = level.circuit.evaluate("Y")

    title = font.render(
        "LOGIC ESCAPE | LEVEL 01",
        True, TEXT_COLOR
    )

    objective = font.render(
        f"Objective: Y = 1 | Current Y = {output}",
        True, TEXT_COLOR
    )

    screen.blit(title, (20, 20))

    screen.blit(
        objective,
        (WIDTH - objective.get_width() - 20, 20)
    )


def draw_overlay(screen, font, heading, subtitle):

    overlay = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 200))

    screen.blit(overlay, (0, 0))

    title = font.render(
        heading, True, ACTIVE_COLOR
    )

    message = font.render(
        subtitle, True, (230, 230, 230)
    )

    screen.blit(
        title,
        title.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 - 30)
        )
    )

    screen.blit(
        message,
        message.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 20)
        )
    )

def main():

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)

    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18, bold=True)
    big_font = pygame.font.SysFont("consolas", 28, bold=True)
    player = Player(100, 100)
    level = Level()
    running = True

    while running:
        #Time elapsed since the previous frame
        dt = min(clock.tick(FPS) / 1000, 0.05)

        #Event
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if level.hint_pending:
                        level.hint_pending = False
                    else:
                        running = False
                elif level.hint_pending:
                    if event.key == pygame.K_y:
                        try:
                            webbrowser.open(RICKROLL_URL)
                        except webbrowser.Error:
                            print("Unable to open browser.")
                        level.hint_pending = False
                    elif event.key == pygame.K_n:
                        level.hint_pending = False
                elif event.key == pygame.K_r:
                    player = Player(100, 100)
                    level = Level()
                elif event.key == pygame.K_e:
                    if not level.completed:
                        level.interact(player)
        #update state
        if not level.completed and not level.hint_pending:
            player.update(dt, level.get_walls())
            level.update(player)

        #background
        screen.fill(BACKGROUND)
        draw_grid(screen)

        #objects
        level.draw(screen, font, player)
        player.draw(screen)

        draw_hud(screen, font, level)

        #easter confirmation
        if level.hint_pending:
            draw_overlay(
                screen,
                font,
                "ACCESS EXTERNAL SOLUTION?",
                "[Y] Open in browser  |  [N] Cancel"
            )

        #completion-
        elif level.completed:
            draw_overlay(
                screen,
                big_font,
                "LEVEL COMPLETED!",
                "[R] Restart  |  [ESC] Exit"
            )
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
