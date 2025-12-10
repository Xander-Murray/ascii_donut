import os
from math import cos, sin
import pygame
import colorsys

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
hue = 0

os.environ["SDL_VIDEO_CENTERED"] = "1"
RES = WIDTH, HEIGHT = 750, 750
FPS = 60

pixel_width = 15
pixel_height = 15

x_pixel = 0
y_pixel = 0

screen_width = WIDTH // pixel_width
screen_height = HEIGHT // pixel_height
screen_size = screen_height * screen_width

A, B = 0, 0

theta_spacing = 10
phi_spacing = 3

chars = ".,-~:;=!*#$@"

R1 = 10
R2 = 20
K2 = 200
K1 = screen_height * K2 * 3 / (8 * (R1 + R2))

pygame.init()

screen = pygame.display.set_mode(RES)
clock = pygame.time.Clock()
pygame.display.set_caption("Donut")
font = pygame.font.SysFont("Arial", 20, bold=True)


def hsv2rgb(h, s, v):
    return tuple(round(i * 255) for i in colorsys.hsv_to_rgb(h, s, v))


def text_display(char, x, y):
    text = font.render(str(char), True, hsv2rgb(hue, 1, 1))
    text_rect = text.get_rect(center=(x, y))
    screen.blit(text, text_rect)


k = 0
pause = False
running = True
while running:
    clock.tick(FPS)

    screen.fill(WHITE)

    output = [" "] * screen_size
    zbuffer = [0.0] * screen_size

    for theta in range(
        0, 628, theta_spacing
    ):  # theta goes aroudn the cross sectional circle of a torus, from 0 to 2pi
        for phi in range(
            0, 628, phi_spacing
        ):  # phi goes around the center of revolution of a torus from 0 to 2pi
            cosA = cos(A)
            sinA = sin(A)
            cosB = cos(B)
            sinB = sin(B)

            ctheta = cos(theta)
            stheta = sin(theta)
            cphi = cos(phi)
            sphi = sin(phi)

            # x, y coordinates before revolving
            circlex = R2 + R1 * ctheta
            circley = R1 * stheta

            # 3D (x, y, z) coordinates after rotation
            x = circlex * (cosB * cphi + sinA * sinB * sphi) - circley * cosA * sinB
            y = circlex * (sinB * cphi - sinA * cosB * sphi) + circley * cosA * cosB
            z = K2 + cosA * circlex * sphi + circley * sinA
            ooz = 1 / z  # on over z

            # x, y, z projection
            xp = int(screen_width / 2 + K1 * ooz * x)
            yp = int(screen_height / 2 - K1 * ooz * y)

            position = xp + screen_width * yp

            # luminance (L ranges from -sqrt(2) to sqrt(2))
            L = (
                cphi * ctheta * sinB
                - cosA * ctheta * sphi
                - sinA * stheta
                + cosB * (cosA * stheta - ctheta * sinA * sphi)
            )
            if ooz > zbuffer[position]:
                zbuffer[position] = (
                    ooz  # larger ooz means the pixel is closer to the viewer than whats already there
                )
                luminance_index = int(
                    L * 8
                )  # multiply by 8 to get luminance_index range 0.. 11(8 * sqrt(2) = 11)
                output[position] = chars[luminance_index if luminance_index > 0 else 0]

    for _ in range(screen_height):
        y_pixel += pixel_height
        for _ in range(screen_width):
            x_pixel += pixel_width
            text_display(output[k], x_pixel, y_pixel)
            k += 1
        x_pixel = 0
    y_pixel = 0
    k = 0
    A += 0.13
    B += 0.03

    hue += 0.005
    if not pause:
        pygame.display.update()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key == pygame.K_SPACE:
                pause = not pause
