import 'package:dio/dio.dart';
import '../../../core/network/api_client.dart';
import '../models/dashboard_models.dart';

class DashboardService {
  final _apiClient = ApiClient();

  Future<DashboardSummary> getSummary() async {
    try {
      final response = await _apiClient.dio.get('/dashboard/summary');
      return DashboardSummary.fromJson(response.data);
    } catch (e) {
      throw Exception('Failed to load dashboard summary: $e');
    }
  }

  Future<List<CategorySpending>> getCategorySpending({int limit = 5}) async {
    try {
      final response = await _apiClient.dio.get(
        '/dashboard/spending',
        queryParameters: {'limit': limit},
      );
      return (response.data as List)
          .map((json) => CategorySpending.fromJson(json))
          .toList();
    } catch (e) {
      throw Exception('Failed to load category spending: $e');
    }
  }

  Future<List<RecentTransaction>> getRecentTransactions({
    int limit = 10,
  }) async {
    try {
      final response = await _apiClient.dio.get(
        '/dashboard/recent-transactions',
        queryParameters: {'limit': limit},
      );
      return (response.data as List)
          .map((json) => RecentTransaction.fromJson(json))
          .toList();
    } catch (e) {
      throw Exception('Failed to load recent transactions: $e');
    }
  }
}
