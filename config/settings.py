"""Central project settings; no secrets in source control."""
from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env', override=False)
API_BASE_URL = os.getenv('API_BASE_URL', 'https://dummyjson.com').rstrip('/')
API_TIMEOUT_SECONDS = float(os.getenv('API_TIMEOUT_SECONDS', '10'))
API_MAX_RESPONSE_SECONDS = float(os.getenv('API_MAX_RESPONSE_SECONDS', '1.5'))
if not 0 < API_MAX_RESPONSE_SECONDS <= 1.5:
    raise ValueError('The assignment requires a response threshold no greater than 1.5 seconds')
APPIUM_SERVER_URL = os.getenv('APPIUM_SERVER_URL', 'http://127.0.0.1:4723')
ANDROID_DEVICE_NAME = os.getenv('ANDROID_DEVICE_NAME', 'Android')
ANDROID_UDID = os.getenv('ANDROID_UDID', '')
ANDROID_APP_PATH = ROOT / os.getenv('ANDROID_APP_PATH', 'apps/my-demo-app.apk')
MOBILE_WAIT_SECONDS = float(os.getenv('MOBILE_WAIT_SECONDS', '20'))
KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', '127.0.0.1:19092')
KAFKA_TOPIC = os.getenv('KAFKA_TOPIC', 'gps-raw-events')
KAFKA_WAIT_SECONDS = float(os.getenv('KAFKA_WAIT_SECONDS', '20'))
