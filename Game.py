import os
from random import random
import pygame
import LevelsInfo
from Enemy import MysteryShip
from LevelsInfo import LevelsInfo
from Window import Window, RenderData
from enums.Attacks import TypeAttacks, Attack
from enums.Bonuses import Bonuses, Bonus


class Game:
    def __init__(self):
        bg = pygame.image.load("images/backgrounds/bg.png").convert_alpha()
        reversed_bg = pygame.image.load(
            "images/backgrounds/reversed_bg.png").convert_alpha()
        self.bg = pygame.transform.scale(bg, (
        Window.WIDTH, Window.HEIGHT)).convert_alpha()
        self.reversed_bg = pygame.transform.scale(reversed_bg, (
        Window.WIDTH, Window.HEIGHT))
        self.level_index = 0
        self.level_count = 0
        self.enemies = []
        self.bonuses = []
        self.bunkers = []
        self.enemy_bullets = []
        self.player_bullets = []
        self.score = 0
        self.ticks_on_pause = 0
        self.buttons_order = [
            (pygame.image.load("images/buttons/exit_in_the_main_menu.png"),
             lambda: ()),
            (pygame.image.load("images/buttons/continue.png"), lambda: ()),
        ]

    def run_game(self):
        player = Player()
        bg_y = 0
        running = True
        clock = pygame.time.Clock()
        while running:
            self.draw_background(bg_y)
            player.move()
            bullet = player.take_shot(self.ticks_on_pause)
            if bullet is not None:
                self.player_bullets.append(bullet)
            if not self.enemies and not self.enemy_bullets and not self.bonuses:
                level = LevelsInfo.levels[self.level_index]()
                self.enemies = level.enemies
                self.bunkers = level.bunkers
                mystery_ship = MysteryShip()
                self.enemies.append(mystery_ship)
                self.level_index = (self.level_index + 1) % len(
                    LevelsInfo.levels)
                self.level_count += 1
                player.rect = player.start_rect.copy()
                self.player_bullets.clear()
            self.processing_bonuses(player)
            running = self.processing_enemies(player, running)
            running = self.processing_enemy_attacks(player, running)
            self.processing_player(player)
            bg_y = bg_y + 2 if bg_y < Window.HEIGHT * 2 else 0
            Window.draw_header(GameInfo(player.health, player.lives,
                                        TypeAttacks.FIREBALL.damage,
                                        player.bullet_timeout,
                                        self.level_count, self.score))
            self.ticks_on_pause = 0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    Window.exit()
                elif event.type == pygame.VIDEORESIZE:
                    Window.size = event.size
                elif event.type == pygame.KEYUP and event.key == pygame.K_ESCAPE:
                    before_pause = pygame.time.get_ticks()
                    running = self.put_on_pause()
                    pygame.mixer.music.unpause()
                    pygame.mixer.unpause()
                    self.ticks_on_pause = pygame.time.get_ticks() - before_pause
            Window.update_screen()

            if not running:
                mystery_ship.sound_appears.set_volume(0)
                self.finish_game()
                TypeAttacks.FIREBALL.damage = 9
                Bonuses.set_bonus_indexes_to_zero()
            clock.tick(30)

    def processing_bonuses(self, player):
        for bonus in self.bonuses:
            bonus.rect[1] += 4
            if bonus.rect[1] > Window.HEIGHT:
                self.bonuses.remove(bonus)
            else:
                if bonus.rect.colliderect(player.rect):
                    match bonus.type_bonus:
                        case Bonuses.POWER:
                            TypeAttacks.FIREBALL.damage = bonus.type_bonus.get_increased_value()
                        case Bonuses.FIRE_RELOAD:
                            player.bullet_timeout = bonus.type_bonus.get_increased_value()
                        case Bonuses.EXTRA_LIFE:
                            player.lives += bonus.type_bonus.get_increased_value() if player.lives < 9 else 0
                        case Bonuses.REPAIR:
                            new_health = player.health + bonus.type_bonus.get_increased_value()
                            player.health = new_health if new_health <= 100 else 100
                    bonus.type_bonus.sound.play()
                    self.bonuses.remove(bonus)
                Window.draw_object(bonus.type_bonus.image,
                                   (bonus.rect[0], bonus.rect[1]))

    def processing_enemies(self, player, running):
        dead_enemy = None
        for enemy in self.enemies:
            if isinstance(enemy, MysteryShip):
                enemy.start_ticks += self.ticks_on_pause
            if isinstance(enemy,
                          MysteryShip) and enemy.out_of_boundaries_count > 1:
                self.enemies.remove(enemy)
            else:
                if enemy.rect.colliderect(player.rect):
                    running = self.loosing_life(player)
                    self.enemy_bullets.clear()
                    dead_enemy = enemy
                    self.score += enemy.ship.points
                    enemy.ship.sound.play()
                    if isinstance(enemy, MysteryShip):
                        enemy.sound_appears.set_volume(0)
                    player.sound.play()
                else:
                    enemy.move()
                    new_attacks = enemy.take_shoot(self.ticks_on_pause)
                    if new_attacks is not None:
                        for attack in new_attacks:
                            self.enemy_bullets.append(attack)
        if dead_enemy is not None:
            self.enemies.remove(dead_enemy)
        return running

    def processing_enemy_attacks(self, player, running):
        deleted_attacks = []
        for attack in self.enemy_bullets:
            hit_bunker = False
            for bunker in self.bunkers:
                if attack.rect.colliderect(bunker.rect):
                    deleted_attacks.append(attack)
                    bunker.health -= attack.type_attack.damage
                    if bunker.health < 0:
                        self.bunkers.remove(bunker)
                        bunker.sound.play()
                    hit_bunker = True
                    break
            if attack.rect[1] > Window.HEIGHT and not hit_bunker:
                deleted_attacks.append(attack)
            elif not hit_bunker:
                affected_area = player.rect.copy()
                affected_area[1] += affected_area[3] // 2
                affected_area[3] //= 2
                if attack.rect.colliderect(player.rect):
                    player.health -= attack.type_attack.damage
                    deleted_attacks.append(attack)
                    attack.type_attack.sound.play()
                    if player.health <= 0:
                        running = self.loosing_life(player)
                        self.enemy_bullets.clear()
                        deleted_attacks.clear()
                    break
                attack.rect[1] += 10
                if attack.type_attack is TypeAttacks.PAWN_ATTACK:
                    attack.rect[0] += attack.side * 2
                Window.draw_object(attack.type_attack.image,
                                   (attack.rect[0], attack.rect[1]))
        for attack in deleted_attacks:
            self.enemy_bullets.remove(attack)
        for bunker in self.bunkers:
            Window.draw_object(bunker.get_actual_status(),
                               (bunker.rect[0], bunker.rect[1]))
        return running

    def processing_player(self, player):
        for bullet in self.player_bullets:
            if bullet.rect[1] < Window.top_offset:
                self.player_bullets.remove(bullet)
            else:
                # there must be else because there was fun error when bullet hits enemy(Mystery ship)
                # and ceiling at the same time :)
                for enemy in self.enemies:
                    if bullet.rect.colliderect(enemy.rect):
                        enemy.health -= bullet.type_attack.damage
                        self.player_bullets.remove(bullet)
                        bullet.type_attack.sound.play()
                        if enemy.health <= 0:
                            for bonus in Bonuses.get_list_bonuses():
                                if random() < bonus.chance:
                                    self.bonuses.append(Bonus(bonus,
                                                              bonus.image.get_rect(
                                                                  topleft=(
                                                                      enemy.rect[
                                                                          0] + (
                                                                                  enemy.rect[
                                                                                      2] -
                                                                                  Bonuses.SIZE[
                                                                                      0]) // 2,
                                                                      enemy.rect[
                                                                          1] +
                                                                      enemy.rect[
                                                                          3]))))
                                    break
                            self.remove_enemy(enemy)
                        break  # the same bullet should not be counted twice
            Window.draw_object(bullet.type_attack.image,
                               (bullet.rect[0], bullet.rect[1]))
            bullet.rect[1] -= 10  # change y coordinate
        if player.lives > 0:
            Window.draw_object(player.image, (player.rect[0], player.rect[1]))

    def loosing_life(self, player):
        player.lives -= 1
        player.health = 100 if player.lives > 0 else 0
        player.bullet_timeout = Bonuses.FIRE_RELOAD.get_decreased_value()
        TypeAttacks.FIREBALL.damage = Bonuses.POWER.get_decreased_value()
        player.rect = player.start_rect.copy()
        player.sound.play()
        return player.lives > 0

    def finish_game(self):
        pygame.mixer.music.pause()
        if not os.path.exists("game_data/records.txt"):
            Game.create_records()
        with open("game_data/records.txt", "r") as file:
            file_data = [line.split(";") for line in file.read().split("\n") if
                         line.split(";") != ["", ""]]
            file_data = sorted([[info[0], int(info[1])] for info in file_data],
                               key=lambda info: info[1], reverse=True)
        place_index = self.define_index(file_data)
        if place_index < 10:
            name = self.read_player_name()
            file_data.insert(place_index, [name, self.score])
        file_data = file_data[:10]
        with open("game_data/records.txt", "w") as file:
            to_write = "\n".join(
                [info[0] + ";" + str(info[1]) for info in file_data])
            to_write += "\n;" * (10 - len(file_data))
            file.write(to_write)

    def put_on_pause(self):
        running = True
        pygame.mixer.pause()
        pygame.mixer.music.pause()
        Window.draw_rect((0, 0, 0), (0, 0, Window.WIDTH, Window.HEIGHT),
                         opacity=128)
        buttons = Window.draw_buttons(self.buttons_order, 0.4, 0.5)
        while running:
            for button in buttons:
                button.check_hover()
            if buttons[0].check_click():
                return False
            elif buttons[1].check_click():
                return True
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    Window.exit()
                elif event.type == pygame.VIDEORESIZE:
                    Window.size = event.size
                elif event.type == pygame.KEYUP and event.key == pygame.K_ESCAPE:
                    return True

            Window.update_screen()

    def read_player_name(self):
        running = True
        name = ""
        rect = (Window.WIDTH // 2, Window.HEIGHT // 2, Window.WIDTH // 2, 40)
        welcome_text = RenderData("INPUT YOUR NAME:",
                                  (rect[0] + 5, rect[1] + 10), font_size=20)
        while running:
            Window.draw_rect((0, 0, 0), rect)
            Window.draw_object(welcome_text.render, welcome_text.coordinates)
            for event in pygame.event.get():
                if event.type == pygame.KEYUP:
                    symbol = event.unicode
                    if symbol.isalpha() and symbol.isascii() and len(
                            symbol) == 1 and len(name) + 1 < 10:
                        name += symbol
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    elif event.key == pygame.K_RETURN and name != "":
                        return name
                elif event.type == pygame.QUIT:
                    Window.exit()
                elif event.type == pygame.VIDEORESIZE:
                    Window.size = event.size
                text_name = RenderData(name, (rect[0] + 200, rect[1] + 10),
                                       font_size=20)
                Window.draw_object(text_name.render, text_name.coordinates)
                Window.update_screen()

    def define_index(self, file_data):
        for i in range(len(file_data)):
            if self.score > file_data[i][1]:
                return i
        return len(file_data)

    def remove_enemy(self, enemy):
        self.score += enemy.ship.points
        self.enemies.remove(enemy)
        enemy.ship.sound.play()
        if isinstance(enemy, MysteryShip):
            enemy.sound_appears.set_volume(0)

    def draw_background(self, bg_y):
        Window.draw_object(self.bg, (0, bg_y))
        Window.draw_object(self.reversed_bg, (0, bg_y - Window.HEIGHT))
        Window.draw_object(self.bg, (0, bg_y - Window.HEIGHT * 2))

    @staticmethod
    def create_records():
        with open("game_data/records.txt", "w") as file:
            file.write("\n".join([";" for _ in range(10)]))
            return [["", ""] for _ in range(10)]


class Player:
    def __init__(self):
        self.image = pygame.image.load("images/ships/ship.png").convert_alpha()
        self.rect = self.image.get_rect(
            topleft=(200, Window.HEIGHT - self.image.get_rect()[3]))
        self.start_rect = self.rect.copy()
        self._player_speed = 8
        self._previous_ticks = 0
        self.bullet_timeout = 1000
        self.lives = 2
        self.health = 100
        self.sound = pygame.mixer.Sound("sounds/deaths/player.mp3")
        self.sound.set_volume(0.1)

    def take_shot(self, ticks_on_pause):
        current_ticks = pygame.time.get_ticks()
        self._previous_ticks += ticks_on_pause
        if current_ticks - self._previous_ticks > self.bullet_timeout:
            self._previous_ticks = current_ticks
            return Attack(TypeAttacks.FIREBALL,
                          TypeAttacks.FIREBALL.image.get_rect(
                              topleft=((2 * self.rect[0] + self.rect[2] -
                                        TypeAttacks.FIREBALL.rect[2]) // 2,
                                       self.rect[1] - 10)))

    def move(self):
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect[
            0] - self._player_speed > 0:
            self.rect[0] -= self._player_speed
        elif (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.rect[
            0] + self._player_speed + self.rect[
            2] < Window.WIDTH:
            self.rect[0] += self._player_speed
        elif (keys[pygame.K_UP] or keys[pygame.K_w]) and self.rect[
            1] - self._player_speed > Window.top_offset:
            self.rect[1] -= self._player_speed
        elif ((keys[pygame.K_DOWN] or keys[pygame.K_s])
              and self.rect[1] + self._player_speed + self.rect[
                  3] < Window.HEIGHT):
            self.rect[1] += self._player_speed


class GameInfo:
    def __init__(self, hp, lives, power, fire_reload, level_index, score):
        self.hp = hp
        self.lives = lives
        self.power = power
        self.fire_reload = fire_reload
        self.level_index = level_index
        self.score = score
