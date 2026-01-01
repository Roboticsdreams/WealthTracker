class DashboardSummary {
  final double totalBalance;
  final double totalIncome;
  final double totalExpenses;
  final int accountCount;
  final int transactionCount;

  DashboardSummary({
    required this.totalBalance,
    required this.totalIncome,
    required this.totalExpenses,
    required this.accountCount,
    required this.transactionCount,
  });

  factory DashboardSummary.fromJson(Map<String, dynamic> json) {
    return DashboardSummary(
      totalBalance: double.parse(json['total_balance'].toString()),
      totalIncome: double.parse(json['total_income'].toString()),
      totalExpenses: double.parse(json['total_expenses'].toString()),
      accountCount: json['account_count'],
      transactionCount: json['transaction_count'],
    );
  }
}

class CategorySpending {
  final String categoryId;
  final String categoryName;
  final double amount;
  final double percentage;
  final String? color;

  CategorySpending({
    required this.categoryId,
    required this.categoryName,
    required this.amount,
    required this.percentage,
    this.color,
  });

  factory CategorySpending.fromJson(Map<String, dynamic> json) {
    return CategorySpending(
      categoryId: json['category_id'],
      categoryName: json['category_name'],
      amount: double.parse(json['amount'].toString()),
      percentage: double.parse(json['percentage'].toString()),
      color: json['color'],
    );
  }
}

class RecentTransaction {
  final String id;
  final String description;
  final String categoryName;
  final double amount;
  final DateTime transactionDate;
  final String transactionType;
  final String? icon;

  RecentTransaction({
    required this.id,
    required this.description,
    required this.categoryName,
    required this.amount,
    required this.transactionDate,
    required this.transactionType,
    this.icon,
  });

  factory RecentTransaction.fromJson(Map<String, dynamic> json) {
    return RecentTransaction(
      id: json['id'],
      description: json['description'],
      categoryName: json['category_name'],
      amount: double.parse(json['amount'].toString()),
      transactionDate: DateTime.parse(json['transaction_date']),
      transactionType: json['transaction_type'],
      icon: json['icon'],
    );
  }

  bool get isExpense => transactionType == 'expense';
  bool get isIncome => transactionType == 'income';
}
