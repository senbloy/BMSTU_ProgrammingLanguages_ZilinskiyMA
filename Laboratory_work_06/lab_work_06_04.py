from pathlib import Path


def process(values):
    largest = values[0]
    positive = []
    for index, value in enumerate(values):
        if abs(value) > abs(largest):
            largest = value
        if value > 0 and len(positive) < 2:
            positive.append(index)
    between = None
    if len(positive) == 2:
        between = sum(values[positive[0] + 1:positive[1]])
    ordered = [value for value in values if value != 0]
    ordered.extend([0.0] * (len(values) - len(ordered)))
    return largest, between, ordered


def main():
    fields = Path("input_04.txt").read_text(encoding="utf-8").split()
    n = int(fields[0])
    values = list(map(float, fields[1:]))
    if not 5 <= n <= 30 or len(values) != n:
        raise ValueError("Нужно от 5 до 30 элементов и ровно N чисел.")
    largest, between, ordered = process(values)
    result = f"Максимальный по модулю элемент: {largest:.3f}\n"
    if between is None:
        result += "В массиве нет двух положительных элементов\n"
    else:
        result += f"Сумма между первыми положительными: {between:.3f}\n"
    result += "Нули в конце: " + " ".join(f"{v:.3f}" for v in ordered) + "\n"
    Path("output_04.txt").write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
