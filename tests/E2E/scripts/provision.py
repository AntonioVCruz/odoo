# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, '/opt/odoo')
from odoo.modules import db
from odoo.tools import config

config.parse_config(['-c', '/run/odoo/odoo.conf'], setup_logging=True)
values = json.loads(Path('/run/odoo/bootstrap.json').read_text(encoding='utf-8'))
if not db.exist('odoo_e2e'):
    db.create(db_name='odoo_e2e', demo=False, lang='en_US', user_login='admin',
              user_password=values['admin_password'], country_code='US', phone=None)
else:
    print('Database exists; preserving records and credentials.')  # noqa: T201
subprocess.run([sys.executable, 'odoo-bin', 'module', 'install', '-c', '/run/odoo/odoo.conf',
                '-d', 'odoo_e2e', 'crm', 'sale_management'], check=True)
with Path('tests/E2E/scripts/fixtures.py').open('rb') as stream:
    subprocess.run([sys.executable, 'odoo-bin', 'shell', '-c', '/run/odoo/odoo.conf',
                    '-d', 'odoo_e2e', '--no-http'], stdin=stream, check=True)
