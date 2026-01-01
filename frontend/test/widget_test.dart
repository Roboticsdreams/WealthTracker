import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/main.dart';

void main() {
  testWidgets('App loads successfully', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const WealthTrackerApp());

    // Verify that the app loads (login screen should be shown)
    expect(find.text('WealthTracker'), findsOneWidget);
  });
}
