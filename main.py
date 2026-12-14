import pygame
import webbrowser
import asyncio

from settings import *
from player import Player
from level import Level , LEVEL_DATA

# XD
RICKROLL_URL = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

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

def centered_text(screen, font, text, color, y):
    label = font.render(text, True, color)
    screen.blit(
        label,
        label.get_rect(center=(WIDTH // 2, y))
    )

def draw_hud(screen, font, level, remaining, score, lives):
    output = level.circuit.evaluate("Y")
    timer_color = (
        (239, 68, 68)
        if remaining < 15
        else TEXT_COLOR
    )
    title = font.render(
        f"LEVEL {level.index + 1}: {level.name}",
        True, TEXT_COLOR
    )
    stats = font.render(
        f"Y: {output} | Score: {score} | Lives: {lives}",
        True, TEXT_COLOR
    )
    timer = font.render(
        f"TIME: {max(0, int(remaining))}s",
        True, timer_color
    )
    screen.blit(title, (20, 10))
    screen.blit(stats, (20, 35))
    screen.blit(
        timer,
        (WIDTH - timer.get_width() - 20, 20)
    )

def draw_overlay(screen, font, big_font, heading, subtitle):
    overlay = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )
    overlay.fill((0, 0, 0, 210))
    screen.blit(overlay, (0, 0))
    centered_text(
        screen, big_font, heading,
        ACTIVE_COLOR, HEIGHT // 2 - 35
    )
    centered_text(
        screen, font, subtitle,
        (230, 230, 230), HEIGHT // 2 + 25
    )

def draw_menu(screen, font, big_font):
    screen.fill(BACKGROUND)
    draw_grid(screen)
    centered_text(
        screen, big_font,
        "L O G I C   E S C A P E",
        ACTIVE_COLOR, 190
    )
    centered_text(
        screen, font,
        "Solve the circuit. Unlock the exit.",
        TEXT_COLOR, 250
    )
    centered_text(
        screen, font,
        "[ENTER] Start Game",
        (255, 255, 255), 360
    )
    centered_text(
        screen, font,
        "WASD / Arrows - Move | E - Interact",
        (160, 174, 192), 430
    )
    centered_text(
        screen, font,
        "R - Restart level | ESC - Main Menu",
        (160, 174, 192), 465
    )
    centered_text(
        screen, font,
        "Trust the circuits. Not every terminal.",
        (192, 132, 252), 560
    )

async def main():
    pygame.init()
    
    try:
        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
    except pygame.error:
        screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(
        "consolas", 18, bold=True
    )
    big_font = pygame.font.SysFont(
        "consolas", 36, bold=True
    )
    level_index = 0
    score = 0
    lives = 3
    player = Player(100, 100)
    level = Level(level_index)
    remaining = float(level.time_limit)
    state = "MENU"
    running = True
    while running:
        elapsed = clock.tick(FPS) / 1000
        dt = min(elapsed, 0.05)
        #events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                key = event.key
                #return to menu or cancel hint
                if key == pygame.K_ESCAPE:
                    if level.hint_pending:
                        level.hint_pending = False
                    elif state == "MENU":
                        running = False
                    else:
                        state = "MENU"
                #new game
                elif state == "MENU":
                    if key == pygame.K_RETURN:
                        level_index = 0
                        score = 0
                        lives = 3
                        player = Player(100, 100)
                        level = Level(level_index)
                        remaining = float(level.time_limit)
                        state = "PLAYING"
                #secret terminal
                elif level.hint_pending:
                    if key == pygame.K_y:
                        try:
                            webbrowser.open(RICKROLL_URL)
                        except Exception:
                            print("External link unavailable.")
                        level.hint_pending = False
                    elif key == pygame.K_n:
                        level.hint_pending = False
                #active gameplay
                elif state == "PLAYING":
                    if key == pygame.K_e:
                        level.interact(player)
                    elif key == pygame.K_r:
                        player = Player(100, 100)
                        level = Level(level_index)
                        #restarting doesn't reset the timer !!

                #next level
                elif state == "COMPLETE":
                    if key == pygame.K_RETURN:
                        level_index += 1
                        if level_index >= len(LEVEL_DATA):
                            state = "VICTORY"
                        else:
                            player = Player(100, 100)
                            level = Level(level_index)
                            remaining = float(level.time_limit)
                            state = "PLAYING"
                #retry after losing a life
                elif state == "FAILED":
                    if key == pygame.K_RETURN:
                        player = Player(100, 100)
                        level = Level(level_index)
                        remaining = float(level.time_limit)
                        state = "PLAYING"
                # Game over or victory
                elif state in ("GAME_OVER", "VICTORY"):
                    if key == pygame.K_RETURN:
                        state = "MENU"
        #updating active gameplay
        if state == "PLAYING" and not level.hint_pending:
            remaining -= elapsed
            if remaining <= 0:
                remaining = 0
                lives -= 1
                if lives > 0:
                    state = "FAILED"
                else:
                    state = "GAME_OVER"
            else:
                player.update(dt, level.get_walls())
                level.update(player)
                if level.completed:

                    score += 100 + int(remaining) * 10
                    state = "COMPLETE"

        #current game state
        if state == "MENU":
            draw_menu(screen, font, big_font)
        else:
            screen.fill(BACKGROUND)
            draw_grid(screen)
            level.draw(screen, font, player)
            player.draw(screen)
            draw_hud(
                screen, font, level,
                remaining, score, lives
            )
            if level.hint_pending:
                draw_overlay(
                    screen, font, big_font,
                    "ACCESS EXTERNAL SOLUTION?",
                    "[Y] Open in browser | [N] Cancel"
                )
            elif state == "COMPLETE":
                draw_overlay(
                    screen, font, big_font,
                    "LEVEL COMPLETED!",
                    f"Score: {score} | [ENTER] Continue"
                )
            elif state == "FAILED":
                draw_overlay(
                    screen, font, big_font,
                    "TIME EXPIRED",
                    f"Lives remaining: {lives} | [ENTER] Retry"
                )
            elif state == "GAME_OVER":
                draw_overlay(
                    screen, font, big_font,
                    "SYSTEM FAILURE",
                    f"Final Score: {score} | [ENTER] Menu"
                )
            elif state == "VICTORY":
                draw_overlay(
                    screen, font, big_font,
                    "SYSTEM OVERRIDDEN",
                    f"You escaped! Score: {score} | [ENTER] Menu"
                )
        pygame.display.flip()

        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())