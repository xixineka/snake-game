import pygame
import random
import sys

# --- вспомогательные штуки ---

def spawn_food(width_cells, height_cells, snake_pos):
   # эта функция создает еду
   # она будет появляться в случайном месте, но не внутри змейки

   while True:
       # выбираем случайные координаты
       food_pos = [random.randint(0, width_cells - 1),
                   random.randint(0, height_cells - 1)]

       # проверяем, что не попали на змейку
       if food_pos not in snake_pos:
           return food_pos # если место хорошее, возвращаем его

def draw_game(screen, snake, food, cell_size, width_px, height_px, colors):
   # эта функция отвечает за всю отрисовку

   # сначала просто заливаем фон темным цветом
   screen.fill(colors["bg"])

   # рисуем сеточку, чтобы было красивее
   for x in range(0, width_px, cell_size):
       pygame.draw.line(screen, colors["grid"], (x, 0), (x, height_px))
   for y in range(0, height_px, cell_size):
       pygame.draw.line(screen, colors["grid"], (0, y), (width_px, y))

   # рисуем каждый кусочек змейки
   for segment in snake:
       rect = pygame.Rect(
           segment[0] * cell_size,  # х
           segment[1] * cell_size,  # y
           cell_size,               # ширина
           cell_size                # высота
       )
       pygame.draw.rect(screen, colors["snake"], rect)

   # рисуем еду
   food_rect = pygame.Rect(
       food[0] * cell_size,
       food[1] * cell_size,
       cell_size,
       cell_size
   )
   pygame.draw.rect(screen, colors["food"], food_rect)

   # и в конце показываем все, что нарисовали
   pygame.display.flip()

def draw_game_over(screen, font, width_px, height_px):
   # показываем экран "игра окончена"

   # делаем темный полупрозрачный слой
   overlay = pygame.Surface((width_px, height_px))
   overlay.set_alpha(180) # немного прозрачности
   overlay.fill((0, 0, 0))
   screen.blit(overlay, (0, 0))

   # пишем текст "игра окончена" без заглавных букв
   text_surface = font.render("игра окончена", True, (255, 255, 255))
   text_rect = text_surface.get_rect(
       center=(width_px / 2, height_px / 2 - 20)
   )
   screen.blit(text_surface, text_rect)

   # и текст про рестарт
   restart_font = pygame.font.Font(None, 30) # шрифт поменьше
   restart_surface = restart_font.render("нажмите 'r' для рестарта", True, (200, 200, 200))
   restart_rect = restart_surface.get_rect(
       center=(width_px / 2, height_px / 2 + 30)
   )
   screen.blit(restart_surface, restart_rect)

   pygame.display.flip()

