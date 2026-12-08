> Historical design/discovery notes. Current execution status and evidence are in [README.md](README.md) and [VALIDATION.md](VALIDATION.md). Earlier pending/allowance statements below describe their original checkpoint.

# Phase 4 expansion: TC-05 through TC-07

2026-12-07. Status: source-backed drafts; strict validation results are recorded in the private expansion manifest. New list/reset/quantity-edit behavior has not been rendered or executed. TC-01 through TC-04 and their rules are preserved.

| Case | Independent UI-created data | Required observable result | Cleanup |
|---|---|---|---|
| TC-05 Keep multiple quotations scoped to their opportunity | One nonce-named customer, two opportunities, three drafts (A1/A2/B1; USD 10/20/30) | A's badge/list shows exactly A1/A2, excludes B1; A2 opens with A linkage. B opens its own B1 with B linkage. Sharing the customer prevents customer-level filtering from passing incorrectly. | Delete all three exact captured references, both opportunities, then the owned customer; assert destinations and absence. |
| TC-06 Aggregate confirmed orders without reducing expected revenue | One customer/opportunity, saved revenue USD 5, orders USD 30 followed by USD 20 | First confirmation gives revenue/Orders USD 30. Second gives revenue USD 30 and Orders USD 50. Orders opens the two references, each with its own amount. | Cancel/delete the USD 30 order, check Orders USD 20, then cancel/delete the remaining order and delete the opportunity/customer. |
| TC-07 Reclassify cancelled and reconfirmed orders without double counting | One customer/opportunity and USD 30 draft | Confirmed: Orders USD 30. Cancelled: no Orders button, Quotations count 0, revenue still USD 30. Reset: same reference is a draft, Quotations count 1. Reconfirmed: same reference, Orders USD 30 and Quotations count 0. | Cancel/delete the final confirmed order, then delete the opportunity/customer. |

## Source and prior rendered evidence

- `addons/sale_crm/models/crm_lead.py::_compute_sale_data`: Orders sums confirmed-order totals; quotation count excludes cancelled orders. `_get_lead_sale_order_domain` excludes draft/sent/cancel. Revenue uses `_update_revenues_from_so`, which increases only for a higher untaxed amount in company currency.
- `action_view_sale_quotation` scopes by opportunity and accepts draft/sent/cancel, returning a direct form for one record; `action_view_sale_order` scopes confirmed orders and returns a list for multiple records. TC-05 targets the multi-record branch and cross-opportunity isolation. TC-07 specifically tests the difference between cancelled count and direct-record action.
- `addons/sale/models/sale_order.py::action_draft` permits cancelled/sent orders to return to draft. Cancellation does not promise reversal of expected revenue; the test explicitly expects it to remain USD 30.
- Prior Phase 4 discovery observed quotation reference forms, Catalog quantity input, highlighted Sales Order/Cancelled states, the Orders amount, Cancel Order / Yes, cancel order, and Set to Quotation. It did not click Set to Quotation or inspect a multi-record quotation/order list. Entering a different Catalog quantity is also unexecuted.

All new locators use visible captions and captured references. Financial totals, counts, active status and link fields use parameterized Vision AI where deterministic targeting is not established; those assertions are probabilistic. No CSS/XPath, hard waits, new module, currency configuration, mail/payment/invoice/stock action or application workaround is introduced.

## Rules and verification

Four new rules isolate repeated opportunity creation, independently expected quantity/amount quotation creation, confirmation and cancellation. The existing single-quotation navigation rule is deliberately not reused for multi-record cases, because it assumes opening a direct form. Existing shared rules remain unchanged.

Direct Catalog editing writes the expected integer quantity, blurs with Tab, checks the displayed quantity, verifies the destination before reload, and checks the independently specified total after reload. This must still be proved in rendered discovery.

The provisional full suite is seven cases, nine rules, no datasets and one flow per case. Each new case has its own `odoo-tc05/06/07` label plus `odoo-phase4`. Reconcile actual CLI-selected scope before any run; labels alone are not execution evidence.

## Approval and next work

The last three-run inspection allowance is closed. The instruction Start TC-05, TC-06 and TC-07 authorizes local implementation and read-only validation; no new run or replacement allowance is recorded here.

Prepared discovery candidates inspect only the unresolved paths. Proposed allowance: up to three serial cloud discoveries, one each of inspect-05, inspect-06 and inspect-07, on suite `ou8mujRJKerhx7bqz`, pinned source/image and `http://localhost:18069/web/login`. No automatic retry. They use fresh synthetic disposable app credentials and separately seeded owned records to reach the controls; these are not final independent-case or reliability runs. The exact bodies, rule hashes, selectors, settings and potential branch-input persistence are recorded in the private proposed scope. Grant and preflight must be recorded before launch.

