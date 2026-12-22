"""Creer un compte local et enregistrer ses acces hors Git."""
import os
import secrets
from pathlib import Path

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'banque.settings')
import django
django.setup()
from django.contrib.auth import get_user_model

path = Path(__file__).resolve().parents[1] / '.admin-local.txt'
User = get_user_model()
if not User.objects.filter(username='tp11').exists():
    password = secrets.token_urlsafe(18)
    User.objects.create_superuser('tp11', '', password)
    path.write_text(f'Utilisateur: tp11\nMot de passe: {password}\n', encoding='utf-8')
    print('Compte tp11 cree. Acces dans tp11-projet/.admin-local.txt (ignore par Git).')
else:
    print('Compte tp11 deja present.')
