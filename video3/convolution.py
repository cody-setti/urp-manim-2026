from manim import *
import numpy as np

# Light background; text and drawing colors were chosen to contrast with it
config.background_color = "#DFE2ED"

# Signals used in the discrete scenes (N = 4, M = 3  ->  N + M - 1 = 6)
F = [1, 2, 3, 1]
G = [1, 2, 1]

CELL = 0.8      # side of each box
STEP = 0.9      # distance between columns
INK = "#1B1F2A"                      # text color
C_F, C_G, C_Y = BLUE_D, GREEN_D, "#C98A00"
C_ALERT, C_WRAP = RED_D, "#D9660A"
C_IDX = GREY_D


# Numeric functions (the values shown in the animations come from here)
def pad(v, L):
    return list(v) + [0] * (L - len(v))

def conv_linear(f, g):
    return [int(x) for x in np.convolve(f, g)]

def conv_circular(f, g, L):
    f, g = pad(f, L), pad(g, L)
    return [sum(f[m] * g[(n - m) % L] for m in range(L)) for n in range(L)]


# Drawing helpers
def tex(s, color=INK, **kw):
    return MathTex(s, color=color, **kw)

def txt(s, color=INK, **kw):
    return Text(s, color=color, **kw)

def cell(value, color=INK, fill=0.25):
    sq = Square(CELL, stroke_color=color, stroke_width=3,
                fill_color=color, fill_opacity=fill)
    t = tex(str(value)).scale(0.8).move_to(sq)
    return VGroup(sq, t)

def make_row(values, color, first_col, y, x_of, zero_color=GREY):
    """Row of boxes; element i sits at column first_col + i."""
    row = VGroup()
    for i, v in enumerate(values):
        c = zero_color if (v == 0 and zero_color is not None) else color
        row.add(cell(v, c).move_to([x_of(first_col + i), y, 0]))
    return row

def index_labels(cols, y, x_of, color=C_IDX):
    return VGroup(*[
        tex(str(c), color=color).scale(0.5).move_to([x_of(c), y, 0])
        for c in cols
    ])

def row_label(s, y, x=-5.4, color=INK):
    return tex(s, color=color).scale(0.8).move_to([x, y, 0])


# 1) Linear convolution: (f*g)[n] = sum_m f[m] g[n-m]
class LinearConvolution(Scene):
    def construct(self):
        N, M = len(F), len(G)
        K = N + M - 1
        x_of = lambda c: (c - (N - 1) / 2) * STEP
        y_f, y_g, y_out = 0.7, -0.6, -2.0
        y_sum = -3.4

        title = txt("Convolução linear", font_size=36).to_edge(UP)
        formula = tex(r"(f*g)[n]=\sum_{m}f[m]\,g[n-m]").next_to(title, DOWN, buff=0.25)
        self.play(Write(title), Write(formula))

        # f stays fixed (columns 0..N-1)
        f_row = make_row(F, C_F, 0, y_f, x_of, zero_color=None)
        f_idx = index_labels(range(N), y_f + 0.65, x_of)
        self.play(FadeIn(f_row), FadeIn(f_idx), FadeIn(row_label("f[m]", y_f, color=C_F)))

        # flipped g: the box at m = n - j holds g[j], so the values are in reverse order
        g_flip = make_row(G[::-1], C_G, -(M - 1), y_g, x_of, zero_color=None)
        g_lab = row_label("g[n-m]", y_g, color=C_G)
        self.play(FadeIn(g_flip), FadeIn(g_lab))

        self.play(FadeIn(row_label("y[n]", y_out, color=C_Y)),
                  FadeIn(index_labels(range(K), y_out - 0.65, x_of)))

        total = None
        for n in range(K):
            if n > 0:
                self.play(g_flip.animate.shift(RIGHT * STEP), run_time=0.6)

            overlap = [m for m in range(N) if 0 <= n - m < M]       # where the signals overlap
            value = sum(F[m] * G[n - m] for m in overlap)
            terms = "+".join(f"{F[m]}\\cdot{G[n - m]}" for m in overlap)
            new_total = tex(f"y[{n}]={terms}={value}").move_to([0, y_sum, 0])
            highlights = VGroup(*[SurroundingRectangle(f_row[m], color=C_Y, buff=0.05) for m in overlap])

            total_anim = FadeIn(new_total) if total is None else ReplacementTransform(total, new_total)
            self.play(Create(highlights), total_anim, run_time=0.6)
            out_cell = cell(value, C_Y).move_to([x_of(n), y_out, 0])
            self.play(FadeIn(out_cell, shift=DOWN * 0.3), run_time=0.5)
            self.play(FadeOut(highlights), run_time=0.25)
            total = new_total

        self.play(FadeOut(total))
        end_text = tex(rf"\text{{comprimento}}=N+M-1={N}+{M}-1={K}").move_to([0, y_sum, 0])
        self.play(Write(end_text))
        self.wait(2)


