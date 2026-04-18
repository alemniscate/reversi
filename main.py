import random
import math
import js

CANVAS_W = 380
CW = CANVAS_W // 8
CW2 = CW // 2
COLORS= ["green", "black", "white"]

board = []
game = {}

#
# utils.py
#

def q(query):
    return js.document.querySelector(query)

def q_text(query, text):
    q(query).innerText = text
    
def set_timeout(f, ms):
    return js.setTimeout(f, ms)

def list_shuffle(list):
    for i in range(len(list) - 1, 0, -1):
        j = random.randint(0, i)
        list[i], list[j] = list[j], list[i]      
       
# 
# reversi_utils.py
#

EMPTY, USER, COM = 0, 1, 2
DIR = [
        (-1, -1), (0, -1), (1, -1),
        (-1, 0),           (1, 0),
        (-1, 1), (0, 1),   (1, 1)
    ] 

def flip_color(v):
    return COM if v == USER else USER

def place_disc(board, x, y, who, is_test=False):
    if not (0 <= x < 8 and 0 <= y < 8):
        return False
    if board[y][x] != EMPTY:
        return False
    result = False
    for dx, dy in DIR:
        nx, ny = x + dx, y + dy
        if not (0 <= nx < 8 and 0 <= ny < 8):
            continue
        if board[ny][nx] != flip_color(who):
            continue
        flip_list = []
        while True:
            flip_list.append((nx, ny))
            nx += dx
            ny += dy
            if not (0 <= nx < 8 and 0 <= ny < 8):
                flip_list = []
                break
            if board[ny][nx] == EMPTY:
                flip_list = []
                break
            if board[ny][nx] == who:
                break
        if len(flip_list) > 0:
            result = True
        if not is_test:
            board[y][x] = who
            for fx, fy in flip_list:
                board[fy][fx] = who
    return result

def get_placeable_cells(board, who):
    result = []
    for y in range(8):
        for x in range(8):
            if place_disc(board, x, y, who, is_test=True):
                result.append((x, y))
    return result

def count_disc(board):
    c = [0, 0, 0]
    for y in range(8):
        for x in range(8):
            c[board[y][x]] += 1
    return c[EMPTY], c[USER], c[COM]
    
#
# main.py
#

def game_init():
    global board
    
    board = [[EMPTY for _ in range(8)] for _ in range(8)]
    board[3][3] = board[4][4] = USER
    board[3][4] = board[4][3] = COM
    game["turn"] = USER
    q_text("#info", "あなたのターンです")
    draw_board(board)
    
set_timeout(game_init, 100)

def check_game_over():
    empty, user, com = count_disc(board)
    if empty == 0:
        q_text("#info", f"ゲーム終了 あなた:{user}  COM:{com}")  
        return True
    user_c = len(get_placeable_cells(board, USER))
    com_c = len(get_placeable_cells(board, COM))
    if user_c == 0 and com_c == 0:
        q_text("#info", f"ゲーム終了 あなた:{user}  COM:{com}")  
        return True
    return False

def user_turn(x, y):
    if not place_disc(board, x, y, USER, is_test=True):
        q_text("#info", "そこには置けません")
        return
    place_disc(board, x, y, USER, is_test=False)
    game["turn"] = COM
    draw_board(board)
    if check_game_over():
        return
    q_text("#info", "COMのターンです")
    set_timeout(com_turn, 1000)
    
def com_turn():
    candidates = get_placeable_cells(board, COM)
    if len(candidates) == 0:
        game["turn"] = USER
        q_text("#info", "COMはパスしました。あなたのターンです")
        draw_board(board)
        return
    x, y = decision(candidates)
    place_disc(board, x, y, COM, is_test=False)
    game["turn"] = USER
    q_text("#info", "あなたのターンです")
    draw_board(board)
    if check_game_over():
        return
    if len(get_placeable_cells(board, USER)) == 0:
        game["turn"] = COM
        q_text("#info", "置くところがないのでCOMのターンです")
        set_timeout(com_turn, 1000)
        
def decision(candidates):
    if MINIMAX_DEPTH == 0:
        return lowlevel_choice(candidates)
    return highlevel_choice(candidates)
        
