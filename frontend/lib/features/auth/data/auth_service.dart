import 'package:dio/dio.dart';
import '../../../core/network/api_client.dart';
import '../../../core/utils/secure_storage.dart';

class AuthService {
  final _storage = SecureStorage();
  final _apiClient = ApiClient();

  Future<bool> login(String email, String password) async {
    try {
      final response = await _apiClient.dio.post(
        '/auth/login',
        data: {'username': email, 'password': password},
        options: Options(contentType: Headers.formUrlEncodedContentType),
      );

      await _storage.write('access_token', response.data['access_token']);
      await _storage.write('refresh_token', response.data['refresh_token']);
      return true;
    } catch (e) {
      return false;
    }
  }

  Future<bool> register(String email, String password, String? fullName) async {
    try {
      await _apiClient.dio.post(
        '/auth/register',
        data: {'email': email, 'password': password, 'full_name': fullName},
      );
      // Auto login after registration
      return await login(email, password);
    } catch (e) {
      return false;
    }
  }

  Future<void> logout() async {
    await _storage.delete('access_token');
    await _storage.delete('refresh_token');
  }

  Future<bool> isLoggedIn() async {
    final token = await _storage.read('access_token');
    return token != null;
  }

  Future<Map<String, dynamic>?> getCurrentUser() async {
    try {
      final response = await _apiClient.dio.get('/auth/me');
      return response.data;
    } catch (e) {
      return null;
    }
  }
}
