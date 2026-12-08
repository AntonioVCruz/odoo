> Historical design/discovery notes. Current execution status and evidence are in [README.md](README.md) and [VALIDATION.md](VALIDATION.md). Earlier pending/allowance statements below describe their original checkpoint.

# Phase 4: CRM-to-Sales coverage expansion

Status: IN PROGRESS, 2026-12-07. Eight cases strictly syntax-validate with nine unchanged rules. TC-08 seeded discovery allowance closed (clean=False). Final TC-02-08 independent execution, expanded reliability and authoritative root synchronization remain pending.

Application baseline: `028325586f9ba6b6b4106559515ac3a40601cbdb`, branch `master-testrigor-e2e`. TC-01 and its two existing rules remain unchanged. Its Phase 3 result is three consecutive clean single-case runs; this does not establish reliability of an expanded suite.

## Selected coverage

| Case | User outcome and checks | Existing native coverage | Browser value and priority |
|---|---|---|---|
| TC-01 Persist quotation created from CRM opportunity | Existing linked-customer journey: quantity 3, USD 30.00, persisted customer/product/reference/origin/opportunity, reopening and deletion | CRM/Sales model tests and broader CRM tours overlap portions | Retained regression baseline; already proven individually |
| TC-02 Create a customer while converting an unlinked opportunity to a quotation | A uniquely named opportunity has no customer. New Quotation opens the customer-choice wizard. Create a new customer, save a quotation, reload and verify the generated customer and the same opportunity/origin; return through the opportunity and reopen that quotation | `test_crm_lead_convert_quotation.py::test_lead_convert_to_quotation_create` | Exercises wizard rendering, action context, customer assignment and persisted navigation missing from TC-01; first addition |
| TC-03 Require a customer selection when linking an existing customer to a quotation | Create a unique customer and a separate unlinked opportunity. Choose Link to an existing customer, submit with no selection, verify the wizard remains and no quotation form is reached. Then select the owned customer, proceed successfully, save/reload and verify that same customer and opportunity | `test_lead_convert_to_quotation_exist`; the native test directly invokes Python and does not establish browser required-field enforcement | Negative and successful control in one journey; checks the XML required field and many2one selection without a permanently rejecting form passing; second addition |
| TC-04 Update opportunity expected revenue after confirming its quotation | Save expected revenue USD 5.00, create a tax-free USD 30.00 quotation, confirm it and reload. Verify the same reference is a sales order, the opportunity's expected revenue is USD 30.00, and its Orders control shows USD 30.00 and opens that same order | `test_sale_crm.py::test_sale_crm_revenue`; `_update_revenues_from_so` and confirmation override | Cross-module saved financial consequence and order navigation; third addition, conditional on verifying cancellation cleanup |

No fixed suite-size quota applies. The provisional final scope is these four independent cases, one execution each per full-suite run, with no datasets/combinators. Additions can be narrowed or removed if rendered evidence disproves feasibility or value.

## Source-backed behavior and important limits

All source references below are relative to this checkout and describe the pinned baseline, not a fresh upstream claim.

- `addons/sale_crm/models/crm_lead.py`: `action_sale_quotations_new` opens the wizard only without `partner_id`; `action_new_quotation` supplies customer, origin and opportunity context. Quotation and order navigation have different domains.
- `addons/sale_crm/wizard/crm_opportunity_to_quotation.py`: actions are create, exist and nothing. Creation assigns a customer; existing selection assigns the chosen customer. Applying the action returns a quotation action; it does not itself save a sale.order.
- `addons/sale_crm/wizard/crm_opportunity_to_quotation_views.xml`: source labels include Who should be linked to this new Quotation?, Go to Quotation, and Customer. The existing-customer field is required only for the exist action. These are source observations; visible positioning and interaction still require inspection.
- `addons/crm/models/crm_lead.py::_create_customer`: without contact name or email, the generated customer falls back to the opportunity name. TC-02 deliberately leaves both empty, using the unique opportunity name as its expected customer name. Do not assume a separately invented customer name is propagated.
- `addons/sale_crm/models/sale_order.py::action_confirm` calls the opportunity revenue update. `_update_revenues_from_so` raises expected revenue only when untaxed order amount is higher and currency matches the opportunity company. It does not promise that cancellation restores the earlier expected revenue.
- `addons/sale_crm/views/crm_lead_views.xml`: the Orders control displays a monetary total; order count is invisible. TC-04 must not assert a visible count of 1 based on the model field.
- `addons/sale/models/sale_order.py::_unlink_except_draft_or_cancel`: confirmed orders cannot be deleted directly. `action_cancel` also refuses locked orders. `addons/sale/views/sale_order_views.xml` defines the cancellation confirmation and manager-only Unlock. Check the runtime state and rendered controls before authoring this cleanup.

