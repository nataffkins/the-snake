"""Игра «Змейка» (библиотека Pygame).

Игрок с помощью стрелок клавиатуры управляет
змейкой, которая движется по игровому полю.
Каждое съеденное яблоко делает змейку длиннее.
Змейка проходит сквозь границы поля и при
столкновении с собой игра начинается заново.
"""

import sys
from random import choice, randint

# Пакет импортируется под коротким именем pg.
import pygame as pg

# Размеры игрового окна в пикселях.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480

# Центр экрана (старт змейки, одна константа).
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Размер одной клетки игрового поля.
GRID_SIZE = 20

# Количество клеток по ширине и по высоте поля.
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения (dx, dy).
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Добавление словаря TURNS.
# Для каждой клавиши новое направление.
TURNS = {
    pg.K_UP: (UP, DOWN),
    pg.K_DOWN: (DOWN, UP),
    pg.K_LEFT: (LEFT, RIGHT),
    pg.K_RIGHT: (RIGHT, LEFT),
}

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
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка')

# Часы (чтобы ограничить скорость игрового цикла).
clock = pg.time.Clock()


class GameObject:
    """Базовый класс для всех игровых объектов."""

    # Настраиваемые поля конструктора, для цвета
    # и для позиции, а их значениям указаны дефолты.
    # position и body_color стали параметрами
    # конструктора со значениями по умолчанию.
    def __init__(self, position=SCREEN_CENTER, body_color=None):
        """Задание позиции и цвета объекта."""
        self.position = position
        self.body_color = body_color

    # Добавлен общий метод draw_cell.
    def draw_cell(self, position, color, border_color=BORDER_COLOR):
        """Отрисовка одной клетки поля с рамкой."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        if border_color:
            pg.draw.rect(screen, border_color, rect, 1)

    # Pass заменен на исключение с подсказкой.
    def draw(self):
        """Отрисовка объекта (в дочерних классах переопределяется)."""
        raise NotImplementedError(
            'Метод draw не переопределен в классе '
            f'{self.__class__.__name__}.'
        )


class Apple(GameObject):
    """Яблоко занимает одну клетку игрового поля."""

    # Параметр цвета передан в родительский конструктор.
    # Цвет уходит в super().__init__(), добавлен
    # параметр occupied_cells.
    def __init__(self, occupied_cells=(), body_color=APPLE_COLOR):
        """Яблоко создается и помещается на свободную клетку."""
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_cells)

    # Добавление проверки, что клетка не занята.
    def randomize_position(self, occupied_cells=()):
        """Ставлю яблоко на случайную свободную клетку поля."""
        # Поиск свободной клетки.
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if self.position not in occupied_cells:
                break

    # Вызывается GameObject.draw_cell.
    def draw(self):
        """Отрисовка яблока размером в одну клетку."""
        self.draw_cell(self.position, self.body_color)


class Snake(GameObject):
    """Змейка двигается и растет."""

    # Параметр цвета передан в родительский конструктор.
    # Цвет в super().__init__().
    def __init__(self, body_color=SNAKE_COLOR):
        """Создание змейки в начальном состоянии."""
        super().__init__(body_color=body_color)
        self.reset()

    def get_head_position(self):
        """Возвращение координат головы змейки."""
        # Голова это первый элемент списка сегментов.
        return self.positions[0]

    def move(self):
        """Змейка двигается на одну клетку в текущем направлении."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        # Голова проходит сквозь границы поля.
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        # Новая голова встает в начало списка сегментов.
        self.positions.insert(0, new_head)
        # last сбрасывается в None при росте.
        # Если змейка не выросла, запоминаем покинутый хвост.
        self.last = (
            self.positions.pop()
            if len(self.positions) > self.length
            else None
        )

    # Позиция берется из self.position.
    def reset(self):
        """Возврат змейки в центр поля."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Применение направления, которое выбрал Игрок."""
        # Меняю курс один раз после нажатия клавиши.
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def draw(self):
        """Рисуется голова змейки и стирается покинутая клетка."""
        # Хвост стирается до головы.
        if self.last:
            self.draw_cell(self.last, BOARD_BACKGROUND_COLOR, None)
        self.draw_cell(self.get_head_position(), self.body_color)


def handle_keys(snake):
    """Обработка нажатия стрелок на клавиатуре и закрытие окна."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            # raise SystemExit заменен на sys.exit().
            pg.quit()
            sys.exit()
        if event.type == pg.KEYDOWN:
            # Игра закрывается по ESC.
            if event.key == pg.K_ESCAPE:
                pg.quit()
                sys.exit()
            # Словарь TURNS: теперь обработка в три строки.
            new_direction, opposite = TURNS.get(event.key, (None, None))
            if new_direction and snake.direction != opposite:
                snake.next_direction = new_direction


def main():
    """Запуск основного игрового цикла."""
    # Инициализация Pygame.
    pg.init()

    snake = Snake()
    # Яблоко получает список занятых клеток.
    apple = Apple(snake.positions)

    while True:
        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Змейка съела яблоко и выросла, яблоко перемещается на другую
        # случайную клетку.
        if snake.get_head_position() == apple.position:
            snake.length += 1
            # Яблоко не появляется на змейке.
            apple.randomize_position(snake.positions)
        # if/elif и срез [4:].
        # Змейка столкнулась с собой, игра начинается заново.
        elif snake.get_head_position() in snake.positions[4:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
            # Яблоко переносится на свободную клетку.
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pg.display.update()
        clock.tick(SPEED)


if __name__ == '__main__':
    main()
