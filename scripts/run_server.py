import os
import sys

# Ensure backend_django is in sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backend_dir = os.path.join(root_dir, 'backend_django')
sys.path.insert(0, backend_dir)
os.chdir(backend_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

import django
django.setup()

import uvicorn
from bankauction_backend.asgi import application

if __name__ == '__main__':
    uvicorn.run(
        application,
        host="0.0.0.0",
        port=8001,
        log_level="warning",
        access_log=False
    )