No equivalent tour was found in the pinned sale_crm addon (it has no static tour tree). This is a bounded coverage assessment; it does not prove absence across all Odoo addons or Enterprise configurations. Native tests cited here were read, not executed during this planning checkpoint.

## Independent data and assertions

Every case generates an 18-character nonce and owns its customer, opportunity and sale.order; TC-02's wizard-created customer is owned too. Use the existing USD/en_US/UTC company and read-only tax-free service fixture. TC-02 and TC-03 can use a quantity-1 USD 10.00 line to save a concrete draft; TC-04 uses quantity 3 and USD 30.00. Keep expected amounts explicit and independent of values read back from the UI.

After meaningful actions, assert the specific record, saved field and resulting state. Reload before persistence claims and reopen through the relevant opportunity control. Reuse the proven customer input and Catalog quantity descriptors only in matching rendered contexts. Total and Tracking fields currently use parameterized Vision AI; do not turn these into generic page-presence assertions or describe them as deterministic.

TC-03 must first establish that Customer is empty, submit once, and observe the blocked wizard. A visible field-specific validation signal should be checked if the rendered evidence supports one. Then use the same wizard to complete a valid selection and persist a quotation. A wizard remaining open alone is insufficient for the complete case to pass.

Cleanup order is sale.order, opportunity, then owned customer. Confirmed sales orders require browser cancellation before deletion; handle Unlock only if actually observed and authorized for the disposable Sales Manager. Verify the destination and absence of each exact owned record. Read-only model reconciliation supplements browser cleanup; backend deletion is failure recovery and cannot count as browser cleanup success. Never delete by broad E2E name prefix or remove the shared product/account. TC-03's no-duplicate-customer check requires an exact-name customer search or scoped model reconciliation, not merely a matching quotation label.

## Authoring sequence

1. Preserve the current TC-01/rules/variables hashes and environment profile. Do not refactor proven files solely to prepare this plan.
2. Inspect the new wizard controls and opportunity-without-customer creation path. Source labels are design evidence, not proof of rendered locators. Respect the existing no-local-browser instruction; use a separately scoped cloud discovery only when approved.
3. Author TC-02 first from observed controls, keeping drafts outside runnable globs until ready. Then author TC-03 and TC-04 with their own cleanup. Reuse the existing sign-in and delete rules; extract more rules only after a sequence actually repeats and its assertions remain meaningful.
4. Use stable TC numbers and YAML titles. Give each new case a unique development selector plus an `odoo-phase4` label. Avoid relabeling TC-01 merely for selection: supply the explicit complete file set for later full-suite runs and reconcile the CLI-selected identities. Confirm nested rule resolution.
5. Strictly validate the changed case with all locally supplied rules before any browser execution. Validation is read-only and does not prove rendered behavior.
6. Version only the applicable non-secret settings once compared with the live suite. Proposed retry fields are `maximumNumerOfRetries: 0`, `maximumNumberOfPreviousClickRetries: 0`, and `useParallelCombinator: false`; do not set maximumParallelServers to 1 (previously rejected). Runtime credentials and proxy settings stay outside source.

## Execution and completion gates

The Phase 3 run allowance is closed. Beginning Phase 4 authorizes this local planning work, not a new cloud allowance. Prepare a concrete manifest before requesting execution: exact suite, cases/rules/hashes, selectors and multiplicity, target, source/image, settings, fresh synthetic inputs, potential remote persistence, run cap and stop conditions. Do not invoke old Phase 3 launchers.

For development, use Odoo suite `ou8mujRJKerhx7bqz` and the established `http://localhost:18069/web/login` profile only after checking live state and exclusive ownership. The public suite needs fresh disposable synthetic app credentials outside source; retired Phase 3 credentials must not be reused. Preserve the private dual-loopback Compose override. Do not run base-only Compose up or change image, application, transport or TLS to accommodate a test.

