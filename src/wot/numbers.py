"""Read small counts written as digits or English words."""
WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen twenty".split())}
WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "single": 1})
NUM_RE = r"(?:\d+|" + "|".join(sorted(WORDS, key=len, reverse=True)) + r")"


def to_int(token: str):
    t = token.strip().lower()
    if t.isdigit():
        return int(t)
    return WORDS.get(t)
