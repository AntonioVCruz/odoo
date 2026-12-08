# Hosted CI validation

The authorized fork test passed on 2026-12-08.

- GitHub run: [48066926251](https://github.com/AntonioVCruz/odoo/actions/runs/48066926251). The actual E2E job and every step succeeded; this conclusion does not rely solely on the advisory workflow status.
- Tested source and harness commit: `549b501e4d26074ab4b3601e5107985b791a6227`, branch `master-testrigor-e2e`.
- Cloud run: [EZ6kkvGE89AkLkScF](https://app.testrigor.com/test-suites/ou8mujRJKerhx7bqz/runs/EZ6kkvGE89AkLkScF), isolated execution branch `ci-48066926251-1`.
- Eight intended cases, exactly one passed flow each; fresh matching JUnit: 8 tests, 0 failures, 0 errors, 0 skips. CLI exit 0. Independent step review found no errors or warnings.
- Source build, CRM/Sales installation, pinned Node/CLI, localhost cloud tunnel and CI token execution worked on the Ubuntu hosted runner.
- Disposable account inactive with password rotated; owned orders/opportunities/customers all zero after UI cleanup. Sanitized artifacts uploaded and ephemeral deployment/private state removal succeeded.
- Saved root cases/rules and exposed metadata independently matched the pre-run baseline; global variables/datasets remained empty. No authoritative root replacement.
- Hosted image: `sha256:82b0b1a2f967ee160e213b671096be09357f6aee0a5e303f49e5d71b0a1af1d8`.

The earlier [attempt 48065695782](https://github.com/AntonioVCruz/odoo/actions/runs/48065695782) failed before cloud dispatch because the idle guard rejected the API's live `/suites/` URL shape. That failure and successful cleanup were preserved. The corrected exact-host/suite/run URL check accepts both `/suites/` and `/test-suites/`, passed offline fixtures and a live read-only check, then passed the hosted run above.

For this explicitly approved test, the existing Odoo suite was selected through `use_existing_suite=true`. This option defaults to false and is restricted to AntonioVCruz/odoo. Future use must coordinate exclusive suite access; repository concurrency and root-status checks are not a global cross-branch lock. A dedicated suite remains preferable for ongoing CI.

On this fork, select **master-testrigor-e2e** when manually dispatching the workflow. The default **20.0** branch contains only the registration workflow; its application tree was preserved. The candidate branch contains the verified master application source and full harness. No upstream PR, schedule or push trigger was created.

This is one successful hosted verification, not a hosted three-run reliability claim. The three unchanged local-cloud reliability runs and scoped root synchronization remain documented in [VALIDATION.md](VALIDATION.md). Subsequent documentation-only commits are not the tested source identity above. Ongoing ownership, retention, token rotation and service terms remain maintainer decisions.
