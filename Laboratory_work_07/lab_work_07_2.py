from math import hypot, pi, sqrt
from random import Random
import turtle as tr


def hit(x, y, r):
    return hypot(x, y) <= r and (
        (x <= 0 and y <= 0) or (x >= 0 and y >= (x - 1) ** 2)
    )


def section(x, r):
    return max(0.0, sqrt(max(0.0, r * r - x * x)) - (x - 1) ** 2)


def reference(r, steps=20_000):
    dx = r / steps
    upper = sum(section((i + 0.5) * dx, r) for i in range(steps)) * dx
    return pi * r * r / 4 + upper


def simulate(r, n):
    rng = Random(9)
    points = []
    for _ in range(n):
        x, y = rng.uniform(-r, r), rng.uniform(-r, r)
        points.append((x, y, hit(x, y, r)))
    count = sum(inside for _, _, inside in points)
    return points, count, 4 * r * r * count / n


def main():
    r = float(input("Радиус R: "))
    n = int(input("Число испытаний N: "))
    if not 0 < r <= 100 or not 1 <= n <= 10_000:
        raise ValueError("Нужно 0 < R ≤ 100 и 1 ≤ N ≤ 10000.")
    points, count, area = simulate(r, n)
    exact = reference(r)
    error = 100 * abs(area - exact) / exact
    print(f"K = {count}, S = {area:.5f}, Sэт = {exact:.5f}, δ = {error:.2f}%")
    tr.setup(700, 700)
    tr.setworldcoordinates(-1.15 * r, -1.15 * r, 1.15 * r, 1.15 * r)
    tr.title("Лабораторная № 7. Мишень, вариант 9")
    tr.hideturtle()
    tr.tracer(0)
    tr.penup()
    for x, y, inside in points:
        tr.goto(x, y)
        tr.dot(2, "green" if inside else "lightgray")
    tr.update()
    tr.done()


if __name__ == "__main__":
    main()
