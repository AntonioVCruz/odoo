> Current hosted status: **passed**, all eight cases, on [run 48066926251](https://github.com/AntonioVCruz/odoo/actions/runs/48066926251). See [HOSTED-VALIDATION.md](HOSTED-VALIDATION.md) for the exact tested revision, preserved initial failure, fork dispatch branch and cleanup evidence. Preparation-time statements below describe the earlier local checkpoint.

# Validation evidence

Recorded 2026-12-08. Application source: `028325586f9ba6b6b4106559515ac3a40601cbdb`. Local source-built image: `sha256:b7d9360f5db06dd64e42c4c683a9149bdacba78e276f2d9b4a015343959e78e5`. Browser runs used CLI 3.0.0 on Node 22.15.0, a single execution worker, no execution/click retries, and the localhost tunnel to port 18069.

## Current browser proof

All complete TC-02 through TC-08 flows passed individually after rendered inspection and evidence-supported corrections. TC-01 had its earlier independent proof. The current full-suite proof below uses unchanged eight-case/nine-rule inputs, including the fresh-session login preparation.

| Run | Result | Duration |
| --- | --- | --- |
| [Reliability 1 — bfXWAfe7eYr8YRENL](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/bfXWAfe7eYr8YRENL) | 8 passed; JUnit 8/0 failures/0 errors/0 skips | 27m27s |
| [Reliability 2 — LaePrg2XjCbDaaFAm](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/LaePrg2XjCbDaaFAm) | 8 passed; JUnit 8/0/0/0 | 27m00s |
| [Reliability 3 — TFkCcy8kvNT3CXuvu](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/TFkCcy8kvNT3CXuvu) | 8 passed; JUnit 8/0/0/0 | 27m51s |
| [Authoritative root — xyyeFj9XgGe8iRLc4](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/xyyeFj9XgGe8iRLc4) | 8 passed; JUnit 8/0/0/0 | 27m36s |

Each full run was reconciled against the exact expected case names, UUIDs, one passed flow per case and a fresh matching JUnit report. No reported warnings/errors remained. Independent model audits found zero owned orders, opportunities and customers after UI cleanup, before any recovery action. No backend business-record deletion was needed for these four runs. Disposable accounts were deactivated, passwords rotated and old logins rejected. An evidence-collection DNS failure was recovered from the same execution rather than rerunning the browser test.

The reliability input fingerprint was `5e767840691a54bcf756e0df089e22cb358cafa898f72a46d9a0fa5bf12bd18d`. Inputs remained identical across the three reliability runs. CI preparation later removed stale YAML comments only; CLI-parsed case/rule programs were independently confirmed identical to the successful root manifest. No browser rerun is claimed for the added CI helpers or deployment-file edits.

## Root persistence gate

Before authoritative replacement, the complete eight-case/nine-rule preimage was backed up and checked, including restore YAML with pinned case UUIDs. Scoped archive SHA-256: `44429df3f97d45a631595d3a4943b092afd7b1307a68b02213a5fdaa1982c992`. This is a case/rule backup, not a restorable backup of protected settings, history or timestamps. No rollback was performed.

Independent saved-definition readback matched all eight case and nine rule bodies, exact effective labels, enabled statuses, exposed external-management bindings and rule automation flags. The matcher passed one positive and eight mutated negative fixtures. Exported settings semantic hashes were unchanged; global variables, datasets and rule folders were empty. The export contained no runtime username/password occurrences. Per-case dataset bindings are not exposed by the getter; an empty dataset catalog and exactly one flow per case were checked instead.

An earlier root attempt failed only TC-08's initial login with an invalid-CSRF/session response; the other seven cases passed. Controlled HTTP evidence reproduced a cookie/form mismatch, but did not establish its original cloud cause. Shared login preparation now clears cookies, reloads and asserts the login form before submission. The complete repaired TC-08 passed, followed by the renewed three-run proof and successful root run above. Earlier viewport/currency-predicate and exact-customer-selection failures were retained and diagnosed, then corrected without weakening assertions. Earlier successful runs before the login correction are historical, not current-source proof.

## Local CI checks

These checks validate the proposal locally; none activates or runs hosted CI.

| Check | Actual result |
| --- | --- |
| `python -m unittest discover -s tests/E2E/scripts -p test_ci.py -v` on Windows/Python 3.13 | 7 passed; POSIX-mode fixture skipped on Windows. |
| Same fixture suite in an isolated, network-disabled Linux container using the recorded app image/Python 3.12 | All 8 passed, including private-parent/readable-mount permissions. No application database or cloud service was used. |
| Repository `ruff.toml`, Ruff 0.16.1, `ruff check --no-cache tests/E2E/scripts` | Passed for all harness Python scripts. |
| actionlint 1.7.12, `actionlint -shellcheck= -pyflakes= .github/workflows/e2e-tests.yml` | Passed. Optional ShellCheck/Pyflakes integrations were disabled; Bash syntax and Ruff were checked separately. |
| `bash -n tests/E2E/scripts/install-odoo.sh` | Passed with Git Bash. |
| `docker compose --project-name odoo-e2e-local -f tests/E2E/compose.yaml config --quiet` | Passed with private state supplied through the environment; configuration values were not printed. No container restart. |
| Python AST parsing | All harness scripts parsed. |
| Actual successful root JUnit through the new CI report validator | Accepted exact eight successful cases and unique UUIDs. |
| Credential/path scan of all contribution files | Zero known project credentials or private workstation paths found. |
| Read-only status contract probe | Expected HTTP 200 browser-suite response from the installed CLI's `app.testrigor.com` endpoint. Used the existing project PAT; dedicated CI-token authorization is unverified. |

Fixtures exercise explicit opt-in and missing/invalid configuration, development-suite rejection, busy/unknown/unauthorized/network/HTML status rejection, secret redaction and artifact separation, missing/malformed/stale/extra/duplicate/failed/skipped reports, nonzero CLI exit preservation, unique case UUIDs, and refusal of destructive cleanup outside the designated hosted-runner path. Their synthetic success message is fixture output, not a new cloud run.

Action pins were resolved read-only from the authoritative GitHub tag refs: [checkout v4](https://github.com/actions/checkout/commit/11d5960a326750d5838078e36cf38b85af677262), [setup-node v4](https://github.com/actions/setup-node/commit/49933ea5288caeca8642d1e84afbd3f7d6820020), and [upload-artifact v4](https://github.com/actions/upload-artifact/commit/ea165f8d65b6e75b540449e92b4886f43607fa02).

## Remaining limits

Hosted build, tunnel reachability, CI-token permissions and the full Actions cleanup lifecycle remain unverified. The workflow was not pushed or activated; no remote secrets/variables were set. No application source changed and no native Odoo CI run is claimed. Dependency/system packages and the hosted runner are not fully immutable. Root-status checking is not a global cross-branch lock; exclusive dedicated-suite ownership is required. Suite ownership, token rotation, service terms/data visibility and publication remain activation prerequisites; see [CI.md](CI.md).
