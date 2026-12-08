> Current hosted status: **passed**, all eight cases, on [run 48066926251](https://github.com/AntonioVCruz/odoo/actions/runs/48066926251). See [HOSTED-VALIDATION.md](HOSTED-VALIDATION.md) for the exact tested revision, preserved initial failure, fork dispatch branch and cleanup evidence. Preparation-time statements below describe the earlier local checkpoint.

# Local source environment for browser E2E development

This harness builds the checked-out Odoo source. It does not install an Odoo release package. Browser cases and cloud connectivity are separate work; HTTP readiness does not establish rendered browser behavior.

## Requirements and installation

Use Docker Engine with Compose v2 or later, Linux containers, Bash, Git and Python 3.12 or later on the host. On Windows use Git Bash (set `PYTHON=python` if needed) or WSL with Docker integration. Run from a clean source checkout and keep the same source revision for a verification scope.

```bash
export ODOO_E2E_STATE_DIR="$HOME/.local/state/odoo-e2e"
bash tests/E2E/scripts/install-odoo.sh install
bash tests/E2E/scripts/install-odoo.sh status
```

Port 18069 binds only to IPv4 and IPv6 loopback (127.0.0.1 and ::1). Set `ODOO_E2E_HTTP_PORT` before first installation to select another unused port. The fixed Compose project `odoo-e2e-local` owns a dedicated internal database network, a separate app network for loopback HTTP, and named PostgreSQL and filestore volumes; PostgreSQL has no host port. Run one installer operation at a time. Do not share this project/state directory with another checkout or deployment.

Python 3.12 and PostgreSQL 16 base images are pinned by digest. Python dependencies follow the checked-out `requirements.txt`; retain image identity and `pip freeze` evidence for exact reproduction because some upstream dependencies and system packages are not fully locked. PDF generation and RTL tooling are outside this initial English-language scope.

The host creates private random credentials in `ODOO_E2E_STATE_DIR/bootstrap.json`, plus generated config and PostgreSQL initialization files. Keep this directory outside the repository, contribution, artifacts, cloud inputs and logs. Do not print its contents. The `admin_password` is for setup; `runner_password` belongs to login `e2e.runner`. Repeat installation preserves these credentials, the existing database and fixtures. Configuration drift fails rather than overwriting an unknown profile. The application database role is not a PostgreSQL superuser and cannot create roles.

Database initialization uses Odoo's supported database creation implementation, followed by `odoo-bin module install crm sale_management`. The auto-installed `sale_crm` module is checked explicitly. Demo data is disabled. The initial company is US/USD; the dedicated Sales Manager user uses en_US/UTC. A named service fixture has unit price 10 and no sales/purchase taxes. Fixtures are created only when absent; repeat installation does not overwrite user edits. Each future write journey must create uniquely named records and clean them up rather than depending on transient demo data.

## Lifecycle

```bash
bash tests/E2E/scripts/install-odoo.sh restart
bash tests/E2E/scripts/install-odoo.sh logs
bash tests/E2E/scripts/install-odoo.sh stop
bash tests/E2E/scripts/install-odoo.sh reset --confirm-reset
```

`restart` preserves database, filestore, credentials and fixtures. `stop` stops only this Compose project's services. Reset explicitly removes this project's two data volumes and network, then reinstalls a fresh database and fixtures. It clears all database records, sessions and stored attachments; it preserves the external state directory/credentials and built images. Back up any valued local data before using reset. No shared service, other Compose project or public deployment is managed.

The status probes check host-loopback HTTP access, database connectivity, required installed modules, fixture identities, non-superuser role and a login form over HTTP. Use logs for failures. Source SHA is an image label; record the harness hashes and image ID alongside it, since local edits are not described by HEAD alone. No testRigor credentials or service calls are needed for this environment.

The app also joins a bridge network so Docker can publish its loopback port; it can initiate outbound connections. PostgreSQL remains only on the internal network. The host-side probe is required because container health alone does not establish host access.

## Browser coverage and verified status

Eight file-based testRigor cases use nine reusable rules. Each case creates nonce-named customers, opportunities and quotations through the UI, verifies saved values after reload, and removes its records. Confirmed orders are cancelled before deletion. Fresh disposable synthetic logins are used for cloud execution; never upload the fixture runner's bootstrap credentials.

| Case | Behavior checked |
| --- | --- |
| TC-01 | Quotation created from a CRM opportunity retains customer, amount, origin and opportunity link. |
| TC-02 | An unlinked opportunity can create a customer through the quotation wizard. |
| TC-03 | Existing-customer selection is required, followed by a successful quotation control. |
| TC-04 | Confirming a quotation updates expected revenue and exposes the order through CRM. |
| TC-05 | Multiple quotations stay scoped to their own opportunity, including an edited quantity. |
| TC-06 | Confirmed-order totals aggregate while expected revenue is not reduced by a smaller subsequent order. |
| TC-07 | Cancelling, resetting and reconfirming the same order changes classification without double counting. |
| TC-08 | Merging two owned opportunities preserves both quotation links and historical origins. |

All eight complete cases passed individually. Three consecutive unchanged full eight-case runs then passed with fresh matching JUnit reports (8 tests, zero failures/errors/skips), exact case/flow results and zero owned business records after UI cleanup. The current proof includes the fresh-session login setup; older successful runs before that correction are historical only. See [VALIDATION.md](VALIDATION.md) for run identities and limits.

The complete authoritative root run also passed. Independent readback matched all eight saved case bodies, nine rule bodies, labels and applicable metadata. Exported settings were unchanged and runtime credentials were not persisted. Disposable accounts were retired and old logins rejected. Earlier failed discoveries and runs were retained and diagnosed; the final proof does not erase those failures.

The verified application source is `028325586f9ba6b6b4106559515ac3a40601cbdb`, with local image `sha256:b7d9360f5db06dd64e42c4c683a9149bdacba78e276f2d9b4a015343959e78e5`. CLI 3.0.0 on Node 22.15.0 used a tunnel to `http://localhost:18069/web/login`. Local deployment files now include the same dual-loopback mapping used during verification. Existing verified containers were not restarted during CI preparation.

## Opt-in CI proposal

See [CI.md](CI.md) and [.github/workflows/e2e-tests.yml](../../.github/workflows/e2e-tests.yml). The workflow is a locally prepared manual/default-branch advisory proposal, with a dedicated-suite gate, pinned tools, private disposable credentials, exact JUnit checks and ephemeral cleanup. Hosted CI has not run. Remote secrets, variables, publication and activation remain pending authorization.

Historical authoring and discovery notes remain in [PHASE-3-DRAFT.md](PHASE-3-DRAFT.md), [PHASE-4-PLAN.md](PHASE-4-PLAN.md), [TC-05-07-DESIGN.md](TC-05-07-DESIGN.md) and [TC-08-DESIGN.md](TC-08-DESIGN.md).
