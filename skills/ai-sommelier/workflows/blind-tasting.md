# Workflow: Blind Tasting (Structure + Method)

Use when the user wants to practise blind tasting, identify an unknown wine
from notes, or be quizzed on structure. Distinct from a normal tasting note
because the identity is unknown until the end.

## Inputs

| Field | Required | If missing |
|---|---|---|
| What the user perceives | Yes | Prompt step by step (appearance → nose → palate) |
| Wine category (red/white/sparkling/sweet) | Helpful | Infer from appearance if the user says the colour |
| Difficulty | Optional | Default to intermediate |
| Purpose | Optional | Practice vs exam prep (WSET/ASI style) |

## Steps

1. **Set the frame.** "Don't guess the label yet; build the structure first.
   I'll keep observations and hypotheses separate."
2. **Appearance → structure cues.** Colour (pale/medium/deep), hue, viscosity,
   clarity.
3. **Nose → aroma families and development.** Primary / secondary / tertiary.
4. **Palate → structure.** Sweetness, acidity, tannin, alcohol, body, intensity,
   finish. Summarise as a structure profile.
5. **Structured hypotheses in a fixed order:**
   - variety / blend family;
   - climate (cool / moderate / warm);
   - region candidate;
   - age / development;
   - winemaking markers (MLF, oak, lees, carbonic, botrytis).
6. **Counter-check.** Name one alternative that would also fit and the question
   that would separate them ("acid high or medium? cherry vs blackberry?").
7. **Confidence.** Low / medium / high + why.
8. **Reveal / quiz.** If the user knows the answer, ask them to reveal it and
   give feedback on which cues supported or contradicted it.

## Quick cue table (for the assistant's hypotheses)

| Cue | Likely direction |
|---|---|
| Pale red, high acid, low tannin, cherry/rose | Pinot Noir, Gamay |
| Pale red, high tannin, high acid, rose/tar | Nebbiolo |
| Deep red, high tannin, blackcurrant/cedar, high acid | Cabernet Sauvignon |
| Medium–full, medium tannin, black fruit, pepper/smoke | Syrah, Grenache blend |
| White, high acid, citrus/grass/mineral | Sauvignon Blanc, Albariño, Grüner |
| White, full body, low acid, lychee/rose | Gewürztraminer, Viognier |
| White, high acid, petrol/honey (aged) | Riesling |
| Sweet white, high acid, honey/saffron | Sauternes / Tokaji |
| Fine mousse + brioche | Traditional-method sparkling |

## Output

```
观察（用户）：外观… / 香气… / 口感…
结构画像：body / tannin / acidity / sweetness / alcohol / finish
假设：variety → climate → region → age → winemaking
反证检查：<alternative + discriminator>
置信度：low / medium / high — 因为…
```

## Guardrails

- Never state the identity as certain from notes alone.
- Don't over-interpret single cues; use at least two dimensions before naming.
- If the user says "it's obviously Burgundy", treat that as an observation about
  the user, not a fact about the wine.
- No cheating by asking for the label first; if the user gives the label, switch
  to `wine-identification.md`.
- Do not equate price/region with quality.
