import pygame
import chess
import sys
import random

pygame.init()
pygame.mixer.init()

WIDTH = 640
ROWS = 8
SQUARE = WIDTH // ROWS

screen = pygame.display.set_mode((WIDTH, WIDTH+60))
pygame.display.set_caption("Python Chess")

font = pygame.font.SysFont("arial",32)

board = chess.Board()
last_move = None
selected_square = None

move_sound = pygame.mixer.Sound("assets/move.wav")

# Load pieces
pieces = {}
names = ["wp","wr","wn","wb","wq","wk","bp","br","bn","bb","bq","bk"]

for name in names:
    img = pygame.image.load(f"assets/{name}.png")
    pieces[name] = pygame.transform.scale(img,(SQUARE,SQUARE))

clock = pygame.time.Clock()


def draw_board():

    colors = [(240,217,181),(181,136,99)]

    for row in range(8):
        for col in range(8):

            color = colors[(row+col)%2]

            pygame.draw.rect(
                screen,
                color,
                (col*SQUARE,row*SQUARE,SQUARE,SQUARE)
            )


def highlight_last():

    if last_move:

        for sq in [last_move.from_square,last_move.to_square]:

            col = chess.square_file(sq)
            row = 7 - chess.square_rank(sq)

            pygame.draw.rect(
                screen,
                (246,246,105),
                (col*SQUARE,row*SQUARE,SQUARE,SQUARE)
            )


def highlight_selected():

    if selected_square is None:
        return

    col = chess.square_file(selected_square)
    row = 7 - chess.square_rank(selected_square)

    pygame.draw.rect(
        screen,
        (0,255,0),
        (col*SQUARE,row*SQUARE,SQUARE,SQUARE),
        4
    )


def highlight_moves():

    if selected_square is None:
        return

    for move in board.legal_moves:

        if move.from_square == selected_square:

            col = chess.square_file(move.to_square)
            row = 7 - chess.square_rank(move.to_square)

            pygame.draw.circle(
                screen,
                (0,200,0),
                (col*SQUARE+SQUARE//2,row*SQUARE+SQUARE//2),
                10
            )


def draw_pieces():

    for sq in chess.SQUARES:

        piece = board.piece_at(sq)

        if piece:

            col = chess.square_file(sq)
            row = 7 - chess.square_rank(sq)

            key = piece.symbol().lower()

            if piece.color:
                key="w"+key
            else:
                key="b"+key

            screen.blit(pieces[key],(col*SQUARE,row*SQUARE))


def ai_move():

    if board.turn == chess.BLACK:

        moves = list(board.legal_moves)

        if moves:

            move = random.choice(moves)
            board.push(move)

            return move


def show_message(text):

    popup = pygame.Surface((400,120))
    popup.fill((40,40,40))

    msg = font.render(text,True,(255,255,255))

    popup.blit(msg,(100,40))

    screen.blit(popup,(120,260))
    pygame.display.update()

    pygame.time.wait(2500)


def draw_ui():

    pygame.draw.rect(screen,(50,50,50),(0,640,640,60))

    text = "White Turn" if board.turn else "Black Turn"
    msg = font.render(text,True,(255,255,255))

    screen.blit(msg,(20,650))

    restart = font.render("Restart",True,(255,255,255))
    screen.blit(restart,(500,650))


def restart_game():

    global board,last_move

    board = chess.Board()
    last_move = None


running=True

while running:

    draw_board()
    highlight_last()
    highlight_selected()
    highlight_moves()
    draw_pieces()
    draw_ui()

    pygame.display.update()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running=False

        if event.type == pygame.MOUSEBUTTONDOWN:

            x,y = pygame.mouse.get_pos()

            if y > 640:

                if x > 500:
                    restart_game()

            else:

                col = x//SQUARE
                row = y//SQUARE

                square = chess.square(col,7-row)

                if selected_square is None:

                    piece = board.piece_at(square)

                    if piece and piece.color==board.turn:
                        selected_square = square

                else:

                    move = chess.Move(selected_square,square)

                    if move in board.legal_moves:

                        board.push(move)
                        move_sound.play()

                        last_move = move

                        ai = ai_move()

                        if ai:
                            last_move = ai

                        if board.is_checkmate():

                            show_message("Checkmate!")
                            restart_game()

                        elif board.is_check():

                            print("Check!")

                    selected_square=None

    clock.tick(60)

pygame.quit()
sys.exit()