import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:app_fraude/service_fraude.dart';

void main() {
  for (final entry in {
    401: 'Application non autorisee.',
    422: 'Donnees saisies invalides.',
    429: 'Trop de demandes, patientez une minute.',
    500: 'Erreur du service (500).',
  }.entries) {
    test('HTTP ${entry.key}', () async {
      final service = ServiceFraude(
        'http://test',
        'cle',
        client: MockClient((r) async => http.Response('{}', entry.key)),
      );
      await expectLater(
        service.predire({}),
        throwsA(
          isA<ErreurService>().having((e) => e.message, 'message', entry.value),
        ),
      );
    });
  }
  test('connexion refusee', () async {
    final service = ServiceFraude(
      'http://test',
      'cle',
      client: MockClient((r) async => throw http.ClientException('offline')),
    );
    await expectLater(
      service.predire({}),
      throwsA(
        isA<ErreurService>().having(
          (e) => e.message,
          'message',
          'Pas de connexion au service.',
        ),
      ),
    );
  });
  test('delai maximum', () async {
    final service = ServiceFraude(
      'http://test',
      'cle',
      delai: const Duration(milliseconds: 20),
      client: MockClient((r) => Completer<http.Response>().future),
    );
    await expectLater(
      service.predire({}),
      throwsA(
        isA<ErreurService>().having(
          (e) => e.message,
          'message',
          'Le service ne repond pas, reessayez.',
        ),
      ),
    );
  });
}
