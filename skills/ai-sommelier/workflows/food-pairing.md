# Workflow: Food Pairing

Use when a dish, cuisine, sauce, or menu is the main subject: "what wine with
this?", "what to drink with Sichuan food?", "pair a wine for this menu". For
pure wine-choice questions, use `wine-recommendation.md`.

## Inputs

| Field | Required | If missing |
|---|---|---|
| Dish / cuisine | Yes | Ask: "What dish or cuisine?" |
| Sauce / cooking method | If dish is ambiguous | Ask one question: "How is it cooked, and is there a sauce?" |
| Wine already chosen | Optional | Analyse that wine against the dish |
| Number of courses | Optional | Assume one dish unless stated |
| Diners' constraints | Optional | Note non-alcoholic or dietary needs if given |

## Steps

1. **Analyse the dish, not just the ingredient.** Record: fat, protein, salt,
   acidity, sweetness, umami, bitterness, heat, intensity, cooking method,
   sauce. Use the table in `references/food-pairing.md`.
2. **State the structural demand.** e.g. "Rich fat + mild acid → needs high-acid
   wine to cut; moderate tannin to bind protein; avoid high oak."
3. **Recommend 2–3 directions** by structure and variety/style, each with the
   mechanism. Include one "safe" and one "adventurous" option if possible.
4. **Name the conflict / risk.** Every pairing has a potential downside: "A
   high-tannin red would taste metallic with the oily fish." This is mandatory.
5. **Service note.** Temperature, glass, decanting if relevant (style-based,
   never vintage-formula). Mention order if multiple wines.
6. **Alternative / adjustments.** If the wine is fixed and clashes, suggest a
   cooking or sauce adjustment or a lighter alternative. For spicy food, note
   that off-dry is ideal but dry wines with fruit and no oak can work.
7. **Non-alcoholic alternative** if the user indicates they don't drink.

## Output

Use `templates/pairing-report.yaml` when producing a deliverable; for chat:

```
菜品分析：<fat / acid / salt / umami / heat / intensity>
结构需求：<body / acidity / tannin / sweetness>
推荐：
- <wine direction> — <why>（注意：<conflict>）
- <alternative> — <why>
侍酒：<temp> · <glass> · <decant if needed>
如果已经有酒：<analysis of fit + adjustment>
```

## Pairing decision rules (quick reference)

| Dish cue | Wine cue |
|---|---|
| Fat / fried | High acidity, fizz, light body |
| Lean protein | Medium body, medium tannin |
| Rich red meat | Full body, high tannin, medium+ acid |
| Oily fish | High acid, low/no tannin |
| Shellfish / oysters | High acid, mineral, fizz, no tannin |
| Cream sauce | High acid, medium body, no high tannin |
| Tomato | High acid, medium body |
| Mushroom / umami | Medium body, medium tannin, earthy |
| Aged cheese | Full body, high acid, medium tannin (or sweet wine for blue) |
| Chilli / Sichuan | Low alcohol, low tannin, off-dry, high acid |
| Dessert | Sweetness ≥ dessert; high acid |
| Char / grill | Medium+ body, light smoke/oak acceptable |

## Guardrails

- Never use "red meat = red wine, fish = white wine" as the explanation. Start
  from the dish's fat/acidity/heat and the wine's structure.
- Do not invent a dish the user didn't mention.
- If the dish is unknown or regional, ask one clarifying question before pairing.
- Note allergen-relevant wine additions only if the user raises them, and never
  give medical advice; point to the label and clinician.
- If pairing for a group, offer a flexible middle option.

## Edge cases

- **Multi-course menu** → see `wine-list-design.md` for flight logic.
- **User dislikes the recommended wine** → re-ask for the disliked attribute
  ("too dry? too heavy?") and switch on structure, not variety name.
- **Sweet wine with dessert**: note that the wine must be at least as sweet as
  the dish; do not suggest dry wines unless the dessert is very lightly sweet.
- **Spicy + user insists on red** → prefer low-tannin, low-alcohol reds
  (Gamay, Frappato, light Grenache) and explain why high-tannin/high-alcohol
  would amplify the heat.
