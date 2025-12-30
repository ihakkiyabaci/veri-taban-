from datetime import datetime
from models import db, User, Author, Category, Book, Borrowing, Penalty
from sqlalchemy import text
import traceback

# =========================
# USER REPOSITORY
# =========================
class UserRepository:
    # Yeni kullanıcı oluşturur
    @staticmethod
    def create(user_data):
        try:
            user = User(**user_data)
            db.session.add(user)
            db.session.commit()
            return user
        except Exception:
            # Hata durumunda işlemi geri al
            db.session.rollback()
            raise

    # Email'e göre kullanıcı bulur
    @staticmethod
    def find_by_email(email):
        return User.query.filter_by(Email=email).first()

    # ID'ye göre kullanıcı bulur
    @staticmethod
    def find_by_id(user_id):
        return User.query.get(user_id)

    # Tüm kullanıcıları getirir
    @staticmethod
    def get_all():
        return User.query.all()

    # Kullanıcı bilgilerini günceller
    @staticmethod
    def update(user_id, user_data):
        try:
            user = User.query.get(user_id)
            if user:
                for key, value in user_data.items():
                    if hasattr(user, key):
                        setattr(user, key, value)
                db.session.commit()
            return user
        except Exception:
            db.session.rollback()
            raise

    # Kullanıcıyı siler
    @staticmethod
    def delete(user_id):
        try:
            user = User.query.get(user_id)
            if user:
                db.session.delete(user)
                db.session.commit()
                return True
            return False
        except Exception:
            db.session.rollback()
            return False


# =========================
# AUTHOR REPOSITORY
# =========================
class AuthorRepository:
    # Yeni yazar ekler
    @staticmethod
    def create(author_data):
        try:
            author = Author(**author_data)
            db.session.add(author)
            db.session.commit()
            return author
        except Exception:
            db.session.rollback()
            raise

    # ID'ye göre yazar bulur
    @staticmethod
    def find_by_id(author_id):
        return Author.query.get(author_id)

    # Tüm yazarları getirir
    @staticmethod
    def get_all():
        return Author.query.all()

    # Yazar bilgilerini günceller
    @staticmethod
    def update(author_id, author_data):
        try:
            author = Author.query.get(author_id)
            if author:
                for key, value in author_data.items():
                    if hasattr(author, key):
                        setattr(author, key, value)
                db.session.commit()
            return author
        except Exception:
            db.session.rollback()
            raise

    # Yazarı siler
    @staticmethod
    def delete(author_id):
        try:
            author = Author.query.get(author_id)
            if author:
                db.session.delete(author)
                db.session.commit()
                return True
            return False
        except Exception:
            db.session.rollback()
            return False


# =========================
# CATEGORY REPOSITORY
# =========================
class CategoryRepository:
    # Yeni kategori ekler
    @staticmethod
    def create(category_data):
        try:
            category = Category(**category_data)
            db.session.add(category)
            db.session.commit()
            return category
        except Exception:
            db.session.rollback()
            raise

    # ID'ye göre kategori bulur
    @staticmethod
    def find_by_id(category_id):
        return Category.query.get(category_id)

    # Tüm kategorileri getirir
    @staticmethod
    def get_all():
        return Category.query.all()

    # Kategori bilgilerini günceller
    @staticmethod
    def update(category_id, category_data):
        try:
            category = Category.query.get(category_id)
            if category:
                for key, value in category_data.items():
                    if hasattr(category, key):
                        setattr(category, key, value)
                db.session.commit()
            return category
        except Exception:
            db.session.rollback()
            raise

    # Kategoriyi siler
    @staticmethod
    def delete(category_id):
        try:
            category = Category.query.get(category_id)
            if category:
                db.session.delete(category)
                db.session.commit()
                return True
            return False
        except Exception:
            db.session.rollback()
            return False


# =========================
# BOOK REPOSITORY
# =========================
class BookRepository:
    # Yeni kitap ekler
    @staticmethod
    def create(book_data):
        try:
            book = Book(**book_data)
            db.session.add(book)
            db.session.commit()
            return book
        except Exception:
            db.session.rollback()
            raise

    # ID'ye göre kitap bulur
    @staticmethod
    def find_by_id(book_id):
        return Book.query.get(book_id)

    # Tüm kitapları getirir
    @staticmethod
    def get_all():
        return Book.query.all()

    # Kitap arama (başlık, yazar, kategori, ISBN)
    @staticmethod
    def search_books(search_term):
        try:
            books = db.session.query(Book, Author, Category).join(
                Author, Book.AuthorID == Author.AuthorID
            ).outerjoin(
                Category, Book.CategoryID == Category.CategoryID
            ).filter(
                db.or_(
                    Book.Title.like(f'%{search_term}%'),
                    Author.AuthorName.like(f'%{search_term}%'),
                    Category.CategoryName.like(f'%{search_term}%'),
                    Book.ISBN.like(f'%{search_term}%')
                )
            ).all()

            result = []
            for book, author, category in books:
                result.append({
                    'BookID': book.BookID,
                    'ISBN': book.ISBN,
                    'Title': book.Title,
                    'AuthorName': author.AuthorName,
                    'CategoryName': category.CategoryName if category else None,
                    'Publisher': book.Publisher,
                    'PublishYear': book.PublishYear,
                    'AvailableCopies': book.AvailableCopies,
                    'TotalCopies': book.TotalCopies,
                    'ShelfLocation': book.ShelfLocation
                })
            return result
        except Exception:
            return []

    # Kitap bilgilerini günceller
    @staticmethod
    def update(book_id, book_data):
        try:
            book = Book.query.get(book_id)
            if book:
                for key, value in book_data.items():
                    if hasattr(book, key):
                        setattr(book, key, value)
                db.session.commit()
            return book
        except Exception:
            db.session.rollback()
            raise

    # Kitabı siler
    @staticmethod
    def delete(book_id):
        try:
            book = Book.query.get(book_id)
            if book:
                db.session.delete(book)
                db.session.commit()
                return True
            return False
        except Exception:
            db.session.rollback()
            return False


