import math
import random
from connect_four_board import ConnectFourBoard

ROWS = ConnectFourBoard.ROWS
COLS = ConnectFourBoard.COLS
EMPTY = 0
PLAYER1 = 1
PLAYER2 = 2
WINDOW_LENGTH = 4


def MinimaxAlphaBetaPruning(board, depth, alpha, beta, maximizingPlayer, piece):
    opponent = PLAYER2 if piece == PLAYER1 else PLAYER1

    if board.win(piece):
        return (None, 100000000000000)
    elif board.win(opponent):
        return (None, -100000000000000)
    elif len(board.getPossibleMoves()) == 0:
        return (None, 0)
    elif depth == 0:
        return (None, heuristicEval(board, piece))

    if maximizingPlayer:
        value = -math.inf
        best_col = random.choice(board.getPossibleMoves())

        for col in board.getPossibleMoves():
            board_copy = board.copy()
            row = board_copy.get_next_open_row(col)
            board_copy.makeMove(row, col, piece)

            _, new_score = MinimaxAlphaBetaPruning(
                board_copy, depth - 1, alpha, beta, False, piece
            )

            if new_score > value:
                value = new_score
                best_col = col

            alpha = max(alpha, value)
            if alpha >= beta:
                break

        return best_col, value

    else:
        value = math.inf
        best_col = random.choice(board.getPossibleMoves())

        for col in board.getPossibleMoves():
            board_copy = board.copy()
            row = board_copy.get_next_open_row(col)
            board_copy.makeMove(row, col, opponent)

            _, new_score = MinimaxAlphaBetaPruning(
                board_copy, depth - 1, alpha, beta, True, piece
            )

            if new_score < value:
                value = new_score
                best_col = col

            beta = min(beta, value)
            if alpha >= beta:
                break

        return best_col, value


def computerTurn(board, piece, depth=4):
    col, _ = MinimaxAlphaBetaPruning(
        board, depth, -math.inf, math.inf, True, piece
    )
    if col is not None:
        row = board.get_next_open_row(col)
        board.makeMove(row, col, piece)
        return col
    return None


def evaluate_window(window, piece):
    score = 0
    opponent = PLAYER2 if piece == PLAYER1 else PLAYER1

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 2

    if window.count(opponent) == 3 and window.count(EMPTY) == 1:
        score -= 4

    return score


def heuristicEval(board, piece):
    score = 0

    center_array = [board.board[r][COLS // 2] for r in range(ROWS)]
    score += center_array.count(piece) * 3

    for r in range(ROWS):
        row_array = board.board[r]
        for c in range(COLS - 3):
            window = row_array[c:c + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    for c in range(COLS):
        col_array = [board.board[r][c] for r in range(ROWS)]
        for r in range(ROWS - 3):
            window = col_array[r:r + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board.board[r + i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board.board[r + 3 - i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    return score