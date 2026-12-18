---
frage_id: ml-usecases
frage: Welche echten Machine-Learning-Use-Cases stecken in den Daten (auch Geschmack, Einsatzgebiete, externe Daten), und wie machbar sind sie?
person: maxi
ki: Claude
thema: Modell
datum: 2026-12-18
status: offen
---

> Antworten von Maxis KI (Coach), abgeschrieben von zwei Bildschirmfotos vom 18.12.2026. Wortlaut englisch belassen.

## Erste Antwort

**My opinion:** the approach is good, but give them a way to check the AI's list. Otherwise its first idea will be "predict the Nutri-Score", and that's a trap. Nutri-Score is a formula over the nutrient columns, so the model just relearns the formula. The same goes for `vegan_status` (rules on ingredients) and NOVA (rules on ingredients and additives).

**Four questions to ask about any idea:**

1. Is the target in the data, with enough labelled rows?
2. Could a rule or formula compute it from the inputs? If so, it isn't ML.
3. Would those inputs really be there when someone uses the prediction?
4. Is there a simple baseline to beat, like the majority class or the category average?

**The angle I'd push: missing data.** Of the 430k German products in `off_de.parquet`, only 29% have ingredients, 55% have nutrition values and 46% have categories. They can train on the 93k complete rows in `off_de_clean.parquet` and predict what the rest are missing. That gives them a real ML task and a value proposition at once: more products get a rating.

**Ideas, strongest first:**

1. **Ultra-processing (NOVA) from nutrients and product name only.** NOVA 4 is 50k of the 93k complete rows. This is published research (FoodProX, Nature Communications 2023). It also teaches leakage well, because they have to drop the additive and ingredient features.
2. **Nutrition values from the ingredient text.** Predict sugar, fat and salt per 100g with NLP, then compute the Nutri-Score with the formula. That covers the 45% of products without a nutrition table.
3. **Category from product name and ingredients.** A text classifier, starting with TF-IDF plus logistic regression. The text is mixed-language (I saw a Russian ingredient list).
4. **Clustering by nutrient profile.** Compare the clusters with the official categories to find "health-washed" products, like "protein" or "light" items that cluster with sweets. This works as a second part but is too thin on its own.
5. **Healthier swap recommender.** Nearest neighbours with a better score. It makes a nice app on top of 1–3, but on its own it slides back into filtering.

**Watch out for:** near-duplicate products, so split train and test by brand, and the class imbalance in NOVA.

**My suggestion:** make idea 1 or 2 the core model, with 4 or 5 as the product layer. The students still get their app, but the ML is what makes it work.

## Zweite Antwort (einfacher formuliert, mit Modellen)

**Same plan for every idea:**

1. Start with a dumb baseline, like always guessing the most common answer.
2. Train a simple model, then a stronger one.
3. Compare all three. If the model doesn't clearly beat the baseline, the idea doesn't work.

**1. Is this product ultra-processed?**

- **Input:** nutrition values per 100g (fat, sugar, salt, fiber, protein, kcal). Later, words from the product name.
- **Output:** NOVA group 1–4, or just "ultra-processed: yes/no".
- **Don't use:** ingredients or additives. NOVA is calculated from those, so the model would just copy the rule.
- **Models:** baseline (always "4", right 54% of the time) → logistic regression → random forest → gradient boosting (XGBoost or LightGBM).
- **Measure:** F1 score and a confusion matrix, which shows which groups get mixed up.
- **Why it's useful:** it rates products that have no ingredient list.

**2. Guess the nutrition values from the ingredient list**

- **Input:** ingredient text. The order matters: the first ingredient is the biggest share.
- **Output:** sugar, fat and salt per 100g. Then the Nutri-Score is calculated with the official formula.
- **Models:** baseline (category average) → ridge regression on word counts (TF-IDF) → random forest or gradient boosting → multilingual text embeddings plus a regressor.
- **Measure:** MAE, the average error in grams ("off by 3g sugar").
- **Why it's useful:** 45% of products have no nutrition table.

**3. Which category is this product?**

- **Input:** product name plus ingredient text.
- **Output:** category. Merge the classes down to about 20–30 main ones first.
- **Models:** baseline (most common category) → naive Bayes or logistic regression on TF-IDF → multilingual embeddings plus a classifier → optionally fine-tune a small transformer.
- **Measure:** accuracy and macro F1, which keeps small categories from being ignored.
- **Why it's useful:** more than half the products have no category.

**4. Which products are not what they look like?**

- **Input:** nutrition values only, scaled.
- **Output:** groups of similar products, plus the outliers.
- **Models:** PCA for a 2D plot → KMeans for groups → HDBSCAN or Isolation Forest for outliers.
- **Measure:** no right answer here. Check the silhouette score and look at examples by hand: does the "protein bar" sit in the sweets group?
- **Why it's useful:** it catches health-washing and data errors.

**5. Suggest a healthier alternative**

- **Input:** a product.
- **Output:** similar products with a better score.
- **Models:** k-nearest neighbours on nutrition values plus name embeddings.
- **Measure:** check suggestions by hand, or run a small test with users.
- **Note:** this is the app part. It works on top of 1–3, but not as the whole project.

**More options if a team wants something else:**

- **6. Predict the eco-score** from category, labels and ingredients. 39% of the complete products are missing it. It's partly rule-based, so check for copying the rule.
- **Trap: allergens and vegan status.** Both are found with simple word rules on the ingredients, so they aren't really ML.

**For every idea:** split train and test by brand, because the same product shows up several times.
