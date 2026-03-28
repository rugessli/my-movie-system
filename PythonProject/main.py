import collections

# 1. Movie Class - Encapsulating movie data and rating calculation
class Movie:
    def __init__(self, movie_id, title, genre, year):
        self.movie_id = movie_id
        self.title = title
        self.genre = genre
        self.year = year
        self.ratings = []  # List to store scores
        self.view_count = 0

    def get_average_rating(self):
        """Calculates arithmetic mean of ratings / calculating average rating """
        return sum(self.ratings) / len(self.ratings) if self.ratings else 0.0

# 2. BaseUser - Abstract base classes provide common properties
class BaseUser:
    def __init__(self, user_id, username):
        self.id = user_id
        self.username = username

# 3. User Class - inherit BaseUser manage viewing history
class User(BaseUser):
    def __init__(self, user_id, username, preferred_genres):
        super().__init__(user_id, username)
        self.preferred_genres = preferred_genres
        self.watch_history = []  # List of movie titles [cite: 50]
        self.rated_movies = {}   # Dict {movie_title: score} [cite: 50]

    def record_activity(self, movie, score=None):
        """Records viewing and rating events / Record viewing and rating events """
        if movie.title not in self.watch_history:
            self.watch_history.append(movie.title)
            movie.view_count += 1
        if score:
            self.rated_movies[movie.title] = score
            movie.ratings.append(score)

# 4. MRSEngine - Recommendation Algorithm Core Engine
class MRSEngine:
    def __init__(self, movie_database):
        self.movies = movie_database

    def recommend_by_genre(self, user):
        """1. Matching genres (Content-based) / Type-based matching """
        return [m for m in self.movies if m.genre in user.preferred_genres]

    def recommend_by_rating(self, n=3):
        """2. Highest average ratings / Recommended based on the highest average score """
        return sorted(self.movies, key=lambda x: x.get_average_rating(), reverse=True)[:n]

    # --- Section A (c) 扩展逻辑 ---
    def get_most_popular_genre(self):
        """1. Identify the most popular genres """
        # Generate a list of genres based on the view_count weight of each movie.
        genre_pool = []
        for m in self.movies:
            genre_pool.extend([m.genre] * m.view_count)

        if not genre_pool: return "N/A"
        # Use Counter to get the most frequently used faction.
        return collections.Counter(genre_pool).most_common(1)[0][0]

    def get_top_trending(self, n=3):
        """2. Top 3 trending movies """
        return sorted(self.movies, key=lambda x: (x.get_average_rating(), x.view_count), reverse=True)[:n]

    def get_user_total_watch(self, user):
        """3. Total user views """
        return len(user.watch_history)

    def display_results(self, user):
        """Display recommendations for a given user / Display recommendation results """
        print(f"\n--- Recommendations for {user.username} ---")
        # Display genre matching results
        genre_rec = self.recommend_by_genre(user)
        print(f"Based on your Genres: {[m.title for m in genre_rec]}")
        # Displaying high scores from across the site
        top_rec = self.recommend_by_rating()
        print(f"Top Rated Movies: {[m.title for m in top_rec]}")

        print(f"3. 平台当前最热门流派: {self.get_most_popular_genre()}")
        print(f"4. Top 3 趋势电影: {[m.title for m in self.get_top_trending()]}")
        print(f"5. 您的总观看次数: {self.get_user_total_watch(user)}")

# --- Demonstration / Object creation and interactive demonstration ---
# Initialize the movie library
m1 = Movie(1, "Inception", "Sci-Fi", 2010)
m2 = Movie(2, "The Dark Knight", "Action", 2008)
m3 = Movie(3, "Interstellar", "Sci-Fi", 2014)

# Create users and simulate behavior
student_user = User(101, "Taylor_Student", ["Sci-Fi"])
engine = MRSEngine([m1, m2, m3])

# Simulate user viewing and rating
student_user.record_activity(m1, 5)
student_user.record_activity(m2, 4)

# Generate and display recommendations
engine.display_results(student_user)