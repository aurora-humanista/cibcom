"""Checks the numbers quoted in RESULTS.md, GUIA.md and GUIDE.md against the files in results/.

Three checks, run by `bash scripts/check.sh docs` (the checker's own tests are in
closure-br and equilibrium-cost, which share this code):

- presence: every number a document quotes is in results/, follows from numbers that are (DERIVED,
  with the calculation), or is listed in ALLOWED with its reason (an input, a version, an example);
- position: docs_numbers.json records the lines of results/ where each quoted number stood when the
  documents were last checked. If a result changes and a quoted number is no longer on one of those
  lines, the document may be quoting an old value. Presence alone would miss that whenever the old
  value still appears elsewhere by chance, which is common with three-decimal numbers;
- parity: GUIA.md and GUIDE.md quote the same numbers (PT_ONLY and EN_ONLY list the exceptions).

After changing results/ or a document, check the documents, then refresh the record:

    python scripts/check_docs.py --update
"""
import ast
import json
import operator
import re
import sys
from decimal import ROUND_HALF_UP, Context, Decimal
from pathlib import Path

# ---- this prototype ----------------------------------------------------------------------------------
DOCS = {"RESULTS.md": False, "GUIA.md": True, "GUIDE.md": False}  # name -> decimal comma
SMALL = ["results/tables.md", "results/checks.txt"] + [f"results/charts/{c}-light.svg" for c in ("dense", "sparse", "host")]
BIG = ["results/measurements.txt", "results/host-prep-before.txt"]  # searched only when the small files lack it
LOCK = "scripts/docs_numbers.json"
UPDATE = "python scripts/check_docs.py --update"

_UK_D = "d = 1.761e-03 in checks.txt (UK-E2), written as a percentage"
_FILE = "the size of economy.bin at 10 million sectors (not kept in results/)"
ALLOWED = {  # numbers that are not results, with the reason
    "RESULTS.md": {
        "0.103": "the profit rate LabVal.java prints on the aligned UK table (not kept in results/)",
        "7.45": _FILE,
        "23.8": "the whole-process time of x before the host-side change, from an earlier session",
        "610.88": "the NVIDIA driver version",
        "2147483647": "Java's largest int, where his printout saturates",
        "0.18": _UK_D,
    },
    "GUIA.md": {"7.45": _FILE, "0.18": _UK_D, "0.5": "the 0.5× example of section 6",
                "2.0": "e = 2.0, the import rate stored in the data files"},
}
ALLOWED["GUIDE.md"] = ALLOWED["GUIA.md"]
DERIVED = {  # numbers computed in the text from results, with the calculation
    "RESULTS.md": {"2518": "6,395 - 3,877", "12201": "27,826 - 15,625"},
    "GUIA.md": {
        "0.3": "301.0 / 1000", "0.4": "356.0 / 1000", "1.0": "982.08 / 1000", "1.8": "1,782 / 1000",
        "3.3": "3,310 / 1000", "5.2": "5,188 / 1000",
    },
}
DERIVED["GUIDE.md"] = DERIVED["GUIA.md"]
PT_ONLY: dict[str, str] = {}
EN_ONLY: dict[str, str] = {}
# -------------------------------------------------------------------------------------------------------


