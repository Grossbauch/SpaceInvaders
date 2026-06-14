import os
import pygame
from Window import Window, RenderData, Button
from Game import Game


class Gui:
    def __init__(self):
        bg = pygame.image.load("images/backgrounds/gui.png")
        self.bg = pygame.transform.scale(bg, (
            Window.WIDTH, Window.HEIGHT)).convert_alpha()
        self._BUTTON_WIDTH_RATIO = 0.4
        self._BUTTON_HEIGHT_RATIO = 0.1
        button_transform = (Window.WIDTH * self._BUTTON_WIDTH_RATIO,
                            Window.HEIGHT * self._BUTTON_HEIGHT_RATIO)
        for i in range(len(Window.list_images)):
            Window.list_images[i] = pygame.transform.scale(
                Window.list_images[i], button_transform)
        self.buttons_order = [
            (Window.list_images[0], lambda: Window.exit()),
            (Window.list_images[1], lambda: self.switch_on_other_window(
                lambda: self.show_table_of_records())),
            (Window.list_images[2], lambda: Game().run_game()),
        ]

    def run_gui(self):
        buttons = self._draw_gui()
        running = True
        while running:
            for button in buttons:
                button.check_hover()
                if button.check_click():
                    buttons = self._draw_gui()
            Window.processing_events()

    def switch_on_other_window(self, show_info):
        new_bg = pygame.transform.scale(
            pygame.image.load("images/backgrounds/new_bg.jpg"),
            (Window.WIDTH, Window.HEIGHT))
        Window.draw_object(new_bg, (0, 0))
        running = True
        return_button = Button(pygame.transform.scale(
            pygame.image.load("images/buttons/return_button.png"), (50, 50)),
            (8, int(Window.HEIGHT * 0.05)), lambda: ())
        show_info()
        while running:
            return_button.check_hover()
            if return_button.check_click():
                running = False
            Window.processing_events()

    def show_table_of_records(self):
        top_offset = int(Window.HEIGHT * 0.1)
        heading = RenderData("TABLE OF RECORDS",
                             (Window.WIDTH / 2, Window.HEIGHT * 0.05),
                             font_size=24)
        heading.coordinates = (
            heading.coordinates[0] - heading.render.get_rect()[2] // 2,
            heading.coordinates[1])
        Window.draw_object(heading.render, heading.coordinates)
        left_offset = int(Window.WIDTH * 0.2)
        right_offset = int(Window.WIDTH * 0.8)
        file_data = [["name", "score"]]
        if not os.path.exists("game_data/records.txt"):
            Game.create_records()
        with open("game_data/records.txt", "r") as file:
            file_data += [line.split(";") for line in file.read().split()]
        for i in range(len(file_data)):
            name = RenderData(f"{i}. {file_data[i][0]}",
                              (left_offset, top_offset)) \
                if i else RenderData(f"{file_data[i][0]}",
                                     (left_offset, top_offset), font_size=20)
            score = RenderData(file_data[i][1], (right_offset, top_offset)) \
                if i else RenderData(file_data[i][1],
                                     (right_offset, top_offset), font_size=20)
            Window.draw_object(name.render, name.coordinates)
            Window.draw_object(score.render, score.coordinates)
            top_offset += int(Window.HEIGHT * 0.08)

    def _draw_gui(self):
        bottom_ratio = 0.3
        line_height_ratio = 0.5
        Window.draw_object(self.bg, (0, 0))
        return Window.draw_buttons(self.buttons_order, bottom_ratio,
                                   line_height_ratio)
