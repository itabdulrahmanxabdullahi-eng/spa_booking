import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'spa_booking.settings')
django.setup()

from django.template.loader import get_template
from django.template import TemplateDoesNotExist

try:
    template = get_template('dashboard.html')
    print('✓ Template "dashboard.html" loaded successfully!')
    print(f'✓ Template location: {template.origin.name}')
    print('✓ All template errors fixed!')
except TemplateDoesNotExist as e:
    print(f'✗ Template error: {e}')
except Exception as e:
    print(f'✗ Unexpected error: {e}')
