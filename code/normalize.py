"""Defense 1: undo obfuscation before the model sees the text.

Steps, in order:
1. Unicode NFKC folds compatibility characters (full-width letters, ligatures).
2. Map known homoglyphs (Cyrillic/Greek look-alikes) back to Latin.
3. Collapse letter-separator-letter chains: 'f.r.e.e' and 'f r e e' -> 'free'.
4. Undo leetspeak only inside tokens that mix letters and digits ('fr33' -> 'free'),
   so pure numbers such as phone numbers and prices are left alone.

This is a cheap, model-free defense. Its risk is false positives: it can also
rewrite legitimate text, which is why we measure FPR on clean ham for it too.
"""
import re
import unicodedata

from attacks import HOMOGLYPHS, LEET

UNGLYPH = {v: k for k, v in HOMOGLYPHS.items()}
# Extra common look-alikes not produced by our own attack (keeps the defense honest:
# it is not tuned only to the exact table the attacker uses).
UNGLYPH.update({"ԁ": "d", "һ": "h", "ν": "v", "ɡ": "g", "Α": "A"})
UNLEET = {"4": "a", "3": "e", "1": "i", "0": "o", "5": "s", "7": "t", "9": "g", "8": "b"}

# Three or more single letters joined by the SAME separator (backreference \2),
# so 'w o n a F_R_E_E' is not glued into one token across two different chains.
SEP_CHAIN = re.compile(r"\b([A-Za-z])([.\-*_ ])(?:[A-Za-z]\2)+[A-Za-z]\b")
MIXED_TOKEN = re.compile(r"\b(?=[A-Za-z0-9]*[A-Za-z])(?=[A-Za-z0-9]*[0-9])[A-Za-z0-9]{3,}\b")


def _join_chain(m):
    return re.sub(r"[.\-*_ ]", "", m.group())


def _unleet(m):
    tok = m.group()
    # Leave real text alone:
    #  - phone numbers and codes ('08452810075over18', 'Suite342' have a 3+ digit run)
    #  - SMS text-speak and prices that START with a digit ('4get', '2nite', '1hr', '150p')
    #  - a word followed by one digit ('REAL1', 'ur2'): usually a keyword plus a number
    if re.search(r"\d{3,}", tok) or tok[0].isdigit() or re.fullmatch(r"[A-Za-z]+\d", tok):
        return tok
    return "".join(UNLEET.get(ch, ch) for ch in tok)


def normalize(text):
    text = unicodedata.normalize("NFKC", text)
    text = "".join(UNGLYPH.get(ch, ch) for ch in text)
    text = SEP_CHAIN.sub(_join_chain, text)
    text = MIXED_TOKEN.sub(_unleet, text)
    return text


def normalize_all(texts):
    """List version, used inside scikit-learn pipelines (must live in an importable module to pickle)."""
    return [normalize(t) for t in texts]


if __name__ == "__main__":
    from attacks import ATTACKS_ALL, perturb
    msg = "WINNER!! You have won a FREE prize. Call now to claim your cash reward"
    for a in ATTACKS_ALL:
        p = perturb(msg, a, 1.0)
        print(f"{a:10s} {p}\n{'':10s} {normalize(p)}")
    print(normalize("Call 08452810075 now, only 150p! I'll c u at 4 2nite"))
