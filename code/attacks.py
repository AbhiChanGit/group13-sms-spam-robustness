"""Obfuscation suite: the character tricks real spammers use, at graded strength.

Threat model: the spammer controls the text of spam messages only. Ham is
written by ordinary users and is never perturbed. So under attack we measure
how much spam still gets caught (recall), while the false positive rate on
clean ham stays a property of the model itself.

Each attack picks a fraction `strength` of the eligible words (3+ letters)
and rewrites them. strength=0 returns the message unchanged.

    python code/attacks.py      # prints examples of every attack
"""
import random
import re

# Latin letter -> visually identical Cyrillic/Greek letter (different Unicode code point).
HOMOGLYPHS = {
    "a": "а", "c": "с", "e": "е", "i": "і", "o": "о",
    "p": "р", "x": "х", "y": "у", "s": "ѕ", "j": "ј",
    "A": "Α", "B": "Β", "C": "С", "E": "Ε", "H": "Η",
    "K": "Κ", "M": "Μ", "O": "Ο", "P": "Ρ", "T": "Τ", "X": "Χ",
}
LEET = {"a": "4", "e": "3", "i": "1", "o": "0", "s": "5", "t": "7", "l": "1", "g": "9", "b": "8"}
SEPARATORS = [".", "-", "*", " ", "_"]

WORD_RE = re.compile(r"[A-Za-z]{3,}")


def homoglyph(word, rng):
    """Swap about half of the swappable letters for look-alikes."""
    idx = [i for i, ch in enumerate(word) if ch in HOMOGLYPHS]
    if not idx:
        return word
    chosen = set(rng.sample(idx, max(1, len(idx) // 2)))
    return "".join(HOMOGLYPHS[ch] if i in chosen else ch for i, ch in enumerate(word))


def leet(word, rng):
    """free -> fr33. Every replaceable lowercase letter is replaced."""
    out = "".join(LEET.get(ch.lower(), ch) if ch.lower() in LEET else ch for ch in word)
    return out if out != word else word + "!"


def separate(word, rng):
    """free -> f.r.e.e : one separator between every letter."""
    sep = rng.choice(SEPARATORS)
    return sep.join(word)


def typo(word, rng):
    """One random edit: swap two neighbours, drop a letter, or double a letter."""
    i = rng.randrange(len(word) - 1)
    op = rng.choice(["swap", "drop", "double"])
    if op == "swap":
        return word[:i] + word[i + 1] + word[i] + word[i + 2:]
    if op == "drop":
        return word[:i] + word[i + 1:]
    return word[:i] + word[i] + word[i:]


ATTACKS = {"homoglyph": homoglyph, "leet": leet, "separator": separate, "typo": typo}


def mixed(word, rng):
    return ATTACKS[rng.choice(list(ATTACKS))](word, rng)


ATTACKS_ALL = dict(ATTACKS, mixed=mixed)


def perturb(text, attack, strength, seed=0):
    """Rewrite a fraction `strength` of the eligible words of `text` with `attack`."""
    if strength <= 0:
        return text
    rng = random.Random(f"{seed}|{attack}|{strength}|{text}")
    matches = list(WORD_RE.finditer(text))
    if not matches:
        return text
    k = max(1, round(strength * len(matches)))
    chosen = sorted(rng.sample(range(len(matches)), min(k, len(matches))))
    fn = ATTACKS_ALL[attack]
    out, last = [], 0
    for j in chosen:
        m = matches[j]
        out.append(text[last:m.start()])
        out.append(fn(m.group(), rng))
        last = m.end()
    out.append(text[last:])
    return "".join(out)


def perturb_spam(texts, labels, attack, strength, seed=0):
    """Apply the attack to spam messages only (label 1); ham is returned unchanged."""
    return [perturb(t, attack, strength, seed) if y == 1 else t for t, y in zip(texts, labels)]


if __name__ == "__main__":
    msg = "WINNER!! You have won a FREE prize. Call now to claim your cash reward"
    for a in ATTACKS_ALL:
        for s in (0.25, 1.0):
            print(f"{a:10s} {s:4.2f}  {perturb(msg, a, s)}")
