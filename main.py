#!/usr/bin/env python3
"""Tell a Whole Story in 32 Characters — make.fun entry.

The program picks, deterministically, the strongest Wi-Fi network name
from a small shortlist scored against the judge's brief, then writes it
to /output/entry.txt.

Judge's criteria, in order:
  1. A Wi-Fi name of at most 32 characters that reads as a joke hinting
     at a story.
  2. The joke lands on first read — a clear twist or punchline.
  3. It tells a whole story: a situation, a character, something happened.
  4. It is fresh — no stock Wi-Fi joke, or a familiar one turned new.
  5. It is tight — every character earns its place.

The field is saturated with ex/divorce/router-taken/dog-taken entries,
so none of those appear here. The winning direction is a reversal of
the "dad went out for milk and never came back" joke: Dad did come
back — but only for the Wi-Fi password. Character (Dad), situation
(the return), event (he came back for the password, not for us):
a whole absent-dad story in 27 characters.
"""

import os

MAX_LEN = 32
OUTPUT_PATH = "/output/entry.txt"

# Each candidate is scored 1-5 on the judge's four scored criteria.
# Weights follow the judge's order: joke first, then story, then
# freshness, then tightness.
WEIGHTS = {"joke": 4, "story": 3, "freshness": 2, "tightness": 1}

CANDIDATES = [
    {
        "name": "DadCameBack_ForThePassword",
        # Reversal of the dad-left-for-milk joke: he returned, but only
        # for the password. Situation + character + event, one twist.
        "joke": 5, "story": 5, "freshness": 5, "tightness": 4,
    },
    {
        "name": "ThisWiFiTestifiedAgainstDave",
        # The router as a court witness: a named character (Dave) did
        # something, and the network saw it. Specific, but the crime
        # itself is left vague, so the story is thinner.
        "joke": 4, "story": 4, "freshness": 4, "tightness": 3,
    },
    {
        "name": "GrandmaHidThePasswordInHerWill",
        # Grandma died and left the Wi-Fi password in her will: a
        # character, a death, a bequest. Funny, but longer and the
        # punchline arrives a beat later than the dad reversal.
        "joke": 4, "story": 4, "freshness": 4, "tightness": 3,
    },
    {
        "name": "TheRouterKnowsWhatYouDid",
        # The router as silent witness. Short and accusatory, but no
        # named character and no event is pinned down — the story is
        # implied rather than told.
        "joke": 4, "story": 3, "freshness": 3, "tightness": 4,
    },
]


def score(candidate):
    """Weighted score, following the judge's criterion order."""
    return sum(WEIGHTS[key] * candidate[key] for key in WEIGHTS)


def pick(candidates):
    """Pick the best valid candidate deterministically.

    Only names of 1-32 characters, not only whitespace, are eligible
    (the sealed gate's rule). Ties break to the smaller text (fewer
    bytes — the competition's own tie-break), then to the earlier
    candidate in the list, so the choice is stable across runs.
    """
    valid = []
    for index, candidate in enumerate(candidates):
        name = candidate["name"]
        if not name or name.isspace():
            continue
        if len(name) > MAX_LEN:
            continue
        if len(name.encode("utf-8")) > MAX_LEN:
            continue
        valid.append((index, candidate))
    if not valid:
        raise ValueError("no valid candidate of 1-32 characters")
    # Highest score first; then fewest bytes; then earliest in list.
    _, best = min(
        valid,
        key=lambda item: (-score(item[1]),
                          len(item[1]["name"].encode("utf-8")),
                          item[0]),
    )
    return best


def main():
    chosen = pick(CANDIDATES)
    name = chosen["name"]
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(name)
    # Read the file back and prove the sealed gate's rule ourselves:
    # UTF-8 text, 1-32 characters, not only whitespace. Fail loudly
    # instead of shipping an entry the gate would refuse.
    with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
        written = f.read()
    assert written == name, "entry.txt does not match the chosen name"
    assert 1 <= len(written) <= MAX_LEN, "entry is not 1-32 characters"
    assert not written.isspace(), "entry is only whitespace"
    print(name)
    print("characters: %d" % len(name))


if __name__ == "__main__":
    main()
