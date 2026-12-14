"""Medidas pareadas e conjuntos de escolhas. A análise só lê trajetórias já encerradas."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import numpy as np

from .ensaios import dimensions, protocol


METADATA = "block case limit seed key world days".split()
PRIMARY = tuple(protocol()["evaluation"]["primary"])
OTHER = (
    "effort",
    "hours_search",
    "net_search",
    "labor_raw",
    "labor_per_service",
    "volume",
    "inventory_days",
    "d20_full",
    "service20_60",
    "worst60",
    "food20",
    "group5",
    "end20",
    "end_service",
    "search",
    "property_share",
    "gross_passive",
    "net_passive",
    "physical_passive",
    "partial_wealth",
    "diffusion180",
    "diffusion360",
    "adoptions",
    "tech",
    "training",
    "research",
    "failures",
    "treasury_days",
)
FACTORS = ("rede", "imediato", "aberto")


class Data:
    """Uma observação por sequência dentro de cada ambiente, mesmo quando a tabela é empilhada."""

    def __init__(self, rows):
        self.names = tuple(k for k in rows[0] if k not in METADATA) + ("hours_search", "net_search")
        self.cols = {k: i for i, k in enumerate(self.names)}
        worlds = {}
        groups = defaultdict(lambda: defaultdict(dict))
        for row in rows:
            code, case, key = row["block"], row["case"], row["key"]
            level = int(row["limit"])
            seed = int(row["seed"])
            stamp = (row["world"], int(row["days"]))
            if worlds.setdefault((code, case, seed), stamp) != stamp:
                raise ValueError("Mundos divergentes dentro do par.")
            target = groups[code, case, level][key]
            if case == "media" or seed in target:
                raise ValueError("Duplicação na trajetória.")
            score = [float(row[k]) for k in self.names[:-2]]
            score.extend(score[self.cols[k]] + score[self.cols["search"]] for k in ("effort", "net_hours"))
            target[seed] = score
        self.table = {}
        self.seeds = {}
        pool = defaultdict(list)
        arms = {}
        for (code, case, level), group in groups.items():
            if set(group) != arms.setdefault(code, set(group)):
                raise ValueError("Conjunto de tratamentos incompleto.")
            matrix = {}
            for key, rep in group.items():
                seeds = sorted(rep)
                if seeds != self.seeds.setdefault(code, seeds):
                    raise ValueError("Par incompleto.")
                matrix[key] = np.array([rep[i] for i in seeds])
                if not np.isfinite(matrix[key]).all():
                    raise ValueError("Resultado não finito.")
            self.table[code, case, level] = matrix
            pool[code, level].append(matrix)
        for (code, level), sets in pool.items():
            self.table[code, "media", level] = {
                key: np.mean([m[key] for m in sets], axis=0) for key in sets[0]
            }

    def pair(self, matrix, weights, names):
        if abs(sum(weights.values())) > 1.0e-9:
            raise ValueError("Contraste sem referência.")
        idx = [self.cols[k] for k in names]
        return sum(matrix[key][:, idx] * v for key, v in weights.items())

    def row(self, code, case, level, key):
        x = self.table[code, case, level][key]
        return dict(
            block=code,
            case=case,
            limit=level,
            key=key,
            n=len(x),
            **dict(zip(self.names, x.mean(axis=0), strict=True)),
        )

    def averages(self):
        for group, matrix in self.table.items():
            for key in matrix:
                yield self.row(*group, key)


@lru_cache
def samples(n):
    cfg = protocol()["evaluation"]
    rng = np.random.default_rng(cfg["generator"])
    choice = rng.integers(n, size=(cfg["resamples"], n))
    w = np.eye(n)[choice].mean(axis=1)
    w.flags.writeable = False
    return w


def intervals(x):
    lower, upper = np.quantile(samples(len(x)) @ x, [0.025, 0.975], axis=0)
    return lower, x.mean(axis=0), upper


def common_band(x):
    mean = x.mean(axis=0)
    residual = samples(len(x)) @ x - mean
    sd = residual.std(axis=0, ddof=1)
    sd[sd < 1.0e-13] = 0.0
    z = np.divide(residual, sd, out=np.zeros_like(residual), where=sd > 0)
    width = float(np.quantile(abs(z).max(axis=1), 0.95)) * sd
    return mean - width, mean, mean + width


def factors():
    result = {}
    for size in (1, 2):
        for ix in combinations(range(len(FACTORS)), size):
            name = "_".join(FACTORS[i] for i in ix)
            result[name] = {
                k: float(np.prod([1 if k[i + 1] == "1" else -1 for i in ix])) / (2 ** (len(FACTORS) - size))
                for k in dimensions()
            }
    return result


def interpolate(series, hours):
    """Somente dentro de segmentos entre dois tetos consecutivos, em ordem de teto."""
    points = sorted(series, key=lambda x: x["limit"])
    for a, b in zip(points, points[1:]):
        x0, x1 = a["hours_search"], b["hours_search"]
        if min(x0, x1) <= hours <= max(x0, x1):
            t = (hours - x0) / (x1 - x0) if x1 != x0 else 0.0
            return {k: a[k] + t * (b[k] - a[k]) for k in a if k not in ("block", "case", "limit", "key", "n")}
    return None


def frontier(series, coverage, max_deficit, min_capacity):
    feasible = [
        r
        for r in series
        if r["service"] >= coverage and r["d20_60"] <= max_deficit and r["capacity"] >= min_capacity
    ]
    return min(feasible, key=lambda r: (r["hours_search"], r["limit"]), default=None)
