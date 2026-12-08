# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEVELOPMENT_SUITE = 'ou8mujRJKerhx7bqz'


def private_dir():
    path = Path(os.environ['ODOO_E2E_STATE_DIR']).resolve()
    if path == ROOT or path.is_relative_to(ROOT):
        msg = 'CI private state must be outside the checkout.'
        raise ValueError(msg)
    return path


def report_dir():
    path = Path(os.environ['ODOO_E2E_REPORT_DIR']).resolve()
    state = private_dir()
    if path == ROOT or path.is_relative_to(ROOT) or path == state or path.is_relative_to(state) or state.is_relative_to(path):
        msg = 'CI reports must be outside the checkout and separate from private state.'
        raise ValueError(msg)
    path.mkdir(parents=True, exist_ok=True)
    return path


def secret_values():
    values = [os.environ.get('TESTRIGOR_API_KEY', '')]
    for name in ('bootstrap.json', 'ci-variables.json'):
        path = private_dir() / name
        if path.exists():
            data = json.loads(path.read_text(encoding='utf-8'))
            values.extend(str(v) for key, v in data.items() if 'password' in key or key == 'e2e_username')
    return sorted({value for value in values if value}, key=len, reverse=True)


def redact(text):
    for value in secret_values():
        text = text.replace(value, '[REDACTED]')
    return re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', text)


def write_report(name, value):
    (report_dir() / name).write_text(redact(json.dumps(value, indent=2)) + '\n', encoding='utf-8')


def write_private(name, value):
    state = private_dir()
    state.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = state / name
    path.write_text(json.dumps(value), encoding='utf-8')
    path.chmod(0o600)


def compose():
    return ['docker', 'compose', '--project-name', 'odoo-e2e-local', '-f', str(ROOT / 'tests/E2E/compose.yaml')]
