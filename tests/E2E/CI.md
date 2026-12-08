> Current hosted status: **passed**, all eight cases, on [run 48066926251](https://github.com/AntonioVCruz/odoo/actions/runs/48066926251). See [HOSTED-VALIDATION.md](HOSTED-VALIDATION.md) for the exact tested revision, preserved initial failure, fork dispatch branch and cleanup evidence. Preparation-time statements below describe the earlier local checkpoint.

> Hosted-test authorization: the existing Odoo suite may be used only with explicit `use_existing_suite=true` dispatch on AntonioVCruz/odoo. The fork also trusts its published master-testrigor-e2e candidate branch so the tested master source can run without replacing the default 20.0 application source. Dedicated CI remains the recommended ongoing arrangement.

# Opt-in CI preparation

This is a local, reviewable workflow proposal. It has not been pushed, activated or run on a hosted runner. Do not treat local cloud browser evidence as hosted CI proof.

## Repository decisions

| Decision | Choice and reason |
| --- | --- |
| Trigger | Manual dispatch on the repository default branch only, with a false-by-default checkbox and repository opt-in variable. No push, schedule or PR trigger. |
| Trust | The configuration gate runs before checkout and emits only readiness. The application and harness come from the trusted dispatch SHA. No `pull_request_target` or `workflow_run` path. Maintainers must review default-branch code before enabling it. |
| Advisory status | The E2E job uses `continue-on-error`; failures remain visible in the job and evidence and do not block unrelated CI. Maximum job duration: 90 minutes, including build and cleanup. |
| Runtime | Ubuntu 24.04 runner, Node 22.15.0 and testRigor CLI 3.0.0. Actions are pinned to full commits. Odoo is built from the checked-out source using digest-pinned Python/PostgreSQL base images. Dependency/system packages are not completely locked. |
| Reachability | CLI `--localhost` tunnel targets `http://localhost:18069/web/login`; Docker publishes only IPv4 and IPv6 loopback. This path passed locally; Ubuntu hosted-runner reachability remains unverified. |
| Remote suite | A dedicated browser CI suite is required; the development suite ID is explicitly rejected. Configure one execution worker, no datasets, no unrelated cases, and the same browser profile before activation. No suite is created by the workflow. |
| Persistence | Ordinary runs provide an isolated `ci-<run id>-<attempt>` branch and source commit. Cases/rules are additive in that execution branch; runtime synthetic credentials go in a private variables file. No routine authoritative root replacement. Retained branch definitions and remote screenshots/logs need an owner/removal policy. |
| Concurrency | A stable suite-specific repository group disables cancellation of active jobs. GitHub may supersede pending jobs. This is not a cross-repository lock. The read-only root-status check fails closed on active/unknown root status, but does not enumerate activity on other branches and has a race between check and dispatch. Reserve the dedicated suite exclusively for this workflow and coordinate any manual use. |
| Evidence | Fresh eight-case JUnit, CLI exit status, source/harness identity, sanitized CLI/container logs and account closure. Artifacts retained seven days; no private state directory is uploaded. |
| Mount permissions | The host private parent stays mode 0700. Only generated bootstrap/config/role-SQL inputs become 0644 inside that protected parent so different container UIDs can read their direct read-only mounts. PostgreSQL environment and disposable cloud variables stay owner-only. These isolated containers contain no untrusted users. |
| Cleanup | A fresh disposable application account is retired and its password rotated in an always step. Owned-record counts must be zero after UI cleanup. The final step removes only the ephemeral runner deployment/volumes and private state. Abrupt runner loss can prevent always steps; investigate the remote run before dispatching another. |
| Ownership | Maintainer suite owner, CI token custodian/rotation schedule, remote evidence retention, service costs/terms and failure triage are unresolved activation prerequisites. No free-tier or data-privacy promise is made. |

## Activation prerequisites (not performed)

Obtain publication/activation authorization, review the candidate, select a dedicated suite and confirm account/service terms and remote data visibility. Set secret `TESTRIGOR_CI_TOKEN` and variable `TESTRIGOR_SUITE_ID`; set `TESTRIGOR_CI_ENABLED=true` only when ready. The run step maps the secret to `TESTRIGOR_API_KEY`; it is never passed in command arguments or used for MCP. Missing/invalid configuration cleanly skips the execution job.

The suite token must authorize CLI execution and the read-only status endpoint. The status contract follows installed CLI 3.0.0: HTTP 227/228 mean new/running, 200/229/230 are terminal; any other response fails closed. Local status probing used the existing project PAT, so CI-token permissions still need a hosted activation check. A newly empty suite with an unknown status is intentionally refused; an owner must establish a known idle profile first.

The source SHA and harness workflow SHA are recorded separately. The test program remains the eight local YAML files and nine reusable rules. A run fails if JUnit is missing, malformed, has extra/missing/duplicate/non-success cases, or if the CLI fails. The private report is removed before dispatch to prevent stale-report acceptance. Report UUIDs must be present and unique. These checks do not independently fetch cloud per-step evidence; the local reliability/root gates did that separately.

Run the first authorized hosted dispatch manually and review the cloud run, source image, tunnel reachability, cleanup and sanitized artifacts before relying on this workflow. A hosted pass has not been claimed.

## Removal and failures

Set `TESTRIGOR_CI_ENABLED=false` to skip new dispatches. Do not cancel an active run merely to start another: CLI 3.0.0 can cancel previous suite execution. After the active cloud run is terminal, revoke/rotate the CI token, remove the secret/variables and retire the dedicated suite according to its owner policy. Review preserved evidence before changing tests; do not add retries to conceal failures.

The workflow does not alter Odoo's existing native test systems. This browser integration is an advisory addition. Repository code checks and workflow validation are recorded in [VALIDATION.md](VALIDATION.md).
