# coilregex

Regular expressions in [Rattle](https://github.com/anthropics/rattle), with a proof that a search finds the first match and its longest end.

```rust
let time = Regex::new(br"([01]\d|2[0-3]):[0-5]\d")?;
time.matches(b"23:59")       // true
time.find(b"at 07:30, 12")   // Some((3, 8))
```

> [!WARNING]
> **Rattle proves every contract here, but Rattle itself is an unaudited research preview with known holes.** Its front end is trusted and not verified, and these specifications have had no independent review.

| Function | Promises |
|---|---|
| `Regex::new(pattern)` | Takes exactly the patterns of the grammar below, and gives `None` for all others |
| `regex.matches(text)` | Says whether the expression stands for the whole text. Rust's `is_match` looks for a match anywhere, as `find` does here |
| `regex.find(text)` | Gives where the first match starts, and the last place where a match from there ends. It gives `None` only if no part of the text matches |

[`Meaning.antt`](coilregex/specs/Meaning.antt) says which texts an expression stands for and what a search gives, and [`Syntax.antt`](coilregex/specs/Syntax.antt) how patterns are written. Neither mentions how the code works.

No function panics, and all end, for every pattern and text. The search doesn't go back: for each byte of the text it visits each node of the expression once. So patterns like `(a*)*b`, which need exponential time elsewhere, are harmless here. This follows from how the code is built, and isn't proved.

## Patterns

| Pattern | Stands for |
|---|---|
| `a` | This byte, if it is none of `\ . [ ] ( ) { } * + ? \| ^ $` |
| `.` | Any byte but LF |
| `\d` `\w` `\s` | A digit, a word character (`A-Z a-z 0-9 _`) or a space (9 to 13, and 32) |
| `\D` `\W` `\S` | Any other byte |
| `\n` `\r` `\t` | LF, CR or a tab |
| `\.` | The sign itself, for each ASCII sign |
| `[a-z_]` `[^a-z_]` | One of these bytes, or any other. Between the brackets, `\ [ ] ^` need a backslash, and so does `-` unless it is the last |
| `ab` `a\|b` `(a)` | One after the other, one of both, a group |
| `a*` `a+` `a?` | Any number, at least one, at most one |

It works on bytes, so `.` takes one byte of a longer UTF-8 character. What isn't in the table is refused and never taken to mean something else, such as `^`, `$`, `{2}`, `a**` and `\x`. Groups may nest 100 deep.

**A search finds the longest match, as in POSIX, and not the one that Perl, Python or Rust's `regex` prefer.** In `category`, the pattern `cat|category` finds `category` here and `cat` there.

## To do

- [x] Prove that each byte keeps exactly the matches that can go on ([`StepLaws`](coilregex/proofs/StepLaws.antt))
- [x] Prove that the search finds the first and longest match ([`SearchLaws`](coilregex/proofs/SearchLaws.antt))
- [x] Prove that all patterns of the grammar are read, and no others ([`ReadingLaws`](coilregex/proofs/ReadingLaws.antt))
- [x] Plant the bugs of [`bugs.py`](tests/bugs.py), and require that the proofs refuse each ([`refused.py`](tests/refused.py))
- [ ] Say where the groups matched
- [ ] Take `^`, `$` and counts like `{2,5}`

## Checks

`ci/verify.sh` runs the first four. GitHub [runs all five](.github/workflows/ci.yml) where its machine has enough memory for Rattle, and [`prove_locally.sh`](ci/prove_locally.sh) does on your own, and can show the result at the commit. [`logic.py`](tests/logic.py) needs no Rattle: it takes the contracts out, tests what is left as ordinary Rust, and plants bugs that the tests have to find.

1. [`check_policy.py`](ci/check_policy.py) refuses build files that skip proofs, assume axioms or call foreign code, and proofs that nothing checks.
2. `bazel build //...` checks the proofs.
3. `bazel test //...` runs the unit tests.
4. [`differential.py`](tests/differential.py) compares the executable with a slow search in Python, and where patterns repeat little also with Python's `re`: for all short patterns and classes, all single bytes and escapes, and random ones. The proofs don't replace this, since Rattle's front end is trusted and not verified.
5. [`refused.py`](tests/refused.py) plants bugs in the source, and fails unless the proofs refuse each. `prove_locally.sh` and GitHub run it after the others, in their own copy, since it changes files.

## Using it

Rattle itself has no package registry. Copy the folder `coilregex/` to your own Bazel workspace, and add `//coilregex` to the `deps` of your crate. The build then checks the proofs on your side too.

## Building

You need x86-64 Linux with AVX2 and 16 GiB of memory.

```sh
ci/install_toolchain.sh ~/rattle   # gets Rattle, its compiler and Bazel, and writes user.bazelrc
ci/verify.sh
```

Rattle has no releases yet, so the compiler is [our build](https://github.com/iluebbe/coilback/releases/tag/toolchain-3237c14) of the commit in [`toolchain/pin.env`](toolchain/pin.env), which also has its hash. To trust nobody, [bootstrap it](https://github.com/anthropics/rattle/blob/main/rattle/README.md#building-from-source) yourself, in hours and with 32 GiB of memory, put it in `~/rattle/rattle/build/rattle`, and write its hash there.

## License

[Apache License 2.0](LICENSE), the same as Rattle. [`NOTICE`](NOTICE) says whose work this is. This project isn't by Anthropic.
