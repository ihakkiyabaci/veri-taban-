# Repository katmanındaki sınıfları import ediyoruz
from repositories import (
    UserRepository, AuthorRepository, CategoryRepository,
    BookRepository, BorrowingRepository, PenaltyRepository
)

# Tarih ve süre hesaplamaları için gerekli
from datetime import datetime, timedelta

# E-posta gönderimi için Flask-Mail
from flask_mail import Message
from flask import current_app

# Veritabanı ve ilgili modeller
from models import db, Book, Borrowing  # DB işlemleri için gerekli


class AuthService:
    @staticmethod
    def register(full_name, email, password, user_type='Student', phone_number=None):
        # Aynı e-posta ile kayıtlı kullanıcı var mı kontrolü
        if UserRepository.find_by_email(email):
            return None, "Bu e-posta adresi zaten kullanılıyor"

        # User modelini burada import ediyoruz (circular import önlemek için)
        from models import User

        try:
            # Yeni kullanıcı nesnesi oluşturma
            user = User(
                FullName=full_name,
                Email=email,
                UserType=user_type,
                PhoneNumber=phone_number
            )
            # Şifreyi hashleyerek kaydet
            user.set_password(password)

            # Veritabanına ekle ve commit et
            db.session.add(user)
            db.session.commit()

            return user, None
        except Exception as e:
            # Hata olursa işlemleri geri al
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def login(email, password):
        # Kullanıcıyı e-posta ile bul
        user = UserRepository.find_by_email(email)

        # Şifre doğruysa ve kullanıcı aktifse giriş başarılı
        if user and user.check_password(password) and user.IsActive:
            return user, None

        return None, "Geçersiz e-posta veya şifre"


class UserService:
    @staticmethod
    def get_all_users():
        # Tüm kullanıcıları getir
        return UserRepository.get_all()

    @staticmethod
    def get_user_by_id(user_id):
        # ID'ye göre kullanıcı getir
        return UserRepository.find_by_id(user_id)

    @staticmethod
    def update_user(user_id, data):
        # Kullanıcı bilgilerini güncelle
        return UserRepository.update(user_id, data)

    @staticmethod
    def delete_user(user_id):
        # Kullanıcıyı sil
        return UserRepository.delete(user_id)


class AuthorService:
    @staticmethod
    def create_author(data):
        # Yeni yazar oluştur
        return AuthorRepository.create(data)

    @staticmethod
    def get_all_authors():
        # Tüm yazarları getir
        return AuthorRepository.get_all()

    @staticmethod
    def get_author_by_id(author_id):
        # ID'ye göre yazar getir
        return AuthorRepository.find_by_id(author_id)

    @staticmethod
    def update_author(author_id, data):
        # Yazar bilgilerini güncelle
        return AuthorRepository.update(author_id, data)

    @staticmethod
    def delete_author(author_id):
        # Yazarı sil
        return AuthorRepository.delete(author_id)


class CategoryService:
    @staticmethod
    def create_category(data):
        # Yeni kategori oluştur
        return CategoryRepository.create(data)

    @staticmethod
    def get_all_categories():
        # Tüm kategorileri getir
        return CategoryRepository.get_all()

    @staticmethod
    def get_category_by_id(category_id):
        # ID'ye göre kategori getir
        return CategoryRepository.find_by_id(category_id)

    @staticmethod
    def update_category(category_id, data):
        # Kategori bilgilerini güncelle
        return CategoryRepository.update(category_id, data)

    @staticmethod
    def delete_category(category_id):
        # Kategoriyi sil
        return CategoryRepository.delete(category_id)


class BookService:
    @staticmethod
    def create_book(data):
        # Yeni kitap ekle
        return BookRepository.create(data)

    @staticmethod
    def get_all_books():
        # Tüm kitapları getir
        return BookRepository.get_all()

    @staticmethod
    def get_book_by_id(book_id):
        # ID'ye göre kitap getir
        return BookRepository.find_by_id(book_id)

    @staticmethod
    def search_books(search_term):
        # Kitap arama işlemi
        return BookRepository.search_books(search_term)

    @staticmethod
    def update_book(book_id, data):
        # Kitap bilgilerini güncelle
        return BookRepository.update(book_id, data)

    @staticmethod
    def delete_book(book_id):
        # Kitabı sil
        return BookRepository.delete(book_id)


