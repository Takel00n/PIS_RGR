"""Діаграма варіантів використання ReleasePulse (актори = ролі з РГР 1)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyBboxPatch  # noqa: E402

plt.rcParams["font.family"] = "DejaVu Sans"
EDGE, FILL, SUPPORT, INC = "#15803d", "#ecfdf3", "#f1f5f3", "#fff7e6"
fig, ax = plt.subplots(figsize=(10, 7.9))
ax.set_xlim(0, 15); ax.set_ylim(-0.4, 11.6); ax.axis("off")
ax.text(7.5, 11.35, "Діаграма варіантів використання ІС ReleasePulse", ha="center", fontsize=18, weight="bold")
ax.add_patch(FancyBboxPatch((2.7, 0.25), 9.6, 10.6, boxstyle="round,pad=0.05,rounding_size=0.25",
                            fill=False, ec=EDGE, lw=1.6))
ax.text(7.5, 10.55, "ReleasePulse", ha="center", fontsize=15, color=EDGE, weight="bold")

UC = {  # ключ: (x, y, текст, вид)
    "q1": (5.0, 9.75, "Переглянути топ треків\nрегіону (Q1)", "b"),
    "q9": (5.0, 8.85, "Відстежити тижневу\nдинаміку артиста (Q9)", "b"),
    "q5": (5.0, 7.95, "Знайти треки-довгожителі\nчарту (Q5)", "b"),
    "q8": (5.0, 7.05, "Оцінити вплив формату\nрелізу (Q8)", "b"),
    "q7": (5.0, 6.0, "Порівняти вартість каналів\nпросування (Q7)", "b"),
    "q2": (5.0, 4.95, "Порівняти частки\nжанрів (Q2)", "b"),
    "q6": (5.0, 4.05, "Знайти треки, сильніші\nза свій жанр (Q6)", "b"),
    "q4": (5.0, 3.15, "Знайти перспективних\nартистів (Q4)", "b"),
    "q10": (5.0, 2.25, "Оцінити охоплення\nкраїн (Q10)", "b"),
    "q3": (5.0, 1.2, "Оцінити портфель\nлейблів (Q3)", "b"),
    "flt": (9.4, 5.6, "Задати фільтри\n(регіон, період)", "i"),
    "etl": (10.0, 9.6, "Завантажити й оновити\nдані (конвеєр)", "s"),
    "dq": (10.0, 8.45, "Перевірити якість\nданих (DQ1–DQ4)", "s"),
    "unm": (10.0, 7.3, "Переглянути журнал\nнезіставлених треків", "s"),
    "dep": (10.0, 2.9, "Розгорнути систему\n(docker compose up)", "s"),
    "doc": (10.0, 1.75, "Переглянути документацію\nAPI (Swagger)", "s"),
}
for k, (x, y, t, kind) in UC.items():
    fc = {"b": FILL, "s": SUPPORT, "i": INC}[kind]
    ax.add_patch(Ellipse((x, y), 3.95, 0.86, fc=fc, ec=EDGE, lw=1.1, zorder=3))
    ax.text(x, y, t, ha="center", va="center", fontsize=12.5, zorder=4)


def actor(x, y, name):
    ax.add_patch(plt.Circle((x, y + 0.42), 0.14, fill=False, lw=1.4, zorder=3))
    ax.plot([x, x], [y + 0.28, y - 0.06], c="k", lw=1.4)
    ax.plot([x - 0.23, x + 0.23], [y + 0.16, y + 0.16], c="k", lw=1.4)
    ax.plot([x, x - 0.18], [y - 0.06, y - 0.36], c="k", lw=1.4)
    ax.plot([x, x + 0.18], [y - 0.06, y - 0.36], c="k", lw=1.4)
    ax.text(x, y - 0.5, name, ha="center", va="top", fontsize=14)


ACT = {"mk": (1.2, 8.1, "Маркетолог"), "ar": (1.2, 4.2, "A&R-менеджер"),
       "hd": (1.2, 1.3, "Керівник\nлейблу"),
       "de": (13.8, 8.45, "Інженер\nданих"), "ad": (13.8, 2.3, "Системний\nадміністратор")}
for x, y, n in ACT.values():
    actor(x, y, n)
LINKS = {"mk": ["q1", "q9", "q5", "q8", "q7"], "ar": ["q2", "q6", "q4", "q10", "q9"],
         "hd": ["q3", "q7", "q10"], "de": ["etl", "dq", "unm"], "ad": ["dep", "doc", "dq"]}
for a, ucs in LINKS.items():
    axx, ay, _ = ACT[a]
    for u in ucs:
        ux, uy, *_ = UC[u]
        sx = axx + 0.3 if axx < 7 else axx - 0.3
        ex = ux - 1.97 if axx < 7 else ux + 1.97
        ax.plot([sx, ex], [ay + 0.1, uy], c="#3f5f52", lw=0.9, zorder=1)
fx, fy, *_ = UC["flt"]
for u in ["q1", "q5", "q8", "q2", "q6", "q4", "q3"]:
    ux, uy, *_ = UC[u]
    ax.annotate("", xy=(fx - 1.9, fy + (uy - fy) * 0.12), xytext=(ux + 1.97, uy),
                arrowprops=dict(arrowstyle="->", ls="--", color="#b45309", lw=0.9))
ax.text(7.3, 6.45, "«include»", fontsize=12.5, color="#b45309", style="italic")
ax.text(7.5, -0.25, "Зелені — бізнес-варіанти; сірі — підтримка системи; помаранчевий — спільний включений варіант",
        ha="center", fontsize=12, color="#374151")
fig.savefig("use_case.png", dpi=170, bbox_inches="tight")
print("saved use_case.png")
