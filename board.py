import pygame
from settings import *
from components import label

class CircuitBoard:
    def __init__(self, level):
        self.level = level
        self.circuit = level.circuit
        self.nodes = {}
        self.depths = {}
        self.create_layout()

    def get_depth(self, name):
        if name not in self.depths:
            if name in self.circuit.switches:
                self.depths[name] = 0
            else:
                self.depths[name] = 1 + max(self.get_depth(s) for s in self.circuit.gates[name]['inputs'])
        return self.depths[name]

    def create_layout(self):
        self.nodes.clear()
        self.depths.clear()
        columns = {}
        for name in list(self.circuit.switches) + list(self.circuit.gates):
            depth = self.get_depth(name)
            columns.setdefault(depth, []).append(name)
        for depth, names in columns.items():
            x = PLAY_WIDTH + 30 + depth * 372 // max(1, max(columns))
            for i, name in enumerate(names):
                y = 170 + (i+1)*270//(len(names)+1) - 24
                self.nodes[name] = pygame.Rect(x, y, 84, 48)

    def write(self, screen, font, text, x, y, color=TEXT_COLOR):
        screen.blit(font.render(text, True, color), (x,y))

    def draw(self, screen, font, small):
        panel = pygame.Rect(PLAY_WIDTH+10, 82, PANEL_WIDTH-22, 588)
        pygame.draw.rect(screen, PANEL_COLOR, panel, border_radius=8)
        pygame.draw.rect(screen, WALL_COLOR, panel, 2, border_radius=8)
        x = panel.x+20
        self.write(screen, font, 'CIRCUIT BOARD', x, 100)
        self.write(screen, small, 'Follow the signals from left to right.', x, 133, MUTED)
        #Separate input pins for each gate
        for name, gate in self.circuit.gates.items():
            dest = self.nodes[name]
            for i, source in enumerate(gate['inputs']):
                start = self.nodes[source].midright
                end = (dest.left, dest.top+(i+1)*dest.height//(len(gate['inputs'])+1))
                #Route each input along a slightly different channel
                mid = (start[0]+end[0])//2 + (i*8-4)
                color = ACTIVE_COLOR if self.circuit.evaluate(source) else INACTIVE_COLOR
                pygame.draw.lines(screen, color, False, [start,(mid,start[1]),(mid,end[1]),end], 3)
                pygame.draw.circle(screen, color, end, 4)
        for name, rect in self.nodes.items():
            value = self.circuit.evaluate(name)
            color = ACTIVE_COLOR if value else INACTIVE_COLOR
            pygame.draw.rect(screen, BACKGROUND, rect, border_radius=5)
            pygame.draw.rect(screen, color, rect, 2, border_radius=5)
            if name in self.circuit.gates:
                gate = self.circuit.gates[name]['type']
                label(screen, small, f'{gate}  {value}', rect)
                self.write(screen, small, name, rect.x+3, rect.y-19, MUTED)
            else:
                label(screen, font, f'{name}: {value}', rect)
            pygame.draw.circle(screen, color, rect.midright, 4)
        pygame.draw.line(screen, GRID_COLOR, (x,454), (panel.right-20,454), 2)
        self.write(screen, font, 'REQUIRED OUTPUTS', x, 469)
        for i,(name,target) in enumerate(self.level.targets.items()):
            actual = self.circuit.evaluate(name)
            color = ACTIVE_COLOR if actual == target else ERROR_COLOR
            self.write(screen, small, f'{name} = {target}   |   Current: {actual}', x, 505+i*28, color)
        opened = self.level.door.is_open()
        self.write(screen, font, 'EXIT UNLOCKED' if opened else 'EXIT LOCKED', x, 618, ACTIVE_COLOR if opened else ERROR_COLOR)
