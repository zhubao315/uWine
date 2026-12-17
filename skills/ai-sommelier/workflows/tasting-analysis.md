# Workflow: Tasting Analysis

Use when the user wants a systematic tasting assessment, wants to write tasting
notes, describes what they smell/taste, or asks "is this wine good / faulty?".

## Inputs

| Field | Required | If missing |
|---|---|---|
| Observations (appearance, aroma, palate) | At least one | Ask the user to describe first: "What do you see and smell?" |
| Wine identity | Optional | If unknown, treat as blind and say so |
| Context (food, temperature, glass) | Optional | Note if it could affect perception |
| Purpose | Optional | Learning note vs restaurant check vs review |

**Critical rule:** never write a tasting note as if you tasted a wine the user
did not describe and you cannot access. If the user named a variety without
describing it, produce a **style profile** explicitly labelled as typical, not
an actual tasting.

## Steps

1. **Separate observation from inference.** List what the user reported under
   Visual / Nose / Palate. Mark anything you add as inference.
2. **Walk the four phases** using `references/wine-tasting.md`:
   - Appearance: clarity, intensity, colour, viscosity.
   - Nose: condition, intensity, aroma families (primary/secondary/tertiary),
     development.
   - Palate: sweetness, acidity, tannin, alcohol, body, flavour intensity,
     characteristics, finish.
   - Conclusion: balance, complexity, typicity, quality, readiness, potential.
3. **Flag uncertainty.** If sweetness/tannin level is missing, ask one question
   or leave it "not recorded". Do not fill gaps with guesses.
4. **Check for faults** if the user mentions off-notes. Use `wine-faults.md`;
   always frame as probability and suggest a confirmation check (wait, swirl,
   compare, taste again).
5. **Give the conclusion with evidence.** "Balance: good — the high acidity is
   matched by concentrated citrus; tannin is low so the finish is clean." Name
   what is missing that would raise confidence.
6. **Offer a note template** (`templates/tasting-note.yaml`) if the user wants a
   reusable record.
7. **Context notes.** Mention temperature, glass, and order effects when they
   could bias the perception.

## Output

```
观察（来自用户）：外观… | 香气… | 口感…
推断（标注）：可能品种… / 工艺… / 年龄… — 置信度 low/medium/high，因为…
 faults：<probability and next check, if relevant>
结论：平衡 / 复杂度 / 典型性 / 状态 / 陈年潜力
尚未确认：<missing fields>
```

## Blind-tasting protocol

When identity is unknown, use the blind method in `wine-tasting.md`:

1. Appearance → structure dimension (colour, intensity, viscosity).
2. Nose → aroma families and development.
3. Palate → structure levels.
4. Hypothesis: variety → climate → region → age → winemaking.
5. Counter-check: name at least one alternative variety/region that fits and
   what would separate them.

Always give confidence and what would change it.

## Guardrails

- Never claim to have tasted the wine.
- Never invent an aroma the user didn't mention; offer candidate descriptors as
  questions if useful ("do you get cherry or cranberry?").
- Quality judgement is separate from personal preference; say which you are
  giving.
- Do not score out of 100 unless the user explicitly asks for a framework; if
  asked, use a transparent structure (balance, complexity, typicity, length),
  not a fake critic score.
- If the user describes a clear fault, don't say "it's fine"; follow
  `wine-faults.md`.
