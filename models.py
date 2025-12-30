from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import event

# SQLAlchemy veritabanı nesnesi
db = SQLAlchemy()


# =========================
# USER MODEL
# =========================
class User(db.Model):
    # Veritabanındaki tablo adı
    __tablename__ = 'Users'

    # Kullanıcıya ait temel alanlar
    UserID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    FullName = db.Column(db.String(100), nullable=False)
    Email = db.Column(db.String(100), unique=True, nullable=False)
    Password = db.Column(db.String(255), nullable=False)
    UserType = db.Column(db.String(20), nullable=False)
    PhoneNumber = db.Column(db.String(15))
    Address = db.Column(db.String(255))
    RegistrationDate = db.Column(db.DateTime, default=datetime.utcnow)
    IsActive = db.Column(db.Boolean, default=True)

    # Kullanıcının yaptığı ödünç alma kayıtları
    borrowings = db.relationship('Borrowing', backref='user', lazy=True)

    # Kullanıcıya ait ceza kayıtları
    penalties = db.relationship('Penalty', backref='user', lazy=True)

    # Şifreyi hashleyerek veritabanına kaydeder
    def set_password(self, password):
        self.Password = generate_password_hash(password)

    # Girilen şifre ile kayıtlı hash'i karşılaştırır
    def check_password(self, password):
        return check_password_hash(self.Password, password)

    # Kullanıcıyı JSON formatına çevirir
    def to_dict(self):
        return {
            'UserID': self.UserID,
            'FullName': self.FullName,
            'Email': self.Email,
            'UserType': self.UserType,
            'PhoneNumber': self.PhoneNumber,
            'Address': self.Address,
            'RegistrationDate': self.RegistrationDate.isoformat() if self.RegistrationDate else None,
            'IsActive': self.IsActive
        }


# =========================
# AUTHOR MODEL
# =========================
class Author(db.Model):
    __tablename__ = 'Authors'

    # Yazar bilgileri
    AuthorID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    AuthorName = db.Column(db.String(100), nullable=False)
    Biography = db.Column(db.Text)
    BirthDate = db.Column(db.Date)
    Country = db.Column(db.String(50))

    # Yazara ait kitaplar
    books = db.relationship('Book', backref='author', lazy=True)

    # Yazarı JSON formatına çevirir
    def to_dict(self):
        return {
            'AuthorID': self.AuthorID,
            'AuthorName': self.AuthorName,
            'Biography': self.Biography,
            'BirthDate': self.BirthDate.isoformat() if self.BirthDate else None,
            'Country': self.Country
        }


# =========================
# CATEGORY MODEL
# =========================
class Category(db.Model):
    __tablename__ = 'Categories'

    # Kategori bilgileri
    CategoryID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    CategoryName = db.Column(db.String(50), unique=True, nullable=False)
    Description = db.Column(db.String(255))

    # Kategoriye ait kitaplar
    books = db.relationship('Book', backref='category', lazy=True)

    # Kategoriyi JSON formatına çevirir
    def to_dict(self):
        return {
            'CategoryID': self.CategoryID,
            'CategoryName': self.CategoryName,
            'Description': self.Description
        }


# =========================
# BOOK MODEL
# =========================
class Book(db.Model):
    __tablename__ = 'Books'

    # Kitap temel bilgileri
    BookID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ISBN = db.Column(db.String(20), unique=True, nullable=False)
    Title = db.Column(db.String(200), nullable=False)
    AuthorID = db.Column(db.Integer, db.ForeignKey('Authors.AuthorID'), nullable=False)
    CategoryID = db.Column(db.Integer, db.ForeignKey('Categories.CategoryID'))
    Publisher = db.Column(db.String(100))
    PublishYear = db.Column(db.Integer)
    PageCount = db.Column(db.Integer)
    TotalCopies = db.Column(db.Integer, default=1)
    AvailableCopies = db.Column(db.Integer, default=1)
    ShelfLocation = db.Column(db.String(20))
    Description = db.Column(db.Text)
    AddedDate = db.Column(db.DateTime, default=datetime.utcnow)

    # Kitaba ait ödünç alma kayıtları
    borrowings = db.relationship('Borrowing', backref='book', lazy=True)

    # Kitabı JSON formatına çevirir
    def to_dict(self):
        return {
            'BookID': self.BookID,
            'ISBN': self.ISBN,
            'Title': self.Title,
            'AuthorID': self.AuthorID,
            'AuthorName': self.author.AuthorName if self.author else None,
            'CategoryID': self.CategoryID,
            'CategoryName': self.category.CategoryName if self.category else None,
            'Publisher': self.Publisher,
            'PublishYear': self.PublishYear,
            'PageCount': self.PageCount,
            'TotalCopies': self.TotalCopies,
            'AvailableCopies': self.AvailableCopies,
            'ShelfLocation': self.ShelfLocation,
            'Description': self.Description,
            'AddedDate': self.AddedDate.isoformat() if self.AddedDate else None
        }


