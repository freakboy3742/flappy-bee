"""
Flappy Bird, but with bees.
"""

import math
import sys
from collections import deque
from pathlib import Path
from random import randint

import pygame
from pygame.locals import *

FPS = 48
ANIMATION_SPEED = 0.18  # pixels per millisecond

# Default window size is only used on desktop platforms.
# On mobile, the device size is used.
# WIN_WIDTH = 640
WIN_WIDTH = 960
WIN_HEIGHT = 480


class Bird(pygame.sprite.Sprite):
    """Represents the bird controlled by the player.

    The bird is the 'hero' of this game. The player can make it climb
    (ascend quickly), otherwise it sinks (descends more slowly). It must
    pass through the space in between pipes (for every pipe passed, one
    point is scored); if it crashes into a pipe, the game ends.

    Attributes:
    x: The bird's X coordinate.
    y: The bird's Y coordinate.
    msec_to_climb: The number of milliseconds left to climb, where a
        complete climb lasts Bird.CLIMB_DURATION milliseconds.

    Constants:
    WIDTH: The width, in pixels, of the bird's image.
    HEIGHT: The height, in pixels, of the bird's image.
    SINK_SPEED: With which speed, in pixels per millisecond, the bird
        descends in one second while not climbing.
    CLIMB_SPEED: With which speed, in pixels per millisecond, the bird
        ascends in one second while climbing, on average. See also the
        Bird.update docstring.
    CLIMB_DURATION: The number of milliseconds it takes the bird to
        execute a complete climb.
    """

    WIDTH = HEIGHT = 32
    SINK_SPEED = 0.18
    CLIMB_SPEED = 0.2
    CLIMB_DURATION = 33.3

    def __init__(self, x, y, msec_to_climb, images):
        """Initialise a new Bird instance.

        :param x: The bird's initial X coordinate.
        :param y: The bird's initial Y coordinate.
        :param msec_to_climb: The number of milliseconds left to climb, where a
            complete climb lasts Bird.CLIMB_DURATION milliseconds. Use this if
            you want the bird to make a (small?) climb at the very beginning of
            the game.
        :param images: A tuple containing the (wing up, wing down) images used
            by this bird.
        """
        super().__init__()
        self.x, self.y = x, y
        self.flapping = False
        self.msec_to_climb = msec_to_climb
        self._img_wingup, self._img_wingdown = images
        self._mask_wingup = pygame.mask.from_surface(self._img_wingup)
        self._mask_wingdown = pygame.mask.from_surface(self._img_wingdown)

    def update(self, delta_frames=1):
        """Update the bird's position.

        This function uses the cosine function to achieve a smooth climb: In the
        first and last few frames, the bird climbs very little, in the middle of
        the climb, it climbs a lot. One complete climb lasts CLIMB_DURATION
        milliseconds, during which the bird ascends with an average speed of
        CLIMB_SPEED px/ms. This Bird's msec_to_climb attribute will
        automatically be decreased accordingly if it was > 0 when this method
        was called.

        :param delta_frames: The number of frames elapsed since this method was
            last called.
        """
        if self.flapping > 0:
            frac_climb_done = 1 - 1 / Bird.CLIMB_DURATION
            self.y -= (
                Bird.CLIMB_SPEED
                * frames_to_msec(delta_frames)
                * (1 - math.cos(frac_climb_done * math.pi))
            )
            self.msec_to_climb -= frames_to_msec(delta_frames)
        else:
            self.y += Bird.SINK_SPEED * frames_to_msec(delta_frames)

    @property
    def image(self):
        """Get a Surface containing this bird's image.

        This will decide whether to return an image where the bird's
        visible wing is pointing upward or where it is pointing downward
        based on pygame.time.get_ticks(). This will animate the flapping
        bird, even though pygame doesn't support animated GIFs.
        """
        if pygame.time.get_ticks() % 100 >= 50:
            return self._img_wingup
        else:
            return self._img_wingdown

    @property
    def mask(self):
        """Get a bitmask for use in collision detection.

        The bitmask excludes all pixels in self.image with a
        transparency greater than 127."""
        if pygame.time.get_ticks() % 500 >= 250:
            return self._mask_wingup
        else:
            return self._mask_wingdown

    @property
    def rect(self):
        """Get the bird's position, width, and height, as a pygame.Rect."""
        return Rect(self.x, self.y, Bird.WIDTH, Bird.HEIGHT)


