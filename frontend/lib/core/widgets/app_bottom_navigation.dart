import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import '../theme/app_theme.dart';

class AppBottomNavigation extends StatelessWidget {
  final String currentRoute;

  const AppBottomNavigation({super.key, required this.currentRoute});

  @override
  Widget build(BuildContext context) {
    return BottomAppBar(
      shape: const CircularNotchedRectangle(),
      notchMargin: 8,
      color: Colors.white,
      elevation: 8,
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _buildNavItem(
            context,
            Icons.home_outlined,
            Icons.home,
            'Home',
            '/dashboard',
          ),
          _buildNavItem(
            context,
            Icons.bar_chart_outlined,
            Icons.bar_chart,
            'Stats',
            '/stats',
          ),
          const SizedBox(width: 48), // Space for FAB
          _buildNavItem(
            context,
            Icons.account_balance_wallet_outlined,
            Icons.account_balance_wallet,
            'Wallet',
            '/wallet',
          ),
          _buildNavItem(
            context,
            Icons.person_outline,
            Icons.person,
            'Profile',
            '/profile',
          ),
        ],
      ),
    );
  }

  Widget _buildNavItem(
    BuildContext context,
    IconData outlinedIcon,
    IconData filledIcon,
    String label,
    String route,
  ) {
    final isActive = currentRoute == route;

    return MouseRegion(
      cursor: SystemMouseCursors.click,
      child: GestureDetector(
        onTap: () {
          if (!isActive) {
            context.go(route);
          }
        },
        child: HoverBuilder(
          builder: (isHovered) {
            final color = isActive
                ? AppTheme.primaryColor
                : isHovered
                ? AppTheme.primaryColor.withValues(alpha: 0.6)
                : Colors.grey.shade400;

            return Column(
              mainAxisSize: MainAxisSize.min,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  isActive ? filledIcon : outlinedIcon,
                  color: color,
                  size: 20,
                ),
                const SizedBox(height: 1),
                Text(
                  label,
                  style: TextStyle(
                    fontSize: 9,
                    color: color,
                    fontWeight: isActive ? FontWeight.w600 : FontWeight.normal,
                  ),
                ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class HoverBuilder extends StatefulWidget {
  final Widget Function(bool isHovered) builder;

  const HoverBuilder({super.key, required this.builder});

  @override
  State<HoverBuilder> createState() => _HoverBuilderState();
}

class _HoverBuilderState extends State<HoverBuilder> {
  bool _isHovered = false;

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onEnter: (_) => setState(() => _isHovered = true),
      onExit: (_) => setState(() => _isHovered = false),
      child: widget.builder(_isHovered),
    );
  }
}
