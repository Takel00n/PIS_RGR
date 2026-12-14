"""BPMN-діаграми ReleasePulse: AS-IS, TO-BE і процес оновлення даних.

Запуск: python bpmn.py  ->  bpmn_as_is.png, bpmn_to_be.png, bpmn_update.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

plt.rcParams["font.family"] = "DejaVu Sans"
TW, TH, ER = 3.3, 1.3, 0.38          # ширина/висота задачі, радіус події
INK, MSG = "#1c2b24", "#3f5f52"


class Diagram:
    def __init__(self, w, h, title):
        self.fig, self.ax = plt.subplots(figsize=(w * 0.62, h * 0.62))
        self.ax.set_xlim(-0.2, w); self.ax.set_ylim(h, -0.6); self.ax.axis("off")
        self.ax.text(w / 2, -0.25, title, ha="center", va="center", fontsize=15, weight="bold")
        self.el = {}

    # --- контейнери ---
    def pool(self, x, y, w, h, label, lanes=(), blackbox=False):
        ax = self.ax
        ax.add_patch(Rectangle((x, y), w, h, fill=blackbox, fc="#f1f5f3", ec=INK, lw=1.4))
        ax.add_patch(Rectangle((x, y), 0.55, h, fill=True, fc="#dfe9e3", ec=INK, lw=1.4))
        ax.text(x + 0.27, y + h / 2, label, rotation=90, ha="center", va="center", fontsize=11.5, weight="bold")
        if blackbox:
            self.el[label] = ("pool", x, y, w, h)
        for ly, lh, lname in lanes:
            ax.add_patch(Rectangle((x + 0.55, ly), w - 0.55, lh, fill=False, ec=INK, lw=1))
            ax.add_patch(Rectangle((x + 0.55, ly), 0.45, lh, fill=True, fc="#eef4f0", ec=INK, lw=1))
            ax.text(x + 0.775, ly + lh / 2, lname, rotation=90, ha="center", va="center", fontsize=10.5)

    # --- елементи ---
    def task(self, key, x, y, text):
        self.ax.add_patch(FancyBboxPatch((x - TW / 2, y - TH / 2), TW, TH, boxstyle="round,pad=0,rounding_size=0.18",
                                         fc="#ecfdf3", ec="#15803d", lw=1.3, zorder=3))
        self.ax.text(x, y, text, ha="center", va="center", fontsize=12, zorder=4)
        self.el[key] = ("task", x, y)

    def event(self, key, x, y, kind, label="", above=False):
        ax = self.ax
        lw = {"start": 1.4, "end": 3.2, "msg_catch": 1.3, "timer": 1.4, "msg_start": 1.4}[kind]
        fc = {"start": "#dcfce7", "timer": "#dcfce7", "msg_start": "#dcfce7", "end": "#fee2e2", "msg_catch": "#fef9c3"}[kind]
        ax.add_patch(Circle((x, y), ER, fc=fc, ec=INK, lw=lw, zorder=3))
        if kind == "msg_catch":
            ax.add_patch(Circle((x, y), ER - 0.07, fill=False, ec=INK, lw=1.0, zorder=4))
        if kind in ("msg_catch", "msg_start"):
            ax.add_patch(Rectangle((x - 0.17, y - 0.11), 0.34, 0.22, fill=False, ec=INK, lw=0.9, zorder=5))
            ax.plot([x - 0.17, x, x + 0.17], [y - 0.11, y + 0.02, y - 0.11], color=INK, lw=0.9, zorder=5)
        if kind == "timer":
            ax.add_patch(Circle((x, y), ER - 0.09, fill=False, ec=INK, lw=0.9, zorder=4))
            ax.plot([x, x], [y, y - 0.17], color=INK, lw=1, zorder=5); ax.plot([x, x + 0.12], [y, y], color=INK, lw=1, zorder=5)
        if label:
            if above:
                ax.text(x, y - ER - 0.1, label, ha="center", va="bottom", fontsize=8.8, zorder=4)
            else:
                ax.text(x, y + ER + 0.12, label, ha="center", va="top", fontsize=8.8, zorder=4)
        self.el[key] = ("event", x, y)

    def gateway(self, key, x, y, label="", below=False):
        d = 0.48
        self.ax.add_patch(Polygon([(x, y - d), (x + d, y), (x, y + d), (x - d, y)], fc="#fff7e6", ec="#b45309", lw=1.3, zorder=3))
        self.ax.text(x, y, "×", ha="center", va="center", fontsize=13, zorder=4, weight="bold")
        if label:
            self.ax.text(x, y + d + 0.08 if below else y - d - 0.08, label, ha="center",
                         va="top" if below else "bottom", fontsize=8.8, zorder=4)
        self.el[key] = ("gw", x, y)

    def path(self, pts, label="", lat=None):
        """Довільний ортогональний потік керування за списком точок."""
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=INK, lw=1.2, zorder=2)
        self.ax.annotate("", xy=pts[-1], xytext=pts[-2],
                         arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=11), zorder=2)
        if label:
            x, y = lat or pts[0]
            self.ax.text(x, y, label, fontsize=10.5, zorder=5, bbox=dict(fc="white", ec="none", pad=0.5))

    # --- точки приєднання ---
    def port(self, key, side, dx=0.0):
        kind, x, y = self.el[key][:3]
        hw, hh = {"task": (TW / 2, TH / 2), "event": (ER, ER), "gw": (0.48, 0.48)}[kind]
        return {"l": (x - hw, y + dx), "r": (x + hw, y + dx), "t": (x + dx, y - hh), "b": (x + dx, y + hh)}[side]

    # --- потоки ---
    def flow(self, a, b, out="r", inn="l", via=None, label="", lpos=0.5):
        p0, p1 = self.port(a, out), self.port(b, inn)
        pts = [p0] + (via or self._route(p0, p1, out, inn)) + [p1]
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=INK, lw=1.2, zorder=2)
        self.ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2, mutation_scale=11), zorder=2)
        if label:
            i = max(0, int((len(pts) - 1) * lpos) - 0)
            (x0, y0), (x1, y1) = pts[i], pts[min(i + 1, len(pts) - 1)]
            self.ax.text((x0 + x1) / 2 + 0.08, (y0 + y1) / 2 - 0.08, label, fontsize=10.5, color="#111827", zorder=5,
                         bbox=dict(fc="white", ec="none", pad=0.5))

    @staticmethod
    def _route(p0, p1, out, inn):
        (x0, y0), (x1, y1) = p0, p1
        if abs(y0 - y1) < 1e-6 or abs(x0 - x1) < 1e-6:
            return []
        if out in "rl" and inn in "rl":
            xm = (x0 + x1) / 2
            return [(xm, y0), (xm, y1)]
        if out in "tb" and inn in "tb":
            ym = (y0 + y1) / 2
            return [(x0, ym), (x1, ym)]
        if out in "rl":
            return [(x1, y0)]
        return [(x0, y1)]

    def message(self, a, b, out, inn, dx_a=0.0, dx_b=0.0, label="", lside="r", ly=None):
        """Потік повідомлень (пунктир): кружок на початку, порожня стрілка в кінці."""
        def pt(key, side, dx):
            if self.el[key][0] == "pool":
                _, x, y, w, h = self.el[key]
                return (dx, y + h) if side == "b" else (dx, y)
            return self.port(key, side, dx)
        p0, p1 = pt(a, out, dx_a), pt(b, inn, dx_b)
        if abs(p0[0] - p1[0]) > 1e-6:
            pts = [p0, (p0[0], (p0[1] + p1[1]) / 2), (p1[0], (p0[1] + p1[1]) / 2), p1]
        else:
            pts = [p0, p1]
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=MSG, lw=1.1, ls=(0, (4, 3)), zorder=2)
        self.ax.add_patch(Circle(p0, 0.09, fc="white", ec=MSG, lw=1, zorder=6))
        self.ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>", fc="white", ec=MSG, lw=1.1, mutation_scale=12), zorder=6)
        if label:
            mx, my = pts[-2] if len(pts) > 2 else ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            self.ax.text(mx + (0.1 if lside == "r" else -0.1), ly if ly is not None else (p0[1] + p1[1]) / 2, label,
                         fontsize=8.6, color=MSG, ha="left" if lside == "r" else "right", va="center", zorder=6, style="italic")

    def save(self, path):
        self.fig.tight_layout()
        self.fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(self.fig)
        print("saved", path)




# ---------- вертикальне компонування (доріжки-стовпці, процес згори вниз) ----------
class VDiagram(Diagram):
    def __init__(self, w, h):
        self.fig, self.ax = plt.subplots(figsize=(w * 0.62, h * 0.62))
        self.ax.set_xlim(-0.1, w); self.ax.set_ylim(h, -0.1); self.ax.axis("off")
        self.el = {}

    def vpool(self, x, y, w, h, label, lanes=()):
        """Пул із заголовком угорі; lanes = [(x, ширина, назва)] — доріжки-стовпці."""
        ax = self.ax
        ax.add_patch(Rectangle((x, y), w, h, fill=False, ec=INK, lw=1.4))
        ax.add_patch(Rectangle((x, y), w, 0.6, fill=True, fc="#dfe9e3", ec=INK, lw=1.4))
        ax.text(x + w / 2, y + 0.3, label, ha="center", va="center", fontsize=13, weight="bold")
        for lx, lw_, name in lanes:
            ax.add_patch(Rectangle((lx, y + 0.6), lw_, h - 0.6, fill=False, ec=INK, lw=1))
            ax.add_patch(Rectangle((lx, y + 0.6), lw_, 0.55, fill=True, fc="#eef4f0", ec=INK, lw=1))
            ax.text(lx + lw_ / 2, y + 0.875, name, ha="center", va="center", fontsize=12)

    def vblackbox(self, key, x, y, w, h, label):
        ax = self.ax
        ax.add_patch(Rectangle((x, y), w, h, fill=True, fc="#f1f5f3", ec=INK, lw=1.4))
        ax.text(x + w / 2, y + h / 2, label, rotation=90, ha="center", va="center", fontsize=12.5, weight="bold")
        self.el[key] = ("pool", x, y, w, h)

    def side_label(self, key, text, side="r"):
        kind, x, y = self.el[key][:3]
        r = {"event": ER, "gw": 0.48, "task": TW / 2}[kind]
        if side == "r":
            self.ax.text(x + r + 0.12, y, text, ha="left", va="center", fontsize=10.5, zorder=4)
        else:
            self.ax.text(x - r - 0.12, y, text, ha="right", va="center", fontsize=10.5, zorder=4)

    def hmessage(self, elem, pool, to_pool=True, dy=0.0, label=""):
        """Горизонтальний потік повідомлень між лівим краєм елемента і правим краєм пулу."""
        kind, x, y = self.el[elem][:3]
        hw = {"task": TW / 2, "event": ER, "gw": 0.48}[kind]
        if kind == "event":
            hw = (ER ** 2 - dy ** 2) ** 0.5
        px = self.el[pool][1] + self.el[pool][3]
        a, b = ((x - hw, y + dy), (px, y + dy)) if to_pool else ((px, y + dy), (x - hw, y + dy))
        self.ax.plot([a[0], b[0]], [a[1], b[1]], color=MSG, lw=1.1, ls=(0, (4, 3)), zorder=2)
        self.ax.add_patch(Circle(a, 0.09, fc="white", ec=MSG, lw=1, zorder=6))
        self.ax.annotate("", xy=b, xytext=(b[0] + (0.3 if to_pool else -0.3), b[1]),
                         arrowprops=dict(arrowstyle="-|>", fc="white", ec=MSG, lw=1.1, mutation_scale=13), zorder=6)
        if label:
            self.ax.text(px + 0.12, y + dy - 0.08, label, ha="left", va="bottom", fontsize=10, color=MSG,
                         style="italic", zorder=6)
