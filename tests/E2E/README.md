# CRM and Sales browser tests

Eight testRigor cases exercise user-visible CRM/Sales workflows across opportunity and quotation screens. They complement the native tests in `addons/crm/tests` and `addons/sale_crm/tests`. Nine reusable rules provide login, setup, saved-record checks and cleanup.

| Case | Behavior |
| --- | --- |
| TC-01 | Preserve a quotation's customer, amount, origin and opportunity link after reload. |
| TC-02 | Create a customer when quoting an unlinked opportunity. |
| TC-03 | Require existing-customer selection, then create the quotation successfully. |
| TC-04 | Update expected revenue and expose the order when confirming a quotation. |
| TC-05 | Keep multiple quotations scoped to their opportunity, including an edited quantity. |
| TC-06 | Aggregate confirmed orders without reducing expected revenue for a smaller subsequent order. |
| TC-07 | Cancel, reset and reconfirm the same order without double counting. |
| TC-08 | Preserve both quotation links and historical origins when merging opportunities. |

Each case creates uniquely named records through the UI and checks saved values after reload. Confirmed orders are cancelled before deletion. No invoices or fulfillment records are created. The fixture profile is English/US, UTC and USD, with a tax-free service priced at 10. These cases do not establish other locale, currency or browser compatibility.

## Local environment

Requirements: Docker Engine with Compose v2 and Linux containers, Bash, Git and Python 3.12 or later. Windows users can use WSL or Git Bash with Docker integration; set `PYTHON=python` if needed. Run from the repository root.

```bash
export ODOO_E2E_STATE_DIR="$HOME/.local/state/odoo-e2e"
export SOURCE_SHA="$(git rev-parse HEAD)"
"${PYTHON:-python3}" tests/E2E/scripts/configure.py "$ODOO_E2E_STATE_DIR"
"${PYTHON:-python3}" tests/E2E/scripts/ci-runtime.py permissions
bash tests/E2E/scripts/install-odoo.sh install
bash tests/E2E/scripts/install-odoo.sh status
```

Configuration is generated before installation so different container user IDs can read the three read-only mounted inputs. On POSIX hosts, their parent directory stays mode 0700; mounted bootstrap/config/role-SQL files are 0644 inside that protected directory. Other private inputs stay owner-only. The hosted workflow uses this arrangement.

The installer builds the checked-out source with digest-pinned Python 3.12 and PostgreSQL 16 images, creates an isolated database, and installs `crm`, `sale_management` and `sale_crm` without demo data. Existing credentials and fixtures are preserved; configuration drift fails rather than overwriting them. Dependencies and system packages are not completely locked: record the source SHA, image ID and installed packages for reproduction. PDF and RTL tooling are outside this scope.

HTTP port 18069 binds only to IPv4/IPv6 loopback. Set `ODOO_E2E_HTTP_PORT` before installation to choose another port; hosted browser execution uses 18069. PostgreSQL has no host port. The fixed Compose project `odoo-e2e-local` owns separate database/filestore volumes and an internal database network. Run one operation at a time and keep the state directory exclusive to this checkout. The application can initiate outbound network connections.

Keep `ODOO_E2E_STATE_DIR` outside the repository and artifacts. It contains random setup and fixture credentials; do not print or upload it. Cloud execution uses a separate disposable account, not the fixture runner's bootstrap password. Installation/status probes verify HTTP and database readiness; rendered behavior is established by browser execution.

## Lifecycle

```bash
bash tests/E2E/scripts/install-odoo.sh restart
bash tests/E2E/scripts/install-odoo.sh logs
bash tests/E2E/scripts/install-odoo.sh stop
bash tests/E2E/scripts/install-odoo.sh reset --confirm-reset
```

Restart preserves data; stop affects only this Compose project. Reset removes its database and filestore volumes, then reinstalls the fixtures. It preserves the external credential directory and built images. Back up any valued data before reset.

## Browser execution and verification

Use the manual workflow described in [CI.md](CI.md). It builds the application, creates a disposable account, starts the CLI localhost tunnel, runs all eight cases, validates fresh JUnit and removes the ephemeral deployment. A testRigor account/token and suite are required; the local environment installer makes no testRigor service calls.

[VALIDATION.md](VALIDATION.md) records the three unchanged local-cloud runs, root persistence check, hosted pass, exact original tested revisions and verification limits. Those results apply to the recorded revisions; no native Runbot or independent contribution-review pass is claimed.
