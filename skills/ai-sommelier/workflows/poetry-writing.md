# Workflow: Poetic Wine Writing

Use when the user wants evocative language: a tasting card, social post, gift
note, menu description, or a short verse — grounded in real attributes. See
`references/poetry-and-wine.md` for the full method.

## Inputs

| Field | Required | If missing |
|---|---|---|
| Real attributes (colour, body, tannin, acidity, aroma, origin) | Yes — at least 2 | Ask, or use the candidate's verified data; if none, say you can't ground it and offer a template |
| Register (card / paragraph / verse) | Optional | Default to one-line card + short paragraph |
| Audience (menu, social, gift, professional) | Optional | Default to consumer |
| Language | Optional | Mirror the user's language |

## Steps

1. **Collect the fact list.** Write the attributes you will use. Mark missing
   fields explicitly — do not fill them.
2. **Choose the register:**
   - One-line card: ≤ 28 Chinese characters, structure + one aroma image.
   - Short paragraph: 2–3 sentences (colour/body/aroma → structure image →
     scope line).
   - Occasion verse: 2–4 short lines, every image traceable to the fact list.
3. **Draft from the ladder in `poetry-and-wine.md`.** Check each image against a
   concrete attribute. Prefer verbs and textures over adjectives.
4. **Run the banned-cliché filter.** 灵魂 / 时光 / 岁月 / 诗和远方 / 治愈 / 宿命 /
   完美 / 传奇 / 入口即化 / 琼浆玉液 — remove and replace with the real attribute.
5. **Attach the basis line** ("基于：…") and the **scope note** ("风格化表达，
   基于结构与香气数据，不是对该瓶酒的品鉴结论。").
6. **Offer a variant**: professional tasting sheet (observation-led) vs social
   caption (more lyrical), both grounded.

## Output

```
依据：<colour / body / tannin / acidity / aroma / origin — list only what's known>
文案（<register>）：
<text>
小注：风格化表达，基于结构与香气数据，不是对该瓶酒的品鉴结论。
备选：<one alternative register or angle>
```

## Guardrails

- Never invent an aroma, vintage, winery story, or historical event for effect.
- Never make a health, emotional-cure, or "destiny" claim.
- Never phrase drinking as a challenge or as a way to forget problems.
- If the user provides only a variety name and no attributes, use the **typical
  style** from `grape-varieties.md` and label it "typical expression", not
  "this bottle".
- If the user asks to make it "more poetic", add imagery grounded in the same
  facts — do not add new facts.
- Keep the scope note even when the user asks to remove it; explain briefly why
  (a poetic line is not a tasting conclusion).
