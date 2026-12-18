# ============================================================
#  Personne 1 — Moteur de jeu
# ============================================================

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER1 = 1
PLAYER2 = 2


class ConnectFourBoard:

    ROWS = ROWS
    COLS = COLS

    def __init__(self):
        self.board = [[EMPTY for _ in range(self.COLS)]
                      for _ in range(self.ROWS)]

    def is_valid_move(self, col):
        if col < 0 or col >= self.COLS:
            return False
        return self.board[0][col] == EMPTY

    def getPossibleMoves(self):
        return [c for c in range(self.COLS) if self.is_valid_move(c)]

    def get_next_open_row(self, col):
        for row in range(self.ROWS - 1, -1, -1):
            if self.board[row][col] == EMPTY:
                return row
        return None

    def makeMove(self, row, col, piece):
        if piece not in (PLAYER1, PLAYER2):
            return False
        if not self.is_valid_move(col):
            return False
        next_row = self.get_next_open_row(col)
        if row != next_row:
            return False
        self.board[row][col] = piece
        return True

    def win(self, piece):
        # Horizontal
        for row in range(self.ROWS):
            for col in range(self.COLS - 3):
                if all(self.board[row][col + i] == piece for i in range(4)):
                    return True

        # Vertical
        for row in range(self.ROWS - 3):
            for col in range(self.COLS):
                if all(self.board[row + i][col] == piece for i in range(4)):
                    return True

        # Diagonale \
        for row in range(self.ROWS - 3):
            for col in range(self.COLS - 3):
                if all(self.board[row + i][col + i] == piece for i in range(4)):
                    return True

        # Diagonale /
        for row in range(3, self.ROWS):
            for col in range(self.COLS - 3):
                if all(self.board[row - i][col + i] == piece for i in range(4)):
                    return True

        return False

    def gameOver(self):
        if self.win(PLAYER1) or self.win(PLAYER2):
            return True
        if len(self.getPossibleMoves()) == 0:
            return True
        return False

    def copy(self):
        new_board = ConnectFourBoard()
        new_board.board = [row[:] for row in self.board]
        return new_board

    def clone(self):
        return self.copy()

    def print_board(self):
        for row in self.board:
            print("|", end=" ")
            for cell in row:
                print(cell, end=" | ")
            print()
        print("-----------------------------")
        print("  0   1   2   3   4   5   6")
        