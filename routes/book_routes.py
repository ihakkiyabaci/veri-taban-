# Flask ve JWT ile ilgili gerekli modüller
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

# Kitap ve kullanıcı işlemlerini yöneten servisler
from services import BookService, UserService

# Kitap işlemleri için Blueprint tanımı
book_bp = Blueprint('books', __name__, url_prefix='/api/books')


@book_bp.route('/', methods=['GET'])
def get_all_books():
    """Sistemdeki tüm kitapları listeler (herkese açık)."""
    try:
        books = BookService.get_all_books()
        return jsonify([book.to_dict() for book in books]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@book_bp.route('/<int:book_id>', methods=['GET'])
def get_book(book_id):
    """ID bilgisine göre tek bir kitabı getirir."""
    try:
        book = BookService.get_book_by_id(book_id)

        if not book:
            return jsonify({'error': 'Kitap bulunamadı'}), 404

        return jsonify(book.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@book_bp.route('/search', methods=['GET'])
def search_books():
    """Kitapları başlık, yazar vb. alanlara göre arar."""
    try:
        search_term = request.args.get('q', '')

        if not search_term:
            return jsonify({'error': 'Arama terimi gerekli'}), 400

        books = BookService.search_books(search_term)
        return jsonify(books), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@book_bp.route('/', methods=['POST'])
@jwt_required()
def create_book():
    """Yeni kitap ekler (sadece admin kullanıcılar)."""
    try:
        # JWT üzerinden giriş yapan kullanıcıyı al
        user_id = get_jwt_identity()
        user = UserService.get_user_by_id(user_id)

        # Yetki kontrolü
        if user.UserType != 'Admin':
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        book = BookService.create_book(data)

        return jsonify({
            'message': 'Kitap başarıyla eklendi',
            'book': book.to_dict()
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@book_bp.route('/<int:book_id>', methods=['PUT'])
@jwt_required()
def update_book(book_id):
    """Mevcut kitabın bilgilerini günceller (sadece admin)."""
    try:
        # Giriş yapan kullanıcıyı al
        user_id = get_jwt_identity()
        user = UserService.get_user_by_id(user_id)

        # Yetki kontrolü
        if user.UserType != 'Admin':
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        book = BookService.update_book(book_id, data)

        if not book:
            return jsonify({'error': 'Kitap bulunamadı'}), 404

        return jsonify({
            'message': 'Kitap başarıyla güncellendi',
            'book': book.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@book_bp.route('/<int:book_id>', methods=['DELETE'])
@jwt_required()
def delete_book(book_id):
    """Belirtilen kitabı sistemden siler (sadece admin)."""
    try:
        # Giriş yapan kullanıcıyı al
        user_id = get_jwt_identity()
        user = UserService.get_user_by_id(user_id)

        # Yetki kontrolü
        if user.UserType != 'Admin':
            return jsonify({'error': 'Yetkiniz yok'}), 403

        success = BookService.delete_book(book_id)

        if not success:
            return jsonify({'error': 'Kitap bulunamadı'}), 404

        return jsonify({'message': 'Kitap başarıyla silindi'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
