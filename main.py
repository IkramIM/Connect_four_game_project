# ============================================================
#  Personne 3 — Menu graphique + lancement
# ============================================================

import sys
import pygame

from gui import (
    ConnectFourGUI,
    WIDTH, HEIGHT, BG_COLOR, BLUE_BOARD,
    WHITE, BLACK, RED, YELLOW
)
from ai_engine import HEURISTIC_AGGRESSIVE, HEURISTIC_DEFENSIVE


# ============================================================
#  MENU GRAPHIQUE
# ============================================================
def show_menu():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect Four — Menu")
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont("arial", 52, bold=True)
    font_btn   = pygame.font.SysFont("arial", 26, bold=True)
    font_small = pygame.font.SysFont("arial", 18)

    btn_human = pygame.Rect(WIDTH // 2 - 200, 260, 400, 70)
    btn_ai    = pygame.Rect(WIDTH // 2 - 200, 360, 400, 70)
    btn_quit  = pygame.Rect(WIDTH // 2 - 200, 460, 400, 70)

    depth = 4

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if btn_human.collidepoint(event.pos):
                    return "human_vs_ai", depth
                if btn_ai.collidepoint(event.pos):
                    return "ai_vs_ai", depth
                if btn_quit.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3,
                                 pygame.K_4, pygame.K_5, pygame.K_6):
                    depth = event.key - pygame.K_0

        screen.fill(BG_COLOR)

        title = font_title.render("CONNECT FOUR", True, BLUE_BOARD)
        screen.blit(title,
                    title.get_rect(center=(WIDTH // 2, 100)))

        subtitle = font_small.render(
            "Master 1 — Visual Computing — 2026/2027", True, BLACK
        )
        screen.blit(subtitle,
                    subtitle.get_rect(center=(WIDTH // 2, 160)))

        for rect, label, color in [
            (btn_human, "Humain vs IA", BLUE_BOARD),
            (btn_ai,    "IA 1 vs IA 2", BLUE_BOARD),
            (btn_quit,  "Quitter", (200, 60, 60)),
        ]:
            pygame.draw.rect(screen, color, rect, border_radius=14)
            text = font_btn.render(label, True, WHITE)
            screen.blit(text, text.get_rect(center=rect.center))

        depth_txt = font_small.render(
            f"Profondeur IA : {depth}  (touches 1-6 pour modifier)",
            True, BLACK
        )
        screen.blit(depth_txt,
                    depth_txt.get_rect(center=(WIDTH // 2, 580)))

        pygame.draw.circle(screen, RED, (WIDTH // 2 - 40, 200), 18)
        pygame.draw.circle(screen, YELLOW, (WIDTH // 2 + 40, 200), 18)

        pygame.display.flip()
        clock.tick(60)


# ============================================================
#  MAIN
# ============================================================
def main():
    mode, depth = show_menu()

    if mode == "human_vs_ai":
        gui = ConnectFourGUI(
            mode="human_vs_ai",
            depth_ai=depth,
            heuristic_ai2=HEURISTIC_DEFENSIVE
        )
    else:
        gui = ConnectFourGUI(
            mode="ai_vs_ai",
            depth_ai=depth,
            heuristic_ai1=HEURISTIC_AGGRESSIVE,
            heuristic_ai2=HEURISTIC_DEFENSIVE
        )

    gui.run()


if __name__ == "__main__":
    main()
    