# 2) Circular convolution: (f ⊛ g)[n] = sum_m f[m] g[(n-m) mod N]
class CircularConvolution(Scene):
    def construct(self):
        N = len(F)
        g_padded = pad(G, N)                    # g padded with zeros up to length N
        x_of = lambda c: (c - (N - 1) / 2) * STEP
        y_f, y_g, y_out = 1.2, -0.1, -1.7

        title = txt("Convolução circular", font_size=20).to_edge(UP)
        formula = tex(r"(f\circledast g)[n]=\sum_{m=0}^{N-1}f[m]\,g[(n-m)\bmod N]").scale(0.6).next_to(title, DOWN, buff=0.25)
        self.play(Write(title), Write(formula))

        f_row = make_row(F, C_F, 0, y_f, x_of, zero_color=None)
        self.play(FadeIn(f_row), FadeIn(index_labels(range(N), y_f + 0.65, x_of)),
                  FadeIn(row_label("f[m]", y_f, color=C_F)))
        self.play(FadeIn(row_label("g[(n-m)\\bmod N]", y_g, x=-5.0, color=C_G)),
                  FadeIn(row_label("y[n]", y_out, color=C_Y)),
                  FadeIn(index_labels(range(N), y_out - 0.65, x_of)))

        legend = txt("laranja: n−m < 0, o índice dá a volta (mod N)", font_size=22,
                     color=C_WRAP).to_edge(DOWN, buff=0.3)
        self.play(FadeIn(legend))

        g_row, idx_row, total = None, None, None
        for n in range(N):
            indices = [(n - m) % N for m in range(N)]
            vals = [g_padded[i] for i in indices]
            new_g = VGroup(*[
                cell(vals[m], C_WRAP if n - m < 0 else C_G).move_to([x_of(m), y_g, 0])
                for m in range(N)
            ])
            new_idx = VGroup(*[
                tex(str(indices[m]), color=C_WRAP if n - m < 0 else C_IDX).scale(0.5)
                .move_to([x_of(m), y_g - 0.65, 0])
                for m in range(N)
            ])
            value = sum(F[m] * vals[m] for m in range(N))
            terms = "+".join(f"{F[m]}\\cdot{vals[m]}" for m in range(N))
            new_total = tex(f"y[{n}]={terms}={value}").move_to([0, -3.0, 0])

            if g_row is None:
                self.play(FadeIn(new_g), FadeIn(new_idx), FadeIn(new_total))
            else:
                self.play(ReplacementTransform(g_row, new_g),
                          ReplacementTransform(idx_row, new_idx),
                          ReplacementTransform(total, new_total), run_time=0.8)
            g_row, idx_row, total = new_g, new_idx, new_total

            self.play(FadeIn(cell(value, C_Y).move_to([x_of(n), y_out, 0]), shift=DOWN * 0.3),
                      run_time=0.5)
            self.wait(0.4)

        self.play(FadeOut(total), FadeOut(legend))
        end_text = txt("saída com o mesmo comprimento N das entradas", font_size=26).move_to([0, -3.0, 0])
        self.play(Write(end_text))
        self.wait(2)


