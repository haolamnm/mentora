# Failures and retests · handoff to the bug report owner

The historical register remains in docs/test/bug_report.md. Use the case and run together to distinguish a product defect from a provider incident.

| Evidence | Case | Relevant record |
| --- | --- | --- |
| quality-1 | NT-01 | BUG-14 |
| quality-1 | NT-06 | BUG-13 |
| quality-1 | NT-09 | BUG-15 |
| run-1 | TC-01-01 | BUG-01 |
| run-1 | TC-01-05 | BUG-02 |
| run-1 | TC-01-14 | BUG-03 |
| run-1 | TC-02-07 | BUG-04 |
| run-1 | TC-03-11 | BUG-05 |
| run-1 | TC-06-05 | BUG-06 |
| run-1 | TC-07-02 | BUG-07 |
| run-1 | TC-07-04 | BUG-08 |
| run-1 | TC-14-07 | BUG-09 |
| run-1 | TC-15-06 | BUG-10 |
| run-3 | TC-01-15 | BUG-11 |
| run-3 | TC-14-13 | BUG-12 |
| run-3 | TC-14-14 | Section 4.2 · external service failure |
| run-4 | TC-14-13 | Section 4.2 · external service failure |
| run-4 | TC-14-14 | Section 4.2 · external service failure |
| run-5 | TC-14-13 | Section 4.2 · external service failure |
| run-5 | TC-14-14 | Section 4.2 · external service failure |
| run-6 | TC-14-13 | Section 4.2 · external service failure |
| run-6 | TC-14-14 | Section 4.2 · external service failure |
| run-7 | TC-14-13 | BUG-16 |
| run-7 | TC-14-14 | BUG-16 |

**Action for the owner.** Cross-reference every 503 row above to an incident with an ID, severity, steps, expected result, actual result and final status. TC-14-14 also failed in run 7 under BUG-16 per section 7. Add the second case ID directly to that bug card. Both live cases passed on run 10.

**New rehearsal defect · TC-01-01.** Enter “AVL trees & rotations before Friday?” before signing in as a new learner. Onboarding step three displayed an empty field. It should have shown the editable question. The legacy callback dropped the query and the form ignored it. Fixed in 6326e94 and retested in run 10. Suggested severity Medium. This is separate from BUG-01, which covered the display name.

**Environment findings.** No open time remained on the hosted calendar. Six times were published, one consumed by rehearsal. Search p95 is still 458 ms against 300 ms. The fresh run did not repeat the December 24 quality suite.
