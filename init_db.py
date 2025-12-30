# Uygulama fabrikasını ve veritabanı modellerini içe aktarıyoruz
from app import create_app
from models import db, User, Author, Category, Book
from datetime import datetime


def init_database():
    """
    Veritabanını sıfırdan oluşturup başlangıç verileriyle dolduran fonksiyon.
    Dikkat: Bu işlem mevcut verileri silecektir!
    """
    # Flask uygulamasını başlatıyoruz
    app = create_app()

    # Flask'ın 'application context'i içinde çalışıyoruz.
    # Bu, veritabanı bağlantılarına ve yapılandırmalara erişim için gereklidir.
    with app.app_context():
        # --- TABLO SIFIRLAMA İŞLEMLERİ ---
        print("Creating database tables...")

        # Mevcut tüm tabloları siler (Temiz bir başlangıç için)
        db.drop_all()

        # Modellerde (models.py) tanımlı olan yapıya göre tabloları yeniden oluşturur
        db.create_all()

        # --- KULLANICI OLUŞTURMA (User) ---

        # 1. Admin Kullanıcısı
        admin = User(
            FullName='Admin User',
            Email='admin@library.com',
            UserType='Admin',
            PhoneNumber='05551234567'
        )
        # Şifreyi düz metin yerine hashlenmiş (güvenli) olarak ayarlıyoruz
        admin.set_password('admin123')
        # Nesneyi veritabanı oturumuna (session) ekliyoruz (henüz kaydedilmedi)
        db.session.add(admin)

        # 2. Öğrenci Kullanıcısı
        student = User(
            FullName='Ahmet Yılmaz',
            Email='ahmet@example.com',
            UserType='Student',
            PhoneNumber='05559876543'
        )
        student.set_password('student123')
        db.session.add(student)

        # 3. Personel Kullanıcısı
        staff = User(
            FullName='Ayşe Demir',
            Email='ayse@example.com',
            UserType='Staff',
            PhoneNumber='05551239999'
        )
        staff.set_password('staff123')
        db.session.add(staff)

        # --- KATEGORİ OLUŞTURMA (Category) ---
        categories = [
            Category(CategoryName='Roman', Description='Kurgu ve roman eserleri'),
            Category(CategoryName='Bilim', Description='Bilimsel yayınlar'),
            Category(CategoryName='Tarih', Description='Tarih kitapları'),
            Category(CategoryName='Teknoloji', Description='Teknoloji ve yazılım'),
            Category(CategoryName='Çocuk', Description='Çocuk kitapları')
        ]
        # Döngü ile tüm kategorileri oturuma ekliyoruz
        for cat in categories:
            db.session.add(cat)

        # --- YAZAR OLUŞTURMA (Author) ---
        authors = [
            Author(AuthorName='Orhan Pamuk', Biography='Nobel ödüllü Türk yazar', Country='Türkiye'),
            Author(AuthorName='Sabahattin Ali', Biography='Türk yazar ve öğretmen', Country='Türkiye'),
            Author(AuthorName='Yaşar Kemal', Biography='Türk roman yazarı', Country='Türkiye'),
            Author(AuthorName='Elif Şafak', Biography='Türk yazar', Country='Türkiye'),
            Author(AuthorName='Zülfü Livaneli', Biography='Türk besteci ve yazar', Country='Türkiye')
        ]
        for author in authors:
            db.session.add(author)

        # ARA KAYIT (COMMIT):
        # Kitapları eklemeden önce kategorileri ve yazarları kaydetmeliyiz.
        # Böylece veritabanı onlara birer 'ID' atayacak ve biz de kitapları eklerken
        # bu ID'leri referans alabileceğiz.
        db.session.commit()

        # --- KİTAP OLUŞTURMA (Book) ---
        # Burada AuthorID ve CategoryID alanlarına dikkat edin.
        # Yukarıdaki ekleme sırasına göre ID'ler (1, 2, 3...) oluştuğu varsayılmıştır.
        books = [
            Book(
                ISBN='978-0-123456-78-9',
                Title='Kürk Mantolu Madonna',
                AuthorID=2,  # Sabahattin Ali
                CategoryID=1,  # Roman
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
                AuthorID=3,  # Yaşar Kemal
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
                AuthorID=1,  # Orhan Pamuk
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
                AuthorID=4,  # Elif Şafak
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
                AuthorID=5,  # Zülfü Livaneli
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

        # SON KAYIT (COMMIT):
        # Kitapları veritabanına kalıcı olarak işliyoruz.
        db.session.commit()

        # --- BİLGİLENDİRME ---
        print("✅ Database initialized successfully!")
        print("\n📚 Test Accounts:")
        print("Admin: admin@library.com / admin123")
        print("Student: ahmet@example.com / student123")
        print("Staff: ayse@example.com / staff123")


# Bu dosya doğrudan çalıştırıldığında (import edilmediğinde) init_database fonksiyonunu çağır
if __name__ == '__main__':
    init_database()