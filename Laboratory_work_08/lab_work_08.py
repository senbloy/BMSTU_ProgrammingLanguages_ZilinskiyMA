import math
import tkinter as tk
from decimal import Decimal, localcontext
from tkinter import ttk


PI = Decimal(
    "3.141592653589793238462643383279502884197169399375105820974944592307816406286"
    "208998628034825342117067982148086513282306647093844609550582231725359408128"
)


def taylor_cos(x: float, epsilon: float) -> float:
    """Evaluate the cosine series after reducing the argument to [-pi, pi]."""
    if abs(x) > math.pi:
        with localcontext() as context:
            context.prec = 165
            x = float(Decimal.from_float(x).remainder_near(2 * PI))
    terms = [1.0]
    term = 1.0
    degree = 0
    while True:
        degree += 2
        term *= -x * x / (degree * (degree - 1))
        if abs(term) <= epsilon and degree >= 4:
            return math.fsum(terms)
        terms.append(term)


def sample(start, end, step, epsilon, offset):
    if not all(map(math.isfinite, (start, end, step, epsilon, offset))):
        raise ValueError("Введите конечные числа.")
    if max(abs(start), abs(end), abs(offset)) > 1e100:
        raise ValueError("Модули границ и смещения не должны превышать 10¹⁰⁰.")
    if start >= end or step <= 0 or not 1e-14 <= epsilon <= 1:
        raise ValueError("Нужны Xнач < Xкон, шаг > 0 и 10⁻¹⁴ ≤ ε ≤ 1.")
    intervals = (end - start) / step
    if intervals > 20_000:
        raise ValueError("Увеличьте шаг, чтобы получить не более 20 001 точки.")
    if start + step == start:
        raise ValueError("Шаг слишком мал для заданного масштаба.")
    points = [start + i * step for i in range(1, math.ceil(intervals))
              if start < start + i * step < end]
    points = [start, *points, end]
    return [(x, taylor_cos(x, epsilon), math.cos(x) + offset) for x in points]


class PlotApp:
    def __init__(self, root):
        root.title("Лабораторная № 8 — графики функций, вариант 9")
        root.geometry(f"{int(root.winfo_screenwidth() * .82)}x"
                      f"{int(root.winfo_screenheight() * .72)}")
        controls = ttk.Frame(root, padding=8)
        controls.pack(fill="x")
        self.fields = []
        for label, default in zip(("Xнач", "Xкон", "Δx", "ε", "b"),
                                  ("-6.28", "6.28", "0.05", "1e-8", "0.5")):
            ttk.Label(controls, text=label).pack(side="left", padx=3)
            entry = ttk.Entry(controls, width=9)
            entry.insert(0, default)
            entry.pack(side="left", padx=(0, 7))
            entry.bind("<Return>", self.update)
            self.fields.append(entry)
        ttk.Button(controls, text="Построить", command=self.update).pack(side="left")
        ttk.Button(controls, text="Выход", command=root.destroy).pack(side="right")
        self.status = ttk.Label(root, padding=(8, 3))
        self.status.pack(fill="x")
        self.canvas = tk.Canvas(root, background="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.points = []
        self.canvas.bind("<Configure>", self.draw)
        root.update_idletasks()
        root.minsize(max(580, controls.winfo_reqwidth()), 360)
        root.after_idle(self.update)

    def update(self, _event=None):
        try:
            self.points = sample(*(float(entry.get().replace(",", "."))
                                   for entry in self.fields))
        except ValueError as error:
            self.status.configure(text=f"Ошибка: {error}", foreground="#a52222")
            return
        self.status.configure(text=f"Точек на каждом графике: {len(self.points)}",
                              foreground="#194d38")
        self.draw()

    def draw(self, _event=None):
        canvas = self.canvas
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if not self.points or width < 160 or height < 140:
            return
        canvas.delete("all")
        xmin, xmax = self.points[0][0], self.points[-1][0]
        ymin = min(min(y, z) for _, y, z in self.points)
        ymax = max(max(y, z) for _, y, z in self.points)
        pad = (ymax - ymin) * .09 if ymax > ymin else max(abs(ymin) * .09, 1)
        ymin, ymax = ymin - pad, ymax + pad
        left, top, right, bottom = 90, 50, width - 32, height - 48

        def sx(x):
            return left + (x - xmin) / (xmax - xmin) * (right - left)

        def sy(y):
            return bottom - (y - ymin) / (ymax - ymin) * (bottom - top)

        for i in range(7):
            fraction = i / 6
            x, y = xmin + (xmax - xmin) * fraction, ymin + (ymax - ymin) * fraction
            canvas.create_line(sx(x), top, sx(x), bottom, fill="#e1e6ec")
            canvas.create_line(left, sy(y), right, sy(y), fill="#e1e6ec")
            canvas.create_text(sx(x), bottom + 12, text=f"{x:.4g}")
            canvas.create_text(left - 9, sy(y), text=f"{y:.4g}", anchor="e")
        canvas.create_rectangle(left, top, right, bottom, outline="#344153")
        axis_x = sx(min(max(0, xmin), xmax))
        axis_y = sy(min(max(0, ymin), ymax))
        canvas.create_line(left, axis_y, right, axis_y, arrow="last", fill="#344153")
        canvas.create_line(axis_x, bottom, axis_x, top, arrow="last", fill="#344153")
        for index, color in ((1, "#1466b8"), (2, "#c53d35")):
            coords = [value for row in self.points for value in (sx(row[0]), sy(row[index]))]
            canvas.create_line(*coords, fill=color, width=2, smooth=True)
        canvas.create_text(width / 2, 15, text="Графики функций, вариант 9",
                           font=("TkDefaultFont", 11, "bold"))
        canvas.create_text(width / 2 - 85, 35, text="y(x): ряд Тейлора", fill="#1466b8")
        canvas.create_text(width / 2 + 95, 35, text="z(x) = cos(x) + b", fill="#c53d35")
        canvas.create_text(right, bottom + 30, text="x", anchor="e")
        canvas.create_text(left - 50, top - 8, text="y, z")


if __name__ == "__main__":
    window = tk.Tk()
    PlotApp(window)
    window.mainloop()
