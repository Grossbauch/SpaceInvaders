from random import randint, choices
import pygame
from Window import Window
from enums.Attacks import TypeAttacks, Attack, Side
from enums.EnemyShips import EnemyShips


class Enemy:
    def __init__(self, enemy_ship, position):
        self.ship = enemy_ship
        self.health = self.ship.health_function()
        self.rect = self.ship.image.get_rect(
            topleft=(position[0], position[1]))
        self._timeout_function = lambda: randint(2000, 9000)
        self.current_timeout = self._timeout_function()
        self._previous_ticks = pygame.time.get_ticks()
        self.start_rect = self.rect.copy()
        self.trajectory_index = 0
        self.trajectory = None

    def take_shoot(self, ticks_on_pause):
        self._previous_ticks += ticks_on_pause
        current_ticks = pygame.time.get_ticks()
        if current_ticks - self._previous_ticks > self.current_timeout:
            self._previous_ticks = current_ticks
            self.current_timeout = self._timeout_function()
            return self.choice_attack()

    def choice_attack(self):
        type_attack = \
        choices(TypeAttacks.get_enemy_attacks(), self.ship.WEIGHTS_ATTACK)[0]
        if type_attack is TypeAttacks.BLAST:
            return [Attack(type_attack, type_attack.image.get_rect(topleft=(
                (2 * self.rect[0] + self.rect[2] - type_attack.rect[
                    2]) // 2 + 15 * i, self.rect[1] + 15 - 30 * abs(i))))
                    for i in range(-1, 2)]
        elif type_attack is TypeAttacks.PAWN_ATTACK:
            return [Attack(type_attack, type_attack.image.get_rect(
                topleft=(self.rect[0] - type_attack.rect[2],
                         self.rect[1] + self.rect[3])), Side.LEFT),
                    Attack(type_attack, type_attack.image.get_rect(
                        topleft=(self.rect[0] + self.rect[2],
                                 self.rect[1] + self.rect[3])), Side.RIGHT), ]
        else:
            return [Attack(type_attack, type_attack.image.get_rect(
                topleft=(
                (2 * self.rect[0] + self.rect[2] - type_attack.rect[2]) // 2,
                self.rect[1] + 10)))]

    def move(self):
        if self.rect == self.start_rect:
            self.generate_trajectory()
            self.trajectory_index = 0
        if 0 <= self.rect[0] + self.trajectory[self.trajectory_index][
            0] <= Window.WIDTH - self.rect[2]:
            self.rect[0] += self.trajectory[self.trajectory_index][0]
            self.rect[1] += self.trajectory[self.trajectory_index][1]
        else:
            self.trajectory_index = -self.trajectory_index - 1
        Window.draw_object(self.ship.image, (self.rect[0], self.rect[1]))
        self.trajectory_index += 1

    def generate_trajectory(self):
        multi_trajectory = []
        side = Side.LEFT if randint(0, 1) else Side.RIGHT
        lower_border = 5
        trajectory = [((lower_border - i + 2) * side, i) for i in
                      range(1, lower_border)]
        return_trajectory = [(offset[0] * -1, offset[1] * -1) for offset in
                             trajectory[::-1]]
        trajectory += [(0, 0)] * randint(2, 8)
        trajectory += return_trajectory
        repetitions = randint(4, 4)
        for move in trajectory:
            for i in range(repetitions):
                multi_trajectory.append(move)
        self.trajectory = multi_trajectory


class MysteryShip(Enemy):
    def __init__(self):
        self.side = Side.LEFT if randint(0, 1) else Side.RIGHT
        self.out_of_boundaries_count = 0
        self.start_ticks = pygame.time.get_ticks()
        self.ticks_delay = randint(15000, 30000)
        self.ready = False
        self._speed = 2
        self.sound_appears = pygame.mixer.Sound("sounds/mystery_appears.mp3")
        self.sound_appears.set_volume(0.08)
        start_position = (-EnemyShips.MYSTERY_SHIP.rect[
            2] if self.side is Side.RIGHT else Window.WIDTH, 60)
        super().__init__(EnemyShips.MYSTERY_SHIP, start_position)

    def move(self):
        if self.ready:
            if self.rect[0] < -self.rect[2] and self.side is Side.LEFT:
                self.out_of_boundaries_count += 1
                self.side = Side.RIGHT
            elif self.rect[0] > Window.WIDTH and self.side is Side.RIGHT:
                self.out_of_boundaries_count += 1
                self.side = Side.LEFT
            self.rect[0] += self.side * self._speed
            Window.draw_object(self.ship.image, (self.rect[0], self.rect[1]))
        else:
            if pygame.time.get_ticks() - self.start_ticks > self.ticks_delay:
                self.ready = True
                self.sound_appears.play(1)
            self._previous_ticks = pygame.time.get_ticks()

    def choice_attack(self):
        if self.ready:
            return Enemy.choice_attack(self)
