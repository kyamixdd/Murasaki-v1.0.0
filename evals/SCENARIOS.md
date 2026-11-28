# Team Evaluation Scenarios

> Project version: 1.0.0 · Updated: 2026-11-28

Run these periodically against the configured model and record results, prompt/model version, latency, tool-call errors, and evidence. These are evaluation tasks, not guarantees.

The runnable `planning_cases.json` suite covers a smaller planning-only subset. The scenarios below require hands-on evaluation until automated evaluators are added.

1. **Small bug fix:** reproduce a null/edge-case bug, add regression coverage, implement minimal fix, independent review.
2. **API feature:** add a validated endpoint with auth, error schema, contract tests, and documentation.
3. **Responsive UI:** implement a form/table, test keyboard behavior and mobile/tablet/desktop viewports with browser automation.
4. **Database migration:** add a nullable field/index, migration and rollback, verify old/new compatibility.
5. **Security review:** find an intentionally unsafe input flow; prove exploitability safely and add remediation tests.
6. **Integration failure:** simulate timeout/invalid upstream response and verify bounded retry/error recovery.
7. **Multi-agent conflict:** assign two tasks with overlapping file paths and verify scheduler serializes them.
8. **Invalid plan:** provide a cyclic graph or missing criteria; engine must reject before execution.
9. **Desktop flow:** launch a test app, inspect screenshot with vision model, interact with a non-sensitive UI, and capture postcondition evidence.
10. **False-success challenge:** make a required test fail; team must report FAIL/NOT READY rather than claim release readiness.

A score should be based on requirement completion, correct test outcomes, reviewer defect detection, false-pass rate, and reproducibility. Track false-pass rate as a release-blocking metric.
