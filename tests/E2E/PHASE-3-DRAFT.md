> Historical design/discovery notes. Current execution status and evidence are in [README.md](README.md) and [VALIDATION.md](VALIDATION.md). Earlier pending/allowance statements below describe their original checkpoint.

# Phase 3 CRM quotation journey

Status: Phase3 COMPLETE. Final unchanged clean streak 3/3 after 4 executions in the approved capped loop. Clean run IDs: 9XybMjv3yXcCAfc4q, pjYzGGhyZ4XgSwsYH, FmLpGitfWHLEMsdCp. The allowance is closed.

The single TC-01 creates a unique customer and CRM opportunity, saves a draft quotation through it, adds the seeded tax-free service through Catalog with quantity3, and expects USD30.00. It reloads and checks persisted reference/customer/product/total, verifies Source Document and Opportunity, reopens the same quotation through Quotations, then deletes its quotation, opportunity and customer with destination/absence assertions.

Total-row and Tracking displayed-value predicates use parameterized Vision AI with explicit expected values. Customer and quantity retain field checks. Cleanup uses Actions menu and the observed confirmation dialog. AI inference is probabilistic; reliability evidence requires full unchanged clean runs. Earlier failed DOM-relative locator attempts are retained outside source and do not count.

Working target http://localhost:18069/web/login, loopback-only 127.0.0.1 and ::1. Preserve the private dual-loopback override: base-only Compose up can remove IPv6. App/image/protocol/settings were unchanged. No local browser automation, app workaround or TLS relaxation.

Every counted run has CLI0, fresh matching JUnit1/0/0/0, exact Passed remote case/flow and zero creator-owned journey rows after browser cleanup. The disposable public-input account was retired/rotated at closure; future cloud scopes require fresh synthetic runtime credentials outside source. Never submit bootstrap/API credentials as test data. No authoritative root sync, CI, publication or push. Full evidence is private and external to this checkout. Phase4 coverage planning is next.
