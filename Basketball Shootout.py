import pygame
import math

pygame.init()


#window setup

WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2 Player Basketball Challenge")

clock = pygame.time.Clock()

#colors

WHITE = (255, 255, 255)
BLACK = (25, 25, 25)
GREEN = (55, 150, 85)
ORANGE = (235, 125, 35)
RED = (190, 55, 55)
GRAY = (100, 100, 100)
YELLOW = (255, 255, 50)

#game settings

SHOTS_PER_PLAYER = 5

scores = [0, 0]
shots_taken = [0, 0]

current_player = 0

game_over = False
winner_text = ""

#level 2
level = 1
level_transition = False
hoop_x = 500.0
hoop_direction = 1
hoop_speed = 100
hoop_min = 445
hoop_max = 555


#basketball variables

ball_x = 500.0
ball_y = 620.0
ball_radius = 65

shot_power = 0
max_power = 100
shot_strength = 0
shot_progress = 0
shot_aim_x = 500

charging = False
shooting = False

#aiming variables

aim_x = 430.0
aim_direction = 1

aim_speed = 180
aim_min = 430
aim_max = 570

aim_locked = False

#results v

shot_result = ""
result_timer = 0
pending_turn_challenge = False

#background

def draw_background():
    screen.fill((135, 190, 225))

    #buildings
    pygame.draw.rect(screen, GRAY, (50, 260, 110, 150))
    pygame.draw.rect(screen, GRAY, (180, 220, 100, 190))
    pygame.draw.rect(screen, GRAY, (760, 240, 100, 170))
    pygame.draw.rect(screen, GRAY, (870, 270, 90, 140))

    # court
    pygame.draw.polygon(screen, GREEN, [
        (0, 700),
        (1000, 700),
        (780, 470),
        (220, 470)
    ])

    #court lines
    pygame.draw.line(screen, WHITE, (220, 470), (0, 700), 5)
    pygame.draw.line(screen, WHITE, (780, 470), (1000, 700), 5)

    #key
    pygame.draw.polygon(screen, RED, [
        (390, 470),
        (610, 470),
        (690, 700),
        (310, 700)
    ])

    pygame.draw.line(screen, WHITE, (390, 470), (310, 700), 5)
    pygame.draw.line(screen, WHITE, (610, 470), (690, 700), 5)

#hoop

def draw_hoop():
    #moving hoop
    # Backboard
    pygame.draw.rect(screen, BLACK, (int(hoop_x - 100), 205, 200, 125), 7)
    pygame.draw.rect(screen, WHITE, (int(hoop_x - 93), 212, 186, 111))

    # Target square
    pygame.draw.rect(screen, RED, (int(hoop_x - 35), 250, 70, 45), 4)

    # Rim
    pygame.draw.ellipse(screen, ORANGE, (int(hoop_x - 40), 285, 80, 22), 5)

    # Net
    for x in range(int(hoop_x - 30), int(hoop_x + 35), 12):
        pygame.draw.line(screen, WHITE, (x, 300), (int(hoop_x), 350), 2)

# aiming dots


def draw_aim_marker():
    # dotted aiming path

    # show the path before shooting
    if charging:
        preview_strength = shot_power
    else:
        preview_strength = 60

    target_y = 296 + (60 - preview_strength) * 2.5
    arc_height = 230 + preview_strength * 0.45

    # aim position
    dot_color = YELLOW if aim_locked else WHITE

    if not shooting:
        for step in range(3, 40, 2):
            t = step / 40

            dot_x = 500 + (aim_x - 500) * t
            dot_y = (
                620
                + (target_y - 620) * t
                - arc_height * 4 * t * (1 - t)
            )

            # draw the dots
            pygame.draw.circle(
                screen,
                dot_color,
                (int(dot_x), int(dot_y)),
                3
            )

        # target point
        pygame.draw.circle(
            screen,
            GREEN if abs(aim_x - hoop_x) <= 14 else dot_color,
            (int(aim_x), int(target_y)),
            4
        )


#basketball

def draw_ball():

    pygame.draw.circle(
        screen,
        ORANGE,
        (int(ball_x), int(ball_y)),
        ball_radius
    )

    # Basketball seams
    pygame.draw.arc(
        screen,
        BLACK,
        (
            int(ball_x - ball_radius),
            int(ball_y - ball_radius),
            ball_radius * 2,
            ball_radius * 2
        ),
        0, math.pi, 3
    )

    pygame.draw.arc(
        screen,
        BLACK,
        (
            int(ball_x - ball_radius),
            int(ball_y - ball_radius),
            ball_radius * 2,
            ball_radius * 2
        ),
        math.pi, 2 * math.pi, 3
    )

    pygame.draw.line(
        screen,
        BLACK,
        (int(ball_x), int(ball_y - ball_radius)),
        (int(ball_x), int(ball_y + ball_radius)),
        3
    )

