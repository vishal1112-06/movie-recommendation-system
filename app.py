import html
import streamlit as st
from engine import movies, recommend, recommend_for_user

st.set_page_config(page_title="MovieBuddy", page_icon="🎬", layout="wide")

# Custom styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap');
html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 1000px; }
.hero { text-align: center; padding: 1.5rem 0 1rem 0; }
.hero h1 { font-size: 3rem; font-weight: 800; margin: 0; color: #F5C518; }
.hero p { color: #9AA0AE; margin: 0.3rem 0 1rem 0; }
.pill { display: inline-block; background: #1A1C23; color: #F2F2F2;
        padding: 6px 16px; border-radius: 999px; margin: 0 6px; font-size: 0.85rem; }
.card { display: flex; justify-content: space-between; align-items: center;
        background: #1A1C23; border-left: 4px solid #F5C518;
        border-radius: 14px; padding: 16px 20px; margin: 10px 0; }
.card .title { font-size: 1.1rem; font-weight: 600; }
.card .meta { color: #9AA0AE; font-size: 0.85rem; margin: 2px 0 8px 0; }
.chip { display: inline-block; background: #2A2D38; color: #D0D4DE;
        padding: 3px 10px; border-radius: 999px; font-size: 0.75rem; margin-right: 6px; }
.rating { font-size: 1.4rem; font-weight: 800; color: #F5C518; white-space: nowrap; }
img { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

# Header
n_movies = f"{len(movies):,}"
n_genres = movies["genres"].str.split(", ").explode().nunique()
st.markdown(
    f'<div class="hero"><h1>🎬 MovieBuddy</h1>'
    f'<p>Content-based movie recommendations</p>'
    f'<span class="pill">{n_movies} movies</span>'
    f'<span class="pill">{n_genres} genres</span></div>',
    unsafe_allow_html=True)


def show_cards(df):
    # Render each recommendation as a styled card
    if isinstance(df, str):
        st.warning(df)
        return
    if df.empty:
        st.info("No strong matches found. Try another movie.")
        return
    for _, r in df.iterrows():
        chips = "".join(
            f'<span class="chip">{html.escape(g)}</span>'
            for g in r["genres"].split(", ")[:4])
        st.markdown(
            f'<div class="card"><div>'
            f'<div class="title">{html.escape(r["title"])}</div>'
            f'<div class="meta">Directed by {html.escape(r["director"])}</div>'
            f'{chips}</div>'
            f'<div class="rating">★ {r["rating"]:.1f}</div></div>',
            unsafe_allow_html=True)


titles = sorted(movies["title"].tolist())
tab1, tab2, tab3 = st.tabs(["Find similar", "My taste", "Insights"])

with tab1:
    # Recommend movies similar to one chosen movie
    default = titles.index("Avatar") if "Avatar" in titles else 0
    choice = st.selectbox("Pick a movie you enjoyed", titles, index=default)
    n = st.slider("How many recommendations", 3, 10, 5)
    show_cards(recommend(choice, n))

with tab2:
    # Recommend movies based on several liked movies (user profile)
    liked = st.multiselect("Pick 2 or more movies you liked", titles)
    if liked:
        show_cards(recommend_for_user(liked, 5))
    else:
        st.info("Pick a few movies to get picks built around your taste.")

with tab3:
    # Dataset insights (static charts created by charts.py)
    c1, c2 = st.columns(2)
    c1.image("chart1_ratings.png", caption="Rating distribution")
    c2.image("chart2_genres.png", caption="Top genres")
    st.image("chart3_top_movies.png", caption="Top rated movies", width=700)