class PipePair(pygame.sprite.Sprite):
    """Represents an obstacle.

    A PipePair has a top and a bottom pipe, and only between them can
    the bird pass -- if it collides with either part, the game is over.

    Attributes:
    x: The PipePair's X position. This is a float, to make movement
        smoother. Note that there is no y attribute, as it will only
        ever be 0.
    image: A pygame.Surface which can be blitted to the display surface
        to display the PipePair.
    mask: A bitmask which excludes all pixels in self.image with a
        transparency greater than 127. This can be used for collision
        detection.
    top_pieces: The number of pieces, including the end piece, in the
        top pipe.
    bottom_pieces: The number of pieces, including the end piece, in
        the bottom pipe.

    Constants:
    WIDTH: The width, in pixels, of a pipe piece. Because a pipe is
        only one piece wide, this is also the width of a PipePair's
        image.
    PIECE_HEIGHT: The height, in pixels, of a pipe piece.
    ADD_INTERVAL: The interval, in milliseconds, in between adding new
        pipes.
    """

    WIDTH = 80
    PIECE_HEIGHT = 32
    ADD_INTERVAL = 3000

    def __init__(self, pipe_end_img, pipe_body_img):
        """Initialises a new random PipePair.

        The new PipePair will automatically be assigned an x attribute of
        float(WIN_WIDTH - 1).

        :param pipe_end_img: The image to use to represent a pipe's end piece.
        :para, pipe_body_img: The image to use to represent one horizontal slice
            of a pipe's body.
        """
        self.x = float(WIN_WIDTH - 1)
        self.score_counted = False

        self.image = pygame.Surface((PipePair.WIDTH, WIN_HEIGHT), SRCALPHA)
        self.image.convert()  # speeds up blitting
        self.image.fill((0, 0, 0, 0))
        total_pipe_body_pieces = int(
            (
                WIN_HEIGHT  # fill window from top to bottom
                - 3 * Bird.HEIGHT  # make room for bird to fit through
                - 3 * PipePair.PIECE_HEIGHT
            )  # 2 end pieces + 1 body piece
            / PipePair.PIECE_HEIGHT  # to get number of pipe pieces
        )
        self.bottom_pieces = randint(1, total_pipe_body_pieces)
        self.top_pieces = total_pipe_body_pieces - self.bottom_pieces

        # bottom pipe
        for i in range(1, self.bottom_pieces + 1):
            piece_pos = (0, WIN_HEIGHT - i * PipePair.PIECE_HEIGHT)
            self.image.blit(pipe_body_img, piece_pos)
        bottom_pipe_end_y = WIN_HEIGHT - self.bottom_height_px
        bottom_end_piece_pos = (0, bottom_pipe_end_y - PipePair.PIECE_HEIGHT)
        self.image.blit(pipe_end_img, bottom_end_piece_pos)

        # top pipe
        for i in range(self.top_pieces):
            self.image.blit(pipe_body_img, (0, i * PipePair.PIECE_HEIGHT))
        top_pipe_end_y = self.top_height_px
        self.image.blit(pipe_end_img, (0, top_pipe_end_y))

        # compensate for added end pieces
        self.top_pieces += 1
        self.bottom_pieces += 1

        # for collision detection
        self.mask = pygame.mask.from_surface(self.image)

    @property
    def top_height_px(self):
        """Get the top pipe's height, in pixels."""
        return self.top_pieces * PipePair.PIECE_HEIGHT

    @property
    def bottom_height_px(self):
        """Get the bottom pipe's height, in pixels."""
        return self.bottom_pieces * PipePair.PIECE_HEIGHT

    @property
    def visible(self):
        """Get whether this PipePair on screen, visible to the player."""
        return -PipePair.WIDTH < self.x < WIN_WIDTH

    @property
    def rect(self):
        """Get the Rect which contains this PipePair."""
        return Rect(self.x, 0, PipePair.WIDTH, PipePair.PIECE_HEIGHT)

    def update(self, delta_frames=1):
        """Update the PipePair's position.

        :param delta_frames: The number of frames elapsed since this method was
            last called.
        """
        self.x -= ANIMATION_SPEED * frames_to_msec(delta_frames)

    def collides_with(self, bird):
        """Get whether the bird collides with a pipe in this PipePair.

        Arguments:
        bird: The Bird which should be tested for collision with this
            PipePair.
        """
        return pygame.sprite.collide_mask(self, bird)


