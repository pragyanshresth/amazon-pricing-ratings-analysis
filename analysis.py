import json, re, sqlite3, pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, seaborn as sns
sns.set_theme(style='whitegrid', palette='deep')
raw = pd.read_csv('data/amazon_raw.csv', encoding='utf-8'); log = {'raw_rows': len(raw)}
# ---- 1. cleaning
df = raw.drop_duplicates('product_id').copy(); log['duplicate_products_removed'] = len(raw)-len(df)
money = lambda s: pd.to_numeric(s.str.replace('[₹,]', '', regex=True), errors='coerce')
df['discounted_price'], df['actual_price'] = money(df.discounted_price), money(df.actual_price)
df['discount_pct'] = pd.to_numeric(df.discount_percentage.str.rstrip('%'), errors='coerce')
df['rating'] = pd.to_numeric(df.rating, errors='coerce'); log['bad_rating_values'] = int(df.rating.isna().sum())
df['rating_count'] = pd.to_numeric(df.rating_count.str.replace(',', ''), errors='coerce'); log['missing_rating_count'] = int(df.rating_count.isna().sum())
pretty = lambda s: re.sub(r',(?=\S)', ', ', re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', s)).replace('&', ' & ').replace('  ', ' ')
parts = df.category.str.split('|'); df['main_cat'] = parts.str[0].map(pretty); df['sub_cat'] = parts.str[1].map(pretty)
df = df.dropna(subset=['rating', 'rating_count']); log['clean_rows'] = len(df)
df['price_band'] = pd.cut(df.discounted_price, [0,500,1000,5000,20000,np.inf], labels=['Under 500','500-1K','1K-5K','5K-20K','20K+']).astype(str)
df['discount_band'] = pd.cut(df.discount_pct, [-1,20,40,60,80,100], labels=['0-20%','21-40%','41-60%','61-80%','81-100%']).astype(str)
df.drop(columns=['user_id','user_name','review_id','review_title','review_content','about_product','img_link','discount_percentage']).to_csv('data/products_clean.csv', index=False)
# ---- 2. SQL layer
con = sqlite3.connect(':memory:'); df.to_sql('products', con, index=False)
Q = {m[0]: pd.read_sql(m[1], con) for m in re.findall(r'-- name: (\w+)\n(.*?;)', open('sql/queries.sql').read(), re.S)}
for k, v in Q.items(): print('\n##', k); print(v.to_string(index=False))
# ---- 3. charts
c = Q['categories'].head(3); fig, ax = plt.subplots(figsize=(8,4.5)); sns.barplot(data=c, x='main_cat', y='avg_discount_pct', ax=ax, color='#2a6f97')
for i, r in c.iterrows(): ax.text(i, r.avg_discount_pct, f"{r.products} products", ha='center', va='bottom', fontsize=9)
ax.set(title='Average discount by main category', xlabel='', ylabel='Avg discount %'); plt.tight_layout(); plt.savefig('charts/01_category_discount.png', dpi=150); plt.close()
s = Q['sub_categories'].head(12); fig, ax = plt.subplots(figsize=(9,6)); sns.barplot(data=s, y='sub_cat', x='avg_discount_pct', ax=ax, color='#e07a5f'); ax.set(title='Which sub-categories discount hardest', xlabel='Avg discount %', ylabel=''); plt.tight_layout(); plt.savefig('charts/02_subcategory_discount.png', dpi=150); plt.close()
fig, ax = plt.subplots(figsize=(8,5)); sns.scatterplot(data=df, x='discount_pct', y='rating', size='rating_count', sizes=(8,220), alpha=.35, legend=False, ax=ax); ax.set(title='Discount vs rating (bubble size = review count)', xlabel='Discount %', ylabel='Rating'); plt.tight_layout(); plt.savefig('charts/03_discount_vs_rating.png', dpi=150); plt.close()
p = Q['price_bands']; fig, axs = plt.subplots(1,2, figsize=(11,4.5)); sns.barplot(data=p, x='price_band', y='products', ax=axs[0], color='#2a6f97'); sns.barplot(data=p, x='price_band', y='avg_rating', ax=axs[1], color='#e07a5f'); axs[1].set_ylim(3.5,4.5)
axs[0].set(title='Products per price band (INR)', xlabel='', ylabel=''); axs[1].set(title='Average rating per price band', xlabel='', ylabel=''); plt.tight_layout(); plt.savefig('charts/04_price_bands.png', dpi=150); plt.close()
m = Q['most_reviewed']; fig, ax = plt.subplots(figsize=(10,5.5)); sns.barplot(data=m, y='product', x='rating_count', ax=ax, color='#1d6f6a'); ax.set(title='Ten most-reviewed products (review count is a demand proxy)', xlabel='Reviews', ylabel=''); plt.tight_layout(); plt.savefig('charts/05_most_reviewed.png', dpi=150); plt.close()
d = Q['discount_bands']; fig, ax = plt.subplots(figsize=(8,4.5)); sns.barplot(data=d, x='discount_band', y='avg_reviews', ax=ax, color='#2a6f97', order=['0-20%','21-40%','41-60%','61-80%','81-100%']); ax.set(title='Average review count by discount band', xlabel='', ylabel='Avg reviews'); plt.tight_layout(); plt.savefig('charts/06_discount_vs_reviews.png', dpi=150); plt.close()
# ---- 4. summary numbers
sp = df[['discount_pct','rating','rating_count']].corr(method='spearman')
df['value'] = df.discounted_price*df.rating_count; cat_val = (df.groupby('main_cat').value.sum()/df.value.sum()*100).round(1).sort_values(ascending=False)
ins = {'cleaning': log, 'median_price': float(df.discounted_price.median()), 'avg_discount': round(df.discount_pct.mean(),1), 'avg_rating': round(df.rating.mean(),2),
 'spearman_discount_rating': round(sp.loc['discount_pct','rating'],2), 'spearman_discount_reviews': round(sp.loc['discount_pct','rating_count'],2),
 'rating_range': [float(df.rating.min()), float(df.rating.max())], 'share_rating_4plus': round((df.rating>=4).mean()*100,1),
 'value_share_by_category': cat_val.to_dict(), 'top5_products_share_of_reviews': round(df.rating_count.nlargest(5).sum()/df.rating_count.sum()*100,1),
 'top10pct_share_of_reviews': round(df.rating_count.nlargest(int(len(df)*.1)).sum()/df.rating_count.sum()*100,1),
 'low_rated_high_review': df[(df.rating<3.8)&(df.rating_count>df.rating_count.median())].shape[0]}
json.dump(ins, open('insights.json','w'), indent=1); print('\n', json.dumps(ins, indent=1))
df[['main_cat','sub_cat','discounted_price','actual_price','discount_pct','rating','rating_count','product_name']].assign(product_name=df.product_name.str[:70]).to_json('dash_data.json', orient='values', force_ascii=False)
