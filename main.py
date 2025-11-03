import pygame, sys, random, os

pygame.init()
W, H = 720, 420
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("High & Low")

# フォントをさらに小さく
FONT = pygame.font.SysFont("arial", 20)
BIG  = pygame.font.SysFont("arial", 32)

GREEN = (10, 90, 40)
WHITE = (240, 240, 240)
YELLOW = (255, 220, 80)
RED = (255, 80, 80)

IMG_DIR = os.path.join("..", "babanuki_51")
CARD_W, CARD_H = 100, 150
def load_card(suit, rank):
    name = f"{suit}_{rank}.png"
    img = pygame.image.load(os.path.join(IMG_DIR, name)).convert_alpha()
    return pygame.transform.smoothscale(img, (CARD_W, CARD_H))

SUITS = ["clubs", "diamonds", "hearts", "spades"]
RANKS = ["A"] + [str(n) for n in range(2, 11)] + ["J", "Q", "K"]
RANK_VAL = {r:i for i, r in enumerate(RANKS, start=1)}

def make_deck():
    deck = [(s, r) for s in SUITS for r in RANKS]
    random.shuffle(deck)
    return deck

deck = make_deck()
coins = 10
bet = 1
streak = 0
state = "title"
current = None
next_card = None
message = ""

def get_multiplier(streak):
    if streak <= 0: return 1
    table = {1:2, 2:3, 3:5, 4:8}
    return table.get(streak, 10)

def draw_table():
    screen.fill(GREEN if coins > 5 else (90, 30, 30))
    if current:
        img = load_card(*current)
        screen.blit(img, (W//2 - CARD_W - 15, H//2 - CARD_H//2))
    if state == "reveal" and next_card:
        img2 = load_card(*next_card)
        screen.blit(img2, (W//2 + 15, H//2 - CARD_H//2))

    screen.blit(FONT.render(f"Coins: {coins}", True, WHITE), (20, 20))
    screen.blit(FONT.render(f"Bet: {bet}", True, WHITE), (20, 40))
    screen.blit(FONT.render(f"Streak: {streak}", True, WHITE), (20, 60))
    screen.blit(FONT.render(f"Multiplier: x{get_multiplier(streak)}", True, WHITE), (20, 80))

    if state == "title":
        t = BIG.render("HIGH & LOW", True, YELLOW)
        screen.blit(t, (W//2 - t.get_width()//2, H//2 - 70))
        s = FONT.render("Press SPACE to start", True, WHITE)
        screen.blit(s, (W//2 - s.get_width()//2, H//2 - 35))
    elif state == "wait_choice":
        s = FONT.render("Press H for HIGH / L for LOW", True, WHITE)
        screen.blit(s, (W//2 - s.get_width()//2, H - 70))
        s2 = FONT.render("Up or Down : Change Bet", True, WHITE)
        screen.blit(s2, (W//2 - s2.get_width()//2, H - 45))
    elif state == "reveal":
        s = BIG.render(message, True, YELLOW if "WIN" in message else RED)
        screen.blit(s, (W//2 - s.get_width()//2, 40))
        s2 = FONT.render("Press SPACE for next | R to reset", True, WHITE)
        screen.blit(s2, (W//2 - s2.get_width()//2, H - 60))

clock = pygame.time.Clock()

def start_round():
    global deck, current, next_card, message
    if len(deck) < 2:
        deck = make_deck()
    current = deck.pop()
    next_card = None
    message = ""
    return "wait_choice"

def judge(choice):
    global next_card, streak, coins, message
    next_card = deck.pop()
    a = RANK_VAL[current[1]]
    b = RANK_VAL[next_card[1]]
    if b == a:
        message = "DRAW - No Change"
        return
    win = (b > a and choice == "H") or (b < a and choice == "L")
    if win:
        streak += 1
        gain = bet * get_multiplier(streak)
        coins += gain
        message = f"YOU WIN! +{gain} coins"
    else:
        coins -= bet
        streak = 0
        message = f"YOU LOSE... -{bet} coins"

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:
            if state == "title" and e.key == pygame.K_SPACE:
                state = start_round()
            elif state == "wait_choice":
                if e.key == pygame.K_UP:
                    bet = min(5, bet + 1)
                elif e.key == pygame.K_DOWN:
                    bet = max(1, bet - 1)
                elif e.key == pygame.K_h:
                    judge("H"); state = "reveal"
                elif e.key == pygame.K_l:
                    judge("L"); state = "reveal"
            elif state == "reveal":
                if e.key == pygame.K_SPACE:
                    if coins <= 0:
                        coins, streak = 10, 0
                        deck = make_deck()
                        state = "title"
                    else:
                        state = start_round()
                elif e.key == pygame.K_r:
                    coins, streak = 10, 0
                    deck = make_deck()
                    state = "title"

    draw_table()
    pygame.display.flip()
    clock.tick(60)
