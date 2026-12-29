"""Each assessment takes one question from each group of its level."""
import random

def groups(*rows: str) -> list[set[str]]:
    return [set(row.split()) for row in rows]


BLUEPRINT = {
    1: groups("b-even-odd b-leap b-grade", "b-sum-to-n b-table b-digit-sum",
              "b-array-sum b-largest b-smallest", "b-vowels b-reverse b-char-count",
              "b-palindrome b-count-even b-factors"),
    2: groups("i-factorial i-fibonacci i-power", "i-gcd i-prime i-binary",
              "i-binary-search i-sort i-merge", "i-anagram i-first-unique i-two-sum",
              "i-brackets i-second-largest i-rotate"),
    3: groups("a-max-subarray a-lcs a-lis", "a-min-coins a-knapsack a-coin-ways",
              "a-shortest-path a-islands a-dijkstra", "a-grid-path a-edit-distance a-window-max",
              "a-tree-height a-components a-meetings"),
}


def pick(level: int, ordered: list, count: int) -> list:
    """`ordered` is already sorted: unseen questions first, then least recently seen."""
    order = list(range(len(BLUEPRINT[level])))
    random.shuffle(order)
    chosen = []
    for i in order:
        chosen += [q for q in ordered if q.id in BLUEPRINT[level][i]][:1]
    chosen += [q for q in ordered if q not in chosen]  # fills any gap
    return chosen[:count]
