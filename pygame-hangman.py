import pygame
import sys
import random

# user-provided get_wordbank
def get_wordbank():
    """sig: None -> list[str]
    Prompts user for a file path and returns a list of words."""
    print("Enter a path to a text file with each word on a different line.")
    print("e.g. C:\\Users\\nwau2\\Downloads\\wordbank.txt")
    path = input("Enter here: ")
    while True:
        try:
            with open(path, 'r') as f:
                wordbank = f.read().split('\n')
            for w in wordbank:
                if not w.isalpha():
                    print("Your text file does not follow the requested format.")
                    path = input("Please enter another text file: ")
                    break
            else:
                return [w.lower() for w in wordbank]
        except Exception:
            print("This is not a valid path to a text file.")
            path = input("Please enter another text file: ")

# record class with methods for scoring
class record:
    def __init__(self):
        """sig: None -> None
        Initializes all scoring and tally counters."""
        self.tScore = 0
        self.tWrong = 0
        self.tCorrect = 0
        self.tTime = 0
        self.tally = {}

    def cLetter(self, guess, t):
        """sig: (str, float) -> float
        Calculates and updates score for a correct letter, returns points earned."""
        letter_freq = {
            'e':12.02,'t':9.10,'a':8.12,'o':7.68,'i':7.31,'n':6.95,'s':6.28,
            'r':6.02,'h':5.92,'d':4.32,'l':3.98,'u':2.88,'c':2.71,'m':2.61,
            'f':2.30,'y':2.11,'w':2.09,'g':2.03,'p':1.82,'b':1.49,'v':1.11,
            'k':0.69,'x':0.17,'q':0.11,'j':0.10,'z':0.07
        }
        max_f = max(letter_freq.values())
        diff = max_f - letter_freq[guess] + 1
        points = t + 10 * diff
        self.tScore += points
        self.tTime  += t
        self.tally[guess] = self.tally.get(guess, 0) + 1
        return points

    def cWord(self, word):
        """sig: list[str] -> None
        Updates score for guessing the entire word correctly."""
        self.tScore += 100 + len(word)
        self.tCorrect += 1

    def wLetter(self):
        """sig: None -> None
        Deducts points for an incorrect letter guess."""
        self.tScore -= 10
        self.tWrong += 1

    def __str__(self):
        """sig: None -> str
        Returns a formatted string report of the current record."""
        lines = [
            "Record Report:",
            f"Rounds = {self.tCorrect + 1}",
            f"Total Score = {int(round(self.tScore))}",
            f"Total Wrong Letters = {self.tWrong}",
            f"Total Correct Words = {self.tCorrect}",
            f"Total Remaining Time = {int(round(self.tTime))}",
            "Distribution of Correct Letters:"
        ]
        for L, c in self.tally.items():
            lines.append(f"{L}: {c}")
        return "\n".join(lines)

# select and mask word
def select_word(wordbank):
    """sig: list[str] -> list[str]
    Removes and returns a random word as a list of characters."""
    w = wordbank.pop(random.randrange(len(wordbank)))
    return list(w)

def setup_secret(word):
    """sig: list[str] -> list[str]
    Returns a list of underscores matching the word length."""
    return ["_"] * len(word)

# initialize Pygame
pygame.init()
width, height = 600, 600
background_color = (225, 225, 225)
black = (0, 0, 0)
screen = pygame.display.set_mode((width, height))
frame_clock = pygame.time.Clock()

# hangman drawing parameters
scale = 0.6
base_y = int(height * 2/3)
origin_x = width // 2
rope_top_y = 100
rope_len = 50
rope_bot_y = rope_top_y + rope_len
head_r = int(25 * scale)
head_c = (origin_x, rope_bot_y + head_r)
body_len = int(105 * scale)
neck_y = head_c[1] + head_r
arm_dx, arm_dy = int(60 * scale), int(40 * scale)
leg_dx, leg_dy = int(50 * scale), int(60 * scale)
hip_y = neck_y + body_len

# keyboard layout
top_kb = base_y
cols, rows = 13, 2
mgn_x, mgn_y = 30, 8
spc_x, spc_y = 4, 4
key_w = (width - 2 * mgn_x - (cols - 1) * spc_x) // cols
key_h = (height - top_kb - 2 * mgn_y - (rows - 1) * spc_y) // rows
letters = [chr(ord('A') + i) for i in range(26)]
letter_rects = {}
clicked = set()
font_small = pygame.font.SysFont(None, 28)
font_med = pygame.font.SysFont(None, 32)
for i, L in enumerate(letters):
    r, c = divmod(i, cols)
    x = mgn_x + c * (key_w + spc_x)
    y = top_kb + mgn_y + r * (key_h + spc_y)
    letter_rects[L] = pygame.Rect(x, y, key_w, key_h)