#powerbar

def draw_power_bar():

    pygame.draw.rect(screen, BLACK, (30, 30, 220, 30))

    bar_width = int((shot_power / max_power) * 210)

    pygame.draw.rect(
        screen,
        GREEN,
        (35, 35, bar_width, 20)
    )

    font = pygame.font.SysFont(None, 30)

    text = font.render("SHOT POWER", True, WHITE)

    screen.blit(text, (30, 70))


# --------------------------------
# SCOREBOARD
# --------------------------------

def draw_score():

    font = pygame.font.SysFont(None, 30)

    # Current player's turn
    turn_text = font.render(
        "PLAYER " + str(current_player + 1) + "'S TURN",
        True,
        YELLOW
    )

    screen.blit(turn_text, (350, 30))

    # Player 1
    p1_text = font.render(
        "P1: " + str(scores[0]) + "  " +
        str(shots_taken[0]) + "/5",
        True,
        YELLOW if current_player == 0 else WHITE
    )

    screen.blit(p1_text, (680, 25))

    # Player 2
    p2_text = font.render(
        "P2: " + str(scores[1]) + "  " +
        str(shots_taken[1]) + "/5",
        True,
        YELLOW if current_player == 1 else WHITE
    )

    screen.blit(p2_text, (835, 25))

    #level
    level_font = pygame.font.SysFont(None, 30)
    level_text = level_font.render("LEVEL " + str(level), True, YELLOW)
    screen.blit(level_text, (30, 110))
    


#instructions

def draw_instructions():

    font = pygame.font.SysFont(None, 27)

    if shooting:
        message = "SHOT IN PROGRESS!"

    elif charging:
        message = "RELEASE SPACE TO SHOOT!"

    elif not aim_locked:
        message = "PRESS SPACE TO STOP THE AIMING MARKER"

    else:
        message = "HOLD SPACE TO CHARGE YOUR SHOT"

    text = font.render(message, True, WHITE)

    text_x = WIDTH // 2 - text.get_width() // 2

    screen.blit(text, (text_x, 105))


#shot result
def draw_result():

    #level change message
    if level_transition:
        message = winner_text + "  PRESS SPACE FOR LEVEL 2!"

    elif game_over:
        message = winner_text

    elif shot_result != "":
        message = shot_result

    else:
        return
    

    font = pygame.font.SysFont(None, 45)

    text = font.render(message, True, YELLOW)

    text_x = WIDTH // 2 - text.get_width() // 2

    screen.blit(text, (text_x, 155))


#restart game
def reset_game():

    global scores, shots_taken
    global current_player, game_over, winner_text
    global ball_x, ball_y, ball_radius
    global shot_power, shot_strength, shot_progress
    global shot_aim_x
    global charging, shooting
    global aim_x, aim_direction, aim_locked
    global shot_result, result_timer, pending_turn_change
    #reset level 2
    global level, level_transition, hoop_x, hoop_direction
    

    scores = [0, 0]
    shots_taken = [0, 0]

    current_player = 0

    game_over = False
    winner_text = ""

    ball_x = 500
    ball_y = 620
    ball_radius = 65

    shot_power = 0
    shot_strength = 0
    shot_progress = 0
    shot_aim_x = 500

    charging = False
    shooting = False

    aim_x = 430
    aim_direction = 1
    aim_locked = False

    shot_result = ""
    result_timer = 0
    pending_turn_change = False

    #back to level 1
    level = 1
    level_transition = False
    hoop_x = 500.0
    hoop_direction = 1
    


#main game loop

running = True

