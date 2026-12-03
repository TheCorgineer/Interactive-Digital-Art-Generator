import pygame
import random
import math

Width = 1200

Height = 760

pygame.init()





class ArtGenerator:

    def __init__(self):
        self.screen = pygame.display.set_mode((Width,Height))

def main():
    app = ArtGenerator()
    app.run()

if __name__ == "__main__":
    main()