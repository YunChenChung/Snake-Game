import random
import pygame


COLUMNS = 24
ROWS = 18
CELL = 24
HEADER = 56
WIDTH = COLUMNS * CELL
HEIGHT = HEADER + ROWS * CELL


STEP_MS = 145


PLAY_BUTTON = pygame.Rect(WIDTH // 2 - 90, HEIGHT // 2, 180, 44)
QUIT_BUTTON = PLAY_BUTTON.move(0, 56)


DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
}


def empty_square(occupied):
    free = []
    for y in range(ROWS):
        for x in range(COLUMNS):
            square = (x, y)
            if square not in occupied:
                free.append(square)

    if len(free) == 0:
        return None
    return random.choice(free)


class Round:
    
    def __init__(self):
        
        x = COLUMNS // 2
        y = ROWS // 2
        self.snake = [(x, y), (x - 1, y), (x - 2, y)]

        self.direction = (1, 0)
        self.next_direction = self.direction
        self.food = empty_square(self.snake)
        self.score = 0
        self.message = ""

    
    def turn(self, direction):
        dx, dy = self.direction
        if direction != (-dx, -dy):
            self.next_direction = direction

    
    def step(self):
        self.direction = self.next_direction
        dx, dy = self.direction
        x, y = self.snake[0]
        new_x = x + dx
        new_y = y + dy
        new_head = (new_x, new_y)

        
        if new_x < 0 or new_x >= COLUMNS or new_y < 0 or new_y >= ROWS:
            self.message = "You hit the wall"
            return

        
        if new_head in self.snake[:-1]:
            self.message = "You hit your tail"
            return

        
        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.food = empty_square(self.snake)
            if self.food is None:
                self.message = "You filled the board!"
        else:
            self.snake.pop()




def tile(position):
    x, y = position
    return pygame.Rect(x * CELL, HEADER + y * CELL, CELL, CELL)



def draw_apple(screen, center):
    x, y = center
    pygame.draw.circle(screen, "#f06458", (x, y + 2), 8)
    pygame.draw.line(screen, "#afde82", (x, y - 5), (x + 4, y - 10), 3)



def draw_face(screen, head, direction):
    face = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
    for y in (7, 17):
        pygame.draw.circle(face, "white", (14, y), 4)
        pygame.draw.circle(face, "#183529", (16, y), 2)
    pygame.draw.line(face, "#dc5365", (18, 12), (22, 12), 2)

   
    angles = {(1, 0): 0, (0, -1): 90, (-1, 0): 180, (0, 1): 270}
    angle = angles[direction]
    face = pygame.transform.rotate(face, angle)
    screen.blit(face, tile(head))



def draw_menu(screen, font):
    screen.fill("#152b2a")
    title = font.render("Snake", True, "white")
    screen.blit(title, title.get_rect(center=(WIDTH // 2, PLAY_BUTTON.top - 50)))

    for button, name in [(PLAY_BUTTON, "Play"), (QUIT_BUTTON, "Quit")]:
        pygame.draw.rect(screen, "#355e50", button, border_radius=8)
        label = font.render(name, True, "white")
        screen.blit(label, label.get_rect(center=button.center))



def draw(screen, font, game):
    screen.fill("#152b2a")
    board = pygame.Rect(0, HEADER, WIDTH, ROWS * CELL)
    pygame.draw.rect(screen, "#416057", board)

    
    for y in range(ROWS):
        for x in range(COLUMNS):
            if (x + y) % 2 == 0:
                color = "#244039"
            else:
                color = "#213c37"
            square = tile((x, y))
            pygame.draw.rect(screen, color, square.inflate(-1, -1))

    if game.food:
        draw_apple(screen, tile(game.food).center)

   
    for position in game.snake:
        if position == game.snake[0]:
            color = "#c4ea91"
        else:
            color = "#77bd80"
        pygame.draw.rect(screen, color, tile(position).inflate(-2, -2), border_radius=6)

    draw_face(screen, game.snake[0], game.direction)
    pygame.draw.rect(screen, "#82a899", board, 2)

   
    draw_apple(screen, (24, HEADER // 2))
    points = font.render(str(game.score), True, "white")
    screen.blit(points, points.get_rect(midleft=(42, HEADER // 2)))

    
    if game.message:
        x, y = board.center
        result = font.render(game.message, True, "white", "#152b2a")
        hint = font.render("Press R to restart", True, "white", "#152b2a")
        screen.blit(result, result.get_rect(midbottom=(x, y - 3)))
        screen.blit(hint, hint.get_rect(midtop=(x, y + 3)))


def main():
    
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake")
    font = pygame.font.Font(None, 26)
    clock = pygame.time.Clock()

   
    game = None
    last_step = 0

    
    while True:
        now = pygame.time.get_ticks()

        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        
            if event.type == pygame.MOUSEBUTTONDOWN:
                if game is None and event.button == 1:
                    if PLAY_BUTTON.collidepoint(event.pos):
                        game = Round()
                        last_step = now
                    elif QUIT_BUTTON.collidepoint(event.pos):
                        pygame.quit()
                        return

            
            if event.type == pygame.KEYDOWN:
                key = event.key
                if key == pygame.K_ESCAPE:
                    pygame.quit()
                    return

                if game is None:
                    if key in (pygame.K_SPACE, pygame.K_RETURN):
                        game = Round()
                        last_step = now
                elif game.message:
                    if key in (pygame.K_r, pygame.K_SPACE):
                        game = Round()
                        last_step = now
                elif key in DIRECTIONS:
                    game.turn(DIRECTIONS[key])

        if game is None:
            draw_menu(screen, font)
        else:
            
            if not game.message and now - last_step >= STEP_MS:
                game.step()
                last_step = now
            draw(screen, font, game)

        
        pygame.display.flip()
        clock.tick(60)



if __name__ == "__main__":
    main()

