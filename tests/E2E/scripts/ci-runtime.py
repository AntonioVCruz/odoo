# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
import os
import secrets
import shutil
import subprocess
import sys
from pathlib import Path

from ci_common import (
    ROOT,
    compose,
    private_dir,
    redact,
    report_dir,
    secret_values,
    write_private,
    write_report,
)


def shell(code):
    process = subprocess.run([
        *compose(), 'exec', '-T', 'app', 'python', 'odoo-bin', 'shell',
        '-c', '/run/odoo/odoo.conf', '-d', 'odoo_e2e', '--no-http',
    ], input=code, text=True, capture_output=True, check=False)
    if process.returncode:
        msg = 'Disposable-account operation failed; raw output withheld.'
        raise RuntimeError(msg)
    rows = [line.removeprefix('E2E_RESULT=') for line in process.stdout.splitlines() if line.startswith('E2E_RESULT=')]
    if len(rows) != 1:
        msg = 'Disposable-account operation returned no unique result.'
        raise RuntimeError(msg)
    return json.loads(rows[0])


def mask():
    for value in secret_values():
        print('::add-mask::' + value)  # noqa: T201


def permissions():
    # Read-only mounts expose files directly; container UIDs differ from the runner.
    # Keep the host parent inaccessible to other users and grant only mounted inputs read access.
    state = private_dir()
    state.chmod(0o700)
    for name in ('bootstrap.json', 'odoo.conf', 'initdb/01-role.sql'):
        path = state / name
        if not path.is_file() or path.is_symlink():
            message = 'Expected generated mount input is missing or is a symbolic link.'
            raise ValueError(message)
        path.chmod(0o644)


def create():
    if (private_dir() / 'ci-account.json').exists():
        msg = 'A CI account was already created; refusing to reuse it.'
        raise ValueError(msg)
    values = json.loads((ROOT / 'tests/E2E/variables.json').read_text(encoding='utf-8'))
    values.update(e2e_username='e2e.public.ci.' + secrets.token_hex(12), e2e_password=secrets.token_urlsafe(32))
    write_private('ci-variables.json', values)
    mask()
    code = 'import json\nfrom odoo import Command\nv=json.loads(' + repr(json.dumps(values)) + ')\n' + '''
assert not env['res.users'].search_count([('login', '=', v['e2e_username'])])
runner = env.ref('e2e_fixture.runner')
u = env['res.users'].with_context(no_reset_password=True, tracking_disable=True).create({
    'name': 'Disposable CI E2E', 'login': v['e2e_username'], 'password': v['e2e_password'],
    'lang': 'en_US', 'tz': 'UTC', 'company_id': runner.company_id.id,
    'company_ids': [Command.set(runner.company_ids.ids)],
    'group_ids': [Command.set([env.ref('base.group_user').id, env.ref('sales_team.group_sale_manager').id,
                              env.ref('base.group_partner_manager').id])],
})
assert not u.has_group('base.group_system')
env.cr.commit()
print('E2E_RESULT=' + json.dumps({'uid': u.id}))
'''
    result = shell(code)
    write_private('ci-account.json', result)
    write_report('account-created.json', {'disposable': True, 'administrator': False})


def close():
    account = private_dir() / 'ci-account.json'
    if not account.exists():
        return
    data = json.loads(account.read_text(encoding='utf-8'))
    data.update(json.loads((private_dir() / 'ci-variables.json').read_text(encoding='utf-8')))
    data['replacement'] = secrets.token_urlsafe(32)
    code = 'import json\nv=json.loads(' + repr(json.dumps(data)) + ')\n' + '''
u = env['res.users'].browse(v['uid'])
assert u.login == v['e2e_username'] and u.login.startswith('e2e.public.ci.')
assert u != env.ref('e2e_fixture.runner') and not u.has_group('base.group_system')
counts = {model: env[model].with_context(active_test=False).search_count([('create_uid', '=', u.id)])
          for model in ['sale.order', 'crm.lead', 'res.partner']}
u.write({'active': False, 'password': v['replacement']})
env.cr.commit()
print('E2E_RESULT=' + json.dumps({'active': u.active, 'password_rotated': True, 'owned_counts': counts}))
'''
    result = shell(code)
    write_report('account-closure.json', result)
    if any(result['owned_counts'].values()):
        msg = 'UI cleanup left owned records; account retired, ephemeral deployment cleanup still required.'
        raise RuntimeError(msg)


def logs():
    result = subprocess.run([*compose(), 'logs', '--no-color', '--tail', '250', 'app', 'db'],
                            text=True, capture_output=True, check=False)
    (report_dir() / 'deployment.log').write_text(redact(result.stdout + result.stderr), encoding='utf-8')
    identity = subprocess.run(['docker', 'inspect', '--format', '{{.Image}}', 'odoo-e2e-local-app-1'],
                              text=True, capture_output=True, check=False)
    write_report('deployment.json', {'source_sha': os.environ['SOURCE_SHA'], 'image_id': identity.stdout.strip() if identity.returncode == 0 else None})


def destroy():
    # Destruction is restricted to a hosted ephemeral Actions runner and this exact state location.
    expected = (private_dir().parent / 'odoo-e2e-private').resolve()
    runner_temp = os.environ.get('RUNNER_TEMP')
    if os.environ.get('GITHUB_ACTIONS') != 'true' or not runner_temp or private_dir() != expected or private_dir().parent != Path(runner_temp).resolve():
        msg = 'Refusing cleanup outside the designated ephemeral Actions state directory.'
        raise ValueError(msg)
    if not private_dir().exists():
        return
    result = subprocess.run([*compose(), 'down', '--volumes', '--remove-orphans'], capture_output=True, text=True, check=False)
    if result.returncode:
        msg = 'Deployment removal failed; private state retained for safe cleanup.'
        raise RuntimeError(msg)
    if private_dir().exists():
        shutil.rmtree(private_dir())


if __name__ == '__main__':
    os.environ['ODOO_E2E_SOURCE_REVISION'] = os.environ['SOURCE_SHA']
    actions = {'mask': mask, 'permissions': permissions, 'create': create, 'close': close, 'logs': logs, 'destroy': destroy}
    try:
        actions[sys.argv[1]]()
    except (OSError, ValueError, RuntimeError) as error:
        print(redact(str(error)), file=sys.stderr)  # noqa: T201
        raise SystemExit(1) from None