def highlevel_choice(candidates):
    best_score = -float('inf')
    best_move = None
    for x, y in candidates:
        board_copy = [row[:] for row in board]
        place_disc(board_copy, x, y, COM)
        score = minimax(board_copy, depth=MINIMAX_DEPTH)
        if score > best_score:
            best_score = score
            best_move = (x, y)
    return best_move
    
def lowlevel_choice(candidates):
    choices = candidates[:]
    for x, y in candidates:
        if x in (0, 7) and y in (0, 7):
            choices = [(x, y)]
            break
        if x in (0, 7) or y in (0, 7):
            choices.extend([(x, y)] * 40)
        if x in (2, 5) or y in (2, 5):
            choices.extend([(x, y)] * 90)
    return random.choice(choices)
#
# draw.py
#

canvas = q("#canvas")
ctx = canvas.getContext("2d")

def draw_circle(x, y, r, color):
    ctx.fillStyle = color
    ctx.beginPath()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    
def draw_line(x1, y1, x2, y2, color="black"):
    ctx.strokeStyle = color
    ctx.beginPath()
    ctx.moveTo(x1, y1)
    ctx.lineTo(x2, y2)
    ctx.stroke()
    
def draw_board(board):
    ctx.fillStyle = "green"
    ctx.fillRect(0, 0, CANVAS_W, CANVAS_W)
    for i in range(9):
        draw_line(i * CW, 0, i * CW, CANVAS_W)
        draw_line(0, i * CW, CANVAS_W, i * CW)
    for y in range(8):
        for x in range(8):
            cx, cy = x * CW + CW2, y * CW + CW2
            if board[y][x] == 0:
                if place_disc(board, x, y, game["turn"], True):
                    draw_circle(cx, cy, 2, "#AAFFAA")
                continue
            draw_circle(cx, cy, CW2 - 4, COLORS[board[y][x]])
            
#
#  click.py
#

def canvas_on_click(event):
    
    rect = canvas.getBoundingClientRect()
    x = event.clientX - rect.left
    y = event.clientY - rect.top
    
    gx, gy = int(x // CW), int(y // CW)
    if not (0 <= gx < 8 and 0 <= gy < 8):
        return
    user_turn(gx, gy)
    
canvas.addEventListener("click", canvas_on_click)

#
# think.py
#
MINIMAX_DEPTH = 0

def evaluate(board, who):
    weight = [
        [100, -20, 10, 5, 5, 10, -20, 100],
        [-20, -30, -5, 0, 0, -5, -30, -20],
        [10,  -5,   5, 1, 1,  5,  -5,  10],
        [5,    0,   1, 0, 0,  1,   0,   5],
        [5,    0,   1, 0, 0,  1,   0,   5],
        [10,  -5,   5, 1, 1,  5,  -5,  10],
        [-20, -30, -5, 0, 0, -5, -30, -20],
        [100, -20, 10, 5, 5, 10, -20, 100]
    ]
    
    score = 0
    for y in range(8):
        for x in range(8):
            cell = board[y][x]
            if cell == who:
                score += weight[y][x]
            elif cell == flip_color(who):
                score -= weight[y][x]
    return score

def minimax(board, depth, is_maximizing=False):
    if depth == 0 or check_game_over():
        return evaluate(board, COM)
    who = COM if is_maximizing else USER
    candidates = get_placeable_cells(board, who)
    if not candidates:
        return minimax(board, depth - 1, not is_maximizing)
    best = -float('inf') if is_maximizing else float('inf')
    for x, y in candidates:
        board_copy = [row[:] for row in board]
        place_disc(board_copy, x, y, who)
        score = minimax(board_copy, depth - 1, not is_maximizing)
        if is_maximizing:
            best = max(best, score)
        else:
            best = min(best, score)
    return best

def difficalty_button_on_click(event):
    global MINIMAX_DEPTH
    
    for i in range(0, 4):
        btn = q(f"#num{i}")
        btn.classList.remove('selected')
    event.target.classList.add('selected')

    num = int(event.target.textContent)
    MINIMAX_DEPTH = num
    game_init()

for i in range(0, 4):
    btn = q(f"#num{i}")
    btn.addEventListener("click", difficalty_button_on_click)
q("#num0").classList.add("selected")    
#MINIMAX_DEPTH = 0