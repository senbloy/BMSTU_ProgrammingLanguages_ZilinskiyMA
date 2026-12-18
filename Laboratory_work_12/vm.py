import operator

BINARY_OPS = {
    "ADD": operator.add, "SUB": operator.sub, "MUL": operator.mul,
    "DIV": operator.truediv, "MOD": operator.mod, "EQ": operator.eq,
    "NE": operator.ne, "LT": operator.lt, "LE": operator.le,
    "GT": operator.gt, "GE": operator.ge,
}
UNARY_OPS = {"UMINUS": operator.neg, "UPLUS": operator.pos, "NOT": operator.not_, "BOOL": bool}
UNDEFINED = object()


def run(bytecode, output=print, environment=None):
    variables = [UNDEFINED] * len(bytecode.names)
    if environment is not None:
        variables = [environment.get(name, UNDEFINED) for name in bytecode.names]
    stack = []
    ip = 0
    result = None
    while 0 <= ip < len(bytecode.code):
        instruction = bytecode.code[ip]
        ip += 1
        op, arg = instruction.op, instruction.arg
        try:
            if op == "LOAD_CONST":
                stack.append(bytecode.consts[arg])
            elif op == "LOAD_VAR":
                value = variables[arg]
                if value is UNDEFINED:
                    raise RuntimeError(f"Не определена переменная {bytecode.names[arg]!r}")
                stack.append(value)
            elif op == "STORE_VAR":
                variables[arg] = stack.pop()
            elif op in BINARY_OPS:
                right = stack.pop()
                left = stack.pop()
                stack.append(BINARY_OPS[op](left, right))
            elif op in UNARY_OPS:
                stack.append(UNARY_OPS[op](stack.pop()))
            elif op in {"JUMP_FWD", "LOOP"}:
                ip = arg
            elif op == "JUMP_IF_FALSE":
                if not stack.pop():
                    ip = arg
            elif op == "CALL":
                name, count = arg
                if name != "print" or not 0 <= count <= len(stack):
                    raise RuntimeError(f"Некорректный вызов {arg!r}")
                args = stack[len(stack) - count:]
                del stack[len(stack) - count:]
                output(*args)
            elif op in {"HALT", "RETURN"}:
                if op == "RETURN":
                    result = stack.pop()
                if stack:
                    raise RuntimeError("Стек после завершения программы не пуст")
                break
            else:
                raise RuntimeError(f"Неизвестная инструкция {op!r}")
        except IndexError as error:
            raise RuntimeError(f"Инструкция {ip - 1}: неверный индекс или пустой стек") from error
        except (TypeError, ZeroDivisionError) as error:
            raise RuntimeError(f"Инструкция {ip - 1}: {error}") from error
    else:
        raise RuntimeError(f"Недопустимый адрес инструкции: {ip}")
    if environment is not None:
        environment.update((name, value) for name, value in zip(bytecode.names, variables)
                           if value is not UNDEFINED)
    return result