# end-of-game buttons
btn_w, btn_h = 160, 40
btn_play = pygame.Rect(width // 2 - btn_w - 10, height // 2 + 80, btn_w, btn_h)
btn_quit = pygame.Rect(width // 2 + 10, height // 2 + 80, btn_w, btn_h)

# drawing functions
def draw_gallow(s):
    """sig: Surface -> None
    Draws the hangman gallows structure."""
    pygame.draw.line(s, black, (100, base_y), (500, base_y), 8)
    pygame.draw.line(s, black, (200, base_y), (200, rope_top_y), 8)
    pygame.draw.line(s, black, (200, rope_top_y), (origin_x, rope_top_y), 8)
    pygame.draw.line(s, black, (origin_x, rope_top_y), (origin_x, rope_bot_y), 4)
def draw_head(s):
    """sig: Surface -> None
    Draws the hangman's head circle."""
    pygame.draw.circle(s, black, head_c, head_r, 4)
def draw_body(s):
    """sig: Surface -> None
    Draws the hangman's body line."""
    pygame.draw.line(s, black, (origin_x, neck_y), (origin_x, neck_y + body_len), 4)
def draw_Larm(s):
    """sig: Surface -> None
    Draws the hangman's left arm."""
    pygame.draw.line(s, black, (origin_x, neck_y), (origin_x - arm_dx, neck_y + arm_dy), 4)
def draw_Rarm(s):
    """sig: Surface -> None
    Draws the hangman's right arm."""
    pygame.draw.line(s, black, (origin_x, neck_y), (origin_x + arm_dx, neck_y + arm_dy), 4)
def draw_Lleg(s):
    """sig: Surface -> None
    Draws the hangman's left leg."""
    pygame.draw.line(s, black, (origin_x, hip_y), (origin_x - leg_dx, hip_y + leg_dy), 4)
def draw_Rleg(s):
    """sig: Surface -> None
    Draws the hangman's right leg."""
    pygame.draw.line(s, black, (origin_x, hip_y), (origin_x + leg_dx, hip_y + leg_dy), 4)

draw_steps = [None, draw_gallow, draw_head, draw_body, draw_Larm, draw_Rarm, draw_Lleg, draw_Rleg]

def draw_hangman(s, stage):
    """sig: (Surface, int) -> None
    Draws hangman parts up to the specified stage."""
    if stage >= 1:
        draw_steps[1](s)
    for st in range(2, min(stage, len(draw_steps) - 1) + 1):
        draw_steps[st](s)
        
def draw_keyboard(s):
    """sig: Surface -> None
    Renders the on-screen keyboard rectangles and letters."""
    for L, rect in letter_rects.items():
        clr = (190,190,190) if L in clicked else (245,245,245)
        pygame.draw.rect(s, clr, rect, border_radius=6)
        pygame.draw.rect(s, black, rect, 2, border_radius=6)
        txt = font_small.render(L, True, black) #render creates a new surface with a given string and displays it
        tw, th = txt.get_size()
        s.blit(txt, (rect.x + (rect.w - tw)//2, rect.y + (rect.h - th)//2)) #blit is short for block transfer which basically draws images

# main function
def main():
    """sig: None -> None
    Executes the main game loop, handling rounds and end menus."""
    pygame.display.set_caption("Hangman")
    running = True
    new_game = True
    first_game = True
    while running:
        # when prompting for a new bank, clear to black
        if new_game:
            screen.fill(black)
            pygame.display.flip() #flip updates the entire screen
            if first_game:    
                wordbank = get_wordbank()
            R = record()
            new_game = False
        # start a round
        try:
            word = select_word(wordbank)
        except Exception: #if the wordbank list is now empty
            print("Your wordbank is out of words!")
            wordbank = get_wordbank()
            word = select_word(wordbank)
        secret = setup_secret(word)
        clicked.clear()
        nwrong = 0
        stage = 0
        msg = "Guess the word!"
        guess_start = pygame.time.get_ticks() #get_ticks gives the amount of time in ms since pygame.innit()
        time_limit = 10000
        game_over = False
        won = False
        # round loop
        while not game_over:
            now = pygame.time.get_ticks()
            remain = max(0, time_limit - (now - guess_start))
            if remain == 0:
                R.wLetter(); nwrong += 1; stage = min(nwrong, 7)
                msg = f"Time's up! -10 pts; {7-nwrong} left."
                guess_start = now
            screen.fill(background_color)
            draw_hangman(screen, stage)
            draw_keyboard(screen)
            screen.blit(font_med.render(" ".join(secret).upper(), True, (20,20,20)), (20,20))
            screen.blit(font_med.render(f"Score: {int(round(R.tScore))}", True, (30,30,30)), (400,20))
            screen.blit(font_med.render(f"Tries left: {7-nwrong}", True, (30,30,30)), (400,60))
            screen.blit(font_med.render(f"Time: {int(remain/1000)}s", True, (200,0,0)), (400,100))
            screen.blit(font_med.render(msg, True, (0,0,100)), (20,60))
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    mx, my = ev.pos
                    for L, rect in letter_rects.items():
                        if rect.collidepoint(mx, my) and L not in clicked: #collidepoint is a condition that sets true when its object gets clicked on by the computer mouse
                            guess = L.lower(); clicked.add(L)
                            dt = (now - guess_start)/1000; guess_start = now
                            if guess in word:
                                pts = R.cLetter(guess, dt)
                                for i, ch in enumerate(word):
                                    if ch == guess: secret[i] = guess
                                msg = f"Correct! +{int(round(pts))} pts; {7-nwrong} left."
                            else:
                                R.wLetter(); nwrong += 1; stage = min(nwrong,7)
                                msg = f"Wrong! -10 pts; {7-nwrong} left."
                            break
            if "_" not in secret:
                R.cWord(word); msg = "You win!"; game_over = True; won = True
            elif nwrong >= 7:
                msg = f"You lose! Word was: {''.join(word)}"; game_over = True
            pygame.display.flip(); frame_clock.tick(30)
        # final redraw & pause
        screen.fill(background_color)
        draw_hangman(screen, stage)
        draw_keyboard(screen)
        screen.blit(font_med.render(" ".join(secret).upper(), True, (20,20,20)), (20,20))
        screen.blit(font_med.render(f"Score: {int(round(R.tScore))}", True, (30,30,30)), (400,20))
        screen.blit(font_med.render(f"Tries left: {7-nwrong}", True, (30,30,30)), (400,60))
        screen.blit(font_med.render(msg, True, (200,0,0)), (20,60))
        pygame.display.flip(); pygame.time.delay(3000)
        # record + continue/play again menu
        lines = str(R).split("\n"); hdr = lines[:6]; lbl = lines[6]; dist = lines[7:]
        wait = True
        while wait:
            screen.fill(background_color)
            for i, line in enumerate(hdr):
                t = font_med.render(line, True, (30,30,30)); tw, th = t.get_size()
                screen.blit(t, ((width-tw)//2, 50 + i*(th+5)))
            t = font_med.render(lbl, True, (30,30,30)); lw, lh = t.get_size()
            screen.blit(t, ((width-lw)//2, 55 + len(hdr)*(lh+5)))
            half = (len(dist) + 1)//2
            def rrow(row, y):
                txt = font_small.render("   ".join(row), True, (50,50,50))
                tw = txt.get_size()[0]
                screen.blit(txt, ((width - tw)//2, y))
            y0 = 50 + (len(hdr)+1)*(lh+5) + 30
            rrow(dist[:half], y0)
            rrow(dist[half:], y0 + font_small.get_height() + 5)
            pygame.draw.rect(screen, (180,240,180), btn_play, border_radius=8)
            pygame.draw.rect(screen, (240,180,180), btn_quit, border_radius=8)           
            label = "Continue" if won else "Play Again"
            pt = font_med.render(label, True, (0,100,0))
            qt = font_med.render("Quit", True, (100,0,0))
            screen.blit(pt, (btn_play.x + (btn_w - pt.get_width())//2,
                             btn_play.y + (btn_h - pt.get_height())//2))
            screen.blit(qt, (btn_quit.x + (btn_w - qt.get_width())//2,
                             btn_quit.y + (btn_h - qt.get_height())//2))
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if btn_play.collidepoint(ev.pos):
                        wait = False; new_game = not won; first_game = False
                    elif btn_quit.collidepoint(ev.pos):
                        pygame.quit(); sys.exit()
            pygame.display.flip(); frame_clock.tick(30)
    pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()
