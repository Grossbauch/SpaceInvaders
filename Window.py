import pygame
import sys


class RenderData:
    pygame.init()
    FONT_NAME = "microsofttaile"
    _STANDARD_FONT = pygame.font.SysFont(FONT_NAME, 15)
    _WHITE = (255, 255, 255)

    def __init__(self, text, coordinates, *, info_lambda=None, font_size=15):
        used_font = RenderData._STANDARD_FONT if font_size == 15 else (
            pygame.font.SysFont
            (RenderData.FONT_NAME, font_size))
        self.render = used_font.render(text, 1, RenderData._WHITE)
        self.coordinates = coordinates
        if info_lambda is not None:
            self.info_lambda = lambda info: used_font.render(
                str(info_lambda(info)), 1, RenderData._WHITE)


class Window:
    WIDTH, HEIGHT = 800, 600
    _SCREEN = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    _virtual_surface = pygame.Surface((WIDTH, HEIGHT))
    size = (WIDTH, HEIGHT)
    pygame.display.set_caption("Space Invaders")
    top_offset = 60
    _LIST_RENDER = [
        RenderData("HP:", (20, 10), info_lambda=lambda info: info.hp),
        RenderData("lives:", (20, 35),
                   info_lambda=lambda info: str(info.lives) + "/9"),
        RenderData("power:", (WIDTH / 2 - 50, 10),
                   info_lambda=lambda info: info.power),
        RenderData("reload:", (WIDTH / 2 - 50, 35),
                   info_lambda=lambda info: str(info.fire_reload) + "ms"),
        RenderData("level:", (WIDTH - 120, 10),
                   info_lambda=lambda info: info.level_index),
        RenderData("score:", (WIDTH - 120, 35),
                   info_lambda=lambda info: info.score),
    ]
    list_images = [
        pygame.image.load("images/buttons/exit.png"),
        pygame.image.load("images/buttons/table_of_records.png"),
        pygame.image.load("images/buttons/play.png"),
    ]

    @staticmethod
    def exit():
        pygame.display.quit()
        pygame.quit()
        sys.exit()

    @staticmethod
    def draw_object(object, coordinates):
        return Window._virtual_surface.blit(object, coordinates)

    @staticmethod
    def draw_rect(color, rect, *, opacity=255):
        surface = pygame.Surface((rect[2], rect[3]))
        surface.fill(color)
        surface.set_alpha(opacity)
        Window.draw_object(surface, (rect[0], rect[1]))

    @staticmethod
    def update_screen():
        scaled_surface = pygame.transform.scale(Window._virtual_surface,
                                                Window.size)
        Window._SCREEN.blit(scaled_surface, (0, 0))
        pygame.display.update()

    @staticmethod
    def processing_events():
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                Window.exit()
            elif event.type == pygame.VIDEORESIZE:
                Window.size = event.size
        Window.update_screen()

    @staticmethod
    def draw_header(info):
        Window.draw_rect((0, 0, 0), (0, 0, Window.size[0], Window.top_offset))
        for render_data in Window._LIST_RENDER:
            Window.draw_object(render_data.render, render_data.coordinates)
            Window.draw_object(render_data.info_lambda(info),
                               (render_data.coordinates[0] + 50,
                                render_data.coordinates[1]))

    @staticmethod
    def draw_buttons(buttons_order, bottom_ratio, line_height_ratio):
        list_buttons = []
        for order in buttons_order:
            image, action = order
            object_size = image.get_size()
            coordinates = (Window.WIDTH - object_size[
                0]) // 2, Window.HEIGHT * (1 - bottom_ratio) - object_size[1]
            list_buttons.append(Button(image, coordinates, action))
            bottom_ratio += (1 + line_height_ratio) * object_size[
                1] / Window.HEIGHT
        return list_buttons


class Button:
    def __init__(self, image, coordinates, action):
        self.image = image
        self.is_hovered = False
        self.previous_click = False
        self.rect_image = Window.draw_object(image, coordinates)
        self.action = action

    def check_hover(self):
        width_ratio = Window.size[0] / Window.WIDTH
        height_ratio = Window.size[1] / Window.HEIGHT
        affected_rect = pygame.Rect(int(self.rect_image[0] * width_ratio),
                                    int(self.rect_image[1] * height_ratio),
                                    int(self.rect_image[2] * width_ratio),
                                    int(self.rect_image[3] * height_ratio))
        is_collide = affected_rect.collidepoint(pygame.mouse.get_pos())
        if is_collide and not self.is_hovered:
            self.is_hovered = True
            image = self.image.copy()
            image.fill((100, 50, 50), special_flags=pygame.BLEND_RGB_ADD)
            Window.draw_object(image, self.rect_image)
        if not is_collide and self.is_hovered:
            self.is_hovered = False
            Window.draw_object(self.image, self.rect_image)

    def check_click(self):
        current_click = pygame.mouse.get_pressed()[0]
        was_action = False
        if self.is_hovered and not current_click and self.previous_click:
            self.action()
            was_action = True
        self.previous_click = current_click
        return was_action
