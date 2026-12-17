# Enhanced-CT

A more readable *superscript* over the ClearText Standard dialect. The core stays simple
("minimal punctuation" is a core design decision); Enhanced-CT is a **translator written in
ClearText** (`enhanced/translate.ct`) that accepts extra punctuation and emits standard `.ct`.

## What Enhanced-CT adds

| feature | Enhanced-CT | translated Standard `.ct` |
|---|---|---|
| line comments | `# note to end of line` | stripped (quote-aware: `"a#b"` untouched) |
| statement terminator | `;` accepted as well as `.` | `.` |
| expression grouping | `(a plus b) times c` | `Set __p1 to a plus b.` then `__p1 times c` |
| nested groups | `(a plus (b times 2)) minus 1` | innermost first, `__p1`, `__p2`, … |
| commas | pass through (core already accepts commas between call arguments and composition stages) | unchanged |

Nothing else is changed: the output is ordinary Standard ClearText compiled by the core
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

compiles `enhanced/translate.ct` with the ClearText core compiler, translates each case, compiles
the translated `.ct` with the core compiler, runs it and compares stdout to the expected answer.

## Limits (honest list)

- Parentheses inside a string literal are not protected yet: `Show "(";` would be treated as a
  group. Quote-aware parenthesising is the next slice.
- Parentheses become `Set __pN to …` lines at the same indentation as their statement; a group
  spanning lines is not supported (ClearText itself is line-based).
- There is no `while` in ClearText, so the translator is recursive over lines and indices.
