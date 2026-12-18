# ============================================================
#  Personne 3 — Interface graphique (Pygame)
# ============================================================

import pygame
import sys
import math
import threading

from connect_four_board import (
    ConnectFourBoard,
    ROWS, COLS, EMPTY, PLAYER1, PLAYER2
)
from ai_engine import (
    MinimaxAlphaBetaPruning,
    HEURISTIC_AGGRESSIVE,
    HEURISTIC_DEFENSIVE,
)

# ============================================================
#  CONSTANTES GRAPHIQUES
# ============================================================
SQUARESIZE = 100
RADIUS = SQUARESIZE // 2 - 8

WIDTH = COLS * SQUARESIZE
HEIGHT = (ROWS + 1) * SQUARESIZE
SIZE = (WIDTH, HEIGHT)

BLUE_BOARD = (30, 60, 180)
BLUE_DARK  = (20, 40, 130)
BG_COLOR   = (240, 240, 245)
RED        = (220, 50, 50)
YELLOW     = (245, 200, 40)
WHITE      = (255, 255, 255)
BLACK      = (20, 20, 20)

pygame.init()
FONT_SMALL = pygame.font.SysFont("arial", 20)
FONT_BIG   = pygame.font.SysFont("arial", 56, bold=True)


# ============================================================
#  CLASSE PRINCIPALE
# ============================================================
class ConnectFourGUI:
    def __init__(self, mode="human_vs_ai", depth_ai=4,
                 heuristic_ai1=None, heuristic_ai2=None):
        self.screen = pygame.display.set_mode(SIZE)
        pygame.display.set_caption("Connect Four — Master 1 VC")
        self.clock = pygame.time.Clock()

        self.mode = mode
        self.depth_ai = depth_ai
        self.heuristic_ai1 = heuristic_ai1 or HEURISTIC_AGGRESSIVE
        self.heuristic_ai2 = heuristic_ai2 or HEURISTIC_DEFENSIVE

        self.board = ConnectFourBoard()
        self.current_piece = PLAYER1
        self.game_over = False
        self.winner = None
        self.ai_thinking = False

        # Résultat IA (rempli dans le thread, consommé dans la boucle)
        self._ai_result = None

        # Animation
        self.falling = None
        self.fall_speed = 40
        self.hover_col = None

        # Compteur de pièces pour détecter un coup joué
        self._last_count = 0

    # --------------------------------------------------------
    def pixel_to_col(self, x):
        if 0 <= x < WIDTH:
            return x // SQUARESIZE
        return None

    # --------------------------------------------------------
    def draw_board(self):
        self.screen.fill(BG_COLOR)

        board_y = SQUARESIZE
        pygame.draw.rect(self.screen, BLUE_BOARD,
                         (0, board_y, WIDTH, ROWS * SQUARESIZE))
        pygame.draw.rect(self.screen, BLUE_DARK,
                         (0, board_y, WIDTH, ROWS * SQUARESIZE), 6)

        for r in range(ROWS):
            for c in range(COLS):
                cx = c * SQUARESIZE + SQUARESIZE // 2
                cy = (r + 1) * SQUARESIZE + SQUARESIZE // 2
                cell = self.board.board[r][c]

                if cell == EMPTY:
                    color = WHITE
                elif cell == PLAYER1:
                    color = RED
                else:
                    color = YELLOW

                pygame.draw.circle(self.screen, color, (cx, cy), RADIUS)

        # Surbrillance de la colonne survolée
        if (self.hover_col is not None and not self.game_over
                and not self.ai_thinking and self.falling is None):
            cx = self.hover_col * SQUARESIZE + SQUARESIZE // 2
            cy = SQUARESIZE // 2
            color = RED if self.current_piece == PLAYER1 else YELLOW
            pygame.draw.circle(self.screen, color, (cx, cy), RADIUS, 4)

    # --------------------------------------------------------
    def draw_falling_piece(self):
        if self.falling is None:
            return

        col = self.falling["col"]
        target_row = self.falling["row"]
        piece = self.falling["piece"]
        y = self.falling["y"]

        cx = col * SQUARESIZE + SQUARESIZE // 2
        target_y = (target_row + 1) * SQUARESIZE + SQUARESIZE // 2
        color = RED if piece == PLAYER1 else YELLOW

        pygame.draw.circle(self.screen, color, (cx, int(y)), RADIUS)

        self.falling["y"] += self.fall_speed
        if self.falling["y"] >= target_y:
            self.falling = None

    # --------------------------------------------------------
    def draw_end_overlay(self):
        if not self.game_over:
            return

        overlay = pygame.Surface(SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        self.screen.blit(overlay, (0, 0))

        if self.winner == 0:
            text, color = "MATCH NUL !", WHITE
        elif self.winner == PLAYER1:
            text, color = "VICTOIRE ROUGE !", RED
        else:
            text, color = "VICTOIRE JAUNE !", YELLOW

        surf = FONT_BIG.render(text, True, color)
        self.screen.blit(surf,
                         surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))

        restart = FONT_SMALL.render("Appuyez sur R pour rejouer", True, WHITE)
        self.screen.blit(restart,
                         restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40)))

    # --------------------------------------------------------
    def draw_turn_indicator(self):
        if self.game_over:
            return

        if self.ai_thinking:
            msg = "IA réfléchit..."
        elif self.mode == "human_vs_ai":
            msg = "Votre tour (ROUGE)" if self.current_piece == PLAYER1 else "IA (JAUNE)"
        else:
            msg = "IA 1 (ROUGE)" if self.current_piece == PLAYER1 else "IA 2 (JAUNE)"

        surf = FONT_SMALL.render(msg, True, BLACK)
        self.screen.blit(surf, (10, 10))

    # --------------------------------------------------------
    def apply_move_with_animation(self, col, piece):
        row = self.board.get_next_open_row(col)
        if row is None:
            return
        self.board.makeMove(row, col, piece)
        self.falling = {
            "col": col,
            "row": row,
            "piece": piece,
            "y": SQUARESIZE // 2
        }

    # --------------------------------------------------------
    def check_end(self):
        if self.board.win(PLAYER1):
            self.game_over = True
            self.winner = PLAYER1
        elif self.board.win(PLAYER2):
            self.game_over = True
            self.winner = PLAYER2
        elif len(self.board.getPossibleMoves()) == 0:
            self.game_over = True
            self.winner = 0

    # --------------------------------------------------------
    def reset_game(self):
        self.board = ConnectFourBoard()
        self.current_piece = PLAYER1
        self.game_over = False
        self.winner = None
        self.falling = None
        self.ai_thinking = False
        self._ai_result = None
        self._last_count = 0

    # --------------------------------------------------------
    def _ai_thread(self, piece, depth, weights):
        board_copy = self.board.copy()
        col, _ = MinimaxAlphaBetaPruning(
            board_copy, depth, -math.inf, math.inf, True, piece, weights
        )
        self._ai_result = col
        self.ai_thinking = False

    # --------------------------------------------------------
    def _is_ai_turn(self):
        if self.mode == "human_vs_ai":
            return self.current_piece == PLAYER2
        return True

    # --------------------------------------------------------
    def run(self):
        running = True

        while running:
            # ---------- ÉVÉNEMENTS ----------
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.MOUSEMOTION:
                    if (not self.game_over and not self.ai_thinking
                            and self.falling is None):
                        self.hover_col = self.pixel_to_col(event.pos[0])
                    else:
                        self.hover_col = None

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and self.game_over:
                        self.reset_game()

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if (self.game_over or self.ai_thinking
                            or self.falling is not None):
                        continue
                    if (self.mode == "human_vs_ai"
                            and self.current_piece == PLAYER1):
                        col = self.pixel_to_col(event.pos[0])
                        if col is not None and self.board.is_valid_move(col):
                            self.apply_move_with_animation(col, PLAYER1)

            # ---------- FIN DE CHUTE → CHECK + CHANGEMENT DE TOUR ----------
            if self.falling is None and not self.game_over:
                count = sum(1 for r in self.board.board for c in r if c != EMPTY)
                if count != self._last_count:
                    self._last_count = count
                    self.check_end()
                    if not self.game_over:
                        self.current_piece = (
                            PLAYER2 if self.current_piece == PLAYER1 else PLAYER1
                        )

            # ---------- TOUR IA ----------
            if (not self.game_over and self.falling is None
                    and not self.ai_thinking and self._is_ai_turn()):

                piece = self.current_piece
                if self.mode == "human_vs_ai":
                    weights = self.heuristic_ai2
                else:
                    weights = (self.heuristic_ai1 if piece == PLAYER1
                               else self.heuristic_ai2)

                self.ai_thinking = True
                self._ai_result = None
                threading.Thread(
                    target=self._ai_thread,
                    args=(piece, self.depth_ai, weights),
                    daemon=True
                ).start()

            # ---------- CONSOMMER RÉSULTAT IA ----------
            if self._ai_result is not None and not self.ai_thinking:
                col = self._ai_result
                self._ai_result = None
                if col is not None and self.board.is_valid_move(col):
                    self.apply_move_with_animation(col, self.current_piece)

            # ---------- DESSIN ----------
            self.draw_board()
            self.draw_falling_piece()
            self.draw_turn_indicator()
            self.draw_end_overlay()

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()
        