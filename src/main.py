import pygame
from pygame.locals import *

pygame.init()

screen_width = 1000
screen_height = 1000

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Platformer')


class Player():
    def __init__(self, x, y)
        player = pygame.image.load("../assets/sprites/player.png")
        self.image = pygame.transform.scale(img, (40,80))

run = True
while run == True:
    for event in  pygame.event.get():
        if event.type  == pygame.QUIT:
            run = False

pygame.quit()