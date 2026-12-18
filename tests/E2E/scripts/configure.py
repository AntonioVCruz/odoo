# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import os
import secrets
import sys
from pathlib import Path

state = Path(sys.argv[1]).resolve()
if state.is_relative_to(Path(__file__).resolve().parents[3]):
    message = 'Private state must be outside the source repository.'
    raise SystemExit(message)
state.mkdir(parents=True, exist_ok=True)
os.chmod(state, 0o700)
marker = state / 'bootstrap.json'
if not marker.exists():
    if any(state.iterdir()):
        message = 'State directory is nonempty without a bootstrap record; refusing to overwrite it.'
        raise SystemExit(message)
    values = {key: secrets.token_hex(24) for key in ('postgres_password', 'db_password', 'admin_password', 'runner_password', 'master_password')}
    with marker.open('x', encoding='utf-8') as stream:
        json.dump(values, stream)
    os.chmod(marker, 0o600)
else:
    values = json.loads(marker.read_text(encoding='utf-8'))

config = f"""[options]
admin_passwd = {values['master_password']}
db_host = db
db_port = 5432
db_user = odoo_e2e
db_password = {values['db_password']}
db_name = odoo_e2e
dbfilter = ^odoo_e2e$
list_db = False
data_dir = /var/lib/odoo
addons_path = /opt/odoo/odoo/addons,/opt/odoo/addons
http_interface = 0.0.0.0
http_port = 8069
workers = 0
max_cron_threads = 0
without_demo = True
limit_time_cpu = 600
limit_time_real = 1200
log_level = warn
"""
outputs = {
    state / 'odoo.conf': config,
    state / 'postgres.env': f"POSTGRES_PASSWORD={values['postgres_password']}\nPOSTGRES_DB=postgres\n",
    state / 'initdb' / '01-role.sql': f"CREATE ROLE odoo_e2e LOGIN CREATEDB NOSUPERUSER NOCREATEROLE PASSWORD '{values['db_password']}';\n",
}
for path, content in outputs.items():
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_text(encoding='utf-8') != content:
            raise SystemExit(f'Existing configuration differs: {path.name}; preserve it and resolve explicitly.')
    else:
        path.write_text(content, encoding='utf-8', newline='\n')
        os.chmod(path, 0o600)
print('Private configuration ready; existing credentials preserved.')  # noqa: T201
