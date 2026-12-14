import base64
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options

from config import settings

MOBILE_ROOT = Path(__file__).parent
sys.path.insert(0, str(MOBILE_ROOT / 'page-objects'))


@pytest.fixture
def mobile_data():
    return {
        name: json.loads((MOBILE_ROOT / f'test-data/{name}.json').read_text())
        for name in ('users', 'products')
    }


@pytest.fixture
def driver():
    if not settings.ANDROID_APP_PATH.is_file():
        pytest.fail(f'Missing APK: {settings.ANDROID_APP_PATH}. Run scripts/download-apk.ps1')
    caps = {
        'platformName': 'Android',
        'appium:automationName': 'UiAutomator2',
        'appium:deviceName': settings.ANDROID_DEVICE_NAME,
        'appium:app': str(settings.ANDROID_APP_PATH.resolve()),
        'appium:noReset': False,
        'appium:fullReset': False,
        'appium:autoGrantPermissions': True,
        'appium:newCommandTimeout': 120,
        'appium:uiautomator2ServerLaunchTimeout': 90000,
        'appium:adbExecTimeout': 60000,
        'appium:appWaitActivity': 'com.saucelabs.mydemoapp.android.view.activities.*',
    }
    if settings.ANDROID_UDID:
        caps['appium:udid'] = settings.ANDROID_UDID
    session = webdriver.Remote(settings.APPIUM_SERVER_URL,
                               options=UiAutomator2Options().load_capabilities(caps))
    session.implicitly_wait(0)
    try:
        yield session
    finally:
        session.quit()


@pytest.fixture
def capture(driver, request):
    folder = settings.ROOT / 'reports/evidence' / request.node.name
    folder.mkdir(parents=True, exist_ok=True)
    steps = []
    request.node.qa_steps = steps

    def save(label):
        path = folder / f'{len(steps) + 1:02d}-{label}.png'
        assert driver.save_screenshot(str(path)), 'Screenshot was not saved'
        steps.append({'label': label, 'file': str(path.relative_to(settings.ROOT)),
                      'utc': datetime.now(timezone.utc).isoformat()})
    yield save
    (folder / 'steps.json').write_text(json.dumps(steps, indent=2), encoding='utf-8')


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != 'call':
        return
    if report.failed and 'driver' in item.funcargs:
        driver = item.funcargs['driver']
        folder = settings.ROOT / 'reports/evidence' / item.name
        folder.mkdir(parents=True, exist_ok=True)
        try:
            driver.save_screenshot(str(folder / 'failure.png'))
            (folder / 'failure.xml').write_text(driver.page_source, encoding='utf-8')
        except Exception as error:
            report.sections.append(('Evidence capture error', str(error)))
    if item.config.pluginmanager.hasplugin('html'):
        import pytest_html
        extras = getattr(report, 'extras', [])
        for step in getattr(item, 'qa_steps', []):
            raw = (settings.ROOT / step['file']).read_bytes()
            extras.append(pytest_html.extras.png(base64.b64encode(raw).decode(), name=step['label']))
        report.extras = extras
