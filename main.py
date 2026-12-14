import asyncio
import webbrowser
import pygame
from settings import *
from player import Player
from level import Level, LEVEL_DATA

#XD
RICKROLL_URL = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'

def centered(screen,font,text,y,color=TEXT_COLOR):
    image = font.render(text,True,color)
    screen.blit(image,image.get_rect(center=(WIDTH//2,y)))

def overlay(screen,font,big,heading,subtitle):
    shade = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
    shade.fill((20,35,33,175))
    screen.blit(shade,(0,0))
    box = pygame.Rect(140,235,720,230)
    pygame.draw.rect(screen,PANEL_COLOR,box,border_radius=10)
    pygame.draw.rect(screen,WALL_COLOR,box,3,border_radius=10)
    centered(screen,big,heading,320)
    centered(screen,font,subtitle,396)

def draw_menu(screen,font,big):
    screen.fill(BACKGROUND)
    centered(screen,big,'LOGIC ESCAPE',190)
    centered(screen,font,'Five rooms. One circuit at a time.',255,MUTED)
    pygame.draw.rect(screen,WALL_COLOR,(350,307,300,62),border_radius=6)
    centered(screen,font,'ENTER  /  START',338,PANEL_COLOR)
    centered(screen,font,'WASD or arrows: Move   |   E: Interact',430)
    centered(screen,font,'R: Restart room   |   Esc: Menu',467)
    centered(screen,font,'Trust the circuits. Not every terminal.',565,INACTIVE_COLOR)

def hud(screen,font,small,level,remaining,score,lives):
    screen.blit(font.render(f'{level.index+1:02d}  /  {level.name}',True,TEXT_COLOR),(22,12))
    targets = '   '.join(f'{name}={value}' for name, value in level.targets.items())
    screen.blit(small.render('Target: ' + targets,True,MUTED),(22,42))
    screen.blit(font.render(f'Score {score}   |   Lives {lives}',True,TEXT_COLOR),(570,22))
    timer = font.render(f'{max(0, int(remaining+0.999)):02d}s',True,ERROR_COLOR if remaining<10 else TEXT_COLOR)
    screen.blit(timer,(WIDTH-22-timer.get_width(),22))


def draw_manual(screen,font,small,big,level):
    shade = pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA)
    shade.fill((20,35,33,185))
    screen.blit(shade,(0,0))

    box = pygame.Rect(110,170,780,360)
    pygame.draw.rect(screen,PANEL_COLOR,box,border_radius=10)
    pygame.draw.rect(screen,WALL_COLOR,box,3,border_radius=10)

    centered(screen,small,f'ROOM {level.index+1:02d} / BRIEFING',205,MUTED)
    centered(screen,big,level.name.upper(),255)

    centered(screen,font,level.manual,315)

    targets = '   |   '.join(f'{n} = {v}' for n,v in level.targets.items())
    centered(screen,font,targets,355,ACTIVE_COLOR)

    centered(screen,small,f'Time available: {level.time_limit} seconds',400,MUTED)

    pygame.draw.rect(screen,WALL_COLOR,(350,445,300,50),border_radius=6)
    centered(screen,font,'ENTER / BEGIN',470,PANEL_COLOR)


async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH,HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.Font(None,28)
    small = pygame.font.Font(None,22)
    big = pygame.font.Font(None,54)
    index, score, lives = 0,0,3
    level, player = Level(index),Player(80,110)
    remaining = float(level.time_limit)

    state = 'MENU'
    running = True
    enter_ready = False

    while running:
        elapsed = clock.tick(FPS)/1000
        dt = min(elapsed,0.05)
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_RETURN:
                    enter_ready = True
            elif event.type == pygame.KEYDOWN:
                key = event.key

                if level.hint_pending:
                    if key == pygame.K_y:
                        try:
                            webbrowser.open(RICKROLL_URL)
                        except Exception:
                            print('External link unavailable')
                        level.hint_pending = False
                    elif key in (pygame.K_n,pygame.K_ESCAPE):
                        level.hint_pending = False
                elif key == pygame.K_ESCAPE:
                    if state == 'MENU':
                        running = False
                    else:
                        state = 'MENU'
                elif state == 'MENU' and key == pygame.K_RETURN:
                    index, score, lives = 0,0,3
                    level, player = Level(index),Player(80,110)
                    remaining = float(level.time_limit)

                    state = 'BRIEFING'
                    enter_ready = False

                elif state == 'BRIEFING' and key == pygame.K_RETURN:
                    if enter_ready:
                        state = 'PLAYING'

                elif state == 'PLAYING':
                    if key == pygame.K_e:
                        level.interact(player)
                    elif key == pygame.K_r:
                        level, player = Level(index),Player(80,110)
                        #Restarting does not reset the timer
                
                
                elif state == 'COMPLETE' and key == pygame.K_RETURN:
                    index += 1
                    if index == len(LEVEL_DATA):
                        state = 'VICTORY'
                    else:
                        level, player = Level(index),Player(80,110)
                        remaining = float(level.time_limit)

                        state = 'BRIEFING'
                        enter_ready = False

                        pygame.event.clear(pygame.KEYDOWN)
                        break

                elif state == 'FAILED' and key == pygame.K_RETURN:
                    level, player = Level(index),Player(80,110)
                    remaining = float(level.time_limit)

                    state = 'BRIEFING'
                    enter_ready = False

                    pygame.event.clear(pygame.KEYDOWN)
                    break

                elif state in ('GAME_OVER','VICTORY') and key == pygame.K_RETURN:
                    state = 'MENU'

        if not running:
            break

        if state == 'PLAYING' and not level.hint_pending:
            remaining = max(0,remaining-elapsed)

            if remaining == 0:
                lives -= 1
                state = 'FAILED' if lives else 'GAME_OVER'
            else:
                player.update(dt,level.get_walls())
                level.update(player)

                if level.completed:
                    score += 100+int(remaining)*10
                    state = 'COMPLETE'

        screen.fill(BACKGROUND)

        if state == 'MENU':
            draw_menu(screen,font,big)

        elif state == 'BRIEFING':
            draw_manual(screen,font,small,big,level)

        else:
            level.draw(screen,font,small,player)
            hud(screen,font,small,level,remaining,score,lives)

            if level.hint_pending:
                overlay(screen,font,big,'OPEN EXTERNAL HINT?','Y: Open in browser | N: Cancel')

            elif state == 'COMPLETE':
                overlay(screen,font,big,'ROOM COMPLETE',f'Score: {score} | Enter: Continue')

            elif state == 'FAILED':
                overlay(screen,font,big,'TIME EXPIRED',f'Lives left: {lives} | Enter: Retry')

            elif state == 'GAME_OVER':
                overlay(screen,font,big,'SYSTEM FAILURE',f'Final score: {score} | Enter: Menu')

            elif state == 'VICTORY':
                overlay(screen,font,big,'SYSTEM ESCAPED',f'Final score: {score} | Enter: Menu')

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == '__main__':
    asyncio.run(main())

