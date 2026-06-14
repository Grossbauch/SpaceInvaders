import pygame
from Bunker import Bunker
from Enemy import Enemy
from Window import Window
from enums.EnemyShips import EnemyShips


class LevelsInfo:
    _BUNKER_POSITIONS = 4
    levels = [
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.IMPROVED_SHIP],
                [EnemyShips.SMALL_SHIP],
            ] * 3,
            0,
            "dreamy.mpeg", 0.08,
            [1]
        ),
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.SMALL_SHIP],
                [EnemyShips.CIRCLE_SHIP for _ in range(2)],
                [EnemyShips.IMPROVED_SHIP for _ in range(2)],
                [EnemyShips.CIRCLE_SHIP for _ in range(4)],
                [EnemyShips.IMPROVED_SHIP for _ in range(2)],
                [EnemyShips.CIRCLE_SHIP for _ in range(2)],
                [EnemyShips.SMALL_SHIP]
            ],
            70,
            "dinamic.mpeg", 0.12,
            [0]
        ),
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.CIRCLE_SHIP for _ in range(2)] + [
                    EnemyShips.SMALL_SHIP for _ in range(2)],
                [EnemyShips.CIRCLE_SHIP, EnemyShips.SMALL_SHIP]
            ] * 3,
            80,
            "dinamic.mpeg", 0.08,
            [2]
        ),

        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.CIRCLE_SHIP for _ in range(3)] + [
                    EnemyShips.SMALL_SHIP for _ in range(2)],
                [EnemyShips.CIRCLE_SHIP for _ in range(3)] + [
                    EnemyShips.SMALL_SHIP],
                [EnemyShips.CIRCLE_SHIP for _ in range(5)] + [
                    EnemyShips.SMALL_SHIP],
                [EnemyShips.CIRCLE_SHIP for _ in range(3)] + [
                    EnemyShips.SMALL_SHIP],
                [EnemyShips.CIRCLE_SHIP for _ in range(3)] + [
                    EnemyShips.SMALL_SHIP for _ in range(2)],
            ],
            50,
            "electronic_division.mp3", 0.05,
            [1, 3]
        ),
        lambda: LevelsInfo.create_level(
            [[EnemyShips.SMALL_SHIP for _ in range(6)],
             [EnemyShips.SMALL_SHIP for _ in range(2)]] * 7,
            50,
            "cosmoparty.mp3", 0.08,
            [2, 4]
        ),
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.IMPROVED_SHIP] + [EnemyShips.CIRCLE_SHIP for _ in
                                              range(2)],
                [EnemyShips.CIRCLE_SHIP for _ in range(3)]
            ] * 2 + [
                [EnemyShips.IMPROVED_SHIP] + [EnemyShips.CIRCLE_SHIP for _ in
                                              range(2)]],
            50,
            "myscene.mp3", 0.04,
            [],
            250
        ),
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.CIRCLE_SHIP for _ in range(5)],
                [EnemyShips.IMPROVED_SHIP for _ in range(2)] + [
                    EnemyShips.SMALL_SHIP for _ in range(3)]
            ] * 4,
            60,
            "skid.mp3", 0.1,
            [2]
        ),
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.IMPROVED_SHIP for _ in range(2)] + [
                    EnemyShips.SMALL_SHIP for _ in range(3)]
            ] * 8,
            50,
            "tense.mp3", 0.1,
            [1],
            120
        ),
        lambda: LevelsInfo.create_level(
            [
                [EnemyShips.MYSTERY_SHIP, EnemyShips.IMPROVED_SHIP, None,
                 EnemyShips.CIRCLE_SHIP, None,
                 EnemyShips.SMALL_SHIP],
                [EnemyShips.IMPROVED_SHIP for _ in range(4)] + [
                    EnemyShips.SMALL_SHIP for _ in range(2)],
            ] * 4 + [[EnemyShips.MYSTERY_SHIP, EnemyShips.IMPROVED_SHIP,
                      EnemyShips.CIRCLE_SHIP]],
            50,
            "final_battle.mp3", 0.15,
            [1]
        )
    ]

    @staticmethod
    def create_level(list_enemies, height_interval, music_file, volume,
                     bunker_positions, top_offset=100):
        bunkers = []
        if len(bunker_positions) != 0:
            bunker_step = Window.WIDTH // LevelsInfo._BUNKER_POSITIONS
            for bunker_position in bunker_positions:
                bunkers.append(Bunker(
                    (bunker_step * bunker_position, Window.HEIGHT - 100)))
        pygame.mixer.music.load("sounds/musics/" + music_file)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)
        width_position = width_interval = Window.WIDTH // (
                    len(list_enemies) + 1)
        enemies = []
        for column in list_enemies:
            height_position = top_offset
            for enemy_type in column:
                if enemy_type is None:
                    continue
                enemies.append(Enemy(enemy_type, (
                width_position - enemy_type.rect[2] // 2, height_position)))
                height_position += height_interval
            width_position += width_interval
        return Level(enemies, bunkers)


class Level:
    def __init__(self, enemies, bunkers):
        self.enemies = enemies
        self.bunkers = bunkers