while running:

    dt = clock.tick(60) / 1000

    #keyboard input

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            #start level 2
            if event.key == pygame.K_SPACE and level_transition:
                level = 2
                level_transition = False
                shots_taken = [0, 0]
                current_player = 0
                aim_x = 430.0
                aim_direction = 1
                aim_locked = False
                hoop_x = 500.0
                hoop_direction = 1
                shot_power = 0
                shot_result = ""
                winner_text = ""
                ball_x = 500.0
                ball_y = 620.0
                ball_radius = 65

            # Restart game
            elif event.key == pygame.K_r and game_over:
                reset_game()

            # SPACE controls aiming and shooting
            elif (
                event.key == pygame.K_SPACE
                and not shooting
                and not charging
                and not game_over
                and result_timer <= 0
            ):

                # First press: stop the aimer
                if not aim_locked:
                    aim_locked = True

                # Second press: begin charging
                else:
                    charging = True
                    shot_result = ""

        elif event.type == pygame.KEYUP:

            # Release SPACE to shoot
            if event.key == pygame.K_SPACE and charging:

                charging = False
                shooting = True

                shot_strength = shot_power
                shot_progress = 0

                shot_aim_x = aim_x

                shot_power = 0
                shot_result = ""

    #move hoop in level 2 after aiming stops
    if (
        level == 2
        and aim_locked
        and result_timer <= 0
        and not level_transition
        and not game_over
    ):
        hoop_x += hoop_speed * hoop_direction * dt

        if hoop_x >= hoop_max:
            hoop_x = hoop_max
            hoop_direction = -1

        elif hoop_x <= hoop_min:
            hoop_x = hoop_min
            hoop_direction = 1

    #moving aim system

    if (
        not aim_locked
        and not shooting
        and not game_over
        and result_timer <= 0
    ):

        aim_x += aim_speed * aim_direction * dt

        # Reverse direction at the edges
        if aim_x >= aim_max:

            aim_x = aim_max
            aim_direction = -1

        if aim_x <= aim_min:

            aim_x = aim_min
            aim_direction = 1

    # --------------------------------
    # CHARGE SHOT POWER
    # --------------------------------

    if charging:

        shot_power += 65 * dt

        if shot_power > max_power:
            shot_power = max_power

    # --------------------------------
    # BASKETBALL TRAJECTORY
    # --------------------------------

    if shooting:

        shot_progress += dt / 1.25

        if shot_progress > 1:
            shot_progress = 1

        # Shot power changes ending height
        target_y = 296 + (60 - shot_strength) * 2.5

        # Shot power changes arc height
        arc_height = 230 + shot_strength * 0.45

        # Ball follows the stopped aimer position
        ball_x = (
            500 + (shot_aim_x - 500) * shot_progress
        )

        # Curved basketball trajectory
        ball_y = (
            620
            + (target_y - 620) * shot_progress
            - arc_height * 4 * shot_progress
            * (1 - shot_progress)
        )

        # Ball gets smaller near the hoop
        ball_radius = int(65 - 43 * shot_progress)

        #check shot result

        if shot_progress >= 1:

            #check if aim is on hoop
            aim_good = abs(shot_aim_x - hoop_x) <= 14
        
            power_good = abs(shot_strength - 60) <= 7

            if aim_good and power_good:

                scores[current_player] += 3
                shot_result = "BUCKET! +3"

            elif not aim_good:

                shot_result = "OFF TARGET!"

            elif shot_strength < 60:

                shot_result = "TOO WEAK!"

            else:

                shot_result = "TOO STRONG!"

            # Count the attempt
            shots_taken[current_player] += 1

            # Reset basketball
            shooting = False

            ball_x = 500
            ball_y = 620
            ball_radius = 65

            # Show result
            result_timer = 1.5
            pending_turn_change = True

    #switch players

    if result_timer > 0:

        result_timer -= dt

        if result_timer <= 0 and pending_turn_change:

            pending_turn_change = False

            # Check whether both players are finished
            if (
                shots_taken[0] >= SHOTS_PER_PLAYER
                and shots_taken[1] >= SHOTS_PER_PLAYER
            ):

                #level 1 finished or game over
                if level == 1:
                    level_transition = True

                    if scores[0] > scores[1]:
                        winner_text = "PLAYER 1 LEADS!"

                    elif scores[1] > scores[0]:
                        winner_text = "PLAYER 2 LEADS!"

                    else:
                        winner_text = "IT'S TIED!"

                else:
                    game_over = True

                    if scores[0] > scores[1]:
                        winner_text = "PLAYER 1 WINS!"

                    elif scores[1] > scores[0]:
                        winner_text = "PLAYER 2 WINS!"

                    else:
                        winner_text = "IT'S A TIE!"
            
            else:

                # Switch players
                current_player = 1 - current_player

                # Restart the aimer for the next player
                aim_x = 430
                aim_direction = 1
                aim_locked = False

   

    draw_background()
    draw_hoop()
    draw_aim_marker()
    draw_ball()
    draw_power_bar()
    draw_score()
    draw_instructions()
    draw_result()

    pygame.display.flip()

pygame.quit()
