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



def random_pos():
    return (random.randint(0, 29), random.randint(0, 29))
def reset_game():
    global snake, dx, dy, food, poison, walls, reverse_tiles
    global grow, speed, last_move_time, last_speed_change_time
    global game_over, reverse_mode, reverse_until, rotation

    # ★ 蛇の初期位置は真ん中に固定
    snake = [(15, 15)]

    # 向きはランダムのまま
    dx, dy = random.choice([(1,0), (-1,0), (0,1), (0,-1)])

    # 他のオブジェクトはランダム
    food = random_pos()
    poison = random_pos()
    walls = [random_pos() for _ in range(10)]
    reverse_tiles = [random_pos() for _ in range(3)]

    grow = 0
    speed = 0.2
    last_move_time = time.time()
    last_speed_change_time = time.time()
    game_over = False
    reverse_mode = False
    reverse_until = 0
    rotation = 0
    
# ====== 基本設定 ======
CELL = 8
GRID_W = 20
GRID_H = 20

snake = [(10, 10)]
dx, dy = 1, 0
food = (5, 5)
grow = 0

speed = 0.2  # 通常スピード
last_move_time = time.time()
last_speed_change_time = time.time()
reverse_until = 0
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
    global poison, reverse_until

    now = time.time()

    # ====== Rキーでリトライ ======
    if game_over:
        if pyxel.btnp(pyxel.KEY_R):
            reset_game()
        return   # ← 必ず update() の中に置く！

# ====== 操作反転（5秒持続） ======
# 反転ゾーンに触れたら 5 秒延長
    if snake[0] in reverse_tiles:
        reverse_until = now + 5

    # 現在時刻が reverse_until より前なら反転中
    reverse_mode = now < reverse_until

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
        # 反転操作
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
        speed = 0.0005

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
    # 🍎 食べ物（点滅＋丸いリンゴ）
    fx, fy = rotate_pos(food[0], food[1], rotation)
    color = 10 if pyxel.frame_count % 10 < 5 else 7
    pyxel.circ(fx * CELL + CELL//2, fy * CELL + CELL//2, CELL//2 - 1, color)
    pyxel.pset(fx * CELL + CELL//2, fy * CELL + 2, 11)  # ヘタ

    # ============================================================
# ☠️ 毒（ドクロ）
    if poison:
        px, py = rotate_pos(poison[0], poison[1], rotation)
        pyxel.rect(px*CELL, py*CELL, CELL, CELL, 0)  # 黒枠
        pyxel.rect(px*CELL+1, py*CELL+1, CELL-2, CELL-2, 8)  # 赤
        # 目
        pyxel.pset(px*CELL+2, py*CELL+2, 0)
        pyxel.pset(px*CELL+5, py*CELL+2, 0)
        # 口
        pyxel.pset(px*CELL+3, py*CELL+5, 0)
        pyxel.pset(px*CELL+4, py*CELL+5, 0)

    # ============================================================
# 🧱 壁（石ブロック）
    for wx, wy in walls:
        rx, ry = rotate_pos(wx, wy, rotation)
        base = 5
        pyxel.rect(rx*CELL, ry*CELL, CELL, CELL, base)
        pyxel.pset(rx*CELL+2, ry*CELL+1, base+1)
        pyxel.pset(rx*CELL+5, ry*CELL+4, base+1)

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
# 🔁 操作反転ゾーン（矢印アイコン）
    for rx0, ry0 in reverse_tiles:
        rx, ry = rotate_pos(rx0, ry0, rotation)
        pyxel.rect(rx*CELL, ry*CELL, CELL, CELL, 13)
        pyxel.text(rx*CELL+2, ry*CELL+2, "<>", 7)

    # ============================================================
    # 👻 影スネーク
    # ============================================================
# 👻 影スネーク（半透明）
    for sx, sy in shadow_snake:
        rx, ry = rotate_pos(sx, sy, rotation)
        pyxel.rect(rx*CELL+1, ry*CELL+1, CELL-2, CELL-2, 2)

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