# Flask ve JWT ile ilgili temel modüller
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

# Ödünç alma, kullanıcı ve e-posta işlemlerini yöneten servisler
from services import BorrowingService, UserService, EmailService

# Hata ayıklama için
import traceback
import sys

# Ödünç alma işlemleri için Blueprint
borrowing_bp = Blueprint('borrowings', __name__, url_prefix='/api/borrowings')


# ===================== HELPER FUNCTIONS =====================
def safe_serialize(obj):
    """
    Servisten dönen veriyi güvenli şekilde JSON'a çevirmek için kullanılır.
    Farklı veri tipleri (dict, model, SQLAlchemy row) ile uyumludur.
    """
    try:
        # Zaten sözlükse doğrudan döndür
        if isinstance(obj, dict):
            return obj

        # Model üzerinde to_dict varsa onu kullan
        if hasattr(obj, 'to_dict') and callable(obj.to_dict):
            return obj.to_dict()

        # Farklı isimlendirilmiş alanlara karşı esnek eşleştirme
        return {
            'BorrowID': getattr(obj, 'BorrowID', getattr(obj, 'id', getattr(obj, 'borrow_id', None))),
            'Title': getattr(obj, 'Title', getattr(obj, 'title', getattr(obj, 'BookTitle', 'Bilinmeyen Kitap'))),
            'AuthorName': getattr(
                obj, 'AuthorName',
                getattr(obj, 'author_name', getattr(obj, 'Author', 'Bilinmeyen Yazar'))
            ),
            'BorrowStatus': getattr(obj, 'BorrowStatus', getattr(obj, 'status', 'Aktif')),
            'BorrowDate': getattr(obj, 'BorrowDate', getattr(obj, 'borrow_date', None)),
            'DueDate': getattr(obj, 'DueDate', getattr(obj, 'due_date', None)),
            'ReturnDate': getattr(obj, 'ReturnDate', getattr(obj, 'return_date', None))
        }
    except Exception as e:
        # Serialize hatası loglanır, API çökmeye zorlanmaz
        print(f"DEBUG: Serialize hatası: {str(e)}")
        return None


# ===================== BORROW BOOK =====================
@borrowing_bp.route('/borrow', methods=['POST'])
@jwt_required()
def borrow_book():
    """Kullanıcının bir kitabı ödünç almasını sağlar."""
    try:
        user_id = int(get_jwt_identity())

        # Content-Type kontrolü
        if not request.is_json:
            return jsonify({'error': 'Content-Type application/json olmalı'}), 400

        data = request.get_json() or {}

        # Farklı frontend isimlendirmelerine tolerans
        book_id = data.get('book_id') or data.get('BookID') or data.get('bookId')
        borrow_days = data.get('borrow_days', 14)

        if not book_id:
            return jsonify({'error': 'Kitap ID gerekli'}), 400

        # Kitap ID güvenli dönüşüm
        try:
            book_id = int(book_id)
        except:
            return jsonify({'error': 'Geçersiz kitap ID'}), 400

        borrowing, error = BorrowingService.borrow_book(user_id, book_id, borrow_days)

        if error:
            return jsonify({'error': error}), 400

        return jsonify({
            'message': 'Kitap başarıyla ödünç alındı',
            'borrowing': safe_serialize(borrowing)
        }), 201

    except Exception:
        # Detaylı hata terminale yazılır, kullanıcıya sade mesaj döner
        print(traceback.format_exc())
        return jsonify({'error': 'Sunucu hatası'}), 500


# ===================== RETURN BOOK =====================
@borrowing_bp.route('/return/<int:borrow_id>', methods=['PUT'])
@jwt_required()
def return_book(borrow_id):
    """Ödünç alınan kitabı iade eder."""
    try:
        user_id = int(get_jwt_identity())
        borrowing, error = BorrowingService.return_book(borrow_id)

        if error:
            return jsonify({'error': error}), 400

        return jsonify({
            'message': 'Kitap başarıyla iade edildi',
            'borrowing': safe_serialize(borrowing)
        }), 200
    except Exception:
        print(traceback.format_exc())
        return jsonify({'error': 'Sunucu hatası'}), 500


# ===================== USER BORROWINGS =====================
@borrowing_bp.route('/my-borrowings', methods=['GET'])
@jwt_required()
def get_my_borrowings():
    """
    Kullanıcının kendi ödünç aldığı kitapları listeler.
    Hata olsa bile API çökmemesi için ekstra korumalıdır.
    """
    try:
        user_id = int(get_jwt_identity())
        print(f"DEBUG: /my-borrowings isteği. UserID: {user_id}")

        raw_data = BorrowingService.get_user_borrowings(user_id)

        # Debug amaçlı veri tipi kontrolü
        print(f"DEBUG: Servisten gelen veri tipi: {type(raw_data)}")

        if not raw_data:
            return jsonify([]), 200

        # Tek kayıt gelirse listeye çevir
        borrowings_list = raw_data if isinstance(raw_data, list) else [raw_data]

        # Her kaydı güvenli şekilde serialize et
        results = []
        for item in borrowings_list:
            serialized = safe_serialize(item)
            if serialized:
                results.append(serialized)

        return jsonify(results), 200

    except Exception as e:
        # En kötü senaryoda bile JSON döndürülür
        print("!!! KRİTİK HATA (/my-borrowings) !!!")
        print(traceback.format_exc())
        return jsonify({'error': 'Veri çekilirken hata oluştu'}), 500


# ===================== ALL BORROWINGS (ADMIN / STAFF) =====================
@borrowing_bp.route('/all', methods=['GET'])
@jwt_required()
def get_all_borrowings():
    """Tüm ödünç kayıtlarını listeler (Admin / Staff)."""
    try:
        user_id = int(get_jwt_identity())
        user = UserService.get_user_by_id(user_id)

        # Yetki kontrolü (dict veya model uyumlu)
        user_type = user.get('UserType') if isinstance(user, dict) else getattr(user, 'UserType', None)
        if user_type not in ['Admin', 'Staff']:
            return jsonify({'error': 'Yetkiniz yok'}), 403

        borrowings = BorrowingService.get_all_borrowings()

        results = []
        if borrowings:
            for b in borrowings:
                res = safe_serialize(b)
                if res:
                    results.append(res)

        return jsonify(results), 200
    except Exception:
        print(traceback.format_exc())
        return jsonify({'error': 'Sunucu hatası'}), 500


# ===================== OVERDUE BOOKS =====================
@borrowing_bp.route('/overdue', methods=['GET'])
@jwt_required()
def get_overdue_books():
    """Süresi geçmiş ödünçleri listeler."""
    try:
        overdue = BorrowingService.get_overdue_books()
        return jsonify(overdue if overdue else []), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===================== EMAIL NOTIFICATIONS =====================
@borrowing_bp.route('/send-overdue-notifications', methods=['POST'])
@jwt_required()
def send_overdue_notifications():
    """Gecikmiş kitaplar için kullanıcılara e-posta gönderir."""
    try:
        overdue = BorrowingService.get_overdue_books()
        count = 0

        if overdue:
            for item in overdue:
                if isinstance(item, dict):
                    email = item.get('Email')
                    title = item.get('Title')
                    days = item.get('DaysOverdue')

                    if email and title:
                        if EmailService.send_overdue_notification(email, title, days):
                            count += 1

        return jsonify({
            'message': f'{count} e-posta gönderildi',
            'total': len(overdue) if overdue else 0
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
