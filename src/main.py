import pygame
from pygame.locals import *

pygame.init()

pygame.mixer.init()

pygame.mixer.music.load("../assets/Music/game music.mp3")
pygame.mixer.music.set_volume(0.6)
pygame.mixer.music.play(-1)

screen_width = 1000
screen_height = 1000

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('NightCrawler')
win_font = pygame.font.Font(None, 100)


class Player():
    def __init__(self, x, y):
        player = pygame.image.load("../assets/sprites/player.png").convert_alpha()
        

        self.Rframes = []
        self.Lframes = []

        frame_width = player.get_width() // 4
        frame_height = player.get_height()

        for i in range(4):
            frame =  player.subsurface(i * frame_width, 0, frame_width, frame_height)
            rframe = pygame.transform.scale(frame, (100,100))
            self.Rframes.append(rframe)
            lframe = pygame.transform.flip(rframe, True, False)
            self.Lframes.append(lframe)

        self.index = 0
        self.image = self.Rframes[self.index]

        self.rect =  self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.vel_y = 0
        self.jumped = False
        self.grounded = False
        self.direction = 1
        self.hitbox = pygame.Rect(x + 15, y + 15, 25, 75)
        self.last_update = pygame.time.get_ticks()
        self.animation_speed = 100
        self.carrying_torch = False

    def update(self, world):
        dx = 0
        dy = 0

        key = pygame.key.get_pressed()
        if key[pygame.K_LEFT] or key[pygame.K_a]:
            dx -= 5
            self.direction = -1
        if key[pygame.K_RIGHT] or key[pygame.K_d]:
            dx += 5
            self.direction = 1
        if (key[pygame.K_UP] or key[pygame.K_w]) and self.jumped == False and self.grounded == True:
            self.vel_y = -20
            self.jumped = True
            self.grounded = False
        if (key[pygame.K_UP] or key[pygame.K_w]) == False:
            self.jumped = False

        self.vel_y += 1
        if self.vel_y > 10:
            self.vel_y = 10
        dy += self.vel_y

        current_time = pygame.time.get_ticks()

        if  current_time - self.last_update >= self.animation_speed:
            self.index += 1

            if  self.index >= len(self.Rframes):
                self.index = 0

            self.last_update = current_time

        if self.direction == 1:
            self.image = self.Rframes[self.index]
        elif self.direction == -1:
            self.image = self.Lframes[self.index]    

        self.hitbox.x += dx

        for tile in world.tile_list:
            if self.hitbox.colliderect(tile):

                if dx > 0:
                    self.hitbox.right = tile.left
                if dx < 0:
                    self.hitbox.left = tile.right 

        self.hitbox.y += dy
        self.grounded = False

        for tile in world.tile_list:
            if self.hitbox.colliderect(tile):

                if dy > 0:
                    self.hitbox.bottom = tile.top
                    self.vel_y = 0
                    self.grounded = True

                elif dy < 0:
                    self.hitbox.top = tile.bottom
                    self.vel_y  = 0

        if self.hitbox.left  < 0:
            self.hitbox.left = 0

        if self.hitbox.right > screen_width:
            self.hitbox.right = screen_width

        if self.hitbox.top < 0:
            self.hitbox.top = 0
            self.vel_y = 0

        if self.direction == 1:
            self.rect.x = self.hitbox.x - 15
        else:
            self.rect.x = self.hitbox.x - 60

        self.rect.y = self.hitbox.y - 15

        for torch in world.torches:
            if self.hitbox.colliderect(torch.rect):
                if torch.collected == False and self.carrying_torch == False:
                    torch.collected = True
                    self.carrying_torch = True

        if self.hitbox.colliderect(world.campfire.rect):
            if self.carrying_torch == True:
                world.torches_deposited += 1
                self.carrying_torch = False

                if world.torches_deposited == len(world.torches):
                    world.end_reveal = True
                    pygame.mixer.music.fadeout(2500)


        screen.blit(self.image, self.rect)

