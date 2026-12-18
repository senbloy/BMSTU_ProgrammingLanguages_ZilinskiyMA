from compiler import BINARY, DEFAULTS, UNARY
from ast_nodes import Assign, BinOp, Block, Declare, If, Literal, Print, Return, Unary, Variable, While
from vm import BINARY_OPS, UNARY_OPS


class ReturnSignal(Exception):
    pass


def interpret(program, output=print):
    variables = {}

    def evaluate(node):
        match node:
            case Literal(value):
                return value
            case Variable(name):
                if name not in variables:
                    raise RuntimeError(f"Не определена переменная {name!r}")
                return variables[name]
            case Unary(op, operand):
                return UNARY_OPS[UNARY[op]](evaluate(operand))
            case BinOp("&&", left, right):
                return bool(evaluate(left) and evaluate(right))
            case BinOp("||", left, right):
                return bool(evaluate(left) or evaluate(right))
            case BinOp(op, left, right):
                return BINARY_OPS[BINARY[op]](evaluate(left), evaluate(right))
            case _:
                raise TypeError(f"Unknown expression: {node!r}")

    def execute(body):
        for node in body:
            match node:
                case Declare(name, type_name, value):
                    variables[name] = DEFAULTS[type_name] if value is None else evaluate(value)
                case Assign(name, "=", value):
                    variables[name] = evaluate(value)
                case Assign(name, op, value):
                    variables[name] = evaluate(BinOp(op[0], Variable(name), value))
                case Block(inner):
                    execute(inner)
                case If(condition, then_body, else_body):
                    execute(then_body if evaluate(condition) else else_body)
                case While(condition, loop_body):
                    while evaluate(condition):
                        execute(loop_body)
                case Print(args):
                    output(*(evaluate(arg) for arg in args))
                case Return(value):
                    raise ReturnSignal(None if value is None else evaluate(value))
                case _:
                    raise TypeError(f"Unknown statement: {node!r}")

    try:
        execute(program.body)
    except ReturnSignal as signal:
        return signal.args[0]
    except (TypeError, ZeroDivisionError) as error:
        raise RuntimeError(str(error)) from error
    return None
