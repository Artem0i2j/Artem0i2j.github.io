import tkinter as tk
import math
import random
import time

CHARS = " .·'`^\",:;Il!i><~+_-?][}{1)(|/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$░▒▓█"


class AsciiFlowerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ASCII Blooming Flower")
        self.root.configure(bg="#060608")
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.root.destroy())
        self.root.bind("<q>", lambda e: self.root.destroy())

        self.width = root.winfo_screenwidth()
        self.height = root.winfo_screenheight()

        self.font_size = 9
        self.cell_w = 7
        self.cell_h = 11

        self.top_bar_h = 28
        self.cols = self.width // self.cell_w
        self.rows = (self.height - self.top_bar_h) // self.cell_h

        self.canvas = tk.Canvas(
            root,
            width=self.width,
            height=self.height,
            bg="#060608",
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.create_rectangle(0, 0, self.width, self.top_bar_h, fill="#f2f2f2", outline="")

        self.palette = [
            "#22c55e",  # 0: зелень (листья)
            "#f43f5e",  # 1: глубокий розовый (внешние лепестки)
            "#fb7185",  # 2: ярко-розовый (средние лепестки)
            "#fda4af",  # 3: светло-розовый (блики лепестков)
            "#fde047",  # 4: золотисто-желтый (сердцевина)
            "#38bdf8",  # 5: голубой (кольцо)
            "#e2e8f0",  # 6: белый (искры)
        ]
        self.num_layers = len(self.palette)

        offset_x = (self.width - self.cols * self.cell_w) / 2
        offset_y = self.top_bar_h + ((self.height - self.top_bar_h) - self.rows * self.cell_h) / 2

        self.row_items = []
        self.prev_lines = [[""] * self.num_layers for _ in range(self.rows)]

        font_spec = ("Consolas", self.font_size, "bold")
        for r in range(self.rows):
            py = offset_y + r * self.cell_h + self.cell_h / 2
            layers = []
            for color in self.palette:
                item = self.canvas.create_text(
                    offset_x,
                    py,
                    text="",
                    fill=color,
                    font=font_spec,
                    anchor="w",
                )
                layers.append(item)
            self.row_items.append(layers)

        self.aspect = (self.cols * self.cell_w) / (self.rows * self.cell_h)
        self.nx_table = [(c / self.cols - 0.5) * self.aspect for c in range(self.cols)]
        self.ny_table = [r / self.rows for r in range(self.rows)]
        self.sin_dx_table = [math.sin(dx * 160.0) for dx in self.nx_table]

        self.chars_max_idx = len(CHARS) - 1
        self.empty_row = [" "] * self.cols

        self.particles = []
        self.exploded = False
        self.cycle_duration = 14.0
        self.start_time = time.perf_counter()
        self.last_time = self.start_time

        self.animate()

    def reset_animation(self, now):
        self.start_time = now
        self.particles = []
        self.exploded = False

    def animate(self):
        frame_start = time.perf_counter()
        dt = min(0.05, frame_start - self.last_time)
        self.last_time = frame_start

        elapsed = frame_start - self.start_time
        t = elapsed / self.cycle_duration

        if t >= 1.0:
            self.reset_animation(frame_start)
            t = 0.0

        if t >= 0.80:
            if not self.exploded:
                self.init_explosion()
                self.exploded = True
            self.render_explosion(dt)
        else:
            self.render_bloom(t / 0.80)

        render_ms = (time.perf_counter() - frame_start) * 1000.0
        delay = max(1, int(16.667 - render_ms))
        self.root.after(delay, self.animate)

    def render_bloom(self, progress):
        bloom = 1.0 - (1.0 - progress) ** 2.3
        rot = progress * math.pi * 1.5

        rise = min(1.0, progress * 3.0)
        center_y = 0.74 - 0.25 * (1.0 - (1.0 - rise) ** 2)

        max_r = 0.03 + 0.45 * bloom
        max_r_sq = max_r * max_r
        leaf_outer_max = max_r * 1.28
        leaf_outer_max_sq = leaf_outer_max * leaf_outer_max
        leaf_inner_min = max_r * 0.50

        rot_leaf = rot * 0.4
        ring_center_y = center_y + 0.15 * bloom
        ring_target = 0.11 + 0.30 * bloom

        core_r = max_r * 0.24 * max(0.0, (bloom - 0.12) / 0.88)
        core_r_sq = core_r * core_r

        l1_scale = max_r * 1.00
        l2_scale = max_r * 0.84
        l3_scale = max_r * 0.66
        l4_scale = max_r * 0.48

        l1_ang_off = rot * 0.22
        l2_ang_off = -rot * 0.18 + math.pi / 10.0
        l3_ang_off = rot * 0.28 + 0.2
        l4_ang_off = -rot * 0.25 + math.pi / 8.0

        chars = CHARS
        max_idx = self.chars_max_idx
        itemconfigure = self.canvas.itemconfigure
        atan2 = math.atan2
        sin = math.sin
        cos = math.cos
        sqrt = math.sqrt
        rand = random.random
        choice = random.choice

        show_leaves = progress > 0.10
        show_ring = progress > 0.04
        show_flower = progress > 0.02

        nx_table = self.nx_table
        ny_table = self.ny_table
        sin_dx_table = self.sin_dx_table
        cols = self.cols
        num_layers = self.num_layers

        for r in range(self.rows):
            ny = ny_table[r]
            dy = ny - center_y
            dy_sq = dy * dy
            ring_y = (ny - ring_center_y) * 2.7
            ring_y_sq = ring_y * ring_y
            sin_dy_160 = sin(dy * 160.0)

            buffers = [self.empty_row[:] for _ in range(num_layers)]

            for c in range(cols):
                dx = nx_table[c]
                dist_sq = dx * dx + dy_sq

                ch = " "
                layer = -1

                if dist_sq <= leaf_outer_max_sq:
                    dist = sqrt(dist_sq)
                    angle = atan2(dy, dx)

                    if show_leaves and dist > leaf_inner_min:
                        leaf_angle = angle - rot_leaf
                        leaf_wave = sin(leaf_angle * 3.0) * 0.5 + 0.5
                        if leaf_wave > 0.54:
                            leaf_r = max_r * (0.88 + 0.40 * leaf_wave)
                            if dist < leaf_r:
                                norm_d = (dist - leaf_inner_min) / (leaf_r - leaf_inner_min + 0.001)
                                vein = abs(sin((leaf_angle * 3.0 - 1.570796) * 6.0)) * 0.25
                                edge = 1.0 - abs(norm_d - 0.6) * 0.8
                                shade = 0.5 + 0.4 * edge + vein
                                if shade > 1.0:
                                    shade = 1.0
                                idx = int(shade * max_idx)
                                ch = chars[idx if idx > 5 else 5]
                                layer = 0

                    if show_flower and dist_sq <= max_r_sq:
                        hit_layer = False
                        petal_edge_factor = 0.0
                        petal_rib = 0.0
                        base_val = 0.5

                        p_ang = angle + l1_ang_off
                        wave = abs(cos(p_ang * 5.0))
                        r_bound = l1_scale * (0.45 + 0.55 * (wave ** 0.55) * (0.48 + 0.52 * wave))
                        if dist <= r_bound:
                            hit_layer = True
                            petal_edge_factor = dist / (r_bound + 0.0001)
                            petal_rib = abs(sin(p_ang * 25.0)) * 0.18
                            base_val = 0.55

                        if dist <= l2_scale:
                            p_ang = angle + l2_ang_off
                            wave = abs(cos(p_ang * 5.0))
                            r_bound = l2_scale * (0.45 + 0.55 * (wave ** 0.55) * (0.48 + 0.52 * wave))
                            if dist <= r_bound:
                                hit_layer = True
                                petal_edge_factor = dist / (r_bound + 0.0001)
                                petal_rib = abs(sin(p_ang * 25.0)) * 0.18
                                base_val = 0.68

                        if dist <= l3_scale:
                            p_ang = angle + l3_ang_off
                            wave = abs(cos(p_ang * 4.0))
                            r_bound = l3_scale * (0.45 + 0.55 * (wave ** 0.55) * (0.48 + 0.52 * wave))
                            if dist <= r_bound:
                                hit_layer = True
                                petal_edge_factor = dist / (r_bound + 0.0001)
                                petal_rib = abs(sin(p_ang * 20.0)) * 0.18
                                base_val = 0.80

                        if dist <= l4_scale:
                            p_ang = angle + l4_ang_off
                            wave = abs(cos(p_ang * 4.0))
                            r_bound = l4_scale * (0.45 + 0.55 * (wave ** 0.55) * (0.48 + 0.52 * wave))
                            if dist <= r_bound:
                                hit_layer = True
                                petal_edge_factor = dist / (r_bound + 0.0001)
                                petal_rib = abs(sin(p_ang * 20.0)) * 0.18
                                base_val = 0.92

                        if hit_layer:
                            if dist_sq < core_r_sq:
                                core_rel = dist / (core_r + 0.0001)
                                stamen = (sin_dx_table[c] * sin_dy_160) * 0.25
                                core_shade = 1.0 - core_rel * 0.35 + stamen
                                if core_shade > 1.0:
                                    core_shade = 1.0
                                idx = int(core_shade * max_idx)
                                ch = chars[idx if idx > 14 else 14]
                                layer = 4
                            else:
                                rim = 0.35 if petal_edge_factor > 0.88 else 0.0
                                shadow = 0.65 + 0.35 * petal_edge_factor
                                highlight = (petal_edge_factor ** 1.4) * 0.75 + petal_rib + rim
                                highlight = max(0.0, min(1.0, highlight))
                                intensity = base_val * shadow + highlight * 0.35
                                intensity = max(0.0, min(1.0, intensity))
                                idx = int(intensity * max_idx)
                                ch = chars[idx if idx > 7 else 7]

                                if highlight > 0.68:
                                    layer = 3
                                elif highlight > 0.38:
                                    layer = 2
                                else:
                                    layer = 1

                if show_ring and ch == " ":
                    ring_dist = sqrt(dx * dx + ring_y_sq)
                    if abs(ring_dist - ring_target) < 0.011:
                        ch = choice(("·", ".", ":", "*", "+", "o", "°"))
                        layer = 5

                if ch == " " and rand() < 0.0018:
                    ch = choice(("·", ".", "*", "+", "✦"))
                    layer = 6

                if layer != -1:
                    buffers[layer][c] = ch

            row_items = self.row_items[r]
            prev_row = self.prev_lines[r]
            for l_idx in range(num_layers):
                line = "".join(buffers[l_idx]).rstrip()
                if prev_row[l_idx] != line:
                    prev_row[l_idx] = line
                    itemconfigure(row_items[l_idx], text=line)

    def init_explosion(self):
        self.particles = []
        center_c = self.cols * 0.5
        center_r = self.rows * 0.49
        hypot = math.hypot
        uniform = random.uniform

        for r in range(self.rows):
            prev_row = self.prev_lines[r]
            for l_idx in range(self.num_layers):
                line = prev_row[l_idx]
                for c, ch in enumerate(line):
                    if ch != " ":
                        dx = c - center_c
                        dy = r - center_r
                        dist = hypot(dx, dy) + 0.1
                        speed = uniform(18.0, 75.0)
                        vx = (dx / dist) * speed + uniform(-15.0, 28.0)
                        vy = (dy / dist) * speed + uniform(-20.0, 20.0)
                        self.particles.append([float(c), float(r), vx, vy, ch, l_idx])

    def render_explosion(self, dt):
        rows = self.rows
        cols = self.cols
        num_layers = self.num_layers
        buffers = [[self.empty_row[:] for _ in range(num_layers)] for _ in range(rows)]
        uniform = random.uniform

        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[2] += uniform(-2.5, 4.0) * dt
            p[3] += uniform(-2.5, 2.5) * dt

            ic = int(p[0])
            ir = int(p[1])
            if 0 <= ir < rows and 0 <= ic < cols:
                buffers[ir][p[5]][ic] = p[4]

        itemconfigure = self.canvas.itemconfigure
        for r in range(rows):
            row_items = self.row_items[r]
            prev_row = self.prev_lines[r]
            row_bufs = buffers[r]
            for l_idx in range(num_layers):
                line = "".join(row_bufs[l_idx]).rstrip()
                if prev_row[l_idx] != line:
                    prev_row[l_idx] = line
                    itemconfigure(row_items[l_idx], text=line)


if __name__ == "__main__":
    root = tk.Tk()
    app = AsciiFlowerApp(root)
    root.mainloop()
