from unittest.mock import Mock, patch
from django.test import TestCase
import requests
from .models import Verification

BENALI = dict(montant=1800, anciennete=30, freq_24h=4, nuit='on')

class VerificationTests(TestCase):
    @patch('fraude.views.requests.post')
    def test_success_saved(self, post):
        post.return_value = Mock(json=lambda: dict(fraude=True, probabilite=0.6738,
            version_modele='1.0.0', id_requete='abcd1234'))
        response = self.client.post('/', BENALI)
        self.assertContains(response, 'abcd1234')
        self.assertEqual(Verification.objects.get().montant, 1800)

    @patch('fraude.views.requests.post')
    def test_invalid_never_calls_api(self, post):
        response = self.client.post('/', {**BENALI, 'montant': -5})
        self.assertContains(response, 'errorlist')
        post.assert_not_called()
        self.assertEqual(Verification.objects.count(), 0)

    @patch('fraude.views.requests.post', side_effect=requests.ConnectionError)
    def test_outage_is_friendly(self, post):
        response = self.client.post('/', BENALI)
        self.assertContains(response, 'Service de prediction indisponible')
        self.assertEqual(Verification.objects.count(), 0)
