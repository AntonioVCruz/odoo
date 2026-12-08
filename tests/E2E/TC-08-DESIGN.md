> Historical design/discovery notes. Current execution status and evidence are in [README.md](README.md) and [VALIDATION.md](VALIDATION.md). Earlier pending/allowance statements below describe their original checkpoint.

# TC-08: preserve quotation links across an opportunity merge

2026-12-07. Source-backed draft; merge selection, stage editing, wizard and post-merge navigation await rendered discovery. No new cloud execution is authorized by Start TC-08. Prior discovery allowances are closed.

## Scope and value

Create one unique owned customer, two nonce-named opportunities A/B and two draft service quotations: A=$10, B=$20. Promote A to Qualified, leave B in New, then merge exactly those two selected opportunities. Verify A survives with the same customer and two quotations; reopen both captured references and verify totals, product, customer and persisted Opportunity linkage to A. B must be absent from the active opportunity list. Delete both drafts, the survivor and the owned customer.

This exercises the CRM list selection/action menu, merge wizard, destructive merge, cross-module one2many reassignment and quotation navigation together. It complements `addons/sale_crm/tests/test_crm_lead_merge.py::test_merge_method_dependencies`, which covers order dependency preservation at model level; this is not an entirely untested business rule. No equivalent browser coverage is claimed absent beyond the bounded source inspection.

## Survivor and deletion semantics

`crm.merge.opportunity.action_merge` calls `_action_merge_to_opportunity`, which calls public `merge_opportunity` with default `auto_unlink=True`. The losing record is deleted, not merely archived. The action returns a Leads merged notification and closes the wizard; it does not explicitly open the survivor form.

`crm.lead._sort_by_confidence_level(reverse=True)` orders by opportunity/activity, type, stage sequence, probability and an ID tie-breaker. Do not infer survivor identity from selection order, creation order or the method's prose about IDs. A Qualified stage sequence 2 outranks B New sequence 1 on the pinned stage data, making A the independent expected survivor without relying on probability/ties. Both must be active, non-won opportunities owned by this case. The case reloads A after stage editing to establish persistence before merging; an optional Save manually click is guarded by the later required persisted-stage assertion.

`sale_crm.crm_lead._merge_get_fields_specific` unions all `order_ids` into the survivor. Therefore the former B quotation's Opportunity field must become A. Its Source Document is historical text (`sale.order.origin`) and should remain B; do not incorrectly expect all visible B text to disappear from the quotation or the merge chatter. Check B absence only in the active opportunity results list, not globally on the survivor form.

## Selection and assertions

- Use the List View accessible caption, explicit row checkboxes to the left of A and B, then Actions / Merge. Source captions are candidates, not rendered locator proof.
- Never use Select all. Before the destructive Merge click, require both exact nonce names and exactly two selected rows; independently check exactly those two rows in the merge dialog. Abort if these cannot be established.
- After Leads merged, reload and assert a results list, A present and B absent. Open A and verify customer, Qualified stage and Quotations count 2; both captured reference rows must be present and no extra quotation row may be accepted.
- Reload each quotation before checking the resulting Opportunity relationship, preserved historical origin, customer/product and independently expected total. Dollar-symbol predicates follow the prior observed UI; USD context remains an environment prerequisite rather than a literal currency-code claim from screenshots.
- Vision AI guards/counts/status/financial fields remain probabilistic. Exact named row selection and fresh isolated synthetic account/fixtures limit the destructive scope; a future run must also inventory the exact owned IDs before merge. No current rendered or reliability claim is made.

## Ownership and cleanup

Only case-owned records may be merged. For final execution all data is created through the UI; there is no dependency on discovery fixtures. Successful UI merge already removes B, so normal cleanup must not try deleting B a second time. Delete draft quotation A, then B, then survivor A and the customer. Confirm destination/absence after deletion. Read-only exact-ID reconciliation must verify no owned losing record, order or customer remains, including inactive records; merely hiding B from the active list is not proof of unlink by itself.

If discovery fails before or after merge, save current exact owned IDs and actual relationships first. Backend recovery removes only that inventory; allow that B may already be gone and both orders may now point to A. Preserve all original fixture/product/account data. Backend recovery is not browser cleanup success.

## Proposed next discovery

One sequential seeded inspect-08 execution on existing Odoo suite `ou8mujRJKerhx7bqz`, same pinned app/image and dual-loopback HTTP profile. A fresh disposable Sales Manager/contact-cleanup account owns exactly one customer, two New opportunities and two draft quotations with origins A/B. The browser promotes A to Qualified, selects only A/B, executes the merge (deleting B), verifies A/two quotes, and checks B quotation's reassigned Opportunity and retained origin after reload.

This tests the new merge controls and the highest-risk cross-module reassignment. It does not execute all final-case UI setup/cleanup or establish reliability. Potential source-backed candidate corrections require retained evidence and strict validation, without adding executions. No retry, root replacement, CI or publication is included. The concrete proposed scope/body/rule hashes and validation results are saved privately; a new explicit grant is required before launch.


## Approved discovery outcome - 20261207T184813Z

One approved seeded discovery completed; clean outcome False; allowance closed. Full independent case execution/reliability remains pending. Disposable account retired and exact owned leftovers removed.

### inspect-08: merge-dialog identity guard stopped before destructive action

Run jwDr7Jtsxd8vjSFif, CLI 1, exact case and flow Failed, JUnit 1/1/0/0. One approved execution used; no retry. Preserve the failed original and do not claim a merge/link-preservation pass.

Reviewed screenshots 18, 25 and 33. A successfully moved to Qualified and retained that stage after reload. List View opened with the two owned rows; explicit row checkboxes selected exactly those rows. Actions / Merge opened the correct Merge Leads/Opportunities dialog, listing two opportunities with stages New and Qualified. These controls have rendered evidence.

The fatal dialog predicate required the full stored nonce-named identities. The dialog's narrow Title column displayed ellipses, so Vision AI correctly declined to verify the hidden timestamp suffix. The count of two was correct; full identity visibility was not established. The final Merge click was never reached. This is a test-data/rendering mismatch, not an established app defect.

Read-only merge-model-audit.json confirms A and B both still exist, A is Qualified, and S00020/S00021 retain their original A/B opportunity IDs, origins and $10/$20 amounts. No merge, losing-record deletion or quotation reassignment occurred. Later post-merge UI assertions remain unexecuted.

Evidence-supported local correction: keep the full-name and exactly-two selection/dialog guards, but generate compact opportunity titles A-<12 hexadecimal characters> and B-<same 12 hexadecimal characters>, using a separate fresh merge nonce. Keep the existing 18-character nonce for the customer. The complete 14-character opportunity identities are intended to fit the observed Title column; that fit still needs rendered verification. Do not weaken identity checks to prefixes or mere row count, and do not merge after a failed guard.

Any future discovery needs a new explicit one-run scope and fresh owned fixtures with compact titles; the current account must be retired and its exact remaining rows cleaned. The current approved allowance is closed after this single failure. No app/layout workaround, additional execution or local browser access is authorized by this source correction.