def load_image(img_file_name):
    """Return the loaded pygame image with the specified file name.

    This function looks for images in the game's images folder
    (dirname(__file__)/images/). All images are converted before being returned
    to speed up blitting.

    :param img_file_name: The file name (including its extension, e.g. '.png')
        of the required image, without a file path.
    """
    file_name = Path(__file__).parent / "images" / img_file_name
    img = pygame.image.load(file_name)
    img.convert()
    return img


def load_images():
    """Load all images required by the game and return a dict of them.

    The returned dict has the following keys:
    - `background`: The game's background image.
    - `brutus-wingup`: An image of the bird with its wing pointing upward.
        Use this and brutus-wingdown to create a flapping bird.
    - `brutus-wingdown`: An image of the bird with its wing pointing downward.
        Use this and brutus-wingup to create a flapping bird.
    - `pipe-end`: An image of a pipe's end piece (the slightly wider bit).
        Use this and pipe-body to make pipes.
    - `pipe-body`: An image of a slice of a pipe's body. Use this and
        pipe-body to make pipes.
    """
    images = {
        "pipe-end": load_image("pipe-end.png"),
        "pipe-body": load_image("pipe-body.png"),
        "brutus-wingup": load_image("brutus-wingup.png"),
        "brutus-wingdown": load_image("brutus-wingdown.png"),
    }

    orig = load_image("background.png")
    images["background"] = pygame.transform.smoothscale(
        orig,
        # (round(orig.size[0] / orig.size[1] * WIN_WIDTH), WIN_HEIGHT),
        (round(orig.size[0] * WIN_HEIGHT / orig.size[1]), WIN_HEIGHT),
    )

    return images


def frames_to_msec(frames, fps=FPS):
    """Convert frames to milliseconds at the specified framerate.

    :param frames: How many frames to convert to milliseconds.
    :param fps: The framerate to use for conversion.
    """
    return 1000.0 * frames / fps


def msec_to_frames(milliseconds, fps=FPS):
    """Convert milliseconds to frames at the specified framerate.

    :param milliseconds: How many milliseconds to convert to frames.
    :param fps: The framerate to use for conversion. Default: FPS.
    """
    return fps * milliseconds / 1000.0


def main():
    global WIN_WIDTH, WIN_HEIGHT
    pygame.init()

    if sys.platform in {"android", "ios"}:
        display_surface = pygame.display.set_mode((0, 0))
        WIN_WIDTH, WIN_HEIGHT = display_surface.get_size()
    else:
        display_surface = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
    pygame.display.set_caption("Flappy Bee")

    images = load_images()

    pygame.mixer.music.load(Path(__file__).parent / "music/bumblebee.mp3")
    pygame.mixer.music.play(loops=-1)

    try:
        done = False
        high_score = -1
        while not done:
            done = menu(display_surface, images, high_score)
            if not done:
                score = game(display_surface, images)
                high_score = max(high_score, score)
    except KeyboardInterrupt:
        pass
    finally:
        pygame.quit()


