import streamlit as st
import pandas as pd
import plotly.express as px
import json
import os
from datetime import datetime

# --- Global data persistence function ---
def load_data():

    if os.path.exists('user_data.json'):
        with open('user_data.json', 'r') as f:
            return json.load(f)
    return {}

def save_data(data):

    with open('user_data.json', 'w') as f:
        json.dump(data, f)

# --- 1. User authentication status initialization ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None
if 'all_users_data' not in st.session_state:
    st.session_state.all_users_data = load_data()

# --- 2. (Requirement: Registered users access) ---
if not st.session_state.logged_in:
    st.title("🔐 Welcome to MRS")
    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        u_id = st.text_input("Enter your User ID (e.g., 101)")
        if st.button("Login"):
            if u_id:  # Eeter ID log in
                st.session_state.logged_in = True
                st.session_state.current_user = u_id
                if u_id not in st.session_state.all_users_data:
                    st.session_state.all_users_data[u_id] = []
                st.session_state.user_history = st.session_state.all_users_data[u_id]
                st.rerun()
            else:
                st.error("Please enter a User ID")

    with tab2:
        st.info("New here? Register to get personalized recommendations!")
        new_user = st.text_input("Choose a Username")
        if st.button("Sign Up"):
            st.success("Account created! Now login with your ID.")

    st.stop()

# --- 3. Navigation and functions displayed after successful login ---
st.sidebar.success(f"Welcome, User {st.session_state.current_user}!")
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()

# --- 1. Initialize the simulation database (Session State) ---
if 'movie_db' not in st.session_state:

    st.session_state.movie_db = [
        {"id": 1, "title": "Inception", "genre": "Sci-Fi", "year": 2010, "ratings": [5, 4, 5], "views": 150},
        {"id": 2, "title": "Interstellar", "genre": "Sci-Fi", "year": 2014, "ratings": [5, 5, 4], "views": 200},
        {"id": 3, "title": "The Dark Knight", "genre": "Action", "year": 2008, "ratings": [5, 5, 5], "views": 250},
        {"id": 4, "title": "Titanic", "genre": "Romance", "year": 1997, "ratings": [3, 4, 4], "views": 120},
        {"id": 5, "title": "The Godfather", "genre": "Crime", "year": 1972, "ratings": [5, 5], "views": 180},
        {"id": 6, "title": "Spirited Away", "genre": "Animation", "year": 2001, "ratings": [5, 4], "views": 160},
        {"id": 7, "title": "The Matrix", "genre": "Sci-Fi", "year": 1999, "ratings": [4, 5], "views": 210},
        {"id": 8, "title": "Parasite", "genre": "Thriller", "year": 2019, "ratings": [5, 4, 5], "views": 195},
        {"id": 9, "title": "Avengers: Endgame", "genre": "Action", "year": 2019, "ratings": [4, 4, 5], "views": 300},
        {"id": 10, "title": "La La Land", "genre": "Romance", "year": 2016, "ratings": [4, 5, 3], "views": 140}
    ]

if 'user_history' not in st.session_state:
    st.session_state.user_history = []


# --- 2. Utility functions (Logic Helpers) ---
def get_avg(ratings):
    return round(sum(ratings) / len(ratings), 1) if ratings else 0.0


# --- 3. Sidebar Navigation  ---
st.sidebar.title("🎬 MRS Navigation")
menu = st.sidebar.selectbox("Select Mode", ["User Dashboard", "Search & Rate", "Admin Console"])

# --- 4. Functional module implementation ---