def main():
   # главная функция, тут все происходит

   # --- 1 спрашиваем настройки у игрока ---
   print("--- 🐍 настройка игры 'змейка' ---")
   try:
       # получаем размеры поля и ячейки
       width_cells = int(input("введите ширину мира (ячеек, например 20): "))
       height_cells = int(input("введите высоту мира (ячеек, например 15): "))
       cell_size = int(input("введите размер ячейки (пикселей, например 25): "))

       # небольшая проверка, что ввели не ерунду
       if width_cells <= 0 or height_cells <= 0 or cell_size <= 0:
           raise ValueError("значения должны быть положительными")

   except ValueError as e:
       # если что-то пошло не так, используем стандартные настройки
       print(f"ошибка ввода: {e} используем значения по умолчанию (20x15, ячейка 25px)")
       width_cells = 20
       height_cells = 15
       cell_size = 25
   print("-----------------------------------")
   print("управление: стрелки рестарт: r выход: закрыть окно")

   # --- 2 инициализация pygame ---
   pygame.init()

   # считаем итоговый размер окна в пикселях
   width_px = width_cells * cell_size
   height_px = height_cells * cell_size

   screen = pygame.display.set_mode((width_px, height_px))
   pygame.display.set_caption("змейка на pygame")

   # clock нужен для контроля фпс
   clock = pygame.time.Clock()

   # готовим шрифт для экрана game over
   try:
       game_over_font = pygame.font.SysFont('arial', 50, bold=True)
   except:
       # если вдруг нет arial, берем стандартный
       game_over_font = pygame.font.Font(None, 50)

   # --- 3 настраиваем переменные игры ---
   colors = {
       "bg": (10, 10, 10),
       "snake": (0, 255, 0),
       "food": (255, 0, 0),
       "grid": (40, 40, 40)
   }

   # змейка это список ее частей, начинаем в центре
   snake_pos = [[width_cells // 2, height_cells // 2]]
   # направление (dx, dy)
   snake_dir = [0, 0] # [0, 0] значит стоим на месте

   # создаем первую еду
   food_pos = spawn_food(width_cells, height_cells, snake_pos)

   game_over = False

   # --- 4 главный игровой цикл ---

   while True: # бесконечный цикл

       # --- 4 1 ловим нажатия клавиш ---
       for event in pygame.event.get():
           # если нажали на крестик
           if event.type == pygame.QUIT:
               pygame.quit()
               sys.exit()

           # если проиграли и нажали 'r'
           if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
               # сбрасываем все к началу
               snake_pos = [[width_cells // 2, height_cells // 2]]
               snake_dir = [0, 0]
               food_pos = spawn_food(width_cells, height_cells, snake_pos)
               game_over = False
               continue # начинаем цикл заново

           # ловим стрелки, но только если игра идет
           if not game_over:
               if event.type == pygame.KEYDOWN:
                   # не даем развернуться на 180 градусов
                   if event.key == pygame.K_UP and snake_dir != [0, 1]:
                       snake_dir = [0, -1]
                   elif event.key == pygame.K_DOWN and snake_dir != [0, -1]:
                       snake_dir = [0, 1]
                   elif event.key == pygame.K_LEFT and snake_dir != [1, 0]:
                       snake_dir = [-1, 0]
                   elif event.key == pygame.K_RIGHT and snake_dir != [-1, 0]:
                       snake_dir = [1, 0]

           # если игра окончена, пропускаем всю логику
           if game_over:
               clock.tick(10) # чтобы окно не зависло
               continue

           # --- 4 2 логика игры ---

           # если игрок еще не нажал стрелку, змейка стоит
           if snake_dir == [0, 0]:
               draw_game(screen, snake_pos, food_pos, cell_size, width_px, height_px, colors)
               clock.tick(10) # тикаем потихоньку
               continue

           # рассчитываем новую позицию головы
           head = snake_pos[0].copy() # берем старую голову
           head[0] += snake_dir[0] # двигаем ее
           head[1] += snake_dir[1]

           # проверка на врезание в стену
           if (head[0] < 0 or head[0] >= width_cells or
                   head[1] < 0 or head[1] >= height_cells):
               game_over = True
               draw_game_over(screen, game_over_font, width_px, height_px)
               continue # пропускаем остаток

           # проверка на врезание в себя
           if head in snake_pos:
               game_over = True
               draw_game_over(screen, game_over_font, width_px, height_px)
               continue

           # если все ок, добавляем новую голову
           snake_pos.insert(0, head)

           # проверяем, съели ли еду
           if head == food_pos:
               # съели, спавним новую еду (хвост не убираем)
               food_pos = spawn_food(width_cells, height_cells, snake_pos)
           else:
               # не съели, убираем последний кусок хвоста
               snake_pos.pop()

           # --- 4 3 отрисовка ---
           draw_game(screen, snake_pos, food_pos, cell_size, width_px, height_px, colors)

           # --- 4 4 контроль скорости ---
           # ждем, чтобы было 10 кадров в секунду
           clock.tick(10)

#  запускает функцию main(),
# когда мы запускаем файл напрямую
if __name__ == "__main__":
   main()
