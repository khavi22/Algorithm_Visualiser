import random
import tkinter as tk
from tkinter import ttk

from algorithms import ALGORITHMS, Grid

ROWS = 22
COLS = 36
CELL = 26
WEIGHT_COST = 5

BG = "#0f172a"
PANEL = "#1e293b"
TEXT = "#e2e8f0"
MUTED = "#94a3b8"
ACCENT = "#6366f1"

COLOR_EMPTY = "#1e293b"
COLOR_WALL = "#cbd5e1"
COLOR_START = "#22c55e"
COLOR_END = "#ef4444"
COLOR_WEIGHT = "#b45309"
COLOR_FRONTIER = "#38bdf8"
COLOR_VISITED_A = "#6366f1"
COLOR_VISITED_B = "#14b8a6"
COLOR_PATH = "#facc15"


def hex_to_rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def lerp_color(a, b, t):
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    r = int(ra + (rb - ra) * t)
    g = int(ga + (gb - ga) * t)
    bl = int(ba + (bb - ba) * t)
    return "#%02x%02x%02x" % (r, g, bl)


class App:
    def __init__(self, root):
        self.root = root
        root.title("Algorithm Visualizer")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.grid = Grid(ROWS, COLS, (ROWS // 2, 5), (ROWS // 2, COLS - 6))
        self.state = {}
        self.visit_color = {}
        self.rects = {}
        self.labels = {}
        self.gen = None
        self.running = False
        self.after_id = None
        self.visited_count = 0

        self.setup_style()
        self.build_header()
        body = tk.Frame(root, bg=BG)
        body.pack(padx=14, pady=(0, 14))
        self.build_canvas(body)
        self.build_panel(body)
        self.redraw_all()
        self.set_status("Draw walls, pick an algorithm, then press Run.")

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background=PANEL)
        style.configure("TLabel", background=PANEL, foreground=TEXT)
        style.configure("Muted.TLabel", background=PANEL, foreground=MUTED)
        style.configure("Title.TLabel", background=PANEL, foreground=TEXT, font=("Segoe UI", 10, "bold"))
        style.configure(
            "TButton",
            background="#334155",
            foreground=TEXT,
            borderwidth=0,
            padding=6,
            focusthickness=0,
        )
        style.map("TButton", background=[("active", "#475569"), ("disabled", "#1e293b")])
        style.configure(
            "Accent.TButton",
            background=ACCENT,
            foreground="#ffffff",
            borderwidth=0,
            padding=8,
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Accent.TButton", background=[("active", "#818cf8"), ("disabled", "#3730a3")])
        style.configure("TRadiobutton", background=PANEL, foreground=TEXT, focuscolor=PANEL)
        style.map("TRadiobutton", background=[("active", PANEL)], foreground=[("active", "#ffffff")])
        style.configure(
            "TCombobox",
            fieldbackground="#334155",
            background="#334155",
            foreground=TEXT,
            arrowcolor=TEXT,
            borderwidth=0,
        )
        style.map("TCombobox", fieldbackground=[("readonly", "#334155")], foreground=[("readonly", TEXT)])
        style.configure("Horizontal.TScale", background=PANEL, troughcolor="#334155")

    def build_header(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=14, pady=(12, 10))
        tk.Label(
            header,
            text="Algorithm Visualizer",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 18, "bold"),
        ).pack(side="left")
        tk.Label(
            header,
            text="BFS  |  DFS  |  Dijkstra  |  A*",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10),
        ).pack(side="left", padx=14, pady=(8, 0))

    def build_canvas(self, parent):
        self.canvas = tk.Canvas(
            parent,
            width=COLS * CELL,
            height=ROWS * CELL,
            bg=BG,
            highlightthickness=0,
        )
        self.canvas.pack(side="left")
        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * CELL, r * CELL
                self.rects[(r, c)] = self.canvas.create_rectangle(
                    x1 + 1,
                    y1 + 1,
                    x1 + CELL - 1,
                    y1 + CELL - 1,
                    fill=COLOR_EMPTY,
                    outline="",
                )
                self.labels[(r, c)] = self.canvas.create_text(
                    x1 + CELL / 2,
                    y1 + CELL / 2,
                    text="",
                    fill="#ffffff",
                    font=("Segoe UI", 9, "bold"),
                )
        self.canvas.bind("<Button-1>", self.paint)
        self.canvas.bind("<B1-Motion>", self.paint)

    def section(self, parent, text):
        ttk.Label(parent, text=text, style="Title.TLabel").pack(anchor="w", pady=(12, 4))

    def build_panel(self, parent):
        panel = ttk.Frame(parent, padding=14)
        panel.pack(side="left", fill="y", padx=(14, 0))

        self.section(panel, "Algorithm")
        self.algo_var = tk.StringVar(value="BFS")
        ttk.Combobox(
            panel,
            textvariable=self.algo_var,
            values=list(ALGORITHMS.keys()),
            state="readonly",
            width=22,
        ).pack(fill="x")

        self.run_btn = ttk.Button(panel, text="Run", style="Accent.TButton", command=self.run)
        self.run_btn.pack(fill="x", pady=(10, 4))
        ttk.Button(panel, text="Stop", command=self.stop).pack(fill="x", pady=2)
        ttk.Button(panel, text="Clear Search", command=self.clear_search).pack(fill="x", pady=2)
        ttk.Button(panel, text="Random Maze", command=self.random_maze).pack(fill="x", pady=2)
        ttk.Button(panel, text="Reset All", command=self.reset_all).pack(fill="x", pady=2)

        self.section(panel, "Speed")
        self.speed = tk.IntVar(value=40)
        ttk.Scale(panel, from_=1, to=100, variable=self.speed).pack(fill="x")

        self.section(panel, "Draw mode")
        self.mode = tk.StringVar(value="wall")
        for label, value in (
            ("Wall", "wall"),
            ("Weight (cost 5)", "weight"),
            ("Erase", "erase"),
            ("Move Start", "start"),
            ("Move End", "end"),
        ):
            ttk.Radiobutton(panel, text=label, variable=self.mode, value=value).pack(anchor="w", pady=1)

        self.section(panel, "Results")
        self.visited_var = tk.StringVar(value="Visited: 0")
        self.length_var = tk.StringVar(value="Path length: 0")
        self.cost_var = tk.StringVar(value="Path cost: 0")
        ttk.Label(panel, textvariable=self.visited_var).pack(anchor="w")
        ttk.Label(panel, textvariable=self.length_var).pack(anchor="w")
        ttk.Label(panel, textvariable=self.cost_var).pack(anchor="w")

        self.status = tk.StringVar()
        ttk.Label(
            panel,
            textvariable=self.status,
            style="Muted.TLabel",
            wraplength=190,
            justify="left",
        ).pack(anchor="w", pady=(10, 0))

        self.section(panel, "Legend")
        legend = ttk.Frame(panel)
        legend.pack(anchor="w")
        items = (
            ("Start", COLOR_START),
            ("End", COLOR_END),
            ("Wall", COLOR_WALL),
            ("Weight", COLOR_WEIGHT),
            ("Frontier", COLOR_FRONTIER),
            ("Visited", COLOR_VISITED_A),
            ("Path", COLOR_PATH),
        )
        for i, (text, color) in enumerate(items):
            tk.Label(legend, bg=color, width=2).grid(row=i // 2, column=(i % 2) * 2, padx=(0, 4), pady=2)
            ttk.Label(legend, text=text, style="Muted.TLabel").grid(
                row=i // 2, column=(i % 2) * 2 + 1, sticky="w", padx=(0, 12)
            )

    def set_status(self, text):
        self.status.set(text)

    def reset_stats(self):
        self.visited_var.set("Visited: 0")
        self.length_var.set("Path length: 0")
        self.cost_var.set("Path cost: 0")

    def node_color(self, node):
        if node == self.grid.start:
            return COLOR_START
        if node == self.grid.end:
            return COLOR_END
        if node in self.grid.walls:
            return COLOR_WALL
        mark = self.state.get(node)
        if mark == "path":
            return COLOR_PATH
        if mark == "visited":
            return self.visit_color.get(node, COLOR_VISITED_A)
        if mark == "frontier":
            return COLOR_FRONTIER
        if node in self.grid.weights:
            return COLOR_WEIGHT
        return COLOR_EMPTY

    def node_label(self, node):
        if node == self.grid.start:
            return "S"
        if node == self.grid.end:
            return "E"
        if node in self.grid.weights and node not in self.grid.walls:
            return str(self.grid.weights[node])
        return ""

    def draw_node(self, node):
        self.canvas.itemconfig(self.rects[node], fill=self.node_color(node))
        label = self.node_label(node)
        color = "#0f172a" if self.node_color(node) == COLOR_PATH else "#ffffff"
        self.canvas.itemconfig(self.labels[node], text=label, fill=color)

    def redraw_all(self):
        for node in self.rects:
            self.draw_node(node)

    def paint(self, event):
        if self.running:
            return
        c = event.x // CELL
        r = event.y // CELL
        if not (0 <= r < ROWS and 0 <= c < COLS):
            return
        node = (r, c)
        mode = self.mode.get()
        special = node == self.grid.start or node == self.grid.end

        if mode == "wall" and not special:
            self.grid.walls.add(node)
            self.grid.weights.pop(node, None)
        elif mode == "weight" and not special and node not in self.grid.walls:
            self.grid.weights[node] = WEIGHT_COST
        elif mode == "erase" and not special:
            self.grid.walls.discard(node)
            self.grid.weights.pop(node, None)
        elif mode == "start" and node != self.grid.end and node not in self.grid.walls:
            old = self.grid.start
            self.grid.start = node
            self.draw_node(old)
        elif mode == "end" and node != self.grid.start and node not in self.grid.walls:
            old = self.grid.end
            self.grid.end = node
            self.draw_node(old)
        self.draw_node(node)

    def clear_marks(self):
        self.state = {}
        self.visit_color = {}
        self.visited_count = 0
        self.reset_stats()

    def clear_search(self):
        self.stop()
        self.clear_marks()
        self.redraw_all()
        self.set_status("Search cleared.")

    def reset_all(self):
        self.stop()
        self.clear_marks()
        self.grid.walls.clear()
        self.grid.weights.clear()
        self.grid.start = (ROWS // 2, 5)
        self.grid.end = (ROWS // 2, COLS - 6)
        self.redraw_all()
        self.set_status("Board reset.")

    def random_maze(self):
        self.stop()
        self.clear_marks()
        self.grid.walls.clear()
        self.grid.weights.clear()
        for r in range(ROWS):
            for c in range(COLS):
                node = (r, c)
                if node == self.grid.start or node == self.grid.end:
                    continue
                roll = random.random()
                if roll < 0.25:
                    self.grid.walls.add(node)
                elif roll < 0.33:
                    self.grid.weights[node] = WEIGHT_COST
        self.redraw_all()
        self.set_status("Random maze created.")

    def stop(self):
        self.running = False
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.run_btn.state(["!disabled"])

    def run(self):
        if self.running:
            return
        self.clear_marks()
        self.redraw_all()
        self.gen = ALGORITHMS[self.algo_var.get()](self.grid)
        self.running = True
        self.run_btn.state(["disabled"])
        self.set_status("Running " + self.algo_var.get() + "...")
        self.tick()

    def tick(self):
        if not self.running:
            return
        steps = max(1, self.speed.get() // 4)
        fade_total = ROWS * COLS * 0.5
        for _ in range(steps):
            try:
                kind, data = next(self.gen)
            except StopIteration:
                self.finish()
                return
            if kind == "visit":
                self.visited_count += 1
                t = min(1.0, self.visited_count / fade_total)
                self.visit_color[data] = lerp_color(COLOR_VISITED_A, COLOR_VISITED_B, t)
                self.state[data] = "visited"
                self.draw_node(data)
            elif kind == "frontier":
                if self.state.get(data) != "visited":
                    self.state[data] = "frontier"
                    self.draw_node(data)
            elif kind == "path":
                self.visited_var.set("Visited: " + str(self.visited_count))
                self.animate_path(data, 0)
                return
            elif kind == "nopath":
                self.visited_var.set("Visited: " + str(self.visited_count))
                self.set_status("No path found.")
                self.finish()
                return
        self.visited_var.set("Visited: " + str(self.visited_count))
        delay = max(1, 101 - self.speed.get())
        self.after_id = self.root.after(delay, self.tick)

    def animate_path(self, path, index):
        if not self.running:
            return
        for _ in range(2):
            if index < len(path):
                self.state[path[index]] = "path"
                self.draw_node(path[index])
                index += 1
        if index < len(path):
            self.after_id = self.root.after(25, lambda: self.animate_path(path, index))
            return
        total_cost = sum(self.grid.cost(node) for node in path[1:])
        self.length_var.set("Path length: " + str(len(path) - 1))
        self.cost_var.set("Path cost: " + str(total_cost))
        self.set_status(self.algo_var.get() + " found a path.")
        self.finish()

    def finish(self):
        self.running = False
        self.after_id = None
        self.run_btn.state(["!disabled"])


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()