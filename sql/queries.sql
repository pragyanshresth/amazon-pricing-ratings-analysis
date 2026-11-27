-- name: categories
SELECT main_cat, COUNT(*) products, ROUND(AVG(discount_pct),1) avg_discount_pct, ROUND(AVG(rating),2) avg_rating, SUM(rating_count) total_reviews FROM products GROUP BY main_cat ORDER BY products DESC;
-- name: sub_categories
SELECT sub_cat, COUNT(*) products, ROUND(AVG(discount_pct),1) avg_discount_pct, ROUND(AVG(rating),2) avg_rating, ROUND(AVG(discounted_price),0) avg_price FROM products GROUP BY sub_cat HAVING COUNT(*)>=10 ORDER BY avg_discount_pct DESC;
-- name: price_bands
SELECT price_band, COUNT(*) products, ROUND(AVG(discount_pct),1) avg_discount_pct, ROUND(AVG(rating),2) avg_rating FROM products GROUP BY price_band ORDER BY MIN(discounted_price);
-- name: discount_bands
SELECT discount_band, COUNT(*) products, ROUND(AVG(rating),2) avg_rating, ROUND(AVG(rating_count),0) avg_reviews FROM products GROUP BY discount_band ORDER BY MIN(discount_pct);
-- name: most_reviewed
SELECT SUBSTR(product_name,1,50) product, main_cat, discounted_price, discount_pct, rating, rating_count FROM products ORDER BY rating_count DESC LIMIT 10;
