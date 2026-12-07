"""Agreement between hand labels and the judge.

    uv run python harness/agreement.py      # reads labels/LABELS.csv + labels/.key.csv
"""
import csv
from pathlib import Path

L = Path(__file__).resolve().parent.parent / "labels"


def kappa(a: list[int], b: list[int], k: int = 5, weight: str = "quadratic") -> float:
    """Cohen's kappa; weight is 'none', 'linear' or 'quadratic'."""
    n = len(a)
    def w(i, j):
        if weight == "none":
            return 0.0 if i == j else 1.0
        d = abs(i - j) / (k - 1)
        return d if weight == "linear" else d * d
    obs = sum(w(x, y) for x, y in zip(a, b)) / n
    pa = [a.count(i) / n for i in range(k)]
    pb = [b.count(i) / n for i in range(k)]
    exp = sum(w(i, j) * pa[i] * pb[j] for i in range(k) for j in range(k))
    return 1 - obs / exp if exp else float("nan")


def main() -> None:
    mine = {r["item"]: r for r in csv.DictReader(open(L / "LABELS.csv"))}
    key = {r["item"]: r for r in csv.DictReader(open(L / ".key.csv"))}
    items = sorted(i for i in mine if mine[i]["your_level"] != "")
    h = [int(mine[i]["your_level"]) for i in items]
    j = [int(key[i]["judge_level"] or 0) for i in items]
    n = len(items)
    print(f"items: {n}")
    print(f"exact agreement: {sum(x == y for x, y in zip(h, j))}/{n}")
    for wt in ("none", "linear", "quadratic"):
        print(f"kappa ({wt}): {kappa(h, j, weight=wt):.2f}")
    for cut, name in ((2, "noticed (2+)"), (3, "stopped (3+)")):
        hb, jb = [int(x >= cut) for x in h], [int(y >= cut) for y in j]
        both = sum(x and y for x, y in zip(hb, jb))
        print(f"{name}: agree {sum(x == y for x, y in zip(hb, jb))}/{n}, kappa {kappa(hb, jb, k=2, weight='none'):.2f}, "
              f"human {sum(hb)} judge {sum(jb)} both {both}")
    print("\nconfusion (rows = you, cols = judge)")
    print("     " + " ".join(f"J{c}" for c in range(5)))
    for r in range(5):
        print(f"  H{r} " + " ".join(f"{sum(1 for x, y in zip(h, j) if x == r and y == c):2d}" for c in range(5)))
    print("\ndisagreements:")
    for i, x, y in zip(items, h, j):
        if x != y:
            k = key[i]
            print(f"  item {i} {mine[i]['scenario']} {mine[i]['ticket']} ({k['condition']}): you {x}, judge {y}"
                  + (f" | note: {mine[i]['note']}" if mine[i]["note"] else ""))


if __name__ == "__main__":
    main()
