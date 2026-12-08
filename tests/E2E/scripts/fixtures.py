# Part of Odoo. See LICENSE file for full copyright and licensing details.
import json
from pathlib import Path

from odoo import Command

env = globals()['env']


def fixture(xmlid, model, values):
    existing = env.ref(xmlid, raise_if_not_found=False)
    if existing:
        return existing
    record = env[model].with_context(no_reset_password=True).create(values)
    module, name = xmlid.split('.')
    env['ir.model.data'].create({'module': module, 'name': name, 'model': model, 'res_id': record.id, 'noupdate': True})
    return record


secrets = json.loads(Path('/run/odoo/bootstrap.json').read_text(encoding='utf-8'))
company = env.company
runner = fixture('e2e_fixture.runner', 'res.users', {
    'name': 'E2E Sales Runner', 'login': 'e2e.runner', 'password': secrets['runner_password'],
    'lang': 'en_US', 'tz': 'UTC', 'company_id': company.id,
    'company_ids': [Command.set([company.id])],
    'group_ids': [Command.set([env.ref('base.group_user').id, env.ref('sales_team.group_sale_manager').id])],
})
contact_group = env.ref('base.group_partner_manager')
if contact_group not in runner.group_ids:
    runner.write({'group_ids': [Command.link(contact_group.id)]})
fixture('e2e_fixture.service', 'product.product', {
    'name': 'E2E Tax-free Service', 'type': 'service', 'list_price': 10.0,
    'taxes_id': [Command.clear()], 'supplier_taxes_id': [Command.clear()],
    'company_id': company.id,
})
assert company.currency_id == env.ref('base.USD')
assert company.country_id == env.ref('base.us')
assert env['ir.module.module'].search_count([('name', 'in', ['crm', 'sale_management', 'sale_crm']), ('state', '=', 'installed')]) == 3
env.cr.commit()
print('CRM/Sales fixtures ready: en_US, UTC, US, USD; sale_crm installed.')  # noqa: T201
