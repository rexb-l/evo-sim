import asyncio
import pygame
import render
from model import Model
from presets import DEFAULTS, PRESETS
from ui import Button, Slider

WINDOW_SIZE = (1280, 720)
PANEL_X = 876
PANEL_WIDTH = 380

SLIDERS = [
    ("N", "N  (pop. per patch)", 5, 500, 0),
    ("m", "m  (migration)", 0.0, 0.4, 3),
    ("u", "u  (mutation)", 0.0, 0.005, 4),
    ("s", "s  (selection on A)", -0.1, 0.1, 3),
    ("h", "h  (dominance of A)", 0.0, 1.0, 2),
    ("p0", "initial p", 0.0, 1.0, 2),
    ("speed", "speed (gen / s)", 1, 60, 0),
]

class App:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 32)
        self.big_font = pygame.font.Font(None, 44)
        self.model = Model(seed=1)
        self.playing = False
        self.time_bank = 0.0
        self.walls_off_at = None
        self.plot = render.HistoryPlot((36, 90, 816, 480), self.model.num_patches)
        self.strip_rect = pygame.Rect(36, 70, 816, 18)

        self.sliders = {}
        slider_y = 136
        for key, label, min_value, max_value, decimals in SLIDERS:
            if key == "speed":
                start_value = 15
            else:
                start_value = DEFAULTS[key]
            slider_rect = (PANEL_X, slider_y, PANEL_WIDTH, 52)
            self.sliders[key] = Slider(label, min_value, max_value, decimals, start_value, slider_rect)
            slider_y += 62

        self.play_button = Button("Play", (PANEL_X, 14, 120, 44))
        self.step_button = Button("Step", (PANEL_X + 130, 14, 120, 44))
        self.reset_button = Button("Reset", (PANEL_X + 260, 14, 120, 44))
        self.clear_button = Button("Clear walls", (PANEL_X, 68, PANEL_WIDTH, 44))

        self.preset_buttons = []
        button_x = 114
        for preset in PRESETS:
            button_width = self.font.size(preset["name"])[0] + 28
            self.preset_buttons.append(Button(preset["name"], (button_x, 14, button_width, 42)))
            button_x += button_width + 10

        self.restart()

    def apply_sliders(self):
        self.model.N = self.sliders["N"].value
        self.model.m = self.sliders["m"].value
        self.model.u = self.sliders["u"].value
        self.model.s = self.sliders["s"].value
        self.model.h = self.sliders["h"].value
        self.model.p0 = self.sliders["p0"].value

    def draw_row(self):
        self.plot.add_row(self.model.p, self.model.barrier)

    def restart(self, seed=None, seed_left=False):
        self.apply_sliders()
        self.model.reset(seed)
        if seed_left:
            self.model.seed_left()
        self.plot.clear()
        self.draw_row()

    def step_once(self):
        self.apply_sliders()
        self.model.step()
        if self.walls_off_at is not None and self.model.generation >= self.walls_off_at:
            self.model.clear_walls()
            self.walls_off_at = None
        self.draw_row()

    def load_preset(self, preset):
        for key in DEFAULTS:
            if key in preset:
                self.sliders[key].set_value(preset[key])
            else:
                self.sliders[key].set_value(DEFAULTS[key])
        self.model.clear_walls()
        for boundary in preset["walls"]:
            self.model.barrier[boundary] = True
        if "remove_walls_at" in preset:
            self.walls_off_at = preset["remove_walls_at"]
        else:
            self.walls_off_at = None
        self.playing = False
        self.restart(preset["seed"], "seed_left" in preset)

    def handle_event(self, event):
        for key in self.sliders:
            self.sliders[key].handle_event(event)

        if self.play_button.clicked(event):
            self.playing = not self.playing
        if self.step_button.clicked(event):
            self.step_once()
        if self.reset_button.clicked(event):
            self.restart()
        if self.clear_button.clicked(event):
            self.model.clear_walls()

        for i in range(len(PRESETS)):
            if self.preset_buttons[i].clicked(event):
                self.load_preset(PRESETS[i])

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.strip_rect.collidepoint(event.pos) or self.plot.rect.collidepoint(event.pos):
                boundary = self.plot.boundary_near(event.pos[0])
                if boundary is not None:
                    self.model.toggle_wall(boundary)

    def update(self, seconds_passed):
        if not self.playing:
            return
        interval = 1.0 / self.sliders["speed"].value
        self.time_bank = min(self.time_bank + seconds_passed, 0.25)
        while self.time_bank >= interval:
            self.time_bank -= interval
            self.step_once()

    def draw(self):
        self.screen.fill(render.BACKGROUND)
        render.draw_text(self.screen, self.font, "Demo:", (24, 26))
        render.draw_strip(self.screen, self.strip_rect, self.plot, self.model.barrier)
        self.plot.draw(self.screen)
        render.draw_legend(self.screen, self.font, 36, 582)
        render.draw_stats(self.screen, self.big_font, 36, 620, self.model)

        if self.playing:
            self.play_button.label = "Pause"
        else:
            self.play_button.label = "Play"
        self.play_button.draw(self.screen, self.font)
        self.step_button.draw(self.screen, self.font)
        self.reset_button.draw(self.screen, self.font)
        self.clear_button.draw(self.screen, self.font)
        for button in self.preset_buttons:
            button.draw(self.screen, self.font)
        for key in self.sliders:
            self.sliders[key].draw(self.screen, self.font)

async def main():
    pygame.init()
    pygame.display.set_caption("Stepping-stone evolution")
    app = App(pygame.display.set_mode(WINDOW_SIZE))
    clock = pygame.time.Clock()
    while True:
        seconds_passed = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            app.handle_event(event)
        app.update(seconds_passed)
        app.draw()
        pygame.display.flip()
        await asyncio.sleep(0)

asyncio.run(main())
