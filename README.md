# Enhanced-CT

## Support Scheda

If Scheda is useful to you, you can leave a tip on Ko-fi: <https://ko-fi.com/kris690383>.

A more readable *superscript* over the Scheda Standard dialect. The core stays simple
("minimal punctuation" is a core design decision); Enhanced-CT is a **translator written in
Scheda** (`enhanced/translate.ct`) that accepts extra punctuation and emits standard `.ct`.

## What Enhanced-CT adds

| feature | Enhanced-CT | translated Standard `.ct` |
|---|---|---|
| line comments | `# note to end of line` | stripped (quote-aware: `"a#b"` untouched) |
| statement terminator | `;` accepted as well as `.` | `.` |
| expression grouping | `(a plus b) times c` | `Set __p1 to a plus b.` then `__p1 times c` |
| nested groups | `(a plus (b times 2)) minus 1` | innermost first, `__p1`, `__p2`, … |
| commas | pass through (core already accepts commas between call arguments and composition stages) | unchanged |

Nothing else is changed: the output is ordinary Standard Scheda compiled by the core
compiler.

## Example

`samples/sample.enhct`:

```
using core.
using io.

# Enhanced-CT sample: comments, semicolons, parenthesised expressions
Set base to 10;
Set doubled to (base times 2) plus 1;
Set nested to (base plus (doubled times 2)) minus 1;
Show doubled;
Show nested;
Set tag to "a#b";
Show tag;
```

## Verify

```
python3 verify.py
```

compiles `enhanced/translate.ct` with the Scheda core compiler, translates each case, compiles
the translated `.ct` with the core compiler, runs it and compares stdout to the expected answer.

## Limits (honest list)

- Parentheses inside a string literal are protected (quote-aware scan).
- Parentheses become `Set __pN to …` lines at the same indentation as their statement; a group
  spanning lines is not supported (Scheda itself is line-based).
- There is no `while` in Scheda, so the translator is recursive over lines and indices.


## Multiline groups and quote-safe depth (2026-12-17)

- `paren depth` (quote- and comment-aware), `gather group` and `merge lines from` join a
  parenthesised group that spans lines into one logical line before hoisting; comments on
  continuation lines are stripped and leading indentation collapsed to one space. `verify.py`
  now runs 8 cases (single/multi-line groups, nested multiline, paren inside a string literal).


## Inline If/Otherwise (ternary-style one-liner) (2026-12-17)

- `expand line`: a line `If <cond>, <statement>; Otherwise, <statement>.` (comma after the condition,
  optional `Otherwise,` branch, trailing `.` or `;` accepted) is expanded before hoisting to the
  block form `If <cond>:` / `  <statement>.` / `Otherwise:` / `  <statement>.`; a branch without
  `Otherwise` expands to a single `If` block. Quote- and comment-aware; nested parens in the
  condition hoist per generated line. `verify.py` now runs 10 cases (inline clamp -> 100/50,
  inline no-else -> 5/0).


## Comma-separated `Set` clauses (2026-12-17)

- `expand set line`: `Set base to 10, doubled to (expr), and nested to (expr);` splits at top-level
  commas (quote- and paren-aware), strips a leading `and` on the last clause, prefixes `Set ` to
  clauses after the first, and expands to one `Set ... .` per clause; parentheses still hoist per
  line. `verify.py` 11 cases (base 10 / doubled 21 / nested 51 -> 82).


## Call-argument commas vs clause commas (2026-12-17)

- A top-level comma in a `Set` line is treated as a clause boundary only when the text after it
  starts a new clause (`<name> to …`, optional leading `and`). Commas inside a call such as
  `slice of using s, i, j` stay call separators (the core already accepts comma-separated call
  arguments). `verify.py` 12 cases (`slice of using s, i, j` -> `ell`).


## `using:` argument list (2026-12-17)

- `fix call commas`: `using:` introduces an argument list; commas in it (outside quotes, after
  hoisting) become `and`, so `slice of using: s, i, j` -> `slice of using s and i and j`.
  Grouped args like `using: s, (i plus 1), (i plus 3)` hoist first and pass through. `verify.py`
  13 cases (`ell`, `ll`).


## Showcase sample

`samples/showcase.enhct` combines comments, semicolons, nested parentheses, an inline `If`/`Otherwise`, comma-separated `Set` clauses, and `using:` argument lists. `verify.py` translates it, compiles it with the core compiler, runs it and expects `100`, `29`, `lea`.
