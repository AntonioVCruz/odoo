# Part of Odoo. See LICENSE file for full copyright and licensing details.
import configparser
import json
import urllib.request
from pathlib import Path

import psycopg2

config = configparser.ConfigParser(interpolation=None)
config.read('/run/odoo/odoo.conf')
options = config['options']
with psycopg2.connect(host=options['db_host'], port=options['db_port'], user=options['db_user'],
                      password=options['db_password'], dbname=options['db_name']) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT rolsuper, rolcreaterole FROM pg_roles WHERE rolname = current_user")
        assert cursor.fetchone() == (False, False), 'Application role is privileged'
        cursor.execute("SELECT name FROM ir_module_module WHERE name IN ('crm', 'sale_management', 'sale_crm') AND state = 'installed'")
        modules = sorted(row[0] for row in cursor.fetchall())
        assert modules == ['crm', 'sale_crm', 'sale_management'], modules
        cursor.execute("SELECT name FROM ir_model_data WHERE module = 'e2e_fixture' ORDER BY name")
        assert [row[0] for row in cursor.fetchall()] == ['runner', 'service']
with urllib.request.urlopen('http://127.0.0.1:8069/web/login', timeout=10) as response:
    page = response.read().decode()
    assert response.status == 200 and 'name="login"' in page and 'name="password"' in page
print(json.dumps({'ready': True, 'modules': modules, 'database_role_superuser': False,  # noqa: T201
                  'http_login': 200, 'source_entrypoint': str(Path('/opt/odoo/odoo-bin').resolve())}))
