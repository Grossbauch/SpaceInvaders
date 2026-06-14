import pygame


class TypeAttack:
    def __init__(self, image, damage, sound_file):
        self.image = image
        self.damage = damage
        self.rect = self.image.get_rect()
        self.sound = pygame.mixer.Sound(
            "sounds/attacks/" + sound_file + ".mp3")
        self.sound.set_volume(0.1)


class TypeAttacks:
    FIREBALL = TypeAttack(
        pygame.transform.scale(
            pygame.image.load("images/attacks/bullet4.png").convert_alpha(),
            (8, 18)), 9,
        "fireball")
    BULLET = TypeAttack(
        pygame.transform.scale(pygame.image.load(
            "images/attacks/enemy_bullet.png").convert_alpha(), (10, 14)),
        5, "bullet")
    BOMB = TypeAttack(
        pygame.transform.scale(
            pygame.image.load("images/attacks/enemy_bomb.png").convert_alpha(),
            (25, 30)), 15,
        "bomb")
    BLAST = TypeAttack(
        pygame.transform.scale(pygame.image.load(
            "images/attacks/enemy_blast.png").convert_alpha(), (8, 40)), 10,
        "blast")
    PAWN_ATTACK = TypeAttack(
        pygame.transform.scale(pygame.image.load(
            "images/attacks/mystery_attack.png").convert_alpha(), (15, 15)),
        25,
        "mystery_blast")

    @staticmethod
    def get_enemy_attacks():
        return [TypeAttacks.BULLET, TypeAttacks.BOMB, TypeAttacks.BLAST,
                TypeAttacks.PAWN_ATTACK]


class Attack:
    def __init__(self, type_attack, rect, side=None):
        self.type_attack = type_attack
        self.rect = rect
        self.side = side


class Side:
    LEFT = -1
    RIGHT = 1
