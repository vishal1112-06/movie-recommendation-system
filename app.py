import streamlit as st
from engine import movies, recommend, recommend_for_user

st.set_page_config(page_title="MovieBuddy", layout="wide")
st.title("MovieBuddy: Movie Recommendation System")

titles = sorted(movies["title"].tolist())
tab1, tab2, tab3 = st.tabs(["Similar movies", "Personalized picks", "Insights"])

with tab1:
    # Recommend movies similar to one chosen movie
    choice = st.selectbox("Pick a movie", titles, key="single")
    n = st.slider("How many recommendations", 3, 10, 5)
    if st.button("Recommend", key="btn1"):
        st.dataframe(recommend(choice, n))

with tab2:
    # Recommend movies based on several liked movies (user profile)
    liked = st.multiselect("Pick movies you liked", titles)
    if st.button("Get my picks", key="btn2"):
        if liked:
            st.dataframe(recommend_for_user(liked, 5))
        else:
            st.warning("Pick at least one movie first.")

with tab3:
    # Dataset insights (static charts created by charts.py)
    col1, col2 = st.columns(2)
    col1.image("chart1_ratings.png", caption="Rating distribution")
    col2.image("chart2_genres.png", caption="Top genres")
    st.image("chart3_top_movies.png", caption="Top rated movies", width=700)