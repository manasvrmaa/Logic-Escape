import json
from pathlib import Path
import pygame
from settings import *
from circuit import Circuit
from components import Switch, Gate, Door, label

with (Path(__file__).resolve().parent / 'levels.json').open(encoding='utf-8') as file:
    LEVEL_DATA = json.load(file)

class Level:
    def __init__(self, index=0):
        self.manual = self.data["manual"]
        self.index = index
        self.data = LEVEL_DATA[index]
        self.name = self.data['name']
        self.time_limit = self.data['time_limit']
        self.targets = self.data['targets']
        self.completed = False
        self.hint_pending = False

        self.walls = [pygame.Rect(0,70,WIDTH,20), pygame.Rect(0,680,WIDTH,20),
                      pygame.Rect(0,90,20,590), pygame.Rect(980,90,20,590),
                      pygame.Rect(780,90,20,320), pygame.Rect(780,510,20,170)]
        
        for wall in self.data['walls']:
            self.walls.append(pygame.Rect(*wall))
        self.circuit = Circuit()
        self.switches = []
        
        for name,x,y,value in self.data['switches']:
            self.circuit.add_switch(name,value)
            self.switches.append(Switch(name,x,y,self.circuit))
        self.gates = []
        self.connections = []
        
        for name, gate_type, inputs, x, y in self.data['gates']:
            self.circuit.add_gate(name, gate_type, inputs)
            self.gates.append(Gate(name, gate_type, x, y, self.circuit))
            for source in inputs:
                self.connections.append((source, name))

        self.nodes = {obj.name: obj for obj in self.switches + self.gates}
        self.door = Door(780,410,self.circuit,'Y',self.targets)
        self.exit_zone = pygame.Rect(865,425,65,70)
        self.terminal = pygame.Rect(65,620,115,42)
        self.nodes['DOOR'] = self.door
        self.connections.append(('Y', 'DOOR'))

    def get_walls(self):
        return self.walls if self.door.is_open() else self.walls+[self.door.rect]

    def interact(self, player):
        for switch in self.switches:
            if switch.is_near(player):
                switch.interact()
                return
        if self.terminal.inflate(48,48).colliderect(player.rect):
            self.hint_pending = True

    def update(self, player):
        if self.door.is_open() and player.rect.colliderect(self.exit_zone):
            self.completed = True

    def draw(self, screen, font, small, player):
        pygame.draw.rect(screen,FLOOR,(0,HUD_HEIGHT,PLAY_WIDTH,HEIGHT-HUD_HEIGHT))
        
        for x in range(0,PLAY_WIDTH,40):
            pygame.draw.line(screen,GRID_COLOR,(x,HUD_HEIGHT),(x,HEIGHT))
        
        for y in range(HUD_HEIGHT,HEIGHT,40):
            pygame.draw.line(screen,GRID_COLOR,(0,y),(PLAY_WIDTH,y))
        self.draw_connections(screen)
        
        for wall in self.walls:
            pygame.draw.rect(screen,WALL_COLOR,wall,border_radius=3)
        
        for switch in self.switches:
            switch.draw(screen,font,player)
        
        for gate in self.gates:
            gate.draw(screen, font)
        self.door.draw(screen,small)

        color = ACTIVE_COLOR if self.door.is_open() else MUTED

        pygame.draw.rect(screen,PANEL_COLOR,self.exit_zone,border_radius=5)
        pygame.draw.rect(screen,color,self.exit_zone,2,border_radius=5)
        label(screen,font,'EXIT',self.exit_zone,color)
        
        pygame.draw.rect(screen,PANEL_COLOR,self.terminal,border_radius=5)
        pygame.draw.rect(screen,INACTIVE_COLOR,self.terminal,2,border_radius=5)
        label(screen,small,'HINT ?  [E]',self.terminal,INACTIVE_COLOR)
        player.draw(screen)


    def draw_connections(self, screen):
        for source, destination in self.connections:
            start = self.nodes[source].rect.midright
            end = self.nodes[destination].rect.midleft
            color = ACTIVE_COLOR if self.circuit.evaluate(source) else INACTIVE_COLOR
            middle = (start[0] + end[0]) // 2
            points = [start, (middle, start[1]), (middle, end[1]), end]
            pygame.draw.lines(screen, color, False, points, 3)