def doc_numbers(text: str, decimal_comma: bool) -> set[str]:
    """Decimals (normalised to a point) and grouped integers (as plain digits) outside code blocks."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    dec, grp = (",", ".") if decimal_comma else (".", ",")
    d, g = re.escape(dec), re.escape(grp)
    decimals = re.findall(rf"(?<![\w.,])\d+{d}\d+(?!\d|{d}\d)", text)
    grouped = re.findall(rf"(?<![\w.,])[1-9]\d{{0,2}}(?:{g}\d{{3}})+(?!\d|{g}\d)", text)
    return {x.replace(dec, ".") for x in decimals} | {x.replace(grp, "") for x in grouped}


_OPERATORS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def evaluate(expression: str) -> tuple[Decimal, set[str]]:
    """The value of an arithmetic expression (numbers, + − × ÷, brackets), in decimal arithmetic, and
    the results it uses: its decimals and grouped integers (plain integers are constants)."""
    sources = set()

    def ungroup(m: re.Match) -> str:
        sources.add(m.group(0).replace(",", ""))
        return m.group(0).replace(",", "")

    plain = re.sub(r"\d{1,3}(?:,\d{3})+", ungroup, expression)

    def value(node: ast.AST) -> Decimal:
        if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
            return _OPERATORS[type(node.op)](value(node.left), value(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -value(node.operand)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            text = ast.get_source_segment(plain, node)
            if "." in text:
                sources.add(text)
            return Decimal(text)
        raise ValueError(f"not an arithmetic expression: {expression!r}")

    try:
        tree = ast.parse(plain, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"not an arithmetic expression: {expression!r}") from e
    return value(tree.body), sources


def follows(number: str, expression: str) -> bool:
    """Whether the expression, rounded half up to the number's last digit, gives the number."""
    q = Decimal(number)
    return evaluate(expression)[0].quantize(q, rounding=ROUND_HALF_UP) == q


_DECIMAL = re.compile(r"(?<![\d.])\d+\.\d+")
_WIDE = Context(prec=200)  # rounding a long result (a CSV cell) needs more digits than the default 28


class Corpus:
    """The lines of the result files, each with an id "path:line"; for a chart (.svg), only its text
    (labels, title, description), one element per line, with ids "path#k". A quoted decimal is found
    on a line holding a result that rounds half up to it (0.0396 for 0.04, not for 0.03); a quoted
    integer, where it is written whole (digits or grouped)."""

    def __init__(self, root: Path, small: list[str], big: list[str]):
        self.small = self._lines(root, small)
        self.big = self._lines(root, big)
        self._rounded: dict[tuple[int, int], dict[str, list[str]]] = {}

    @staticmethod
    def _lines(root: Path, paths: list[str]) -> list[tuple[str, str]]:
        out = []
        for p in paths:
            text = (root / p).read_text(encoding="utf-8")
            if p.endswith(".svg"):
                parts = re.findall(r"<(text|title|desc)\b[^>]*>(.*?)</\1>", text, flags=re.S)
                labels = [re.sub(r"<[^>]+>", " ", body) for _tag, body in parts]
                labels += re.findall(r'aria-label="([^"]*)"', text)
                out += [(f"{p}#{k}", label) for k, label in enumerate(labels, 1)]
            else:
                out += [(f"{p}:{k}", line) for k, line in enumerate(text.splitlines(), 1)]
        return out

    def _rounded_index(self, which: int, places: int) -> dict[str, list[str]]:
        """For the small (0) or big (1) files: each decimal with at least `places` digits after the
        point, rounded half up to `places` -> the lines that hold it (built once per file set and places)."""
        key = (which, places)
        if key not in self._rounded:
            unit, index = Decimal(1).scaleb(-places), {}
            for lid, line in (self.small, self.big)[which]:
                for token in set(_DECIMAL.findall(line)):
                    if places <= len(token) - token.index(".") - 1 and len(token) < 150:
                        value = format(Decimal(token).quantize(unit, rounding=ROUND_HALF_UP, context=_WIDE), "f")
                        hits = index.setdefault(value, [])
                        if not hits or hits[-1] != lid:
                            hits.append(lid)
            self._rounded[key] = index
        return self._rounded[key]

    def locate(self, number: str) -> list[str]:
        if "." in number:
            places = len(number) - number.index(".") - 1
            for which in (0, 1):
                hits = self._rounded_index(which, places).get(number)
                if hits:
                    return hits
            return []
        grouped = f"{int(number):,}"
        pattern = re.compile(rf"(?<![\d.,])(?:{number}|{re.escape(grouped)})(?![\d,]|\.\d)")
        for lines in (self.small, self.big):
            hits = [lid for lid, line in lines if pattern.search(line)]
            if hits:
                return hits
        return []


