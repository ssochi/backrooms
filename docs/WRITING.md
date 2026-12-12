# Writing notes, wall writing and other found text

Everything the player reads was written by a person who is lost, scared and
tired, with a cheap pen, on whatever paper they had. The test for every line:
*would someone actually write this, here, like this?*

## How real notes read

- **Specific, not general.** Names, times, counts, places they can point at:
  "Dan found it Tuesday", "6 hrs ago", "the hall with the dead lights". Never
  "we learned the hard way", "beware", "the truth is".
- **Short and uneven.** Fragments. Run-ons. Lower case when hurried, CAPITALS
  when it matters. Punctuation goes missing. A list, if any, is a few rough
  dashes, not a tidy rulebook.
- **Mistakes stay.** Cross a word out and write the stronger one after it
  (`~~not~~ **NOT**`). Underline what they need you to do (`__GET IN IT__`).
  Correct a time. Start a sentence over.
- **Addressed to someone.** "if you're reading this", "Dan —", "whoever finds
  this". People write to a person, not to an audience.
- **No narration of feelings, no lore lectures.** Fear shows in what they
  choose to write down and how fast they wrote it. They do not explain what
  the place *is*; they only know what happened to them.
- **No twist lines or aphorisms.** Avoid quotable lines like "It is not
  someone." Say it plainly: "it's not one of us. it copies voices."

### Tells that make text sound machine-written (avoid)

- Balanced triads ("cold, dark and silent"), parallel bullet lists, every
  item a full sentence.
- Em dashes everywhere, colons introducing neat lists, semicolons.
- Dramatic one-line paragraphs, "And then…", rhetorical questions.
- Over-explaining a rule and its reason in the same sentence.
- Words nobody writes in a panic: "ominous", "eerie", "endless", "liminal",
  "remember:", "lesson", "the hard way".

## Chinese (中文)

Write Chinese notes **in Chinese**, as a mainland speaker would scrawl them,
not as a translation of the English:

- 口语、短句、省略主语："表第二天就停了"、"走了6个钟头了"、"我去找他"。
- Numbers as people write them: "6个钟头", "第二卷线", "周二？周三？".
- Names localise naturally: Dan → 阿丹.
- Same markup: `~~不是~~ **绝对不是**`, `__往里钻__`.
- 标点用中文全角，句末经常不加句号；不要用破折号堆砌、不要"我们用惨痛代价换来的经验"这种书面腔。
- **Font quirk:** Long Cang draws 时 like 時. Prefer wording without 时
  (时候 → 要是…/的工夫, 小时 → 钟头) until the font is replaced.

## Markup (rendered by `src/game/handwriting.js`)

| Markup | Meaning |
| --- | --- |
| `~~text~~` | scratched out |
| `**text**` | pressed hard / written bigger |
| `__text__` | underlined |
| `>>text` (line start) | pushed to the right, e.g. a signature |
| leading spaces | indent (about 1 em per 3 spaces) |
| `- ` at line start | list dash; wrapped lines hang under the text |

Write each paragraph as **one line**; the renderer wraps it to the paper the
way a hand would. Blank lines separate paragraphs. The renderer shrinks the
writing if it runs out of page, so keep notes short enough to stay readable
through the camcorder (a notebook page holds about 120 English words, an
index card about 35).

## Hands and paper

Hands and paper stock are defined in `handwriting.js` (`HANDS`, `PAPERS`) and
assigned per note in `notes.js` (`NOTE_SPECS`). Each character keeps one
hand: M. writes fast in blue ballpoint (Reenie Beanie / Long Cang). Pick the
paper the person would have had on them: a spiral notebook, an index card, the
back of a map, a receipt, tape on a wall.

After changing any Chinese text, rebuild the font subset:

```bash
python3 tools/build/subset_fonts.py <dir with the downloaded OFL fonts>
```
