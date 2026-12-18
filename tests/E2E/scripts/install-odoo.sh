#!/usr/bin/env bash
# Part of Odoo. See LICENSE file for full copyright and licensing details.
set -euo pipefail
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "$script_dir/../../.." && pwd)"
export ODOO_E2E_STATE_DIR="${ODOO_E2E_STATE_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/odoo-e2e}"
if command -v cygpath >/dev/null 2>&1; then
    ODOO_E2E_STATE_DIR="$(cygpath -m "$ODOO_E2E_STATE_DIR")"
fi
export ODOO_E2E_HTTP_PORT="${ODOO_E2E_HTTP_PORT:-18069}"
export ODOO_E2E_SOURCE_REVISION
ODOO_E2E_SOURCE_REVISION="$(git -C "$repo_dir" rev-parse HEAD)"
project="odoo-e2e-local"
compose=(docker compose --project-name "$project" -f "$repo_dir/tests/E2E/compose.yaml")
python_command="${PYTHON:-python3}"

wait_ready() {
    local attempt
    for attempt in {1..120}; do
        if "${compose[@]}" exec -T app python tests/E2E/scripts/probe.py 2>/dev/null \
            && "$python_command" "$script_dir/probe-host.py" 2>/dev/null; then
            return 0
        fi
        if [[ "$("${compose[@]}" ps --status exited --services app)" == app ]]; then
            echo 'Odoo exited; inspect the logs command.' >&2
            return 1
        fi
        sleep 2
    done
    echo 'Readiness timed out; inspect the logs command.' >&2
    return 1
}

install() {
    "$python_command" "$script_dir/configure.py" "$ODOO_E2E_STATE_DIR"
    "${compose[@]}" build app
    "${compose[@]}" up -d --wait db
    "${compose[@]}" stop app
    "${compose[@]}" run --rm --no-deps -T app python tests/E2E/scripts/provision.py
    "${compose[@]}" up -d app
    wait_ready
    echo "Local source-built Odoo ready at http://127.0.0.1:$ODOO_E2E_HTTP_PORT"
}

case "${1:-install}" in
    install) install ;;
    status) "${compose[@]}" ps; "${compose[@]}" exec -T app python tests/E2E/scripts/probe.py; "$python_command" "$script_dir/probe-host.py" ;;
    logs) "${compose[@]}" logs --no-color --tail 100 app db ;;
    restart) "${compose[@]}" restart app; wait_ready ;;
    stop) "${compose[@]}" stop app db ;;
    reset)
        if [[ "${2:-}" != --confirm-reset ]]; then
            echo 'Reset removes only this environment database and filestore volumes. Use reset --confirm-reset.' >&2
            exit 2
        fi
        "${compose[@]}" down --volumes
        install
        ;;
    *) echo 'Usage: install-odoo.sh {install|status|logs|restart|stop|reset --confirm-reset}' >&2; exit 2 ;;
esac
