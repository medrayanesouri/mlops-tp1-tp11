import 'dart:async';

import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:app_fraude/main.dart';
import 'package:app_fraude/service_fraude.dart';

void main() {
  testWidgets('formulaire, chargement, resultat et erreur recuperable', (
    tester,
  ) async {
    var response = Completer<http.Response>();
    final service = ServiceFraude(
      'http://test',
      'cle',
      client: MockClient((_) => response.future),
    );
    await tester.pumpWidget(
      MaterialApp(home: EcranVerification(service: service)),
    );
    expect(find.text('Verifier'), findsOneWidget);
    await tester.tap(find.text('Verifier'));
    await tester.pump();
    expect(
      tester.widget<FilledButton>(find.byType(FilledButton)).onPressed,
      isNull,
    );
    response.complete(
      http.Response(
        '{"fraude":true,"probabilite":0.6738,"version_modele":"1.0.0","id_requete":"abc12345"}',
        200,
      ),
    );
    await tester.pumpAndSettle();
    expect(find.textContaining('0.6738'), findsOneWidget);
    response = Completer<http.Response>();
    await tester.tap(find.text('Verifier'));
    response.complete(http.Response('{}', 422));
    await tester.pumpAndSettle();
    expect(find.text('Donnees saisies invalides.'), findsOneWidget);
    expect(
      tester.widget<FilledButton>(find.byType(FilledButton)).onPressed,
      isNotNull,
    );
  });
}