# =========================
# BORROWING MODEL
# =========================
class Borrowing(db.Model):
    __tablename__ = 'Borrowings'

    # Ödünç alma bilgileri
    BorrowID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    BookID = db.Column(db.Integer, db.ForeignKey('Books.BookID'), nullable=False)
    UserID = db.Column(db.Integer, db.ForeignKey('Users.UserID'), nullable=False)
    BorrowDate = db.Column(db.DateTime, default=datetime.utcnow)
    DueDate = db.Column(db.DateTime, nullable=False)
    ReturnDate = db.Column(db.DateTime)
    Status = db.Column(db.String(20), default='Borrowed')

    # Ödünç alma işlemine ait cezalar
    penalties = db.relationship('Penalty', backref='borrowing', lazy=True)

    # Ödünç alma kaydını JSON formatına çevirir
    def to_dict(self):
        return {
            'BorrowID': self.BorrowID,
            'BookID': self.BookID,
            'BookTitle': self.book.Title if self.book else None,
            'UserID': self.UserID,
            'UserName': self.user.FullName if self.user else None,
            'BorrowDate': self.BorrowDate.isoformat() if self.BorrowDate else None,
            'DueDate': self.DueDate.isoformat() if self.DueDate else None,
            'ReturnDate': self.ReturnDate.isoformat() if self.ReturnDate else None,
            'Status': self.Status
        }


# =========================
# PENALTY MODEL
# =========================
class Penalty(db.Model):
    __tablename__ = 'Penalties'

    # Ceza bilgileri
    PenaltyID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    BorrowID = db.Column(db.Integer, db.ForeignKey('Borrowings.BorrowID'), nullable=False)
    UserID = db.Column(db.Integer, db.ForeignKey('Users.UserID'))
    Amount = db.Column(db.Numeric(10, 2), nullable=False)
    PenaltyReason = db.Column(db.String(255))
    IsPaid = db.Column(db.Boolean, default=False)
    CreatedDate = db.Column(db.DateTime, default=datetime.utcnow)

    # Ceza kaydını JSON formatına çevirir
    def to_dict(self):
        return {
            'PenaltyID': self.PenaltyID,
            'BorrowID': self.BorrowID,
            'UserID': self.UserID,
            'Amount': float(self.Amount),
            'PenaltyReason': self.PenaltyReason,
            'IsPaid': self.IsPaid,
            'CreatedDate': self.CreatedDate.isoformat() if self.CreatedDate else None
        }


# =========================
# EVENT LISTENERS
# =========================

# Event Listeners devre dışı - manuel olarak service katmanında yapılıyor
# Gerekirse tekrar aktifleştirilebilir

# @event.listens_for(Borrowing, 'after_insert')
# def decrease_available_copies(mapper, connection, target):
#     """Kitap ödünç alındığında mevcut kopya sayısını azalt"""
#     pass


@event.listens_for(Borrowing, 'after_update')
def increase_available_copies_and_check_penalty(mapper, connection, target):
    """Kitap iade edildiğinde mevcut kopya sayısını artır ve ceza kontrolü yap"""
    session = db.session.object_session(target)
    if not session:
        return

    # Kitap iade edilmişse
    if target.ReturnDate and target.Status == 'Returned':
        # Mevcut kopya sayısını artır
        book = session.query(Book).get(target.BookID)
        if book:
            book.AvailableCopies += 1

        # Geç iade varsa ceza oluştur
        if target.ReturnDate > target.DueDate:
            existing_penalty = session.query(Penalty).filter_by(BorrowID=target.BorrowID).first()
            if not existing_penalty:
                days_late = (target.ReturnDate - target.DueDate).days
                penalty = Penalty(
                    BorrowID=target.BorrowID,
                    UserID=target.UserID,
                    Amount=days_late * 2.0,  # Günlük 2 TL ceza
                    PenaltyReason=f'Geç iade: {days_late} gün gecikme'
                )
                session.add(penalty)

        session.commit()