# 3) Zero padding: the circular convolution with L >= N+M-1 points matches the linear one
class ZeroPadding(Scene):
    def construct(self):
        N, M = len(F), len(G)
        K = N + M - 1
        x_of = lambda c: (c - (K - 1) / 2) * STEP

        title = txt("Zero padding: linear via circular", font_size=36).to_edge(UP)
        self.play(Write(title))

        # linear convolution (reference)
        lin = conv_linear(F, G)
        y_lin = 1.7
        lin_row = make_row(lin, C_Y, 0, y_lin, x_of, zero_color=None)
        lin_lab = txt("linear", font_size=26, color=C_Y).move_to([-5.4, y_lin, 0])
        self.play(FadeIn(lin_row), FadeIn(lin_lab),
                  FadeIn(index_labels(range(K), y_lin + 0.65, x_of)))

        # circular with L = N < N+M-1: aliasing
        L1 = N
        circ1 = conv_circular(F, G, L1)
        y_c1 = 0.3
        c1_row = make_row(circ1, C_ALERT, 0, y_c1, x_of, zero_color=None)
        c1_lab = txt(f"circular, L={L1}", font_size=26, color=C_ALERT).move_to([-5.2, y_c1, 0])
        arrows = VGroup(*[
            Arrow(lin_row[n].get_bottom(), c1_row[n - L1].get_top(), buff=0.1,
                  color=C_ALERT, stroke_width=3, max_tip_length_to_length_ratio=0.12)
            for n in range(L1, K)
        ])
        self.play(FadeIn(c1_lab), FadeIn(c1_row))
        self.play(*[GrowArrow(a) for a in arrows])
        explanation = tex(
            "".join(rf"y[{n - L1}]\!:\ {lin[n - L1]}+{lin[n]}={circ1[n - L1]}\qquad " for n in range(L1, K))
        ).scale(0.8).move_to([0, -0.9, 0])
        warning = txt(f"L = {L1} < N+M−1 = {K}: a cauda volta e soma no início (aliasing)",
                      font_size=24, color=C_ALERT).move_to([0, -1.6, 0])
        self.play(Write(explanation), FadeIn(warning))
        self.wait(1.5)

        # zero padding up to L = N+M-1
        self.play(FadeOut(arrows), FadeOut(c1_row), FadeOut(c1_lab), FadeOut(explanation), FadeOut(warning))
        L2 = K
        circ2 = conv_circular(F, G, L2)
        y_fp, y_gp, y_c2 = 0.5, -0.65, -1.9
        f_padded = make_row(pad(F, L2), C_F, 0, y_fp, x_of)
        g_padded = make_row(pad(G, L2), C_G, 0, y_gp, x_of)
        self.play(FadeIn(f_padded), FadeIn(g_padded),
                  FadeIn(txt(f"f com zeros (L={L2})", font_size=22, color=C_F).move_to([-5.2, y_fp, 0])),
                  FadeIn(txt(f"g com zeros (L={L2})", font_size=22, color=C_G).move_to([-5.2, y_gp, 0])))

        c2_row = make_row(circ2, C_G, 0, y_c2, x_of, zero_color=None)
        c2_lab = txt(f"circular, L={L2}", font_size=26, color=C_G).move_to([-5.2, y_c2, 0])
        self.play(FadeIn(c2_lab), FadeIn(c2_row))

        equal_boxes = VGroup(SurroundingRectangle(lin_row, color=C_G, buff=0.1),
                             SurroundingRectangle(c2_row, color=C_G, buff=0.1))
        ok_text = txt(f"L = N+M−1 = {K}: circular = linear", font_size=26, color=C_G).move_to([0, -2.9, 0])
        self.play(Create(equal_boxes), Write(ok_text))
        self.wait(2)


# 4) Continuous convolution: the same function f with two different kernels
def continuous_signal(x):
    """Wide box + thin peak + triangle: edges and details to show the effect of each kernel."""
    box = 0.9 * ((x > -4.5) & (x < -3.0))
    peak = 1.2 * np.exp(-(x / 0.15) ** 2)
    triangle = 0.8 * np.clip(1 - np.abs(x - 3.0), 0, None)
    return box + peak + triangle

