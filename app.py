# Flask uygulaması ve temel bileşenler
from flask import Flask, render_template, jsonify

# JWT, Mail ve CORS eklentileri
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_cors import CORS

# Uygulama ayarları ve veritabanı
from config import Config
from models import db


def create_app():
    """
    Flask App Factory.
    Uygulamanın tüm konfigürasyonu, extension'ları ve route'ları burada kurulur.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # ===================== EXTENSIONS =====================
    # Veritabanı bağlantısı
    db.init_app(app)

    # JWT kimlik doğrulama
    jwt = JWTManager(app)

    # Mail servisi
    mail = Mail(app)

    # API için CORS ayarı (Frontend erişimi)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ===================== JWT ERROR HANDLERS =====================
    # Token yoksa veya header hatalıysa
    @jwt.unauthorized_loader
    def unauthorized_callback(callback):
        return jsonify({'error': 'Token eksik veya geçersiz'}), 401

    # Token formatı hatalıysa
    @jwt.invalid_token_loader
    def invalid_token_callback(callback):
        return jsonify({'error': 'Geçersiz token'}), 422

    # Token süresi dolmuşsa
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token süresi dolmuş'}), 401

    # ===================== DATABASE INIT =====================
    # Uygulama ilk çalıştığında tabloları ve örnek verileri oluşturur
    with app.app_context():
        db.create_all()

        # Gerekli modelleri içeri al
        from models import User, Author, Category, Book

        # Eğer admin yoksa başlangıç verilerini oluştur
        if not User.query.filter_by(Email='admin@library.com').first():
            print("📌 Initial database setup started...")

            # -------- ADMIN USER --------
            admin = User(
                FullName='Admin User',
                Email='admin@library.com',
                UserType='Admin',
                PhoneNumber='05551234567'
            )
            admin.set_password('admin123')
            db.session.add(admin)

            # -------- SAMPLE USERS --------
            student = User(
                FullName='Ahmet Yılmaz',
                Email='ahmet@example.com',
                UserType='Student',
                PhoneNumber='05559876543'
            )
            student.set_password('student123')
            db.session.add(student)

            staff = User(
                FullName='Ayşe Demir',
                Email='ayse@example.com',
                UserType='Staff',
                PhoneNumber='05551239999'
            )
            staff.set_password('staff123')
            db.session.add(staff)

            # -------- CATEGORIES --------
            categories = [
                Category(CategoryName='Roman', Description='Kurgu ve roman eserleri'),
                Category(CategoryName='Bilim', Description='Bilimsel yayınlar'),
                Category(CategoryName='Tarih', Description='Tarih kitapları'),
                Category(CategoryName='Teknoloji', Description='Teknoloji ve yazılım'),
                Category(CategoryName='Çocuk', Description='Çocuk kitapları')
            ]
            for cat in categories:
                db.session.add(cat)

            # -------- AUTHORS --------
            authors = [
                Author(AuthorName='Orhan Pamuk', Biography='Nobel ödüllü Türk yazar', Country='Türkiye'),
                Author(AuthorName='Sabahattin Ali', Biography='Türk yazar ve öğretmen', Country='Türkiye'),
                Author(AuthorName='Yaşar Kemal', Biography='Türk roman yazarı', Country='Türkiye'),
                Author(AuthorName='Elif Şafak', Biography='Türk yazar', Country='Türkiye'),
                Author(AuthorName='Zülfü Livaneli', Biography='Türk besteci ve yazar', Country='Türkiye')
            ]
            for author in authors:
                db.session.add(author)

            db.session.commit()

            # -------- BOOKS --------
            books = [
                Book(
                    ISBN='978-0-123456-78-9',
                    Title='Kürk Mantolu Madonna',
                    AuthorID=2,
                    CategoryID=1,
                    Publisher='Yapı Kredi Yayınları',
                    PublishYear=1943,
                    PageCount=160,
                    TotalCopies=3,
                    AvailableCopies=3,
                    ShelfLocation='A-12',
                    Description='Sabahattin Ali\'nin klasik eseri'
                ),
                Book(
                    ISBN='978-0-123456-79-6',
                    Title='İnce Memed',
                    AuthorID=3,
                    CategoryID=1,
                    Publisher='Yapı Kredi Yayınları',
                    PublishYear=1955,
                    PageCount=420,
                    TotalCopies=2,
                    AvailableCopies=2,
                    ShelfLocation='A-15',
                    Description='Yaşar Kemal\'in ünlü eseri'
                ),
                Book(
                    ISBN='978-0-123456-80-2',
                    Title='Kar',
                    AuthorID=1,
                    CategoryID=1,
                    Publisher='İletişim Yayınları',
                    PublishYear=2002,
                    PageCount=463,
                    TotalCopies=5,
                    AvailableCopies=5,
                    ShelfLocation='B-08',
                    Description='Orhan Pamuk\'un Nobel sonrası eseri'
                ),
                Book(
                    ISBN='978-0-123456-81-9',
                    Title='Aşk',
                    AuthorID=4,
                    CategoryID=1,
                    Publisher='Doğan Kitap',
                    PublishYear=2009,
                    PageCount=400,
                    TotalCopies=4,
                    AvailableCopies=4,
                    ShelfLocation='B-12',
                    Description='Elif Şafak\'ın sevilen romanı'
                ),
                Book(
                    ISBN='978-0-123456-82-6',
                    Title='Serenad',
                    AuthorID=5,
                    CategoryID=1,
                    Publisher='Doğan Kitap',
                    PublishYear=2011,
                    PageCount=320,
                    TotalCopies=3,
                    AvailableCopies=3,
                    ShelfLocation='C-05',
                    Description='Zülfü Livaneli\'den aşk ve tutku'
                )
            ]
            for book in books:
                db.session.add(book)

            db.session.commit()

            print("✅ Initial data created successfully!")
            print("Admin: admin@library.com / admin123")
            print("Student: ahmet@example.com / student123")
            print("Staff: ayse@example.com / staff123")

    # ===================== BLUEPRINT REGISTRATION =====================
    from routes.auth_routes import auth_bp
    from routes.book_routes import book_bp
    from routes.borrowing_routes import borrowing_bp
    from routes.admin_routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(borrowing_bp)
    app.register_blueprint(admin_bp)

    # ===================== FRONTEND ROUTES =====================
    # Basit template render endpoint'leri
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/login')
    def login_page():
        return render_template('login.html')

    @app.route('/register')
    def register_page():
        return render_template('register.html')

    @app.route('/dashboard')
    def dashboard():
        return render_template('dashboard.html')

    @app.route('/books')
    def books_page():
        return render_template('books.html')

    @app.route('/admin')
    def admin_page():
        return render_template('admin.html')

    return app


# ===================== APP RUN =====================
if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
