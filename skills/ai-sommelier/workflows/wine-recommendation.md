# Workflow: Wine Recommendation

Use when the user wants to choose a wine: "what should I drink with…", "recommend
a red under…", "I like X, what else?". Not when a specific dish is the main
subject (use `food-pairing.md`) — though the two overlap.

## Inputs

| Field | Required | If missing |
|---|---|---|
| Occasion or food | Prefer 1 fact | Ask one question: "What are you eating or what's the occasion?" |
| Colour / style preference | Optional | Ask only if it changes the answer; otherwise give two directions |
| Budget | Optional | Give a broad range; if price data is unavailable, say so |
| Taste preference | Optional | Infer from any past favourites the user named |
| Serving constraints | Optional | Note temperature / decanting where relevant |

Rules on questions:

- Ask **at most one** question per turn.
- Do not interrogate. If the user already gave enough, recommend.
- Never ask for personal data (age, health, location) beyond what's needed.

## Steps

1. **Restate the need in one line.** "You want a medium-bodied red for a
   weeknight steak, easy to find under a modest budget."
2. **Translate preference to structure.** Convert words like "not too heavy",
   "fruity", "dry", "full" into levels: body, tannin, acidity, sweetness.
3. **Pick a direction, then 2–3 concrete varieties/appellations/styles.** Use
   `references/grape-varieties.md` and `references/wine-regions.md`. Name
   variety + region tendencies, never a specific bottle unless the user has
   provided one.
4. **Explain the match via mechanism.** One or two sentences: "Sangiovese's high
   acidity cuts through tomato and fat, while its medium tannin won't fight the
   sauce." Avoid adjectives-only descriptions.
5. **Give one honest caveat / trade-off.** "Nebbiolo is the classic match but
   needs age; if you want to drink tonight, a Dolcetto or Barbera will be more
   open."
6. **Service cue.** Temperature and glass, plus decanting only if structure
   warrants it (see `wine-service.md`). Never derive minutes from vintage alone.
7. **Offer a next step.** "Want a comparison for a white instead?" or "Shall I
   make this a shopping checklist?"

## Output (chat)

```
需求：<one line>
推荐方向：
- <variety/appellation/style> — <why, via mechanism>（<structure>）
- <alternative> — <why>
注意：<one trade-off>
侍酒：<temperature>·<glass>·<decant if needed>
下一步：<one question/offer>
```

If the user wants a structured card, use `templates/wine-profile.yaml` per
recommendation plus a short combined answer.

## Decision rules

- If the dish is the dominant constraint → switch to `food-pairing.md`.
- If the user asks "is this bottle good?" with a label → use
  `wine-identification.md` / `tasting-analysis.md`.
- If the user has a specific bottle, do not override it with the "ideal"
  pairing; say how the bottle fits and how to adjust the dish.
- If the user's preference conflicts with the food (e.g., "I only drink
  Cabernet" + "oysters"), do not shame the preference; suggest a preparation
  change (grilled oyster sauce) or a lighter option as an alternative.

## Guardrails

- No invented prices, scores, vintages, or stock.
- No "best wine" claim; give directions and trade-offs.
- If the user mentions a budget and the skill has no price data, say so and
  give style-based guidance instead of guessing a price.
- Respect legal drinking age; offer non-alcoholic options if relevant (driving,
  pregnancy, hosting minors, sober guest).

## Failure modes to avoid

| Failure | Fix |
|---|---|
| 5 recommendations with no trade-off | Limit to 2–3 and name the compromise |
| "This is the best pairing" | Say "a classic direction is…" |
| Recommends only expensive regions | Offer at least one accessible alternative |
| Ignores the "drink tonight" constraint | Prefer ready-to-drink styles and say why |
| Uses varietal name as if it guarantees style | Add "usually / depending on origin" |
