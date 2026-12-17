import pygame

BACKGROUND = "white"
TEXT = "black"
MUTED = "gray40"
WALL = "black"
STRIP_BACKGROUND = "gray90"
CORAL = (0xD8, 0x5A, 0x30)
OFF_WHITE = (0xF1, 0xEF, 0xE8)
TEAL = (0x1D, 0x9E, 0x75)

def draw_text(surface, font, text, position):
    image = font.render(text, True, TEXT)
    surface.blit(image, position)
    return image.get_width()

def blend(start_color, end_color, fraction):
    red = round(start_color[0] + (end_color[0] - start_color[0]) * fraction)
    green = round(start_color[1] + (end_color[1] - start_color[1]) * fraction)
    blue = round(start_color[2] + (end_color[2] - start_color[2]) * fraction)
    return (red, green, blue)

def freq_color(frequency):
    if frequency < 0.5:
        return blend(CORAL, OFF_WHITE, frequency / 0.5)
    return blend(OFF_WHITE, TEAL, (frequency - 0.5) / 0.5)

#the actual plot of the patches
class HistoryPlot:
    def __init__(self, rect, num_patches):
        self.rect = pygame.Rect(rect)
        self.num_patches = num_patches
        self.row_height = 3
        self.surface = pygame.Surface(self.rect.size)
        self.clear()

    def patch_x(self, patch):
        return round(patch * self.rect.width / self.num_patches)

    def clear(self):
        self.surface.fill(BACKGROUND)
        self.next_row_y = 0

    def add_row(self, frequencies, barrier):
        if self.next_row_y + self.row_height > self.rect.height:
            self.surface.scroll(0, -self.row_height)
            self.next_row_y -= self.row_height
        row_y = self.next_row_y
        for patch in range(len(frequencies)):
            left = self.patch_x(patch)
            right = self.patch_x(patch + 1)
            color = freq_color(frequencies[patch])
            self.surface.fill(color, (left, row_y, right - left, self.row_height))
        for boundary in range(len(barrier)):
            if barrier[boundary]:
                wall_x = self.patch_x(boundary + 1)
                self.surface.fill(WALL, (wall_x - 1, row_y, 2, self.row_height))
        self.next_row_y += self.row_height

    def boundary_near(self, screen_x):
        patch_width = self.rect.width / self.num_patches
        boundary = round((screen_x - self.rect.x) / patch_width) - 1
        if 0 <= boundary < self.num_patches - 1:
            return boundary
        return None

    def draw(self, screen):
        screen.blit(self.surface, self.rect.topleft)

def draw_strip(screen, strip_rect, plot, barrier):
    pygame.draw.rect(screen, STRIP_BACKGROUND, strip_rect)
    for boundary in range(len(barrier)):
        boundary_x = plot.rect.x + plot.patch_x(boundary + 1)
        if barrier[boundary]:
            pygame.draw.rect(screen, WALL, (boundary_x - 3, strip_rect.y, 6, strip_rect.height))
        else:
            pygame.draw.line(screen, MUTED, (boundary_x, strip_rect.bottom - 6), (boundary_x, strip_rect.bottom - 1))

def draw_legend(screen, font, x, y):
    x += draw_text(screen, font, "freq of A:  0", (x, y)) + 10
    for block in range(26):
        pygame.draw.rect(screen, freq_color(block / 25), (x + block * 10, y + 2, 10, 16))
    draw_text(screen, font, "1", (x + 270, y))

def draw_stats(screen, font, x, y, model):
    fst = model.fst()
    if fst is None:
        fst_text = "—"
    else:
        fst_text = str(round(fst, 3))
    group_means = model.group_means()
    if group_means is None:
        group_text = "no walls"
    else:
        group_text = ""
        for group in range(len(group_means)):
            if group > 0:
                group_text += "  |  "
            group_text += str(round(group_means[group], 2))
    line1 = "Gen " + str(model.generation)
    line1 += "    mean p " + str(round(model.mean_p(), 3))
    line1 += "    F_ST " + fst_text
    line1 += "    Nm " + str(round(model.nm_per_side(), 2)) + " per side"
    draw_text(screen, font, line1, (x, y))
    draw_text(screen, font, "Group means: " + group_text, (x, y + 38))
