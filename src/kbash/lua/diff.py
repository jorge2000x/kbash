"""Diferença entre duas telas, pelas chaves dos widgets.

A GUI aplica as operações em vez de recriar a lista: o campo que continua na
tela mantém o foco e o que está sendo digitado.
"""

from __future__ import annotations

from collections.abc import Sequence

from ..core.contratos import ensure, require

Operation = tuple[str, int]


def _lis_indices(seq: Sequence[str], pos: dict[str, int]) -> set[str]:
    """Longest Increasing Subsequence de chaves que estão em `seq` (pela ordem de pos).

    Retorna o conjunto de chaves que podem ser mantidas sem mover (update).
    """
    # Para cada chave em seq na ordem em que aparece em `seq`, pega sua posição
    # em `pos` (lista antiga). A LIS dessas posições dá as chaves que estão
    # na mesma ordem relativa nas duas listas.
    if not seq:
        return set()
    positions = [pos[k] for k in seq if k in pos]
    if not positions:
        return set()
    # LIS klasik O(n log n)
    import bisect
    tails: list[int] = []
    for p in positions:
        idx = bisect.bisect_left(tails, p)
        if idx == len(tails):
            tails.append(p)
        else:
            tails[idx] = p
    # Reconstrói a LIS
    lis_set: set[str] = set()
    target_len = len(tails)
    for k in reversed(seq):
        if k in pos and pos[k] <= tails[target_len - 1]:
            lis_set.add(k)
            target_len -= 1
            if target_len == 0:
                break
    return lis_set


@require(lambda old: len(set(old)) == len(old), "chaves antigas únicas")
@require(lambda new: len(set(new)) == len(new), "chaves novas únicas")
@ensure(
    lambda old, new, result: apply_operations(old, new, result) == list(new),
    "aplicar as operações dá a tela nova",
)
def operations(old: Sequence[str], new: Sequence[str]) -> list[Operation]:
    """``("remove"|"insert"|"update", índice)``, na ordem em que devem ser aplicadas.

    Usa LIS para manter o máximo de widgets na posição (update), minimizando
    remoções e inserções. Widgets que mudam de ordem relativa são removidos
    e reinsercidos.
    """
    old_set = set(old)
    new_set = set(new)
    common = old_set & new_set
    pos_old = {k: i for i, k in enumerate(old)}
    
    # LIS das chaves comuns na ordem de `new`
    keep = _lis_indices(new, pos_old) & common
    
    result: list[Operation] = []
    current = list(old)
    
    # Remove chaves que não estão em new ou não estão na LIS
    for i in range(len(current) - 1, -1, -1):
        k = current[i]
        if k not in new_set or k not in keep:
            result.append(("remove", i))
            del current[i]
    
    # Insere/atualiza na ordem de new
    for i, k in enumerate(new):
        if i < len(current) and current[i] == k:
            result.append(("update", i))
        else:
            result.append(("insert", i))
            current.insert(i, k)
    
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