class Campfire():
    def __init__(self,x,y):
        campfire = pygame.image.load("../assets/sprites/campfire.png").convert_alpha()

        self.frames = []

        frame_width = campfire.get_width()//4
        frame_height = campfire.get_height()

        for i in range(4):
            frame = campfire.subsurface(i * frame_width, 0, frame_width, frame_height)
            frame = pygame.transform.scale(frame, (150, 150))
            self.frames.append(frame)

        self.index = 0
        self.image = self.frames[self.index]

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.last_update = pygame.time.get_ticks()
        self.animation_speed = 100

    def update(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_update >= self.animation_speed:
            self.index += 1

            if self.index >= len(self.frames):
                self.index = 0

            self.last_update = current_time

        self.image = self.frames[self.index]

        screen.blit(self.image,self.rect)

class Torch():
    def __init__(self,x,y):
        torch = pygame.image.load("../assets/sprites/Torch.png")

        self.frames = []

        frame_width = torch.get_width() // 2
        frame_height = torch.get_height()

        for i in range(2):
            frame = torch.subsurface(i * frame_width, 0, frame_width, frame_height)
            frame = pygame.transform.scale(frame, (50, 50))
            self.frames.append(frame)

        self.index = 0
        self.image = self.frames[self.index]
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        self.collected = False
        self.last_update = pygame.time.get_ticks()
        self.animation_speed = 150

    def update(self):
        current_time = pygame.time.get_ticks()

        if current_time - self.last_update >= self.animation_speed:
            self.index += 1

            if self.index >= len(self.frames):
                self.index =  0

            self.last_update = current_time

        self.image=  self.frames[self.index]

        if self.collected == False:
            screen.blit(self.image, self.rect)

class World():
    def __init__(self):
        self.tile_list =  [
            pygame.Rect(0, 950, 1000, 50),
            pygame.Rect(300, 875, 200, 25),
            pygame.Rect(650, 725, 200, 25),
            pygame.Rect(0, 575, 200, 25),
            pygame.Rect(175, 475, 25,100),
            pygame.Rect(400, 575, 200, 25),
            pygame.Rect(400, 425, 200, 25),
            pygame.Rect(600, 275, 200, 25),
            pygame.Rect(150, 200, 200, 25),
            pygame.Rect(450, 125, 200, 25)
        ]

        self.campfire  = Campfire(850, 850)

        self.torches = [
            Torch(375, 825),
            Torch(725, 225),
            Torch(100, 525),
            Torch(525, 75)
        ]

        self.torches_deposited = 0
        self.previous_deposited = 0
        self.end_reveal  = False
        self.darkness = pygame.Surface(
            (screen_width, screen_height), pygame.SRCALPHA
        )
        self.player_light = self.gradiant_light(80)
        self.campfire_light = self.gradiant_light(100)

        self.background = pygame.image.load("../assets/sprites/Background.png").convert()
        self.background = pygame.transform.scale(self.background, (100,100))

    def draw(self):
        for y in range(0, screen_height, 100):
            for x in range(0, screen_width, 100):
                screen.blit(self.background, (x,y))

        for tile in self.tile_list:
            pygame.draw.rect(screen, (150,150,150), tile)

        self.campfire.update()

    def gradiant_light(self, radius):
        light = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)

        for r in range(radius, 0, -1):
            brightness = int(255 * (1-r/radius))

            pygame.draw.circle(
                light, (0,0,0, brightness), (radius, radius), r)

        return light

    def lighting(self, player):

        self.darkness.fill((0,0,0,255))

        if self.previous_deposited != self.torches_deposited:

            radius = 100 + self.torches_deposited * 200
            self.campfire_light= self.gradiant_light(radius)

            self.previous_deposited = self.torches_deposited

        player_rect =  self.player_light.get_rect(
            center= player.hitbox.center
        )

        self.darkness.blit(
            self.player_light, player_rect, special_flags=pygame.BLEND_RGBA_SUB
        )

        campfire_rect  = self.campfire_light.get_rect(
            center= self.campfire.rect.center
        )

        self.darkness.blit(
            self.campfire_light, campfire_rect, special_flags=pygame.BLEND_RGBA_SUB
        )

        screen.blit(self.darkness, (0,0))

        for torch in self.torches:
            torch.update()



def main():
    world  = World()
    player = Player(500,screen_height - 140 )

    clock = pygame.time.Clock()

    run = True
    while run == True:

        clock.tick(60)

        if world.end_reveal == False:
            world.draw()
            player.update(world)
            world.lighting(player)

        else:
            world.draw()
            player.update(world)
            text = win_font.render("YOU WIN!", True, (255,255,255))
            text_rect = text.get_rect(center=(500,500))
            screen.blit(text, text_rect)

        for event in  pygame.event.get():
            if event.type  == pygame.QUIT:
                run = False

        pygame.display.update()

    pygame.quit()

if __name__ == "__main__":
    main()