# Opt-in browser CI

[The workflow](../../.github/workflows/e2e-tests.yml) is manual and advisory. It has no push, schedule or PR trigger. The E2E job uses `continue-on-error`, so inspect its job/step results and JUnit rather than relying on the overall workflow status. The job timeout is 90 minutes.

## Configuration and dispatch

| Type | Name | Value |
| --- | --- | --- |
| Secret | `TESTRIGOR_CI_TOKEN` | Token authorized for CLI execution and the suite's read-only status endpoint. |
| Variable | `TESTRIGOR_SUITE_ID` | Browser suite with one execution worker, no datasets and no unrelated cases. |
| Variable | `TESTRIGOR_CI_ENABLED` | `true` to allow explicitly requested runs. |

The trusted configuration gate runs before checkout and emits only readiness. Missing configuration or an unchecked `run_e2e` input skips E2E. The run step maps the secret to `TESTRIGOR_API_KEY`; credentials are not passed in command arguments or used for MCP.

Dispatch from the repository default branch with `run_e2e` checked. That branch must contain the complete workflow and harness. The same default-branch restriction applies to every repository; there is no personal repository or branch allowlist and no development-suite override.

Repository owners choose the suite through `TESTRIGOR_SUITE_ID`. Use a suite reserved for this workflow and coordinate any manual use. Suite ownership is an operational requirement, not a hard-coded ID check; the workflow does not create suites or change repository settings.

## Execution and data

- Ubuntu 24.04 runs Node 22.15.0 and testRigor CLI 3.0.0. Third-party actions are pinned to full commit SHAs. Docker builds the checked-out application source; dependencies and the hosted runner are not fully immutable.
- The CLI tunnel targets `http://localhost:18069/web/login` over dual loopback bindings. Source and harness SHAs, execution branch, run ID and image identity are recorded. [Hosted validation](VALIDATION.md) confirms this path worked for the recorded revision.
- Eight cases and nine rules are sent to an isolated `ci-<run id>-<attempt>` execution branch. No routine `--explicit-mutations` root replacement occurs. Execution and previous-click retries are disabled.
- Random application credentials and configuration live outside the checkout and uploaded reports. Only a fresh disposable non-administrator login is supplied to the cloud. Remote case definitions, screenshots and logs require an owner and retention policy.
- The private JUnit file is removed before dispatch. A nonzero CLI exit, missing/malformed report, extra/missing/duplicate/non-success cases, or missing/duplicate UUIDs fails the run step. Sanitized JUnit, CLI/container logs, execution metadata and account-closure evidence are uploaded for seven days.

## Concurrency and cleanup

A stable suite-specific repository concurrency group disables cancellation of active jobs; GitHub may supersede pending jobs. This is not a global cross-repository or cross-branch lock. The read-only status check rejects new/running/unknown root status, but does not enumerate activity on other branches and has a check-to-dispatch race. Reserve the suite for this workflow or coordinate other use: CLI 3.0.0 can cancel a previous suite execution.

Always steps retire the disposable account, rotate its password, audit owned records, collect diagnostics, upload evidence and remove only this runner's deployment/volumes/private state. Owned order/opportunity/customer counts must be zero after UI cleanup. Abrupt runner loss can prevent these steps; inspect the remote execution and cleanup before another dispatch.

The status guard follows CLI 3.0.0: HTTP 227/228 is new/running and 200/229/230 is terminal. It also verifies a Chrome desktop suite and an exact-host/suite/run URL, accepting the live API's `/suites/` and CLI's `/test-suites/` routes. Unknown/unauthorized/network responses fail closed. A new suite with an unknown idle status needs owner inspection before use.

## Ownership and removal

Ongoing suite ownership, failure triage, token rotation, costs/service terms and remote data visibility remain maintainer decisions. The successful one-off hosted test does not settle those policies or establish hosted reliability across three runs.

Set `TESTRIGOR_CI_ENABLED=false` to skip new dispatches. Wait for active cloud execution to finish before rotating/revoking the token, removing configuration or retiring the suite. Preserve failure evidence before changing tests; do not add retries to conceal failures.
