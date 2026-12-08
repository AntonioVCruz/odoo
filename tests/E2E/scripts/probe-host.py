# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import os
import urllib.request

port = int(os.environ.get('ODOO_E2E_HTTP_PORT', '18069'))
url = f'http://127.0.0.1:{port}/web/login'
with urllib.request.urlopen(url, timeout=5) as response:
    page = response.read().decode()
    assert response.status == 200 and 'name="login"' in page and 'name="password"' in page
print(json.dumps({'host_login_http': 200, 'url': url, 'rendered_browser': 'not tested'}))  # noqa: T201
