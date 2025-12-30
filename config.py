import os
from datetime import timedelta
from dotenv import load_dotenv

# .env dosyasındaki ortam değişkenlerini yükler
load_dotenv()


class Config:
    # =========================
    # DATABASE CONFIGURATION
    # =========================

    # SQLite veritabanı bağlantı adresi
    # library.db dosyası proje kök dizininde oluşturulur
    SQLALCHEMY_DATABASE_URI = 'sqlite:///library.db'

    # SQLAlchemy'nin gereksiz değişiklik takibini kapatır (performans için)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Çalıştırılan SQL sorgularını terminalde gösterir
    # Geliştirme aşamasında hata ayıklamak için faydalıdır
    SQLALCHEMY_ECHO = True


    # =========================
    # JWT CONFIGURATION
    # =========================

    # JWT token'larını imzalamak için kullanılan gizli anahtar
    # .env dosyasında varsa oradan alınır, yoksa varsayılan kullanılır
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'super-secret-key')

    # JWT access token geçerlilik süresi
    # Varsayılan: 3600 saniye (1 saat)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600))
    )


    # =========================
    # MAIL CONFIGURATION
    # =========================

    # SMTP mail sunucusu adresi
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')

    # SMTP port numarası (TLS için genellikle 587)
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))

    # TLS (şifreli bağlantı) kullanılıp kullanılmayacağını belirtir
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True') == 'True'

    # Mail gönderimi için kullanılacak e-posta adresi
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', '')

    # Mail hesabının şifresi (genellikle .env içinde tutulur)
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', '')

    # Varsayılan gönderici e-posta adresi
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_USERNAME', '')


    # =========================
    # APPLICATION CONFIGURATION
    # =========================

    # Flask uygulaması için gizli anahtar
    # Session ve güvenlik işlemlerinde kullanılır
    SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'super-secret-key')

    # Flask debug modunu açıp kapatır
    # True ise detaylı hata mesajları gösterilir
    DEBUG = os.getenv('FLASK_DEBUG', 'True') == 'True'
