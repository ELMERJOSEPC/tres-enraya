"""
TRES EN RAYA - Implementación con algoritmo Minimax
====================================================
Métodos implementados:
  - Player(state)   → Determina qué jugador tiene el turno
  - Actions(state)  → Retorna las acciones posibles
  - Result(state, action) → Retorna el nuevo estado tras una acción
  - Terminal(state) → Indica si el juego terminó
  - Utility(state)  → Retorna el valor utilitario del estado terminal
  - Minimax(state)  → Elige la mejor acción para la IA
"""

import tkinter as tk
from tkinter import messagebox
import math
import copy
import time

# ──────────────────────────────────────────────
# CONSTANTES
# ──────────────────────────────────────────────
X = "X"
O = "O"
EMPTY = None
EMPTY_BOARD = [[EMPTY] * 3 for _ in range(3)]


# ══════════════════════════════════════════════
#  LÓGICA DEL JUEGO  (Minimax API)
# ══════════════════════════════════════════════

def Player(state: list) -> str:
    """
    Determina qué jugador le toca mover.
    X siempre empieza. Si el número de X == O → turno de X, si hay más X → turno de O.
    """
    x_count = sum(row.count(X) for row in state)
    o_count = sum(row.count(O) for row in state)
    return X if x_count == o_count else O


def Actions(state: list) -> list:
    """
    Retorna el conjunto de acciones posibles: celdas vacías como tuplas (fila, col).
    """
    return [(r, c) for r in range(3) for c in range(3) if state[r][c] is EMPTY]


def Result(state: list, action: tuple) -> list:
    """
    Retorna el nuevo tablero resultante de aplicar 'action' en 'state'.
    No modifica el estado original.
    """
    r, c = action
    if state[r][c] is not EMPTY:
        raise ValueError("Acción inválida: la celda ya está ocupada.")
    new_state = copy.deepcopy(state)
    new_state[r][c] = Player(state)
    return new_state


def Winner(state: list):
    """Retorna el ganador (X u O) o None si no hay ganador aún."""
    lines = []
    # Filas y columnas
    for i in range(3):
        lines.append([state[i][0], state[i][1], state[i][2]])
        lines.append([state[0][i], state[1][i], state[2][i]])
    # Diagonales
    lines.append([state[0][0], state[1][1], state[2][2]])
    lines.append([state[0][2], state[1][1], state[2][0]])

    for line in lines:
        if line[0] is not None and line[0] == line[1] == line[2]:
            return line[0]
    return None


def Terminal(state: list) -> bool:
    """
    Retorna True si el juego terminó:
    hay un ganador o no quedan celdas vacías (empate).
    """
    if Winner(state) is not None:
        return True
    return len(Actions(state)) == 0


def Utility(state: list) -> int:
    """
    Retorna el valor utilitario de un estado terminal:
      +1  si X ganó
      -1  si O ganó
       0  si es empate
    """
    w = Winner(state)
    if w == X:
        return 1
    elif w == O:
        return -1
    return 0


# ══════════════════════════════════════════════
#  ALGORITMO MINIMAX
# ══════════════════════════════════════════════

def Minimax(state: list) -> tuple | None:
    """
    Retorna la acción óptima para el jugador actual usando Minimax.
    X maximiza, O minimiza.
    Retorna None si el estado es terminal.
    """
    if Terminal(state):
        return None

    current = Player(state)

    if current == X:
        best_val = -math.inf
        best_action = None
        for action in Actions(state):
            val = _min_value(Result(state, action))
            if val > best_val:
                best_val = val
                best_action = action
        return best_action
    else:
        best_val = math.inf
        best_action = None
        for action in Actions(state):
            val = _max_value(Result(state, action))
            if val < best_val:
                best_val = val
                best_action = action
        return best_action


def _max_value(state: list) -> int:
    """Función auxiliar MAX del Minimax."""
    if Terminal(state):
        return Utility(state)
    v = -math.inf
    for action in Actions(state):
        v = max(v, _min_value(Result(state, action)))
    return v


def _min_value(state: list) -> int:
    """Función auxiliar MIN del Minimax."""
    if Terminal(state):
        return Utility(state)
    v = math.inf
    for action in Actions(state):
        v = min(v, _max_value(Result(state, action)))
    return v


# ══════════════════════════════════════════════
#  INTERFAZ GRÁFICA (Tkinter)
# ══════════════════════════════════════════════

PALETTE = {
    "bg":        "#0f0f1a",
    "panel":     "#1a1a2e",
    "cell":      "#16213e",
    "cell_hover":"#1f2b4a",
    "x_color":   "#e94560",
    "o_color":   "#0f9b8e",
    "text":      "#e0e0f0",
    "subtext":   "#7a7aaa",
    "accent":    "#f5a623",
    "win_line":  "#f5a623",
    "border":    "#2a2a4e",
}

