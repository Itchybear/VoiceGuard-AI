# AI Assistance Audit Log

ChatGPT (GPT-6) was used as a supporting development and learning assistant during the project.

Its contributions included:

Clarifying Python concepts and explaining implementation approaches.

Suggesting edge cases and test scenarios for validating the policy detection logic.

Assisting in interpreting errors and troubleshooting dependency and environment setup issues.

Reviewing documentation for clarity and consistency.

Helping identify potential false positives in keyword-based detection.

## Example of an AI-generated issue found and corrected

The first-pass keyword-matching design for credential requests could confuse a harmful request with a safe warning, e.g. “Never share your password.” A regression test was added for this safe phrase. The credential rule was then refined to account for nearby negation language, and the test suite checks that this warning is not classified as credential harvesting.

Candidate verification: run `pytest -q`, inspect the rule behaviour on additional examples, and update this entry if the observed development history differs. Do not claim a test or correction that you have not personally verified.

## Candidate completion checklist

- [ ] Add every AI tool/model actually used, including coding assistants.
- [ ] Confirm the example issue and correction against the code/test history.
- [ ] Record any additional AI-generated defects and their fixes.
- [ ] Review and understand all submitted code.