class BorrowingService:
    @staticmethod
    def borrow_book(user_id, book_id, borrow_days=14):
        # Önceki hatalardan kalan session kilitlerini temizle
        try:
            db.session.rollback()
        except:
            pass

        try:
            # Kitabı veritabanından getir
            book = Book.query.get(book_id)
            if not book:
                return None, "Kitap bulunamadı"

            # AvailableCopies None ise 0 olarak ayarla
            if book.AvailableCopies is None:
                book.AvailableCopies = 0

            # Stok kontrolü
            if book.AvailableCopies <= 0:
                return None, "Kitap şu anda müsait değil (Stokta yok)"

            # Ödünç alma kaydı oluştur
            borrowing = Borrowing(
                BookID=book_id,
                UserID=user_id,
                BorrowDate=datetime.now(),
                DueDate=datetime.now() + timedelta(days=borrow_days),
                Status='Aktif'
            )

            # Borrowing kaydını ekle
            db.session.add(borrowing)

            # Kitabın mevcut kopya sayısını azalt
            book.AvailableCopies -= 1

            # Değişiklikleri kaydet
            db.session.commit()
            return borrowing, None

        except Exception as e:
            # Hata durumunda rollback
            db.session.rollback()
            print(f"Borrow Error: {str(e)}")
            return None, f"Ödünç alma hatası: {str(e)}"

    @staticmethod
    def return_book(borrow_id):
        # Önceki işlemlerden kalan hatalı transaction'ları temizle
        try:
            db.session.rollback()
        except:
            pass

        try:
            # Ödünç alma kaydını getir
            borrowing = Borrowing.query.get(borrow_id)

            if not borrowing:
                return None, "Ödünç kaydı bulunamadı"

            # Zaten iade edilmiş mi kontrolü
            if borrowing.ReturnDate:
                return None, "Bu kitap zaten iade edilmiş"

            # İade bilgilerini güncelle
            borrowing.ReturnDate = datetime.now()
            borrowing.Status = 'Tamamlandı'

            # Kitabın stok bilgisini artır
            book = Book.query.get(borrowing.BookID)
            if book:
                if book.AvailableCopies is None:
                    book.AvailableCopies = 0
                book.AvailableCopies += 1

            # Değişiklikleri kaydet
            db.session.commit()

            return borrowing, None

        except Exception as e:
            # Hata durumunda rollback
            db.session.rollback()
            print(f"Return Error: {str(e)}")
            return None, f"İade işlemi sırasında hata: {str(e)}"

    @staticmethod
    def get_user_borrowings(user_id):
        # Okuma işlemlerinde bile session temizlemek faydalı olabilir
        try:
            db.session.rollback()
        except:
            pass
        return BorrowingRepository.get_user_borrowings(user_id)

    @staticmethod
    def get_all_borrowings():
        # Tüm ödünç kayıtlarını getir
        return BorrowingRepository.get_all()

    @staticmethod
    def get_overdue_books():
        # Gecikmiş kitapları getir
        return BorrowingRepository.get_overdue_books()


class PenaltyService:
    @staticmethod
    def get_user_penalties(user_id):
        # Kullanıcının cezalarını getir
        return PenaltyRepository.get_user_penalties(user_id)

    @staticmethod
    def get_all_penalties():
        # Tüm cezaları getir
        return PenaltyRepository.get_all()

    @staticmethod
    def pay_penalty(penalty_id):
        try:
            # Ceza kaydını getir
            penalty = PenaltyRepository.find_by_id(penalty_id)
            if not penalty:
                return None, "Ceza bulunamadı"

            # Ceza ödendi olarak işaretle
            penalty.IsPaid = True
            db.session.commit()
            return penalty, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)


class EmailService:
    @staticmethod
    def send_email(subject, recipients, body):
        try:
            # Flask-Mail extension'ını al
            mail = current_app.extensions.get('mail')
            if mail:
                # E-posta mesajı oluştur
                msg = Message(
                    subject=subject,
                    recipients=recipients,
                    body=body
                )
                # E-postayı gönder
                mail.send(msg)
                return True
        except Exception as e:
            print(f"E-posta gönderme hatası: {str(e)}")
            return False

    @staticmethod
    def send_overdue_notification(user_email, book_title, days_overdue):
        # Gecikme bilgilendirme e-postası başlığı
        subject = "Gecikmiş Kitap İadesi Hatırlatması"

        # E-posta içeriği
        body = f"""
Sayın Kullanıcı,

"{book_title}" adlı kitabın iade tarihi {days_overdue} gün geçmiştir.
Lütfen en kısa sürede kitabı iade ediniz.

Günlük ceza ücreti: 2 TL
Toplam ceza: {days_overdue * 2} TL

Saygılarımızla,
Kütüphane Yönetimi
        """

        # E-postayı gönder
        return EmailService.send_email(subject, [user_email], body)