def quoted(numbers: set[str], allowed: dict[str, str], derived: dict[str, str]) -> set[str]:
    """The results a document depends on: what it quotes, less the exceptions, plus the results its
    derived numbers are computed from."""
    out = numbers - set(allowed) - set(derived)
    for n in set(derived) & numbers:
        out |= evaluate(derived[n])[1]
    return out


def problems(docs: dict[str, set[str]], allowed: dict[str, dict[str, str]], corpus: Corpus,
             lock: dict[str, list[str]], derived: dict[str, dict[str, str]] | None = None) -> list[str]:
    derived = derived or {}
    out = []
    for name, numbers in docs.items():
        exc, der = allowed.get(name, {}), derived.get(name, {})
        for n in sorted((set(exc) | set(der)) - numbers):
            out.append(f"{name}: the exception {n} is no longer in the document; remove it from ALLOWED or DERIVED")
        for n in sorted(set(der) & numbers):
            if not follows(n, der[n]):
                out.append(f"{name}: {n} does not follow from {der[n]}")
        for n in sorted(quoted(numbers, exc, der)):
            where = corpus.locate(n)
            if not where:
                out.append(f"{name}: {n} is not in the results (a stale number, or an exception to list)")
            elif n not in lock:
                out.append(f"{name}: {n} is not in {LOCK}; check it, then run {UPDATE}")
            else:
                gone = sorted(set(lock[n]) - set(where))
                if gone:
                    shown = ", ".join(gone[:3]) + (f" and {len(gone) - 3} more" if len(gone) > 3 else "")
                    out.append(f"{name}: {n} is no longer at {shown} in the results; the result may have "
                               f"changed: check the document, then run {UPDATE}")
    return out


def _docs(root: Path) -> dict[str, set[str]]:
    return {name: doc_numbers((root / name).read_text(encoding="utf-8"), comma) for name, comma in DOCS.items()}


def locked_numbers(root: Path) -> set[str]:
    return {n for name, numbers in _docs(root).items()
            for n in quoted(numbers, ALLOWED.get(name, {}), DERIVED.get(name, {}))}


def parity(pt: set[str], en: set[str]) -> list[str]:
    """The Portuguese and English guides must quote the same numbers, less those only one of them has."""
    pt, en = pt - set(PT_ONLY), en - set(EN_ONLY)
    return ([f"GUIA.md quotes {n} and GUIDE.md does not" for n in sorted(pt - en, key=float)]
            + [f"GUIDE.md quotes {n} and GUIA.md does not" for n in sorted(en - pt, key=float)])


def check(root: Path) -> list[str]:
    lock = json.loads((root / LOCK).read_text(encoding="utf-8"))["numbers"]
    docs = _docs(root)
    return problems(docs, ALLOWED, Corpus(root, SMALL, BIG), lock, DERIVED) + parity(docs["GUIA.md"], docs["GUIDE.md"])


def update(root: Path) -> int:
    corpus = Corpus(root, SMALL, BIG)
    missing = sorted(n for n in locked_numbers(root) if not corpus.locate(n))
    if missing:
        print("not in the results, so not recorded:", ", ".join(missing), file=sys.stderr)
        return 1
    numbers = {n: corpus.locate(n) for n in sorted(locked_numbers(root), key=lambda x: (len(x), x))}
    (root / LOCK).write_text(json.dumps({"numbers": numbers}, indent=1, ensure_ascii=False) + "\n",
                             encoding="utf-8", newline="\n")
    print(f"recorded {len(numbers)} numbers in {LOCK}")
    return 0


def main(root: Path) -> int:
    if sys.argv[1:] == ["--update"]:
        return update(root)
    found = check(root)
    print("\n".join(found) or "documents match the results")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(Path(__file__).resolve().parents[1]))
