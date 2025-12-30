# Flask ve JWT için gerekli modüller
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

# Kimlik doğrulama ve kullanıcı işlemlerini yöneten servisler
from services import AuthService, UserService

# Auth işlemleri için Blueprint tanımı
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """Yeni kullanıcı kaydı oluşturur."""
    try:
        # İstek gövdesindeki JSON verisini al
        data = request.get_json()

        # Kullanıcıdan gelen alanlar
        full_name = data.get('full_name')
        email = data.get('email')
        password = data.get('password')
        user_type = data.get('user_type', 'Student')  # Varsayılan kullanıcı tipi
        phone_number = data.get('phone_number')

        # Zorunlu alan kontrolü
        if not all([full_name, email, password]):
            return jsonify({'error': 'Tüm zorunlu alanları doldurunuz'}), 400

        # Servis katmanı üzerinden kayıt işlemi
        user, error = AuthService.register(
            full_name, email, password, user_type, phone_number
        )

        if error:
            return jsonify({'error': error}), 400

        return jsonify({
            'message': 'Kayıt başarılı',
            'user': user.to_dict()
        }), 201

    except Exception as e:
        # Beklenmeyen sunucu hataları
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Kullanıcı giriş yapar ve JWT token alır."""
    try:
        # İstekten kullanıcı bilgilerini al
        data = request.get_json()

        email = data.get('email')
        password = data.get('password')

        # Gerekli alan kontrolü
        if not all([email, password]):
            return jsonify({'error': 'E-posta ve şifre gerekli'}), 400

        # Kullanıcı doğrulama işlemi
        user, error = AuthService.login(email, password)

        if error:
            return jsonify({'error': error}), 401

        # JWT identity string olarak saklanır
        access_token = create_access_token(identity=str(user.UserID))

        return jsonify({
            'message': 'Giriş başarılı',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200

    except Exception as e:
        # Beklenmeyen sunucu hataları
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Giriş yapmış kullanıcının bilgilerini döner."""
    try:
        # JWT içinden kullanıcı kimliğini al
        user_id = int(get_jwt_identity())  # String → int dönüşümü
        user = UserService.get_user_by_id(user_id)

        if not user:
            return jsonify({'error': 'Kullanıcı bulunamadı'}), 404

        return jsonify(user.to_dict()), 200

    except Exception as e:
        # Beklenmeyen sunucu hataları
        return jsonify({'error': str(e)}), 500
