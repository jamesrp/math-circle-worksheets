#!/usr/bin/env python3
"""Check every factual claim in plans/home-plans/2026-11-29-spot-it.md.

    python3 plans/home-plans/src/spot_it_check.py

A card is a set of pictures. A deck is good when every two cards share exactly
one picture. A deck is a cheat (a "sunflower") when one picture is on every
card; then the other pictures can all be different and the deck can grow
forever, so the plan bans it.

Exits non-zero if any claim fails.
"""
from itertools import combinations
import sys

FAILS = []


def check(ok, text):
    print(("PASS  " if ok else "FAIL  ") + text)
    if not ok:
        FAILS.append(text)


def good(deck):
    return all(len(set(a) & set(b)) == 1 for a, b in combinations(deck, 2))


def cheat(deck):
    return bool(set.intersection(*map(set, deck)))


def biggest_honest(k, pictures):
    """Largest good deck of k-picture cards from `pictures` pictures, with no
    picture on every card. Exhaustive clique search with symmetry breaking:
    the first card is always {0..k-1} (any good deck can be renamed so)."""
    cards = [frozenset(c) for c in combinations(range(pictures), k)]
    first = frozenset(range(k))
    rest = [c for c in cards if c != first and len(c & first) == 1]
    def grow(deck, cand):
        if not cheat(deck) and len(deck) > len(best[0]):
            best[0] = list(deck)
        if len(deck) + len(cand) <= len(best[0]):
            return
        for i, c in enumerate(cand):
            grow(deck + [c], [d for d in cand[i + 1:] if len(d & c) == 1])

    best = [[]]
    grow([first], rest)
    return best[0]


# --- 2 pictures per card --------------------------------------------------
tri = [("cat", "dog"), ("dog", "fish"), ("fish", "cat")]
check(good(tri) and not cheat(tri), "triangle: cat-dog, dog-fish, fish-cat is good and honest")
for p in range(3, 8):
    d = biggest_honest(2, p)
    check(len(d) == 3, f"2 per card, {p} pictures available: biggest honest deck has 3 cards")
star = [("sun", x) for x in "abcdefgh"]
check(good(star) and cheat(star), "cheat deck sun-a, sun-b, ... is good with any number of cards")

# --- 3 pictures per card: the Fano deck ------------------------------------
P7 = ["sun", "cat", "tree", "fish", "star", "heart", "house"]
FANO = [(1, 2, 3), (1, 4, 5), (1, 6, 7), (2, 4, 6), (2, 5, 7), (3, 4, 7), (3, 5, 6)]
fano = [tuple(P7[i - 1] for i in c) for c in FANO]
check(good(fano) and not cheat(fano), "answer key 7-card deck is good and honest")
check(all(sum(p in c for c in fano) == 3 for p in P7), "each of the 7 pictures is on exactly 3 cards")
check(all(sum(a in c and b in c for c in fano) == 1 for a, b in combinations(P7, 2)),
      "any two pictures are together on exactly one card (21 pairs)")
for p in range(4, 10):
    d = biggest_honest(3, p)
    want = 7 if p >= 7 else len(d)
    check(len(d) == want and (p < 7 or len(d) == 7),
          f"3 per card, {p} pictures available: biggest honest deck has {len(d)} cards")
check(len(biggest_honest(3, 6)) < 7, "with only 6 pictures, 3 per card, no honest deck of 7")

# The hint: after sun-cat-tree, sun-fish-star, sun-heart-house, every other
# card takes one of cat/tree, one of fish/star, one of heart/house.
# Of those 2 x 2 x 2 = 8 cards, exactly 4 fit together, and they are the key's.
from itertools import product
suns = fano[:3]
choices = [c for c in product(("cat", "tree"), ("fish", "star"), ("heart", "house"))]
check(len(choices) == 8 and all(good(suns + [c]) for c in choices),
      "each of the 8 one-from-each-pair cards fits the three sun cards")
fours = [d for d in combinations(choices, 4) if good(suns + list(d))]
check(len(fours) == 2 and any(set(map(frozenset, d)) == set(map(frozenset, fano[3:])) for d in fours),
      "exactly two ways to pick 4 of the 8, one of them the key's, the other the key with heart and house swapped")

# Every honest 7-card deck on 7 pictures is the key with the pictures renamed:
# count them all; 7!/168 = 30 labelled Fano planes.
cards7 = [frozenset(c) for c in combinations(range(7), 3)]
count = 0
for deck in combinations(cards7, 7):
    if good(deck) and not cheat(deck):
        count += 1
check(count == 30, f"honest 7-card decks on 7 named pictures: {count} (all the same deck renamed; 7!/168 = 30)")

# Building on 7 pictures never gets stuck: every honest good deck of 2 to 6
# cards made from the 7 pictures has a card that fits.
cards7f = [frozenset(c) for c in combinations(range(7), 3)]
stuck_any = False
for n in range(2, 7):
    for deck in combinations(cards7f, n):
        if good(deck) and not cheat(deck) and not any(
                c not in deck and good(list(deck) + [c]) for c in cards7f):
            stuck_any = True