Start with one new journey at a time. Any approved iterative allowance must name its exact scope, stop on unexplained failures, retain artifacts and allow only supported corrections followed by validation. No automatic retries or parallel tests. A failure or execution-input change resets the affected reliability count.

After authoring stabilizes, the complete intended suite needs three consecutive unchanged clean full-scope runs. Record intended and actual case/flow identities, numeric CLI exit, fresh matching JUnit, final remote outcomes, warnings and exact owned cleanup. Historical TC-01 passes cannot fill the four-case suite streak.

Phase 4 completion also requires a separately authorized authoritative root synchronization: complete unfiltered files, explicit replacement permission, scoped restorable backup, no effective branch/commit context, passing run and independent persisted-manifest comparison. If backup or protected-state limits prevent proving the intended match, leave the gate pending. Development success, root synchronization and publication eligibility remain distinct.

## Deferred coverage

- Higher existing revenue and cross-currency confirmation: valid model branches, but defer new currency/pricelist configuration until the basic rendered confirmation journey is proven.
- CRM won/lost, generic contact CRUD and onboarding: existing native browser coverage and lower incremental value for this focused contribution.
- Portal signing/payment, email, invoices, stock fulfillment, role isolation and multi-company: need extra capabilities, roles or setup beyond the verified environment.
- Historical red/green regression demonstrations: optional only when suitable compatible versions and a concrete rendered symptom are established.

No application defect is established by this planning pass. Investigate real observed failures within scope rather than expanding into unrelated fixes.


## Rendered inspection / authoring checkpoint

Three serial seeded cloud discoveries inspected customer creation, existing-customer required validation, and confirmation/revenue/cancellation. The first retained discovery failed after reloading during Catalog return navigation; final shared verification now asserts Order Lines and the expected quotation/total before reload. The other two discoveries passed. These seeded discoveries do not establish independent-case reliability.

Observed required error is Missing required fields. Orders displays USD 30, not the hidden order count. Confirmation changes expected revenue from USD 5 to USD 30; Cancel Order / Yes, cancel order leads to Set to Quotation before deletion. The inspected order was unlocked; no Unlock step is authored. Nonces and all customer/opportunity/order data in the final cases are created via the UI; discovery fixtures are not a final-suite dependency.

TC-01 and existing execution inputs are unchanged. The final authored cases have not run. Strict validation selected four cases without datasets and supplied all five rules, including nested deletion dependencies; every case returned No issues found. New Vision AI predicates, field targeting and full cleanup still need execution evidence. Disposable discovery credentials were retired and exact leftovers cleaned; no root replacement, CI or publication occurred.


## Additional TC-05 / TC-06 / TC-07 drafts

See [TC-05-07-DESIGN.md](TC-05-07-DESIGN.md) for multi-quotation opportunity isolation, multiple confirmed orders with a non-decreasing revenue guard, and cancellation/reset/reconfirmation without double counting. Seven source cases and nine rules now strictly validate. The original four cases and five rules remain unchanged. New list/reset/quantity-edit behavior has not been rendered or executed; three exact discovery candidates are prepared, but the previous cloud allowance is closed and a new scope needs approval. No new run or account/fixture provisioning occurred during this authoring checkpoint.


## TC-05-07 discovery checkpoint - 20261207T182750Z

Approved three serial seeded discoveries completed; clean journeys [7]. See [TC-05-07-DESIGN.md](TC-05-07-DESIGN.md) for actual rendered findings and limits. Account retired and owned records cleaned; existing case inputs preserved. Current strict validation covers seven cases/nine rules. No complete-case execution, new reliability, root replacement, CI or publication occurred.


## TC-08 merge draft

[TC-08-DESIGN.md](TC-08-DESIGN.md) defines merging two owned opportunities without losing their quotation links. Higher-stage A is the expected survivor; B is deleted by the actual wizard default. Both captured quotations must point to A while B's historical Source Document remains B. Eight cases/nine rules strictly validate. TC-08 has not been rendered or executed. A single seeded merge discovery is prepared; prior allowances are closed and new approval is required. Existing TC-01-07 and rule bodies remain unchanged.


## TC-08 discovery checkpoint - 20261207T184813Z

One approved seeded merge discovery completed, clean outcome False. See [TC-08-DESIGN.md](TC-08-DESIGN.md) for actual observations and limitations. Account retired, exact remaining owned records cleaned, old source inputs preserved. Current strict validation covers eight cases/nine rules. No final-case/reliability or root synchronization claim.