# =========================
# BORROWING REPOSITORY
# =========================
class BorrowingRepository:
    # Yeni ödünç alma kaydı oluşturur
    @staticmethod
    def create(borrowing_data):
        try:
            borrowing = Borrowing(**borrowing_data)
            db.session.add(borrowing)
            db.session.commit()
            return borrowing
        except Exception:
            db.session.rollback()
            raise

    # ID'ye göre ödünç alma kaydı bulur
    @staticmethod
    def find_by_id(borrow_id):
        return Borrowing.query.get(borrow_id)

    # Kullanıcının ödünç aldığı kitapları listeler
    @staticmethod
    def get_user_borrowings(user_id):
        try:
            borrowings = db.session.query(Borrowing, Book, Author).join(
                Book, Borrowing.BookID == Book.BookID
            ).join(
                Author, Book.AuthorID == Author.AuthorID
            ).filter(
                Borrowing.UserID == user_id
            ).order_by(Borrowing.BorrowDate.desc()).all()

            result = []
            for borrowing, book, author in borrowings:
                status = 'Tamamlandı'
                if not borrowing.ReturnDate:
                    if borrowing.DueDate and datetime.now() > borrowing.DueDate:
                        status = 'Gecikmiş'
                    else:
                        status = 'Aktif'

                result.append({
                    'BorrowID': borrowing.BorrowID,
                    'Title': book.Title,
                    'AuthorName': author.AuthorName,
                    'BorrowDate': borrowing.BorrowDate.isoformat() if borrowing.BorrowDate else None,
                    'DueDate': borrowing.DueDate.isoformat() if borrowing.DueDate else None,
                    'ReturnDate': borrowing.ReturnDate.isoformat() if borrowing.ReturnDate else None,
                    'Status': borrowing.Status,
                    'BorrowStatus': status
                })
            return result
        except Exception as e:
            print(f"Repo Error: {e}")
            return []

    # Tüm ödünç alma kayıtlarını getirir
    @staticmethod
    def get_all():
        return Borrowing.query.all()

    # Ödünç alma kaydını günceller
    @staticmethod
    def update(borrow_id, borrowing_data):
        try:
            borrowing = Borrowing.query.get(borrow_id)
            if borrowing:
                for key, value in borrowing_data.items():
                    if hasattr(borrowing, key):
                        setattr(borrowing, key, value)
                db.session.commit()
            return borrowing
        except Exception:
            db.session.rollback()
            raise

    # Gecikmiş kitapları getirir
    @staticmethod
    def get_overdue_books():
        try:
            overdue_borrowings = Borrowing.query.filter(
                Borrowing.ReturnDate.is_(None),
                Borrowing.DueDate < datetime.now(),
                Borrowing.Status == 'Borrowed'
            ).all()

            # Gecikmiş kayıtların durumunu güncelle
            if overdue_borrowings:
                for borrowing in overdue_borrowings:
                    borrowing.Status = 'Overdue'
                db.session.commit()

            # Gecikmiş kitapları kullanıcı ve kitap bilgileriyle getir
            results = db.session.query(
                Borrowing, User, Book
            ).join(
                User, Borrowing.UserID == User.UserID
            ).join(
                Book, Borrowing.BookID == Book.BookID
            ).filter(
                Borrowing.Status == 'Overdue'
            ).all()

            overdue = []
            for borrowing, user, book in results:
                days_overdue = (datetime.now() - borrowing.DueDate).days
                overdue.append({
                    'BorrowID': borrowing.BorrowID,
                    'FullName': user.FullName,
                    'Email': user.Email,
                    'Title': book.Title,
                    'DueDate': borrowing.DueDate.isoformat() if borrowing.DueDate else None,
                    'DaysOverdue': days_overdue
                })

            return overdue
        except Exception:
            db.session.rollback()
            return []


# =========================
# PENALTY REPOSITORY
# =========================
class PenaltyRepository:
    # Yeni ceza kaydı oluşturur
    @staticmethod
    def create(penalty_data):
        try:
            penalty = Penalty(**penalty_data)
            db.session.add(penalty)
            db.session.commit()
            return penalty
        except Exception:
            db.session.rollback()
            raise

    # ID'ye göre ceza bulur
    @staticmethod
    def find_by_id(penalty_id):
        return Penalty.query.get(penalty_id)

    # Kullanıcıya ait cezaları getirir
    @staticmethod
    def get_user_penalties(user_id):
        return Penalty.query.filter_by(UserID=user_id).all()

    # Tüm cezaları getirir
    @staticmethod
    def get_all():
        return Penalty.query.all()

    # Ceza bilgisini günceller
    @staticmethod
    def update(penalty_id, penalty_data):
        try:
            penalty = Penalty.query.get(penalty_id)
            if penalty:
                for key, value in penalty_data.items():
                    if hasattr(penalty, key):
                        setattr(penalty, key, value)
                db.session.commit()
            return penalty
        except Exception:
            db.session.rollback()
            raise
