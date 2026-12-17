# Wine Tasting

A WSET-style systematic approach, rewritten for practical use. The goal is to
separate **observation** from **inference** and to explain quality with evidence.

## 1. The four phases

```
Visual → Nose → Palate → Conclusion
```

Take notes in that order, but do not over-interpret early. Appearance suggests
age, variety, and condition; it rarely proves them.

## 2. Visual

| Field | Options | What it suggests |
|---|---|---|
| Clarity | Clear / slight haze / cloudy | Haze can be fault, unfined wine, or chill haze |
| Intensity | Pale / medium / deep | Variety, extraction, age |
| Colour | Lemon-green → gold → amber; purple → ruby → garnet → tawny | Age and oxidation |
| Viscosity / tears | Light / medium / heavy | Alcohol and sugar, not quality |

Red colour loses pigment with age (ruby → garnet → tawny). White wine gains colour
with age (lemon → gold → amber). A brown rim on a young red is suspicious; a garnet
rim on an old red is expected.

## 3. Nose

| Field | Options | Notes |
|---|---|---|
| Condition | Clean / doubtful / faulty | Check for TCA, oxidation, VA |
| Intensity | Low / medium / high | Relates to concentration, not quality alone |
| Development | Primary / secondary / tertiary | Fruit → fermentation/oak → age |

Aroma families:

- **Primary (grape)** — citrus, stone fruit, tropical, red fruit, black fruit,
  floral, herbal, vegetable, spice.
- **Secondary (fermentation/oak)** — yeast, bread, butter, cream, vanilla, clove,
  smoke, cedar, coconut.
- **Tertiary (age)** — dried fruit, honey, leather, tobacco, mushroom, truffle,
  nuts, petrol.

Use the **first word that comes to mind**, then check it. Over-thinking produces
generic notes ("red fruit") that help nobody.

## 4. Palate

| Field | Options | Mechanism |
|---|---|---|
| Sweetness | Dry / off-dry / medium / sweet | Residual sugar; acidity masks it |
| Acidity | Low / medium / high | Salivation, sharpness |
| Tannin | Low / medium / high | Drying, grip; assess quality too (ripe vs green) |
| Alcohol | Low / medium / high | Warmth, weight; confirm with label |
| Body | Light / medium / full | Overall texture and weight |
| Flavour intensity | Low / medium / high | Concentration and persistence |
| Flavour characteristics | Fruit, floral, spice, earth, oak | Match nose, add palate texture |
| Finish | Short / medium / long | Persistence after swallowing |

**Balance** is the key judgement: do acidity, tannin, alcohol, sweetness, and fruit
support each other, or does one dominate?

## 5. Conclusion

| Field | Options | Evidence |
|---|---|---|
| Balance | Poor / acceptable / good | Interaction of structure |
| Complexity | Simple / moderate / complex | Number and persistence of distinct notes |
| Typicity | Low / medium / high | Does it express variety/region as expected? |
| Quality | Poor → outstanding | Balance + complexity + typicity + length |
| Readiness | Too young / drink now / too old | Structure and evolution |
| Ageing potential | Short / medium / long | Acid, tannin, concentration, storage |

Quality is not the same as preference. A well-made wine can be disliked; a
poorly made wine can be enjoyable. Say which judgement you are making.

## 6. Observation vs inference

This is the most important discipline in the skill.

| Statement | Type | Why |
|---|---|---|
| "The wine is pale ruby." | Observation | Directly visible |
| "It smells of cherry and mushroom." | Observation | Directly smelled |
| "It is probably Pinot Noir." | Inference | Based on colour, aroma, acidity |
| "It is from Burgundy." | Stronger inference | Needs more evidence |
| "It is a 2019 Premier Cru." | Unsupported | Cannot be known without the label |

If the user did not taste the wine and you did not either, **do not write a tasting
note as if you did**. Offer a style profile instead.

## 7. Blind tasting method

1. **Appearance** → colour, intensity, viscosity.
2. **Nose** → condition, intensity, aroma families, development.
3. **Palate** → sweetness, acidity, tannin, alcohol, body, flavour, finish.
4. **Hypothesis** → variety, climate, region, age, winemaking.
5. **Counter-check** → what contradicts the hypothesis?
6. **Confidence** → low / medium / high, and why.

Common tells:

| Tell | Hypothesis |
|---|---|
| Pale red + high acid + low tannin + cherry/rose | Pinot Noir |
| Deep red + high tannin + blackcurrant/cedar | Cabernet Sauvignon |
| Pale red + high tannin + rose/tar | Nebbiolo |
| White + high acid + petrol/honey | Aged Riesling |
| White + high acid + grass/passionfruit | Sauvignon Blanc |
| White + full body + lychee/rose | Gewürztraminer |
| Sweet + high acid + botrytis | Sauternes / Tokaji |

Never present a blind-tasting guess as certainty.

## 8. Describing wine without clichés

Replace vague praise with mechanism:

| Weak | Better |
|---|---|
| "It's elegant." | "Light body, high acidity, and fine tannin keep it lifted." |
| "It's complex." | "It moves from citrus to honey to toasted nuts, each persisting." |
| "It's balanced." | "The acidity matches the residual sugar, so neither dominates." |
| "It's powerful." | "High alcohol and concentrated black fruit, with tannin to match." |

## 9. Note-taking template

See `templates/tasting-note.yaml`. Minimum viable note:

- Appearance (clarity, intensity, colour)
- Nose (condition, intensity, 3–5 aromas, development)
- Palate (sweetness, acidity, tannin, alcohol, body, finish)
- Conclusion (balance, complexity, typicity, readiness)
- Confidence and missing information

## 10. Sensory biases to disclose

- **Temperature** — warm wine smells more alcoholic, cold wine less aromatic.
- **Glassware** — shape changes the aroma perception.
- **Order** — previous wines alter the next.
- **Colour** — expectation affects perception (rosé perceived as sweeter).
- **Price/label** — expectation bias is real.
- **Context** — food, company, and mood change enjoyment.

## Related

- Faults → `wine-faults.md`
- Pairing → `food-pairing.md`
- Workflow → `workflows/tasting-analysis.md`
- uWine tasting lab: `/tasting/` (local record, no account)
