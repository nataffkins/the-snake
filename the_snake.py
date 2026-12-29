"""Игра «Змейка» (библиотека Pygame).

Суть игры: Игрок с помощью стрелок клавиатуры управляет змейкой, которая
движется по игровому полю.
Каждое съеденное яблоко делает змейку длиннее на один сегмент - квадрат.
Змейка проходит сквозь границы поля, а при столкновении с собой
игра начинается заново.
"""

from random import choice, randint

import pygame

# Размеры игрового окна в пикселях.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480

# Центр экрана — старт змейки.
SCREEN_CENTER_X, SCREEN_CENTER_Y = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2

# Размер одной клетки игрового поля.
GRID_SIZE = 20

# Сколько клеток помещается по ширине и по высоте поля.
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения (dx, dy).
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона игрового поля.
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет рамки вокруг клеток.
BORDER_COLOR = (93, 216, 228)

# Цвет яблока.
APPLE_COLOR = (255, 0, 0)

# Цвет змейки.
SNAKE_COLOR = (0, 255, 0)

# Скорость игры: сколько раз в секунду обновляется экран.
SPEED = 8

# Настройка игрового окна.
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')

# Часы (чтобы ограничить скорость игрового цикла).
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для всех игровых объектов"""

    def __init__(self):
        """Задаю позицию в центре экрана и цвет объекта"""
        self.position = (SCREEN_CENTER_X, SCREEN_CENTER_Y)
        self.body_color = None

    def draw(self):
        """Рисую объект"""
        pass


class Apple(GameObject):
    """Яблоко занимает одну клетку игрового поля"""

    def __init__(self, body_color=APPLE_COLOR):
        """Создаю яблоко и помещаю его на случайную клетку поля"""
        super().__init__()
        self.body_color = body_color
        self.randomize_position()

    def randomize_position(self):
        """Ставлю яблоко на случайную клетку игрового поля"""
        # Умножаю номер клетки на GRID_SIZE, чтобы попасть в ее угол.
        self.position = (
            randint(0, GRID_WIDTH - 1) * GRID_SIZE,
            randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
        )

    def draw(self):
        """Рисую яблоко размером в одну клетку"""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Змейка двигается и растет"""

    def __init__(self, body_color=SNAKE_COLOR):
        """Создаю змейку"""
        super().__init__()
        self.body_color = body_color
        self.reset()

    def get_head_position(self):
        """Возвращаю координаты головы змейки"""
        # Голова - первый элемент списка сегментов.
        return self.positions[0]

    def move(self):
        """Змейка двигается на одну клетку в текущем направлении"""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        # Голова проходит сквозь границы поля.
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        # Голова всегда встает в начало списка сегментов.
        self.positions.insert(0, new_head)
        # Если змейка не выросла - убираем хвост и запоминаем его.
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def reset(self):
        """Возвращаюб змейку в центр поля в начальное состояние"""
        self.length = 1
        self.positions = [(SCREEN_CENTER_X, SCREEN_CENTER_Y)]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применяю направление, которое выбрал Игрок"""
        # Меняю курс единожды после нажатия клавиши.
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def draw(self):
        """Рисую все сегменты змейки, стираю клетку, которую покинула змейка"""
        for position in self.positions:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)
        # Стираю клетку, которую покинула змейка.
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(snake):
    """Обрабатываю нажатие стрелок на клавиатуре и закрытие игрового окна"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            # Змейка не может развернуться сразу.
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.next_direction = UP
            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.next_direction = DOWN
            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.next_direction = RIGHT


def main():
    """Запуск основного игрового цикла"""
    # Инициализация Pygame.
    pygame.init()

    snake = Snake()
    apple = Apple()

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Змейка съела яблоко и выросла, яблоко перемещается
        # на другую случайную клетку.
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Змейка столкнулась с собой - игра начинается заново.
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pygame.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
