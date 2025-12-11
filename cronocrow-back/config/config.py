# backend/config/config.py
import os
from pathlib import Path
from urllib.parse import urlparse, urlunparse
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name('.env'))

url = os.getenv('BACKEND_URL')
if url:
    p = urlparse(url)
    BACKEND_PROTOCOL = p.scheme
    BACKEND_HOST = p.hostname
    BACKEND_PORT = p.port or (443 if p.scheme == 'https' else 80)
    BACKEND_URL = url
else:
    BACKEND_PROTOCOL = os.getenv('BACKEND_PROTOCOL', 'http')
    BACKEND_HOST = os.getenv('BACKEND_HOST', '192.168.1.246:8000')
    BACKEND_PORT = int(os.getenv('BACKEND_PORT', 8000))
    BACKEND_URL = urlunparse((BACKEND_PROTOCOL,
                              f'{BACKEND_HOST}:{BACKEND_PORT}',
                              '', '', '', ''))

__all__ = ['BACKEND_PROTOCOL', 'BACKEND_HOST', 'BACKEND_PORT', 'BACKEND_URL']