import os
import sys
from pathlib import Path

# Add backend directory to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / 'backend'
sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

from django.core.wsgi import get_wsgi_application

django_app = get_wsgi_application()

def app(environ, start_response):
    # Ensure PATH_INFO starts with /api if routed without it
    path_info = environ.get('PATH_INFO', '')
    if path_info.startswith('/v1/'):
        environ['PATH_INFO'] = '/api' + path_info
    return django_app(environ, start_response)

handler = app