After approved discovery: retain failures/screenshots/CLI exit/JUnit and exact remote identities, make supported local corrections, revalidate affected inputs, retire the disposable user and remove only exact owned leftovers. Then prepare a separate final-case development/reliability allowance. Full-suite reliability, authoritative root replacement, CI and publication remain pending.


## Approved discovery checkpoint - 20261207T182750Z

The user approved the exact three-discovery scope. Exactly three distinct seeded discoveries completed; clean discovery journeys: [7]. Reviews and original failures are retained privately. This does not execute the final independent cases or establish reliability. Seven cases/nine rules strictly revalidated; old TC-01..04 inputs unchanged. Disposable account retired, old login rejected and exact owned leftovers cleaned. Approval is CLOSED.

### inspect-05: partial rendered observations; failed currency-label predicate

Run BEdWNvSG8qXQyyn2B, CLI 1, exact case/flow Failed, JUnit 1/1/0/0. Retain as failed, not a clean discovery.

Reviewed screenshots 14, 19 and 21. Screenshot 14 shows opportunity A's filtered quotation list containing S00014/S00015, exactly two rows, and excluding B's S00016 despite the shared customer. Screenshot 19 shows direct Catalog entry changed quantity to 2 and displays $20.00. Screenshot 21 shows saved quotation S00015 with quantity 2.00 and Total $20.00 after returning to the form.

The combined Order Lines / Total assertion failed because Vision AI interpreted the words USD 20.00 as requiring the literal USD code. Its error explicitly says the numeric $20.00 amount is correct but the code is absent. No application defect is established. Post-reload persistence and the later B direct-form visit were not reached. Direct quantity editing has partial rendered evidence; no full journey pass or reliability claim.

The approved original discovery/rule bodies remain frozen for the remaining independent inspect-06/07 flows. This explained predicate failure does not prevent safely inspecting those distinct paths with their own fixtures and different assertions. No inspect-05 retry is permitted or planned. At scope closure, prepare a source-only correction to new financial predicates matching the actual dollar-symbol display while retaining independent exact numerical expectations and verified USD environment context. Do not change TC-01..04 or claim the corrected predicate was executed.


### inspect-06: first confirmation observed; failed literal currency-code predicate

Run boXLTBK3pdfDMgEfu, CLI 1, exact case/flow Failed, JUnit 1/1/0/0. No retry; preserve the failure.

Reviewed screenshot 25: the opportunity shows Expected Revenue $30.00 and Orders $30.00 after the first order S00017 was confirmed. The USD 20 draft remains unconfirmed. The failure explicitly acknowledges both numerical values match but rejects the words USD because the image only shows the dollar sign. Read-only currency-profile-audit.json separately proves the company and all six orders are USD.

The second confirmation, summed $50 total and two-order list were not reached and remain unverified. No app defect or aggregation success is claimed. The two-order source case still needs full execution.

The same explained display-label mismatch would stop the remaining unexecuted inspect-07 before its reset/reconfirmation controls. Normalize only inspect-07's two monetary AI predicate lines from USD 30.00 to $30.00, preserving every action, independently expected number, selected identity, scope limit and all nine rule bodies. Record the original/new body hashes and exact textual diff, then strictly validate before its one allowed first execution. This is a supported predicate correction within the same approved discovery; it is not an additional run or a retry. The scope's Exact inputs section requires rechecking hashes after changes. Preserve the original approved body alongside the correction record.


### inspect-07: seeded cancellation/reset/reconfirmation discovery passed

Run CAwpEAzPX5pisYcjH, CLI 0, exact single case and flow Passed, JUnit 1/0/0/0, no recorded step errors or warnings. This is one seeded discovery, not a final-case or reliability pass.

Reviewed screenshots 24, 32, 35, 38, 52 and 55. S00019 is Cancelled at $30.00. Its opportunity then has no Orders smart button, Quotations badge 0 and Expected Revenue $30.00. Clicking that zero-count Quotations control reopens the same cancelled reference. Set to Quotation changes that same reference to the Quotation state with its existing service line and $30 total. Reconfirmation yields Orders $30.00, Quotations 0 and Expected Revenue $30.00; Orders reopens the same S00019 in Sales Order state. No duplicated reference or $60 total is observed.

The two monetary predicate lines in this previously unexecuted discovery were normalized from literal USD to the rendered dollar symbol after the explained inspect-05/06 failures. Original body, exact diff, before/after hashes, verified USD company/order profile and fresh strict validation are preserved in remaining-predicate-correction.json. All actions, expected numbers, nine rule bodies and the one-first-execution scope were preserved; no retry or additional execution occurred.

The final independent TC-07 still has UI-created setup, additional draft badge/persistence checks and full browser cleanup that this seeded discovery does not prove. In particular, the intermediate CRM Quotations badge of 1 after reset is source-backed but was not separately revisited in this discovery. Preserve that limitation. The two-order $50 path in TC-06 and the later B direct-form control in TC-05 remain unverified. No application defect is established.
