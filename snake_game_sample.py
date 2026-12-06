import pyxel
import random
import time
# ====== 座標回転関数（画面回転用） ======
def rotate_pos(x, y, angle):
    # 0度（回転なし）
    if angle == 0:
        return x, y

    # 90度回転
    elif angle == 90:
        return GRID_H - 1 - y, x

    # 180度回転
    elif angle == 180:
        return GRID_W - 1 - x, GRID_H - 1 - y

    # 270度回転
    elif angle == 270:
        return y, GRID_W - 1 - x

    # それ以外はそのまま
    return x, y
# ====== 基本設定 ======
CELL = 8
GRID_W = 20
GRID_H = 20

snake = [(10, 10)]
dx, dy = 1, 0
food = (5, 5)
grow = 0

speed = 0.2
last_move_time = time.time()
last_speed_change_time = time.time()

game_over = False

# ====== ギミック全部 ======
poison = None
walls = []
ice_tiles = [(5,5), (10,10), (15,3)]
reverse_tiles = [(3,3), (12,8)]
reverse_mode = False

rotation = 0

shadow_snake = [(0,0)]
shadow_delay = []

# ====== 食べ物配置 ======
def place_food():
    global food
    while True:
        x = random.randint(0, GRID_W - 1)
        y = random.randint(0, GRID_H - 1)
        if (x, y) not in snake:
            food = (x, y)
            break

# ====== 毒配置 ======
def place_poison():
    global poison
    while True:
        x = random.randint(0, GRID_W - 1)
        y = random.randint(0, GRID_H - 1)
        if (x, y) not in snake and (x, y) != food:
            poison = (x, y)
            break

# ====== 壁追加 ======
def add_wall():
    while True:
        x = random.randint(0, GRID_W - 1)
        y = random.randint(0, GRID_H - 1)
        if (x, y) not in snake and (x, y) != food:
            walls.append((x, y))
            break

# ====== メイン更新 ======
def update():
    global dx, dy, last_move_time, game_over
    global speed, last_speed_change_time
    global grow, rotation, reverse_mode
    global poison

    if game_over:
        return

    now = time.time()

    # ====== 操作反転ゾーン判定 ======
    if snake[0] in reverse_tiles:
        reverse_mode = True
    else:
        reverse_mode = False
    def rotate_pos(x, y, angle):
        if angle == 0:
            return x, y
        elif angle == 90:
            return GRID_H - 1 - y, x
        elif angle == 180:
            return GRID_W - 1 - x, GRID_H - 1 - y
        elif angle == 270:
            return y, GRID_W - 1 - x
        return x, y

    # ====== 方向入力（反転対応） ======
    if not reverse_mode:
        if pyxel.btnp(pyxel.KEY_LEFT) and dx != 1:
            dx, dy = -1, 0
        if pyxel.btnp(pyxel.KEY_RIGHT) and dx != -1:
            dx, dy = 1, 0
        if pyxel.btnp(pyxel.KEY_UP) and dy != 1:
            dx, dy = 0, -1
        if pyxel.btnp(pyxel.KEY_DOWN) and dy != -1:
            dx, dy = 0, 1
    else:
        if pyxel.btnp(pyxel.KEY_LEFT) and dx != -1:
            dx, dy = 1, 0
        if pyxel.btnp(pyxel.KEY_RIGHT) and dx != 1:
            dx, dy = -1, 0
        if pyxel.btnp(pyxel.KEY_UP) and dy != -1:
            dx, dy = 0, 1
        if pyxel.btnp(pyxel.KEY_DOWN) and dy != 1:
            dx, dy = 0, -1

    # ====== スピード変化 ======
    if now - last_speed_change_time > 5:
        speed = random.uniform(0.05, 0.5)
        last_speed_change_time = now

    # ====== 移動タイミング ======
    if now - last_move_time < speed:
        return
    last_move_time = now

    # ====== 画面回転（10秒ごと） ======
    if now % 10 < 0.05:
        rotation = (rotation + 90) % 360

    # ====== 壁追加（5秒ごと） ======
    if now % 5 < 0.05:
        add_wall()

    # ====== 毒出現（10秒ごと） ======
    if poison is None and now % 10 < 0.05:
        place_poison()

    # ====== 影スネーク追跡 ======
    shadow_delay.append(snake[0])
    if len(shadow_delay) > 20:
        shadow_snake.insert(0, shadow_delay.pop(0))
        shadow_snake.pop()

    # ====== 移動処理 ======
    head_x, head_y = snake[0]
    new_x = head_x + dx
    new_y = head_y + dy

    # ====== 衝突判定 ======
    if new_x < 0 or new_x >= GRID_W or new_y < 0 or new_y >= GRID_H:
        game_over = True
        return

    if (new_x, new_y) in snake:
        game_over = True
        return

    if (new_x, new_y) in walls:
        game_over = True
        return

    if (new_x, new_y) in shadow_snake:
        game_over = True
        return

    # ====== 氷床（高速化） ======
    if (new_x, new_y) in ice_tiles:
        speed = 0.05

    snake.insert(0, (new_x, new_y))

    # ====== 食べ物 ======
    if (new_x, new_y) == food:
        grow = 2
        place_food()
    else:
        if grow > 0:
            grow -= 1
        else:
            snake.pop()

    # ====== 毒 ======
    if (new_x, new_y) == poison:
        for _ in range(2):
            if len(snake) > 1:
                snake.pop()
            else:
                game_over = True
                return
        poison = None