def menu(display_surface, images, high_score):
    title_font = pygame.font.SysFont(None, 72, bold=True)  # default font
    score_font = pygame.font.SysFont(None, 32, bold=True)  # default font

    while True:
        for e in pygame.event.get():
            if e.type == QUIT or (e.type == KEYUP and e.key == K_ESCAPE):
                return True
            elif e.type == KEYUP or e.type == MOUSEBUTTONUP:
                return False

        x = 0
        while x < WIN_WIDTH:
            display_surface.blit(images["background"], (x, 0))
            x += images["background"].width

        # Print the game title
        title_surface = title_font.render("Flappy Bee!", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 4))
        display_surface.blit(title_surface, title_rect)

        # Show the high score
        high = None if high_score < 0 else high_score
        score_surface = score_font.render(f"High score: {high}", True, (255, 255, 255))
        title_rect = score_surface.get_rect(center=(WIN_WIDTH / 2, WIN_HEIGHT / 2))
        display_surface.blit(score_surface, title_rect)

        pygame.display.flip()


def game(display_surface, images):
    clock = pygame.time.Clock()
    score_font = pygame.font.SysFont(None, 32, bold=True)  # default font

    # the bird stays in the same x position, so bird.x is a constant
    # center bird on screen
    bird = Bird(
        50,
        int(WIN_HEIGHT / 2 - Bird.HEIGHT / 2),
        2,
        (images["brutus-wingup"], images["brutus-wingdown"]),
    )

    pipes = deque()

    frame_clock = 0  # this counter is only incremented if the game isn't paused
    score = 0
    done = paused = False
    while not done:
        clock.tick(FPS)

        # Handle this 'manually'. If we used pygame.time.set_timer(),
        # pipe addition would be messed up when paused.
        if not (paused or frame_clock % msec_to_frames(PipePair.ADD_INTERVAL)):
            pp = PipePair(images["pipe-end"], images["pipe-body"])
            pipes.append(pp)

        for e in pygame.event.get():
            if e.type == QUIT or (e.type == KEYUP and e.key == K_ESCAPE):
                return score
            elif e.type == KEYUP and e.key in (K_PAUSE, K_p):
                paused = not paused
            elif e.type == MOUSEBUTTONDOWN or (
                e.type == KEYDOWN and e.key in (K_UP, K_RETURN, K_SPACE)
            ):
                bird.flapping = True
            elif e.type == MOUSEBUTTONUP or (
                e.type == KEYUP and e.key in (K_UP, K_RETURN, K_SPACE)
            ):
                bird.flapping = False

        if paused:
            continue  # don't draw anything

        if bird.flapping:
            bird.msec_to_climb += frames_to_msec(1)

        # check for collisions
        pipe_collision = any(p.collides_with(bird) for p in pipes)
        if pipe_collision or 0 >= bird.y or bird.y >= WIN_HEIGHT - Bird.HEIGHT:
            done = True

        x = 0
        while x < WIN_WIDTH:
            display_surface.blit(images["background"], (x, 0))
            x += images["background"].width

        while pipes and not pipes[0].visible:
            pipes.popleft()

        for p in pipes:
            p.update()
            display_surface.blit(p.image, p.rect)

        bird.update()
        display_surface.blit(bird.image, bird.rect)

        # update and display score
        for p in pipes:
            if p.x + PipePair.WIDTH < bird.x and not p.score_counted:
                score += 1
                p.score_counted = True

        score_surface = score_font.render(str(score), True, (255, 255, 255))
        score_x = WIN_WIDTH / 2 - score_surface.get_width() / 2
        display_surface.blit(score_surface, (score_x, PipePair.PIECE_HEIGHT))

        pygame.display.flip()
        frame_clock += 1

    return score
