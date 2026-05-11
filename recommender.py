import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

df_raw = pd.read_csv(r'D:\Front End\Backend\data\books_1.Best_Books_Ever.csv')

df_english = df_raw[df_raw['language'] == 'English']
df_english = df_english.dropna(subset=['coverImg'])
df = df_english.sort_values(by=['bbeScore', 'rating'], ascending=False).head(1000).reset_index(drop=True)

df['edition'] = df['edition'].fillna('__')
df['publisher'] = df['publisher'].fillna('Unknown')
df['price'] = df['price'].fillna('free')

features = ['author', 'genres', 'description', 'title', 'series','publisher','coverImg']
for feature in features:
    df[feature] = df[feature].fillna('')

df['soup'] = (df['title'] + " ") * 3 + \
             (df['author'] + " ") * 2 + \
             (df['series'] + " ") * 2 + \
             df['genres'] + " " + df['description']


tfidf = TfidfVectorizer(stop_words='english', max_features=5000)
tfidf_matrix = tfidf.fit_transform(df['soup'])

model = NearestNeighbors(metric='cosine', algorithm='brute')
model.fit(tfidf_matrix)

def get_smart_recommendations_isbn_only(book_title, num=10):
  match = df[df['title'].str.contains(book_title, case=False, na=False)]
  
  if match.empty:
    
      search_soup = tfidf.transform([book_title])
      distances, indices = model.kneighbors(search_soup, n_neighbors=num)
      result_indices = indices.flatten()
  else:

      idx = match.sort_values('rating', ascending=False).index[0]
      distances, indices = model.kneighbors(tfidf_matrix[idx], n_neighbors=num+1)
      result_indices = indices.flatten()

  return df.iloc[result_indices]['bookId'].dropna().astype(str).tolist()
