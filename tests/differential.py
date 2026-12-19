#!/usr/bin/env python3
"""Compares the built program with Python's `re`, and with a slow search that is easy to check.

The proofs are about MIR, and the front end that writes MIR is trusted. So this tests the executable.

Both try the parts of the text one after the other to find the first and longest. `re` needs time that is exponential
in the number of repetitions, so it only looks at patterns with few of them. The slow search looks at all.
"""

import argparse
import itertools
import random
import re
import struct
import subprocess
import sys

SIGN = rb"\\[nrt!-/:-@\[-`{-~]"
MEMBER = rb"(?:[^\\\[\]^-]|" + SIGN + rb")"
ITEM = rb"(?:\\[dws]|" + MEMBER + rb"-" + MEMBER + rb"|" + MEMBER + rb")"
SET = re.compile(
    rb"[^\\.\[\](){}*+?|^$]|\.|\\[dDwWsS]|" + SIGN + rb"|\[\^?(?:" + ITEM + rb"+-?|-)\]", re.DOTALL
)
GROUP = re.compile(rb"\((?:a[*+?]?|\|)*\)")
MAX_DEPTH = 100


def is_pattern(text):
    """Writes `a` for each set, and then for each innermost group, until there is none."""
    plain, at = b"", 0
    while at < len(text):
        found = SET.match(text, at)
        if found:
            plain += b"a"
            at = found.end()
        elif text[at : at + 1] in b"()*+?|":
            plain += text[at : at + 1]
            at += 1
        else:
            return False
    for _ in range(MAX_DEPTH):
        if b"(" not in plain:
            break
        plain = GROUP.sub(b"a", plain)
    if not re.fullmatch(rb"(?:a[*+?]?|\|)*", plain):
        return False
    try:
        re.compile(text)
    except re.error as error:
        # Only the order of a range isn't checked yet.
        if "bad character range" not in str(error):
            raise
        return False
    return True


class Slow:
    """Reads a right pattern from left to right, with all places in the text where it may be by then."""

    def __init__(self, pattern, text):
        self.pattern, self.text = pattern, text

    def matches(self, start, end):
        return end in self.choice(0, {start})[0]

    def choice(self, at, places):
        reached = set()
        while True:
            after, at = self.sequence(at, places)
            reached |= after
            if self.pattern[at : at + 1] != b"|":
                return reached, at
            at += 1

    def sequence(self, at, places):
        while self.pattern[at : at + 1] not in (b"", b"|", b")"):
            places, at = self.piece(at, places)
        return places, at

    def piece(self, at, places):
        after, end = self.atom(at, places)
        sign = self.pattern[end : end + 1]
        if sign in (b"*", b"+"):
            new = after
            while new:
                new = self.atom(at, new)[0] - after
                after = after | new
        if sign in (b"*", b"?"):
            after = after | places
        return after, end + (sign in (b"*", b"+", b"?"))

    def atom(self, at, places):
        if self.pattern[at : at + 1] == b"(":
            after, end = self.choice(at + 1, places)
            return after, end + 1
        found = SET.match(self.pattern, at)
        one = re.compile(found[0])
        return {place + 1 for place in places if one.match(self.text, place)}, found.end()


def search(matches, text):
    """Whether the whole text matches, and the first and longest part that does."""
    whole = matches(0, len(text))
    for start in range(len(text) + 1):
        for end in range(len(text), start - 1, -1):
            if matches(start, end):
                return whole, (start, end)
    return whole, None


def wanted(pattern, text):
    if not is_pattern(pattern):
        return None
    right = search(Slow(pattern, text).matches, text)
    if sum(map(pattern.count, (b"*", b"+", b"?"))) <= 4:
        regex = re.compile(pattern)
        if right != search(lambda start, end: regex.fullmatch(text[start:end]) is not None, text):
            sys.exit(f"Python's re and the slow search disagree about {pattern} in {text}")
    return right


def fixed_cases():
    texts = [b"", b"a", b"b", b"ab", b"ba", b"aab", b"abab", b"bbaabb"]
    for length in range(5):
        for pattern in itertools.product(b"ab(|)*+?", repeat=length):
            for text in texts if length < 4 else texts[5:7]:
                yield bytes(pattern), text
    for length in range(5):
        for inside in itertools.product(b"a-]^\\d[", repeat=length):
            yield b"[" + bytes(inside) + b"]", b"a-]^\\d[5"
    for byte in range(256):
        yield bytes([byte]), bytes([byte])
        yield b"\\" + bytes([byte]), bytes(range(256))
        yield b"[\\" + bytes([byte]) + b"]+", bytes(range(256))
    for depth in (MAX_DEPTH, MAX_DEPTH + 1):
        yield b"(" * depth + b"a" + b")" * depth, b"a"


def random_pattern(source, depth):
    """A pattern that is right."""
    choices = []
    for _ in range(source.choice([1, 1, 2, 3])):
        parts = b""
        for _ in range(source.randrange(4)):
            if depth and source.random() < 0.4:
                parts += b"(" + random_pattern(source, depth - 1) + b")"
            else:
                parts += source.choice([b"a", b"b", b"c", b".", b"[ab]", b"[^a]", b"[b-c]", rb"\w", rb"\W", rb"\.", b"-"])
            parts += source.choice([b"", b"", b"*", b"+", b"?"])
        choices.append(parts)
    return b"|".join(choices)


def random_cases(source, count):
    for _ in range(count):
        pattern = random_pattern(source, 3)
        if source.random() < 0.1:
            at = source.randrange(len(pattern) + 1)
            pattern = pattern[:at] + bytes([source.choice(b"a()[]|*+?\\-^.")]) + pattern[at + source.randrange(2) :]
        yield pattern, bytes(source.choice(b"aaabbbcc.-\n") for _ in range(source.randrange(8)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program")
    parser.add_argument("--cases", type=int, default=20000, help="how many random patterns")
    parser.add_argument("--seed", type=int, default=random.randrange(2**32))
    options = parser.parse_args()
    print(f"seed {options.seed}")

    cases = [*fixed_cases(), *random_cases(random.Random(options.seed), options.cases)]
    message = b"".join(struct.pack("<I", len(part)) + part for case in cases for part in case)
    output = subprocess.run([options.program], input=message, stdout=subprocess.PIPE, check=True).stdout
    at = taken = 0
    for pattern, text in cases:
        kind = output[at]
        at += 1
        found = None
        if kind & 4:
            found = struct.unpack_from("<II", output, at)
            at += 8
        given = (bool(kind & 2), found) if kind else None
        right = wanted(pattern, text)
        if given != right:
            sys.exit(f"{pattern} gives {given} in {text}, and not {right}")
        taken += given is not None
    if at != len(output):
        sys.exit(f"{len(output) - at} bytes too many")
    print(f"{len(cases)} cases agree with Python, and {taken} of their patterns are right")


if __name__ == "__main__":
    main()
