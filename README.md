# Amazon India Product Pricing, Discount and Ratings Analysis
https://pragyanshresth.github.io/amazon-pricing-ratings-analysis/dashboard.html
![Discount vs rating](charts/03_discount_vs_rating.png)
![Subcategory discounts](charts/02_subcategory_discount.png)

**Question:** Which products and categories discount hardest, and does deep discounting go with better or worse customer ratings?

**Stack:** Python (pandas, NumPy, Matplotlib, Seaborn), SQL (SQLite), interactive HTML dashboard (Chart.js). Power BI optional: import `data/products_clean.csv`.

## Data
Kaggle "Amazon Sales Dataset" (Amazon India product listings, 1,465 rows). Add the exact dataset link and license here before publishing.
The file has no dates, regions or sales figures, so this project analyses pricing, discounts, ratings and review counts. It does not analyse sales trends.

## Run it
```
pip install pandas numpy matplotlib seaborn
python analysis.py
```
This cleans the data, runs the SQL queries, saves six charts in `charts/`, and writes `insights.json` and `data/products_clean.csv`. Open `dashboard.html` in a browser.

## Pipeline
1. **Clean:** removed 114 duplicate product IDs, converted prices (₹ symbols and commas) and percentages to numbers, fixed one corrupted rating value, dropped 2 rows with no review count (1,348 clean rows), split the category path into main category and sub-category.
2. **Engineer:** price bands (Under 500 to 20K+) and discount bands (0-20% to 81-100%).
3. **Query:** `sql/queries.sql` covers categories, sub-categories, price bands, discount bands and most-reviewed products.
4. **Visualise:** six charts plus the filterable dashboard.

## Findings
- Average discount is 46.7%, median price is ₹899, and 75% of products are rated 4.0 or higher.
- Wearable Technology (70% off) and Headphones, Earbuds & Accessories (60% off) discount hardest, and both rate below the 4.09 catalog average.
- Products discounted over 80% average a 3.97 rating and the fewest reviews. The discount-rating link is weak (Spearman -0.15), so this is a pattern, not proof of cause.
- Under-500 products are 37% of listings and carry the deepest discounts (55%). Products over 20K discount least (31%) and rate highest (4.24).
- Electronics is 36% of products but about 82% of a price-times-reviews value proxy.
- 32 products have above-median review counts and ratings under 3.8.

## Recommendations
Review discount depth on wearables and earbuds, where heavy discounting has not bought better ratings. Investigate the 32 low-rated, high-volume products for quality problems. Concentrate promotional effort on Electronics, where engagement is highest.

## Limitations
Review count is a popularity proxy, not units sold. Counts are shared across variants of the same product, so concentration figures are inflated. Ratings are self-selected, and the data is a single snapshot with no time dimension.
