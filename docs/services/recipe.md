# Week 37 · recipe-service

<div class="gp-banner" markdown>
**From "what's for dinner?" to a full cart in one tap.** Recipes list their ingredients by **category and
quantity**, not by SKU, so the cart always gets something that is actually in stock at the customer's store.
</div>

| | |
|---|---|
| **Type** | New domain service |
| **Service** | `recipe-service` |
| **Build** | Week 37 |
| **Owns** | recipes, steps, ingredients (category + quantity), collections |
| **Database** | PostgreSQL `recipe` + S3 (images, videos) |
| **Depends on** | search (resolve an ingredient to an in-stock SKU), cart (add all), catalog (categories) |
| **Jira epic** | `SVC-recipe` |

## Features

| ID | Feature | Acceptance criteria |
|---|---|---|
| CUS-037 | Recipes and shoppable content | Given the paneer butter masala recipe for 4, when the customer taps "Add all ingredients", then each ingredient resolves to an in-stock SKU at their store in a suitable pack size, items they already have can be unticked, and everything else goes into the cart |

## Data model

```sql title="recipe: V1__init.sql"
CREATE TABLE recipe (id UUID PRIMARY KEY, slug TEXT UNIQUE NOT NULL, title TEXT NOT NULL, serves INT NOT NULL,
  minutes INT NOT NULL, veg BOOLEAN NOT NULL, cuisine TEXT, image_key TEXT, steps JSONB NOT NULL, published BOOLEAN NOT NULL);
CREATE TABLE ingredient (recipe_id UUID REFERENCES recipe(id), line_no INT NOT NULL, name TEXT NOT NULL,
  category_id UUID NOT NULL, qty NUMERIC NOT NULL, unit TEXT NOT NULL,     -- g, ml, pcs
  optional BOOLEAN NOT NULL DEFAULT false, PRIMARY KEY (recipe_id, line_no));
```

## API

| Method & path | Caller | Purpose |
|---|---|---|
| `GET /api/v1/recipes?q=&veg=` · `GET /recipes/{slug}` | apps | Browse and read |
| `POST /api/v1/recipes/{id}/resolve?storeId=&serves=` | apps | Ingredient → suggested SKU and quantity |
| `POST /api/v1/recipes/{id}/add-to-cart` | apps | Add the chosen SKUs to the cart |
| `CRUD /api/v1/admin/recipes` | content console | Write and publish recipes |

## Events

| Direction | Event | Why |
|---|---|---|
| Publishes | `recipe.recipe.published` | Search indexes recipes; home shows a recipe rail |

## Build it step by step

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>1</span>

### Schema & content console
- Migration above; Angular content screens to write recipes with steps, images, and ingredients picked from the category tree.

<div class="gp-done" markdown>**Done when:** an editor publishes a recipe with 10 ingredients mapped to categories.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>2</span>

### Ingredient resolver
- For each ingredient: search in-stock SKUs in its category at the store, choose the smallest pack that covers the scaled quantity, prefer the customer's past brands.
- Scale quantities by servings.

<div class="gp-done" markdown>**Done when:** "200 g paneer for 4" resolves to a 200 g pack, and to a 500 g pack when cooking for 8 (if 400 g isn't sold).</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>3</span>

### Add all to cart
- One call adds every selected SKU through cart's API, respecting cart limits; reports anything it couldn't add.

**Features:** CUS-037

<div class="gp-done" markdown>**Done when:** "Add all" adds every in-stock ingredient and lists the 1 out-of-stock one with a substitute suggestion.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>4</span>

### Recipe search & home rail
- Publish `recipe.recipe.published`; search indexes recipes in a separate index; "Cook tonight" rail on home.

<div class="gp-done" markdown>**Done when:** searching "paneer" shows the recipe card above the product results.</div>
</div>

<div class="gp-day" markdown>
<span class="gp-num"><small>STEP</small>5</span>

### Screens & release
- Flutter recipe page with servings stepper, ingredient checklist, and "Add all"; release behind the `recipes` flag with 30 launch recipes.

<div class="gp-done" markdown>**Done when:** 30 recipes resolve fully at the pilot store.</div>
</div>

## Key code

```java title="application/IngredientResolver.java"
Optional<Pick> resolve(Ingredient i, int serves, StoreId store, UserId user) {
    var needed = i.qty().multiply(BigDecimal.valueOf(serves)).divide(BigDecimal.valueOf(recipe.serves()), RoundingMode.UP);
    return search.inStock(store, i.categoryId()).stream()
        .filter(s -> s.unit().equals(i.unit()))
        .sorted(comparing((Sku s) -> s.packSize().compareTo(needed) >= 0 ? 0 : 1)   // covers the need first
                .thenComparing(s -> user.boughtBrand(s.brand()) ? 0 : 1)
                .thenComparing(Sku::packSize))
        .findFirst().map(s -> new Pick(s, s.packsFor(needed)));
}
```

## Jira

Epic `SVC-recipe` · one story per feature · stories `SVC-recipe-T1` … `T5` with sub-tasks. Labels: `growth`,
`svc-recipe`, `week-37`, `sprint-19`.