FONT_TITLE  = ("Courier New", 26, "bold")
FONT_SYMBOL = ("Courier New", 52, "bold")
FONT_STATUS = ("Courier New", 14)
FONT_BTN    = ("Courier New", 11, "bold")
FONT_SMALL  = ("Courier New", 10)

CELL_SIZE   = 160
PADDING     = 12
BOARD_SIZE  = CELL_SIZE * 3 + PADDING * 4   # ~516


class TresEnRayaApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Tres en Raya — Minimax AI")
        self.root.resizable(False, False)
        self.root.configure(bg=PALETTE["bg"])

        self.state      = copy.deepcopy(EMPTY_BOARD)
        self.human      = X      # El humano juega X
        self.ai         = O      # La IA juega O
        self.game_over  = False
        self.ai_first   = False  # ¿Empieza la IA?

        self._build_ui()
        self._draw_board()

    # ── Construcción de la UI ──────────────────

    def _build_ui(self):
        # Título
        tk.Label(
            self.root, text="TRES EN RAYA",
            font=FONT_TITLE, fg=PALETTE["accent"], bg=PALETTE["bg"]
        ).pack(pady=(20, 4))

        tk.Label(
            self.root, text="Minimax AI  ·  Tú=X  IA=O",
            font=FONT_SMALL, fg=PALETTE["subtext"], bg=PALETTE["bg"]
        ).pack(pady=(0, 10))

        # Estado
        self.status_var = tk.StringVar(value="Tu turno  (X)")
        tk.Label(
            self.root, textvariable=self.status_var,
            font=FONT_STATUS, fg=PALETTE["text"], bg=PALETTE["bg"]
        ).pack(pady=(0, 8))

        # Canvas del tablero
        canvas_size = BOARD_SIZE
        self.canvas = tk.Canvas(
            self.root, width=canvas_size, height=canvas_size,
            bg=PALETTE["bg"], highlightthickness=0
        )
        self.canvas.pack(padx=20)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>",   self._on_hover)

        self._hover_cell = None

        # Botones inferiores
        btn_frame = tk.Frame(self.root, bg=PALETTE["bg"])
        btn_frame.pack(pady=18)

        self._make_btn(btn_frame, "Nueva partida",  self._reset,         PALETTE["x_color"]).pack(side="left", padx=6)
        self._make_btn(btn_frame, "IA empieza",     self._ai_first_move, PALETTE["o_color"]).pack(side="left", padx=6)

        # Panel de info Minimax
        info = tk.Frame(self.root, bg=PALETTE["panel"], bd=0)
        info.pack(pady=(0, 20), padx=20, fill="x")

        tk.Label(
            info,
            text=(
                "Minimax:  Player · Actions · Result · Terminal · Utility\n"
                "X maximiza (+1) · O minimiza (−1) · Empate = 0"
            ),
            font=FONT_SMALL, fg=PALETTE["subtext"], bg=PALETTE["panel"],
            justify="center"
        ).pack(pady=8, padx=10)

    def _make_btn(self, parent, text, cmd, color):
        return tk.Button(
            parent, text=text, command=cmd,
            font=FONT_BTN, fg="#0f0f1a", bg=color,
            activebackground=color, activeforeground="#0f0f1a",
            relief="flat", padx=14, pady=6, cursor="hand2"
        )

    # ── Dibujo ────────────────────────────────

    def _cell_rect(self, r, c):
        """Retorna (x0, y0, x1, y1) de la celda (r, c)."""
        x0 = PADDING + c * (CELL_SIZE + PADDING)
        y0 = PADDING + r * (CELL_SIZE + PADDING)
        return x0, y0, x0 + CELL_SIZE, y0 + CELL_SIZE

    def _draw_board(self):
        self.canvas.delete("all")

        # Fondo del canvas
        self.canvas.create_rectangle(
            0, 0, BOARD_SIZE, BOARD_SIZE,
            fill=PALETTE["bg"], outline=""
        )

        # Celdas
        for r in range(3):
            for c in range(3):
                x0, y0, x1, y1 = self._cell_rect(r, c)
                is_hover = (self._hover_cell == (r, c)
                            and self.state[r][c] is EMPTY
                            and not self.game_over)
                fill = PALETTE["cell_hover"] if is_hover else PALETTE["cell"]
                self.canvas.create_rectangle(
                    x0, y0, x1, y1,
                    fill=fill, outline=PALETTE["border"], width=2,
                    tags=f"cell_{r}_{c}"
                )

                # Símbolo
                val = self.state[r][c]
                if val is not None:
                    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
                    color = PALETTE["x_color"] if val == X else PALETTE["o_color"]
                    self.canvas.create_text(
                        cx, cy, text=val,
                        font=FONT_SYMBOL, fill=color
                    )

        # Línea ganadora (si existe)
        self._draw_win_line()

    def _draw_win_line(self):
        """Dibuja una línea sobre la combinación ganadora."""
        if not Terminal(self.state):
            return
        # Buscar línea ganadora
        combos = []
        for i in range(3):
            combos.append([(i, 0), (i, 1), (i, 2)])   # fila
            combos.append([(0, i), (1, i), (2, i)])   # col
        combos.append([(0, 0), (1, 1), (2, 2)])
        combos.append([(0, 2), (1, 1), (2, 0)])

        for combo in combos:
            vals = [self.state[r][c] for r, c in combo]
            if vals[0] is not None and vals[0] == vals[1] == vals[2]:
                # Centro de primera y última celda
                r0, c0 = combo[0]
                r1, c1 = combo[2]
                x0, y0, x1, y1 = self._cell_rect(r0, c0)
                cx0, cy0 = (x0 + x1) // 2, (y0 + y1) // 2
                x0, y0, x1, y1 = self._cell_rect(r1, c1)
                cx1, cy1 = (x0 + x1) // 2, (y0 + y1) // 2
                self.canvas.create_line(
                    cx0, cy0, cx1, cy1,
                    fill=PALETTE["win_line"], width=6,
                    capstyle="round"
                )
                return

    # ── Interacción ───────────────────────────

    def _on_hover(self, event):
        cell = self._pixel_to_cell(event.x, event.y)
        if cell != self._hover_cell:
            self._hover_cell = cell
            self._draw_board()

    def _on_click(self, event):
        if self.game_over:
            return
        if Player(self.state) != self.human:
            return  # No es el turno humano

        cell = self._pixel_to_cell(event.x, event.y)
        if cell is None:
            return
        r, c = cell
        if self.state[r][c] is not EMPTY:
            return

        self.state = Result(self.state, (r, c))
        self._draw_board()
        self._check_game_over()

        if not self.game_over:
            self.root.after(200, self._ai_move)

    def _pixel_to_cell(self, px, py):
        for r in range(3):
            for c in range(3):
                x0, y0, x1, y1 = self._cell_rect(r, c)
                if x0 <= px <= x1 and y0 <= py <= y1:
                    return (r, c)
        return None

    # ── Turno de la IA ────────────────────────

    def _ai_move(self):
        if self.game_over:
            return
        if Player(self.state) != self.ai:
            return

        self.status_var.set("IA pensando…")
        self.root.update()

        action = Minimax(self.state)
        if action:
            self.state = Result(self.state, action)
        self._draw_board()
        self._check_game_over()

    def _ai_first_move(self):
        """Reinicia y hace que la IA mueva primero."""
        self.state     = copy.deepcopy(EMPTY_BOARD)
        self.game_over = False
        self.human     = O   # ahora el humano es O
        self.ai        = X   # la IA es X
        self.status_var.set("IA empieza (X)  →  tú eres O")
        self._draw_board()
        self.root.after(400, self._ai_move)

    # ── Control del juego ─────────────────────

    def _check_game_over(self):
        if Terminal(self.state):
            self.game_over = True
            self._draw_board()
            w = Winner(self.state)
            if w == self.human:
                self.status_var.set("🎉 ¡Ganaste!  (imposible con Minimax perfecto…)")
            elif w == self.ai:
                self.status_var.set("🤖 La IA ganó.  ¡Inténtalo de nuevo!")
            else:
                self.status_var.set("🤝 ¡Empate!  Buen juego.")
        else:
            turn = Player(self.state)
            if turn == self.human:
                self.status_var.set(f"Tu turno  ({self.human})")
            else:
                self.status_var.set(f"Turno de la IA  ({self.ai})")

    def _reset(self):
        self.state     = copy.deepcopy(EMPTY_BOARD)
        self.game_over = False
        self.human     = X
        self.ai        = O
        self._hover_cell = None
        self.status_var.set("Tu turno  (X)")
        self._draw_board()


# ══════════════════════════════════════════════
#  PUNTO DE ENTRADA
# ══════════════════════════════════════════════

if __name__ == "__main__":
    root = tk.Tk()

    # Icono simple (evita error en sistemas sin icono disponible)
    try:
        root.iconbitmap("")
    except Exception:
        pass

    app = TresEnRayaApp(root)
    root.mainloop()