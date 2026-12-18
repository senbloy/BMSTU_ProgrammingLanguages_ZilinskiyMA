def disasm(bytecode):
    lines = [" IP   OP               ARG"]
    for ip, instruction in enumerate(bytecode.code):
        op, arg = instruction.op, instruction.arg
        argument = "" if arg is None else str(arg)
        if op == "LOAD_CONST":
            argument += f"  # {bytecode.consts[arg]!r}"
        elif op in {"LOAD_VAR", "STORE_VAR"}:
            argument += f"  # {bytecode.names[arg]}"
        elif op == "CALL":
            name, argc = arg
            argument = f"{name}, {argc}"
        lines.append(f"{ip:3}   {op:16} {argument}".rstrip())
    return "\n".join(lines)
