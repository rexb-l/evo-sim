import pygame

BG = "white"
TEXT = "black"
MUTED = "gray40"
WALL = "black"
STRIP_BG = "gray90"
CORAL = (0xD8, 0x5A, 0x30)
OFF_WHITE = (0xF1, 0xEF, 0xE8)
TEAL = (0x1D, 0x9E, 0x75)

def draw_text(surface, font, text, pos):
    image = font.render(text, True, TEXT)
    surface.blit(image, pos)
    return image.get_width()

def blend(a, b, t):
    r = round(a[0] + (b[0] - a[0]) * t)
    g = round(a[1] + (b[1] - a[1]) * t)
    bl = round(a[2] + (b[2] - a[2]) * t)
    return (r, g, bl)

def freq_color(freq):
    if freq < 0.5:
        return blend(CORAL, OFF_WHITE, freq / 0.5)
    return blend(OFF_WHITE, TEAL, (freq - 0.5) / 0.5)

class HistoryPlot:
    def __init__(self, rect, D):
        self.rect = pygame.Rect(rect)
        self.D = D
        self.row_height = 3
        self.surface = pygame.Surface(self.rect.size)
        self.clear()

    def cell_x(self, i):
        return round(i * self.rect.width / self.D)

    def clear(self):
        self.surface.fill(BG)
        self.next_y = 0

    def add_row(self, p, barrier):
        h = self.row_height
        if self.next_y + h > self.rect.height:
            self.surface.scroll(0, -h)
            self.next_y -= h
        y = self.next_y
        for i in range(len(p)):
            x0 = self.cell_x(i)
            x1 = self.cell_x(i + 1)
            self.surface.fill(freq_color(p[i]), (x0, y, x1 - x0, h))
        for b in range(len(barrier)):
            if barrier[b]:
                self.surface.fill(WALL, (self.cell_x(b + 1) - 1, y, 2, h))
        self.next_y += h

    def boundary_near(self, screen_x):
        cell = self.rect.width / self.D
        b = round((screen_x - self.rect.x) / cell) - 1
        if 0 <= b < self.D - 1:
            return b
        return None

    def draw(self, screen):
        screen.blit(self.surface, self.rect.topleft)

def draw_strip(screen, strip_rect, plot, barrier):
    pygame.draw.rect(screen, STRIP_BG, strip_rect)
    for b in range(len(barrier)):
        x = plot.rect.x + plot.cell_x(b + 1)
        if barrier[b]:
            pygame.draw.rect(screen, WALL, (x - 3, strip_rect.y, 6, strip_rect.height))
        else:
            pygame.draw.line(screen, MUTED, (x, strip_rect.bottom - 6), (x, strip_rect.bottom - 1))

def draw_legend(screen, font, x, y):
    x += draw_text(screen, font, "freq of A:  0", (x, y)) + 10
    for i in range(26):
        pygame.draw.rect(screen, freq_color(i / 25), (x + i * 10, y + 2, 10, 16))
    draw_text(screen, font, "1", (x + 270, y))

def draw_stats(screen, font, x, y, model):
    fst = model.fst()
    if fst is None:
        fst_text = "—"
    else:
        fst_text = str(round(fst, 3))
    groups = model.group_means()
    if groups is None:
        group_text = "no walls"
    else:
        group_text = ""
        for i in range(len(groups)):
            if i > 0:
                group_text += "  |  "
            group_text += str(round(groups[i], 2))
    line1 = "Gen " + str(model.gen)
    line1 += "    mean p " + str(round(model.mean_p(), 3))
    line1 += "    F_ST " + fst_text
    line1 += "    Nm " + str(round(model.nm_per_side(), 2)) + " per side"
    draw_text(screen, font, line1, (x, y))
    draw_text(screen, font, "Group means: " + group_text, (x, y + 38))