# ====== 描画 ======
def draw():
    pyxel.cls(0)

    # ============================================================
    # 🍎 食べ物
    # ============================================================
    fx, fy = rotate_pos(food[0], food[1], rotation)
    pyxel.rect(fx * CELL, fy * CELL, CELL, CELL, 10)

    # ============================================================
    # ☠️ 毒
    # ============================================================
    if poison:
        px, py = rotate_pos(poison[0], poison[1], rotation)
        pyxel.rect(px * CELL, py * CELL, CELL, CELL, 8)

    # ============================================================
    # 🧱 壁
    # ============================================================
    for wx, wy in walls:
        rx, ry = rotate_pos(wx, wy, rotation)
        pyxel.rect(rx * CELL, ry * CELL, CELL, CELL, 5)

    # ============================================================
# ❄️ 氷床（グラデーション）
    for ix, iy in ice_tiles:
        rx, ry = rotate_pos(ix, iy, rotation)

        # 外枠（濃い青）
        pyxel.rect(rx * CELL, ry * CELL, CELL, CELL, 1)

        # 中間（薄い青）
        pyxel.rect(rx * CELL + 1, ry * CELL + 1, CELL - 2, CELL - 2, 11)

        # 中心（白）
        pyxel.pset(rx * CELL + CELL//2, ry * CELL + CELL//2, 7)

    # ============================================================
    # 🔁 操作反転ゾーン
    # ============================================================
    for rx0, ry0 in reverse_tiles:
        rx, ry = rotate_pos(rx0, ry0, rotation)
        pyxel.rect(rx * CELL, ry * CELL, CELL, CELL, 13)

    # ============================================================
    # 👻 影スネーク
    # ============================================================
    for sx, sy in shadow_snake:
        rx, ry = rotate_pos(sx, sy, rotation)
        pyxel.rect(rx * CELL, ry * CELL, CELL, CELL, 2)

    # ============================================================
    # 🐍 スネーク本体
    # ============================================================
    for x, y in snake:
        rx, ry = rotate_pos(x, y, rotation)
        pyxel.rect(rx * CELL, ry * CELL, CELL, CELL, 3)

    # ============================================================
    # 💀 GAME OVER
    # ============================================================
    if game_over:
        pyxel.text(60, 80, "GAME OVER", 7)

# ====== 起動 ======
pyxel.init(GRID_W * CELL, GRID_H * CELL, title="地獄スネーク")
pyxel.run(update, draw)