SIGMA = 0.5     # kernel 1: Gaussian
WIDTH = 1.5     # kernel 2: rectangular window (moving average)

def gaussian_kernel(x):
    return np.exp(-np.asarray(x, dtype=float) ** 2 / (2 * SIGMA ** 2)) / (SIGMA * np.sqrt(2 * np.pi))

def box_kernel(x):
    return (np.abs(np.asarray(x, dtype=float)) <= WIDTH / 2) / WIDTH


class ContinuousConvolution(Scene):
    def construct(self):
        xs = np.arange(-6, 6 + 0.005, 0.01)
        dx = xs[1] - xs[0]
        f = continuous_signal(xs)

        title = txt("Convolução contínua", font_size=20).to_edge(UP)
        formula = tex(r"(h*f)(x)=\int_{-\infty}^{\infty}f(y)\,h(x-y)\,\mathrm dy").scale(0.75).next_to(title, DOWN, buff=0.25)
        self.play(Write(title), Write(formula))

        axes = Axes(
            x_range=[-6, 6, 2], y_range=[0, 1.4, 0.5], x_length=11, y_length=3.4,
            axis_config={"color": INK, "include_tip": False, "stroke_width": 3},
        ).shift(UP * 0.1)
        f_graph = axes.plot(lambda x: float(np.interp(x, xs, f)), x_range=[-6, 6, 0.02],
                            use_smoothing=False, color=C_F, stroke_width=5)

        def make_legend(*items):
            return VGroup(*[tex(s, color=c) for s, c in items]).arrange(RIGHT, buff=0.9).move_to([0, -2.5, 0])

        def make_caption(s):
            return txt(s, font_size=26).move_to([0, -3.3, 0])

        # only the function
        legend = make_legend(("f(x)", C_F))
        caption = make_caption("O sinal original f(x), sem kernel")
        self.play(Create(axes), run_time=1)
        self.play(Create(f_graph), FadeIn(legend), FadeIn(caption), run_time=1.5)
        self.wait(1.5)

        # a sliding kernel while the result is being built
        def apply_kernel(kernel, result_color, caption_text, previous):
            y = np.convolve(f, kernel(xs), mode="same") * dx
            x0 = ValueTracker(-5.98)

            kernel_graph = always_redraw(lambda: axes.plot(
                lambda x: float(kernel(x - x0.get_value())), x_range=[-6, 6, 0.02],
                use_smoothing=False, color=C_G, stroke_width=4))
            result = always_redraw(lambda: axes.plot(
                lambda x: float(np.interp(x, xs, y)),
                x_range=[-6, max(x0.get_value(), -5.98), 0.02],
                use_smoothing=False, color=result_color, stroke_width=5))
            dot = always_redraw(lambda: Dot(
                axes.c2p(x0.get_value(), float(np.interp(x0.get_value(), xs, y))),
                color=result_color, radius=0.09))

            new_legend = make_legend(("f(x)", C_F), (r"h(x-x_0)", C_G), (r"(h*f)(x)", result_color))
            new_caption = make_caption(caption_text)
            self.play(ReplacementTransform(previous[0], new_legend),
                      ReplacementTransform(previous[1], new_caption),
                      FadeIn(kernel_graph), FadeIn(result), FadeIn(dot))
            self.play(x0.animate.set_value(6), run_time=7, rate_func=linear)
            self.wait(1.5)

            for m in (kernel_graph, result, dot):
                m.clear_updaters()
            self.play(FadeOut(kernel_graph), FadeOut(dot), FadeOut(result))
            return new_legend, new_caption

        current = apply_kernel(gaussian_kernel, C_Y, "Kernel 1: Gaussiano (σ = 0,5)", (legend, caption))
        current = apply_kernel(box_kernel, C_ALERT, "Kernel 2: Média móvel (largura 1,5)", current)
        self.wait(1)