from math import isfinite
import turtle as tr


def series(x, eps=0.001):
    term = total = x
    n = 0
    while True:
        term *= -(x * x) * (2 * n + 1) / (2 * n + 3)
        total += term
        n += 1
        if abs(term) < eps:
            return total


def tabulate(start, end, step):
    if not all(map(isfinite, (start, end, step))):
        raise ValueError("Все значения должны быть конечными.")
    if not -1 <= start <= end <= 1 or step <= 0:
        raise ValueError("Нужно −1 ≤ Xнач ≤ Xкон ≤ 1 и шаг > 0.")
    count = int((end - start) / step + 1e-10)
    if count > 10_000:
        raise ValueError("Слишком много точек.")
    return [(x, series(x)) for x in
            (min(end, start + i * step) for i in range(count + 1))]


def main():
    start = float(input("Введите Xнач: "))
    end = float(input("Введите Xкон: "))
    step = float(input("Введите шаг: "))
    points = tabulate(start, end, step)
    tr.setup(780, 560)
    tr.setworldcoordinates(-1.15, -1, 1.15, 1)
    tr.title("Лабораторная № 7. Арктангенс, вариант 9")
    tr.hideturtle()
    tr.tracer(0)
    for x1, y1, x2, y2 in [(-1.1, 0, 1.1, 0), (0, -0.9, 0, 0.9)]:
        tr.penup()
        tr.goto(x1, y1)
        tr.pendown()
        tr.goto(x2, y2)
    tr.color("green")
    tr.penup()
    tr.goto(*points[0])
    tr.pendown()
    for point in points[1:]:
        tr.goto(*point)
    if len(points) == 1:
        tr.dot(4)
    tr.update()
    tr.done()


if __name__ == "__main__":
    main()
