from pathlib import Path


def smooth(matrix):
    size = len(matrix)
    result = []
    for i in range(size):
        row = []
        for j in range(size):
            neighbors = [
                matrix[k][m]
                for k in range(max(0, i - 1), min(size, i + 2))
                for m in range(max(0, j - 1), min(size, j + 2))
                if (k, m) != (i, j)
            ]
            row.append(sum(neighbors) / len(neighbors))
        result.append(row)
    return result


def main():
    fields = Path("input_05.txt").read_text(encoding="utf-8").split()
    n = int(fields[0])
    values = list(map(float, fields[1:]))
    if n < 2 or len(values) != n * n:
        raise ValueError("Нужна квадратная матрица размера N ≥ 2.")
    matrix = [values[i:i + n] for i in range(0, n * n, n)]
    result = smooth(matrix)
    total = sum(abs(result[i][j]) for i in range(n) for j in range(i))
    lines = ["Сглаженная матрица"]
    lines.extend(" ".join(f"{v:.3f}" for v in row) for row in result)
    lines.append(f"Сумма модулей ниже главной диагонали: {total:.3f}")
    Path("output_05.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
