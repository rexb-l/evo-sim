import pygame
from render import TEXT, MUTED, WALL

BUTTON = "gray90"
TRACK = "gray75"

class Button:
    def __init__(self, label, rect):
        self.label = label
        self.rect = pygame.Rect(rect)

    def clicked(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False
        return self.rect.collidepoint(event.pos)

    def draw(self, surface, font):
        pygame.draw.rect(surface, BUTTON, self.rect, border_radius=6)
        pygame.draw.rect(surface, MUTED, self.rect, 2, border_radius=6)
        image = font.render(self.label, True, TEXT)
        surface.blit(image, image.get_rect(center=self.rect.center))

class Slider:
    def __init__(self, label, lo, hi, decimals, value, rect):
        self.label = label
        self.lo = lo
        self.hi = hi
        self.decimals = decimals
        self.rect = pygame.Rect(rect)
        self.dragging = False
        self.set_value(value)

    def set_value(self, value):
        if value < self.lo:
            value = self.lo
        if value > self.hi:
            value = self.hi
        if self.decimals == 0:
            self.value = round(value)
        else:
            self.value = round(value, self.decimals)

    def move_knob(self, mouse_x):
        frac = (mouse_x - self.rect.x) / self.rect.width
        self.set_value(self.lo + frac * (self.hi - self.lo))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
                self.move_knob(event.pos[0])
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        if event.type == pygame.MOUSEMOTION and self.dragging:
            self.move_knob(event.pos[0])

    def draw(self, surface, font):
        surface.blit(font.render(self.label, True, TEXT), self.rect.topleft)
        value_image = font.render(str(self.value), True, TEXT)
        surface.blit(value_image, (self.rect.right - value_image.get_width(), self.rect.y))
        track_y = self.rect.bottom - 10
        pygame.draw.line(surface, TRACK, (self.rect.x, track_y), (self.rect.right, track_y), 6)
        frac = (self.value - self.lo) / (self.hi - self.lo)
        knob_x = self.rect.x + round(frac * self.rect.width)
        pygame.draw.circle(surface, WALL, (knob_x, track_y), 11)
