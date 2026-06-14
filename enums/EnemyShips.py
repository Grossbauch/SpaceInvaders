import pygame
from random import randint


class EnemyShip:
    def __init__(self, health_function, image, weigths_attack, points,
                 sound_file):
        self.health_function = health_function
        self.image = image
        self.WEIGHTS_ATTACK = weigths_attack
        self.points = points
        self.rect = image.get_rect()
        self.sound = pygame.mixer.Sound("sounds/deaths/" + sound_file + ".mp3")
        self.sound.set_volume(0.1)


class EnemyShips:
    SMALL_SHIP = EnemyShip(lambda: randint(9, 23),
                           pygame.transform.scale(pygame.image.load(
                               "images/ships/small_ship.png").convert_alpha(),
                                                  (30, 30)), [1, 0, 0, 0], 1,
                           "small")
    CIRCLE_SHIP = EnemyShip(lambda: randint(27, 40),
                            pygame.transform.scale(pygame.image.load(
                                "images/ships/circle_ship.png").convert_alpha(),
                                                   (50, 24)), [0.4, 0.6, 0, 0],
                            3, "circle")
    IMPROVED_SHIP = EnemyShip(lambda: randint(50, 91), pygame.transform.scale(
        pygame.image.load("images/ships/improved_ship.png").convert_alpha(),
        (40, 60)), [0.1, 0.4, 0.5, 0], 7,
                              "improved")
    MYSTERY_SHIP = EnemyShip(lambda: 50,
                             pygame.transform.scale(pygame.image.load(
                                 "images/ships/mystery_ship.png").convert_alpha(),
                                                    (100, 30)), [0, 0, 0, 1],
                             40, "mystery")
