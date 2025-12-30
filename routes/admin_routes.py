# Flask ve JWT ile ilgili gerekli modüller
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

# İş mantığını yöneten servis katmanı
from services import UserService, AuthorService, CategoryService, PenaltyService

# Admin işlemleri için Blueprint tanımı
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


def admin_required():
    """
    JWT içinden kullanıcı kimliğini alır ve
    kullanıcının Admin yetkisine sahip olup olmadığını kontrol eder.
    """
    user_id = int(get_jwt_identity())  # JWT identity string geldiği için int'e çevrilir
    user = UserService.get_user_by_id(user_id)
    return user and user.UserType == 'Admin'


# ===================== USER MANAGEMENT =====================
@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_all_users():
    """Sistemdeki tüm kullanıcıları listeler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        users = UserService.get_all_users()
        return jsonify([user.to_dict() for user in users]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """Belirtilen kullanıcının bilgilerini günceller (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        user = UserService.update_user(user_id, data)

        if not user:
            return jsonify({'error': 'Kullanıcı bulunamadı'}), 404

        return jsonify({
            'message': 'Kullanıcı başarıyla güncellendi',
            'user': user.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """Belirtilen kullanıcıyı sistemden siler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        success = UserService.delete_user(user_id)

        if not success:
            return jsonify({'error': 'Kullanıcı bulunamadı'}), 404

        return jsonify({'message': 'Kullanıcı başarıyla silindi'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===================== AUTHOR MANAGEMENT =====================
@admin_bp.route('/authors', methods=['GET'])
def get_all_authors():
    """Tüm yazarları listeler (herkese açık)."""
    try:
        authors = AuthorService.get_all_authors()
        return jsonify([author.to_dict() for author in authors]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/authors', methods=['POST'])
@jwt_required()
def create_author():
    """Yeni yazar ekler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        author = AuthorService.create_author(data)

        return jsonify({
            'message': 'Yazar başarıyla eklendi',
            'author': author.to_dict()
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/authors/<int:author_id>', methods=['PUT'])
@jwt_required()
def update_author(author_id):
    """Mevcut yazar bilgisini günceller (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        author = AuthorService.update_author(author_id, data)

        if not author:
            return jsonify({'error': 'Yazar bulunamadı'}), 404

        return jsonify({
            'message': 'Yazar başarıyla güncellendi',
            'author': author.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/authors/<int:author_id>', methods=['DELETE'])
@jwt_required()
def delete_author(author_id):
    """Belirtilen yazarı siler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        success = AuthorService.delete_author(author_id)

        if not success:
            return jsonify({'error': 'Yazar bulunamadı'}), 404

        return jsonify({'message': 'Yazar başarıyla silindi'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===================== CATEGORY MANAGEMENT =====================
@admin_bp.route('/categories', methods=['GET'])
def get_all_categories():
    """Tüm kategorileri listeler (herkese açık)."""
    try:
        categories = CategoryService.get_all_categories()
        return jsonify([cat.to_dict() for cat in categories]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/categories', methods=['POST'])
@jwt_required()
def create_category():
    """Yeni kategori oluşturur (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        category = CategoryService.create_category(data)

        return jsonify({
            'message': 'Kategori başarıyla eklendi',
            'category': category.to_dict()
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/categories/<int:category_id>', methods=['PUT'])
@jwt_required()
def update_category(category_id):
    """Kategori bilgisini günceller (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        data = request.get_json()
        category = CategoryService.update_category(category_id, data)

        if not category:
            return jsonify({'error': 'Kategori bulunamadı'}), 404

        return jsonify({
            'message': 'Kategori başarıyla güncellendi',
            'category': category.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/categories/<int:category_id>', methods=['DELETE'])
@jwt_required()
def delete_category(category_id):
    """Belirtilen kategoriyi siler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        success = CategoryService.delete_category(category_id)

        if not success:
            return jsonify({'error': 'Kategori bulunamadı'}), 404

        return jsonify({'message': 'Kategori başarıyla silindi'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===================== PENALTY MANAGEMENT =====================
@admin_bp.route('/penalties', methods=['GET'])
@jwt_required()
def get_all_penalties():
    """Sistemdeki tüm cezaları listeler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        penalties = PenaltyService.get_all_penalties()
        return jsonify([p.to_dict() for p in penalties]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/penalties/<int:penalty_id>/pay', methods=['PUT'])
@jwt_required()
def mark_penalty_paid(penalty_id):
    """Belirtilen cezayı ödendi olarak işaretler (sadece admin)."""
    try:
        if not admin_required():
            return jsonify({'error': 'Yetkiniz yok'}), 403

        penalty, error = PenaltyService.pay_penalty(penalty_id)

        if error:
            return jsonify({'error': error}), 404

        return jsonify({
            'message': 'Ceza ödendi olarak işaretlendi',
            'penalty': penalty.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
