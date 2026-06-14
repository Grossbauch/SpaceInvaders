import pygame


class Bunker:
    _transform = (100, 50)
    MAX_HEATH = 200
    status_dict = {
        MAX_HEATH // 4: pygame.transform.scale(
            pygame.image.load("images/bunker/3.png"), _transform),
        MAX_HEATH // 2: pygame.transform.scale(
            pygame.image.load("images/bunker/2.png"), _transform),
        MAX_HEATH: pygame.transform.scale(
            pygame.image.load("images/bunker/1.png"), _transform),
    }

    def __init__(self, position):
        self.health = Bunker.MAX_HEATH
        self.rect = (
        position[0], position[1], Bunker._transform[0], Bunker._transform[1])
        self.sound = pygame.mixer.Sound("sounds/bunker.mp3")
        self.sound.set_volume(0.5)

    def get_actual_status(self):
        items = list(Bunker.status_dict.items())
        for item in items:
            if self.health <= item[0]:
                return item[1]
        else:
            return items[0][1]
