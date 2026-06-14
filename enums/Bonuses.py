import pygame


class BonusType:
    def __init__(self, image, bonus_info, chance, file_sound):
        self.image = image
        self._bonus_index = 0
        self.bonus_info = bonus_info
        self.chance = chance
        self.sound = pygame.mixer.Sound(
            "sounds/bonuses/" + file_sound + ".mp3")
        self.sound.set_volume(0.2)

    def get_increased_value(self):
        if self._bonus_index < len(self.bonus_info) - 1:
            self._bonus_index += 1
        return self.bonus_info[self._bonus_index]

    def get_decreased_value(self):
        if self._bonus_index != 0:
            self._bonus_index -= 1
        return self.bonus_info[self._bonus_index]

    def set_bonus_index_to_zero(self):
        self._bonus_index = 0


class Bonuses:
    SIZE = (30, 30)
    POWER = BonusType(pygame.transform.scale(
        pygame.image.load("images/bonuses/power.png").convert_alpha(), SIZE),
                      [9, 12, 20, 30], 0.03, "power")
    FIRE_RELOAD = BonusType(
        pygame.transform.scale(pygame.image.load(
            "images/bonuses/fire_reload.png").convert_alpha(), SIZE),
        [1000, 900, 700, 500], 0.03, "fire_speed")
    EXTRA_LIFE = BonusType(
        pygame.transform.scale(
            pygame.image.load("images/bonuses/extra_life.png").convert_alpha(),
            SIZE), [1], 0.01,
        "extra_life")
    REPAIR = BonusType(pygame.transform.scale(
        pygame.image.load("images/bonuses/repair.png").convert_alpha(), SIZE),
                       [20], 0.07, "repair")

    @staticmethod
    def get_list_bonuses():
        return [Bonuses.POWER, Bonuses.FIRE_RELOAD, Bonuses.REPAIR,
                Bonuses.EXTRA_LIFE]

    @staticmethod
    def set_bonus_indexes_to_zero():
        list_bonuses = Bonuses.get_list_bonuses()
        for bonus in list_bonuses:
            bonus.set_bonus_index_to_zero()


class Bonus:
    def __init__(self, type_bonus, rect):
        self.type_bonus = type_bonus
        self.rect = rect
