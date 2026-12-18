# Verification evidence

Results were collected on 2026-12-08. A rewritten Git commit or documentation-only edit does not constitute another execution. The identities below refer to the original tested revisions; the eight browser cases and nine rules remain unchanged. The portable CI gate and suite-configuration revision has local verification only; the recorded hosted pass applies to the earlier harness.

## Hosted CI

[GitHub run 48066926251](https://github.com/AntonioVCruz/odoo/actions/runs/48066926251) passed, including the actual E2E job and every step. Tested source/harness: `549b501e4d26074ab4b3601e5107985b791a6227`, on `master-testrigor-e2e`. The cloud run was [EZ6kkvGE89AkLkScF](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/EZ6kkvGE89AkLkScF), execution branch `ci-48066926251-1`.

The CLI exited 0. Fresh JUnit contained the exact eight cases with zero failures, errors or skips; names, UUIDs, branch, commit and task ID matched the cloud execution. Each case had exactly one passed flow. Independent per-step inspection found no errors or warnings.

Source build, CRM/Sales installation, CI-token authentication and the localhost cloud tunnel worked on Ubuntu 24.04 with Node 22.15.0 and CLI 3.0.0. Image: `sha256:82b0b1a2f967ee160e213b671096be09357f6aee0a5e303f49e5d71b0a1af1d8`. The disposable account was inactive with its password rotated, and owned orders/opportunities/customers were zero after UI cleanup. Artifact upload and ephemeral deployment/private-state removal succeeded. Saved root cases/rules and exposed metadata were independently unchanged; global variables/datasets remained empty.

The earlier [attempt 48065695782](https://github.com/AntonioVCruz/odoo/actions/runs/48065695782) failed before browser dispatch because the idle guard rejected the API's `/suites/` URL shape. Its cleanup succeeded. The corrected URL predicate passed fixtures and a live read-only check before the successful hosted run. The first attempt's green advisory workflow status was not counted as an E2E pass.

## Local-cloud reliability and root synchronization

Application source: `028325586f9ba6b6b4106559515ac3a40601cbdb`. Local image: `sha256:b7d9360f5db06dd64e42c4c683a9149bdacba78e276f2d9b4a015343959e78e5`. The localhost tunnel, one worker and disabled execution/click retries were used.

| Run | Result | Duration |
| --- | --- | --- |
| [Reliability 1: bfXWAfe7eYr8YRENL](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/bfXWAfe7eYr8YRENL) | 8 passed; JUnit 8/0 failures/0 errors/0 skips | 27m27s |
| [Reliability 2: LaePrg2XjCbDaaFAm](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/LaePrg2XjCbDaaFAm) | 8 passed; JUnit 8/0/0/0 | 27m00s |
| [Reliability 3: TFkCcy8kvNT3CXuvu](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/TFkCcy8kvNT3CXuvu) | 8 passed; JUnit 8/0/0/0 | 27m51s |
| [Authoritative root: xyyeFj9XgGe8iRLc4](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/xyyeFj9XgGe8iRLc4) | 8 passed; JUnit 8/0/0/0 | 27m36s |

The three reliability runs used unchanged case/rule, runtime-variable and settings inputs. Each was reconciled against exact case/flow outcomes and fresh JUnit. UI cleanup left zero owned business records before recovery; no backend business-record deletion was needed. Disposable accounts were retired and old logins rejected. A read-only evidence-collection DNS failure was recovered from the same run without another browser execution.

Root synchronization used a verified scoped case/rule preimage backup. Independent readback matched eight case and nine rule bodies, effective labels, enabled flags, exposed external bindings and rule-automation flags. Exported settings semantic hashes were unchanged; global variables, datasets and rule folders were empty, with no runtime credentials found in the export. The matcher passed one positive and eight mutated negative fixtures. Protected settings/history/timestamps are not covered by the restorable case/rule backup; per-case dataset bindings are not exposed by the getter, so empty catalog and single-flow execution were checked instead.

Earlier discovery/run failures were retained and diagnosed. Corrections addressed clipped Tracking fields, displayed currency text, exact existing-customer selection and fresh login-form/session preparation. An earlier root attempt failed only the initial CSRF login; its origin was not established. The complete repaired case and renewed three-run proof above followed. Earlier successful inputs do not substitute for the current proof.

## Local checks

| Check | Result |
| --- | --- |
| Repository `ruff.toml`, Ruff 0.16.1: `ruff check --no-cache tests/E2E/scripts` | Passed. |
| `python -m unittest discover -s tests/E2E/scripts -p test_ci.py -v` | Windows: 8 passed, POSIX-mode fixture skipped. Isolated network-disabled Linux/Python 3.12 container: all 9 passed for the portable CI revision. |
| actionlint 1.7.12: `actionlint -shellcheck= -pyflakes= .github/workflows/e2e-tests.yml` | Passed; optional ShellCheck/Pyflakes integrations disabled. |
| `bash -n tests/E2E/scripts/install-odoo.sh` and `docker compose ... config --quiet` with private environment | Passed; configuration values were not printed. |
| Python AST parsing, Git whitespace, contribution credential/path scans | Passed. |

Fixtures exercise explicit opt-in, configuration/suite rejection, live/invalid status URL shapes, busy/unknown/unauthorized/network/HTML responses, credential redaction, artifact separation, report failures, stale-report rejection, CLI exit preservation, case identity, permissions and destructive-cleanup guards. The new report validator also accepted the actual successful root JUnit. Fixture output does not represent additional cloud runs.

## Limits

This is one hosted pass, not three hosted reliability runs. The current portable default-branch/configuration gate has not been run on hosted CI. No native Odoo Runbot, latest-upstream compatibility, other browser/locale or independent contribution-review pass is claimed. Dependencies and the hosted runner are not completely immutable. Suite concurrency is not a global lock. Ongoing ownership, token rotation, retention and service/data-visibility decisions remain open; see [CI.md](CI.md).
