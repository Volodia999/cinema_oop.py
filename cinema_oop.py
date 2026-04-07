import sqlite3
from typing import List, Dict, Any, Optional


class Movie:
    """Модель фильма — только структура данных."""

    def __init__(self, id: int = None, title: str = None, genre: str = None,
                 year: int = None, duration: int = None, rating: float = None,
                 is_available: bool = True):
        self.id = id
        self.title = title
        self.genre = genre
        self.year = year
        self.duration = duration
        self.rating = rating
        self.is_available = is_available

    def __repr__(self) -> str:
        return (f"Movie(id={self.id}, title='{self.title}', genre='{self.genre}', "
                f"year={self.year}, duration={self.duration}, rating={self.rating}, "
                f"available={self.is_available})")


class MovieManager:
    """Менеджер для всех операций CRUD с фильмами."""

    def __init__(self, db_path: str = 'cinema.db'):
        self.db_path = db_path
        print(f"🔧 Инициализация БД: {self.db_path}")
        self._init_db()
        print("✅ Таблица movies создана!")

    def _init_db(self):
        """Инициализация БД и таблицы."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT,
                year INTEGER,
                duration INTEGER,
                rating REAL,
                is_available INTEGER DEFAULT 1
            )
        ''')
        conn.commit()
        conn.close()

    def create_movie(self, title: str, genre: str, year: int, duration: int, rating: float) -> Optional[Movie]:
        """Создает и добавляет фильм в БД."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO movies (title, genre, year, duration, rating)
            VALUES (?, ?, ?, ?, ?)
        ''', (title, genre, year, duration, rating))
        movie_id = cursor.lastrowid
        conn.commit()
        conn.close()
        print(f"➕ Создан фильм ID={movie_id}")
        return self.get_by_id(movie_id)

    def get_all_movies(self) -> List[Movie]:
        """Возвращает все фильмы."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies')
        rows = cursor.fetchall()
        conn.close()
        return [Movie(*row) for row in rows]

    def get_by_id(self, movie_id: int) -> Optional[Movie]:
        """Фильм по ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies WHERE id = ?', (movie_id,))
        row = cursor.fetchone()
        conn.close()
        return Movie(*row) if row else None

    def get_movie_by_title(self, title: str) -> Optional[Movie]:
        """Фильм по названию."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies WHERE title = ?', (title,))
        row = cursor.fetchone()
        conn.close()
        return Movie(*row) if row else None

    def get_movies_by_genre(self, genre_name: str) -> List[Movie]:
        """Фильмы по жанру."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies WHERE genre = ?', (genre_name,))
        rows = cursor.fetchall()
        conn.close()
        return [Movie(*row) for row in rows]

    def get_high_rated_movies(self, min_rating: float) -> List[Movie]:
        """Фильмы с рейтингом >= min_rating."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies WHERE rating >= ?', (min_rating,))
        rows = cursor.fetchall()
        conn.close()
        return [Movie(*row) for row in rows]

    def get_movies_after_year(self, year: int) -> List[Movie]:
        """Фильмы после указанного года."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM movies WHERE year > ?', (year,))
        rows = cursor.fetchall()
        conn.close()
        return [Movie(*row) for row in rows]

    def update_rating(self, movie_id: int, new_rating: float):
        """Обновляет рейтинг."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE movies SET rating = ? WHERE id = ?', (new_rating, movie_id))
        conn.commit()
        conn.close()
        print(f"📈 Рейтинг ID={movie_id} → {new_rating}")

    def update_genre(self, movie_id: int, new_genre: str):
        """Обновляет жанр."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE movies SET genre = ? WHERE id = ?', (new_genre, movie_id))
        conn.commit()
        conn.close()
        print(f"🎭 Жанр ID={movie_id} → {new_genre}")

    def update_availability(self, movie_id: int, is_available: bool):
        """Меняет статус доступности."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('UPDATE movies SET is_available = ? WHERE id = ?', (int(is_available), movie_id))
        conn.commit()
        conn.close()
        print(f"🔄 Доступность ID={movie_id} → {'Да' if is_available else 'Нет'}")

    def update_full(self, movie_id: int, **kwargs):
        """Полное обновление по kwargs."""
        if not kwargs:
            return
        set_parts = ', '.join([f"{k} = ?" for k in kwargs.keys()])
        values = list(kwargs.values()) + [movie_id]
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f'UPDATE movies SET {set_parts} WHERE id = ?', values)
        conn.commit()
        conn.close()
        print(f"🔄 Полное обновление ID={movie_id}: {kwargs}")

    def delete_by_id(self, movie_id: int):
        """Удаляет по ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM movies WHERE id = ?', (movie_id,))
        conn.commit()
        conn.close()
        print(f"🗑️ Удалён фильм ID={movie_id}")

    def delete_by_title(self, title: str):
        """Удаляет по названию."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM movies WHERE title = ?', (title,))
        conn.commit()
        conn.close()
        print(f"🗑️ Удалён фильм '{title}'")

    def soft_delete(self, movie_id: int):
        """Soft delete — меняет is_available на False."""
        self.update_availability(movie_id, False)


class MovieViewer:
    """Класс для красивого вывода в консоль."""

    @staticmethod
    def print_header(text: str):
        """Заголовок с разделителем."""
        print("\n" + "=" * 70)
        print(f"  {text.upper()}")
        print("=" * 70)

    @staticmethod
    def print_one(movie: Movie):
        """Один фильм."""
        status = "✅ Доступен" if movie.is_available else "❌ Недоступен"
        print(f"ID: {movie.id:2d} | {movie.title:<25} ({movie.year})")
        print(f"    Жанр: {movie.genre:<12} | {movie.duration:3d} мин | Рейтинг: {movie.rating:5.1f} | {status}")
        print("-" * 70)

    @staticmethod
    def print_all(movies: List[Movie]):
        """Список фильмов."""
        if not movies:
            print("  Фильмы не найдены.")
            return
        for movie in movies:
            MovieViewer.print_one(movie)

    @staticmethod
    def print_statistics(movies: List[Movie]):
        """Статистика."""
        if not movies:
            print("  Нет данных для статистики.")
            return
        total = len(movies)
        avg_rating = sum(m.rating for m in movies if m.rating is not None) / total
        available = sum(1 for m in movies if m.is_available)
        genres = ', '.join(set(m.genre for m in movies if m.genre))
        print(f"  Всего: {total} | Доступно: {available}/{total} | Рейтинг: {avg_rating:.1f}")
        print(f"  Жанры: {genres}")


if __name__ == "__main__":
    manager = MovieManager('cinema.db')
    viewer = MovieViewer()

    # 🟢 CREATE (5 фильмов)
    viewer.print_header("1. CREATE — СОЗДАНИЕ ФИЛЬМОВ")
    manager.create_movie("Интерстеллар", "Sci-Fi", 2014, 169, 9.0)
    manager.create_movie("Бойцовский клуб", "Драма", 1999, 139, 8.8)
    manager.create_movie("Матрица", "Боевик", 1999, 136, 8.7)
    manager.create_movie("Начало", "Фантастика", 2010, 148, 8.8)
    manager.create_movie("Криминальное чтиво", "Криминал", 1994, 154, 8.9)
    viewer.print_all(manager.get_all_movies())

    # 🔵 READ (все запросы)
    viewer.print_header("2. READ — ЧТЕНИЕ")
    viewer.print_all(manager.get_movies_by_genre("Sci-Fi"))
    viewer.print_all(manager.get_high_rated_movies(8.8))
    viewer.print_all(manager.get_movies_after_year(2000))
    viewer.print_statistics(manager.get_all_movies())

    # 🟡 UPDATE (все методы)
    viewer.print_header("3. UPDATE — РЕДАКТИРОВАНИЕ")
    manager.update_rating(1, 9.2)
    manager.update_genre(2, "Триллер")
    manager.update_availability(3, False)
    manager.update_full(1, rating=9.1, duration=170, genre="Sci-Fi/Драма")
    viewer.print_one(manager.get_by_id(1))

    # 🔴 DELETE
    viewer.print_header("4. DELETE — УДАЛЕНИЕ")
    manager.soft_delete(2)
    viewer.print_one(manager.get_by_id(2))
    manager.delete_by_id(3)
    manager.delete_by_title("Начало")

    viewer.print_header("5. ФИНАЛЬНЫЙ СОСТОЯНИЕ")
    viewer.print_statistics(manager.get_all_movies())
    viewer.print_all(manager.get_all_movies())

    print("\n🎉 CRUD-ЦИКЛ ВЫПОЛНЕН! Проверь файл cinema.db")