# A. Search and rating module
if menu == "Search & Rate":
    st.header("🔍 Search & Rate Movies")

    # Multi-criteria search
    col1, col2 = st.columns(2)
    with col1:
        query = st.text_input("Search by Title")
    with col2:
        genre_sel = st.selectbox("Genre filter", ["All"] + list(set(m['genre'] for m in st.session_state.movie_db)))

    # Filtering logic
    filtered = [m for m in st.session_state.movie_db if query.lower() in m['title'].lower()]
    if genre_sel != "All":
        filtered = [m for m in filtered if m['genre'] == genre_sel]

    # Display results and allow scoring.
    for m in filtered:
        # Get the average score of the current movie and display it on the title.
        avg_score = get_avg(m['ratings'])

        with st.expander(f"{m['title']} ({m['year']}) - {m['genre']} | ⭐ {avg_score}"):
            rating = st.slider(f"Rate '{m['title']}'", 1, 5, 5, key=f"slide_{m['id']}")

            if st.button(f"Submit Rating for {m['title']}", key=f"btn_{m['id']}"):
                # 1. Update the global movie database (to ensure all users can see the changes in average scores).
                m['ratings'].append(rating)
                m['views'] += 1

                # 2. Prepare rating log data
                new_entry = {
                    "Movie": m['title'],
                    "My Rating": rating,
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                st.session_state.user_history.append(new_entry)

                save_data(st.session_state.all_users_data)

                st.success(f"✅ Rated and Saved to Disk!")
                st.balloons()

                # B. Store in the global repository (ensuring it can be retrieved after logging out and logging back in).
                current_id = st.session_state.current_user
                if current_id in st.session_state.all_users_data:

                    pass

                    # 4. Save to a local file (to resolve the issue of the file disappearing upon refresh).

                st.success(f"✅ Successfully rated {m['title']} as {rating} stars!")
                st.balloons()

# B. User Dashboard Module
elif menu == "User Dashboard":
    st.header("📊 User Insights Dashboard")

    # 1. Top Recommendations
    st.subheader("Recommended for You")
    if st.session_state.movie_db:
        df_movies = pd.DataFrame(st.session_state.movie_db)

        df_movies['Avg Rating'] = df_movies['ratings'].apply(lambda x: round(sum(x) / len(x), 1) if x else 0.0)

        top_3 = df_movies.sort_values(by='Avg Rating', ascending=False).head(3)
        st.table(top_3[['title', 'genre', 'year', 'Avg Rating']])

    # 2. Tabular Watch History
    st.subheader("III. Your Activity Logs")
    if st.session_state.user_history:
        history_df = pd.DataFrame(st.session_state.user_history)

        # use st.dataframe and setting height
        # width=None
        st.dataframe(history_df, use_container_width=True, height=300)
    else:
        st.info("No activity recorded yet. Go to 'Search & Rate' to start!")

    # 3. Data Visualizations
    st.subheader("Visual Analytics: Top Rated Content")
    if st.session_state.user_history:
        history_df = pd.DataFrame(st.session_state.user_history)

        fig = px.bar(
            history_df,
            x='Movie',
            y='My Rating',
            color='My Rating',
            title="My Personalized Rating Distribution",
            labels={'My Rating': 'Your Score', 'Movie': 'Movie Title'},
            text_auto=True,
            range_y=[0, 5.5]
        )

        # If you want your charts to look better, you can add this line (this way of calling them is safer).
        fig.update_layout(
            yaxis_title="Rating Score (1-5)",
            xaxis_title="Movies I've Rated",
            coloraxis_showscale=False
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No visualization available yet. Rate some movies to see your data insights!")

# C. Administrator console (Enhanced for Section B - c)
elif menu == "Admin Console":
    st.header("🔐 Admin Strategic Control Panel")


    key = st.text_input("Enter Admin Access Key", type="password", help="Default key is: taylors2026")

    if key == "taylors2026":
        st.success("Access Granted. Welcome, System Administrator.")

        # --- 1. Database Management (CRUD Operations) ---
        st.subheader("🛠️ Movie Database Management")

        col_add, col_del = st.columns(2)

        with col_add:
            with st.expander("➕ Add New Movie"):
                new_t = st.text_input("Movie Title", key="add_t")
                new_g = st.selectbox("Select Genre",
                                     ["Action", "Sci-Fi", "Romance", "Comedy", "Horror", "Animation", "Crime"])
                new_y = st.number_input("Release Year", 1888, 2026, 2024)
                if st.button("Add to System"):
                    if new_t:
                        new_movie = {
                            "id": len(st.session_state.movie_db) + 1,
                            "title": new_t,
                            "genre": new_g,
                            "year": new_y,
                            "ratings": [],
                            "views": 0
                        }
                        st.session_state.movie_db.append(new_movie)
                        st.toast(f"Successfully added {new_t}!", icon='✅')
                        st.rerun()
                    else:
                        st.warning("Title cannot be empty.")

        with col_del:
            with st.expander("🗑️ Delete Movie"):
                movie_titles = [m['title'] for m in st.session_state.movie_db]
                to_delete = st.selectbox("Select movie to remove", movie_titles)
                if st.button("Confirm Delete", type="primary"):
                    st.session_state.movie_db = [m for m in st.session_state.movie_db if m['title'] != to_delete]
                    st.toast(f"Removed {to_delete} from database.")
                    st.rerun()

        # --- 2. Advanced Engagement Analytics ---
        st.divider()
        st.subheader("📈 Platform Engagement Analytics")

        df_admin = pd.DataFrame(st.session_state.movie_db)


        tab_views, tab_genres = st.tabs(["Views Distribution", "Genre Popularity"])

        with tab_views:
            fig_views = px.bar(df_admin, x='title', y='views',
                               color='views', title="Cumulative Views per Title",
                               labels={'views': 'Total Watch Count', 'title': 'Movie Name'})
            st.plotly_chart(fig_views, use_container_width=True)

        with tab_genres:
            # count movies
            genre_counts = df_admin['genre'].value_counts().reset_index()
            genre_counts.columns = ['Genre', 'Count']
            fig_pie = px.pie(genre_counts, values='Count', names='Genre', title="Library Content Mix")
            st.plotly_chart(fig_pie, use_container_width=True)

    elif key != "":
        st.error("Invalid Administrative Key. Access Denied.")