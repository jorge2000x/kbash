"""Diferença entre duas telas, pelas chaves dos widgets.

A GUI aplica as operações em vez de recriar a lista: o campo que continua na
tela mantém o foco e o que está sendo digitado.
"""

from __future__ import annotations

from collections.abc import Sequence

from ..core.contratos import ensure, require

Operation = tuple[str, int]


@require(lambda old: len(set(old)) == len(old), "chaves antigas únicas")
@require(lambda new: len(set(new)) == len(new), "chaves novas únicas")
@ensure(
    lambda old, new, result: apply_operations(old, new, result) == list(new),
    "aplicar as operações dá a tela nova",
)
def operations(old: Sequence[str], new: Sequence[str]) -> list[Operation]:
    """``("remove"|"insert"|"update", índice)``, na ordem em que devem ser aplicadas.

    Mantém um dicionário de posições para lookup O(1).
    """
    current = list(old)
    pos = {k: i for i, k in enumerate(current)}
    wanted = set(new)
    result: list[Operation] = []
    for index, key in enumerate(new):
        while index < len(current) and current[index] != key and (
            current[index] not in wanted or (key in pos and pos[key] > index)
        ):
            removed = current.pop(index)
            result.append(("remove", index))
            del pos[removed]
            for k in pos:
                if pos[k] > index:
                    pos[k] -= 1
        if index < len(current) and current[index] == key:
            result.append(("update", index))
        else:
            result.append(("insert", index))
            current.insert(index, key)
            for k in pos:
                if pos[k] >= index:
                    pos[k] += 1
            pos[key] = index
    while len(current) > len(new):
        removed = current.pop()
        result.append(("remove", len(current)))
        del pos[removed]
    return result


@ensure(lambda new, result: len(result) == len(new), "mesmo tamanho da tela nova")
def apply_operations(old: Sequence[str], new: Sequence[str], ops: Sequence[Operation]) -> list[str]:
    """Aplica ``ops`` sobre as chaves antigas (o que o modelo Qt faz com as linhas)."""
    current = list(old)
    for op, index in ops:
        if op == "remove":
            del current[index]
        elif op == "insert":
            current.insert(index, new[index])
        else:
            current[index] = new[index]
    return current