for n in range(1, 7):
    for deck in combinations(cards7f, n):
        if good(deck) and not any(c not in deck and good(list(deck) + [c]) for c in cards7f):
            stuck_any = True
check(not stuck_any, "on 7 pictures, every good deck of 1-6 cards (cheat so far or not) can take another card")

# The real dead end: one picture on 4 cards (3 per card). Then every new card
# must also carry it, using any number of fresh pictures.
sun4 = [frozenset(c) for c in [(0, 1, 2), (0, 3, 4), (0, 5, 6), (0, 7, 8)]]
fits = [frozenset(c) for c in combinations(range(12), 3) if good(sun4 + [frozenset(c)])]
check(fits and all(0 in c for c in fits),
      "sun on 4 cards: every card that fits (12 pictures tried) also has sun, so the deck can only cheat")

# --- the "why 7" argument, as a statement checked on the key ---------------
# A card without sun meets each sun card in a different picture, so at most 3 sun cards.
for p in P7:
    on = [c for c in fano if p in c]
    off = [c for c in fano if p not in c]
    ok = all(len({q for s in on for q in set(o) & set(s)}) == len(on) for o in off)
    check(ok and len(on) == 3, f"card without {p} meets the 3 {p}-cards in 3 different pictures")
check(1 + 3 * 2 == 7 and 1 + 4 * 3 == 13 and 1 + 8 * 7 == 57, "bound 1 + k(k-1): 7, 13, 57")


# --- 4 per card: 13 cards; 8 per card: 57 cards (prime order planes) -------
def plane(q):
    """Projective plane of prime order q: points and lines of F_q^3 / scalars."""
    pts = []
    for x in range(q):
        for y in range(q):
            pts.append((x, y, 1))
    for x in range(q):
        pts.append((x, 1, 0))
    pts.append((1, 0, 0))
    lines = [[i for i, p in enumerate(pts) if sum(a * b for a, b in zip(L, p)) % q == 0]
             for L in pts]
    return pts, lines


# GF(4) = {0, 1, w, w+1} as 0..3: add is xor, multiply by table.
G4 = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]


def plane4():
    pts = [(x, y, 1) for x in range(4) for y in range(4)] + [(x, 1, 0) for x in range(4)] + [(1, 0, 0)]

    def dot(L, p):
        r = 0
        for a, b in zip(L, p):
            r ^= G4[a][b]
        return r
    return pts, [[i for i, p in enumerate(pts) if dot(L, p) == 0] for L in pts]


pts, lines = plane4()
check(len(lines) == 21 and all(len(l) == 5 for l in lines) and good(lines) and not cheat(lines),
      "5 per card: a good honest deck of 21 cards (over the 4-element field)")

for q, k in [(2, 3), (3, 4), (5, 6), (7, 8)]:
    pts, lines = plane(q)
    check(len(lines) == k * k - k + 1 and all(len(l) == k for l in lines) and good(lines)
          and not cheat(lines), f"{k} per card: a good honest deck of {len(lines)} cards, {len(pts)} pictures")

# The 13-card key printed in the plan, letters A-M.
KEY13 = ["ABCD", "AEFG", "AHIJ", "AKLM", "BEHK", "BFIL", "BGJM",
         "CEIM", "CFJK", "CGHL", "DEJL", "DFHM", "DGIK"]
check(good(KEY13) and not cheat(KEY13) and len(KEY13) == 13, "the plan's 13-card key (A-M) is good and honest")
check(all(sum(x in c for c in KEY13) == 4 for x in "ABCDEFGHIJKLM"), "each letter A-M is on 4 cards")

# 3, 7, 13, 21: the next one, 5 per card.
check([k * k - k + 1 for k in (2, 3, 4, 5, 6)] == [3, 7, 13, 21, 31], "sequence 3, 7, 13, 21, 31 (gaps 4, 6, 8, 10)")

# SET (81 cards, 4 attributes of 3 values): any two cards lie in exactly one
# set, but two sets can share no card.
from itertools import product as _p
SETCARDS = list(_p(range(3), repeat=4))
third = lambda a, b: tuple((-x - y) % 3 for x, y in zip(a, b))
check(all(third(a, b) not in (a, b) for a, b in combinations(SETCARDS, 2)),
      "SET: any two cards have exactly one card completing a set")
s1 = {(0, 0, 0, 0), (1, 0, 0, 0), (2, 0, 0, 0)}
s2 = {(0, 1, 0, 0), (1, 1, 0, 0), (2, 1, 0, 0)}
check(third(*sorted(s1)[:2]) in s1 and third(*sorted(s2)[:2]) in s2 and not (s1 & s2),
      "SET: two sets that share no card exist")

# Game counts.
check(len(list(combinations(fano, 2))) == 21, "7 cards make 21 pairs to spot")

print()
print("Cited, not checked: the 55-card shop deck of Spot It (Dobble) with 8 pictures per card,"
      " where a full deck would be 57; no deck with 7 per card reaches 43 (no plane of order 6:"
      " Tarry 1900; Bruck-Ryser 1949).")
if FAILS:
    print(f"\n{len(FAILS)} FAILED")
    sys.exit(1)
print("\nall checks passed")
