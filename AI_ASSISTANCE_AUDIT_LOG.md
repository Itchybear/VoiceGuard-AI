# AI Assistance Audit Log

This project was developed with AI coding assistance. Record the actual tools and models used during your build; do not list tools you did not use.

| Tool / model | Use |
|---|---|
| ChatGPT (model used in this conversation: GPT-6) | Architecture, code drafting, test design, documentation and review |
| [Add any other tool/model actually used] | [Describe actual use] |

## Example of an AI-generated issue found and corrected

The first-pass keyword-matching design for credential requests could confuse a harmful request with a safe warning, e.g. “Never share your password.” A regression test was added for this safe phrase. The credential rule was then refined to account for nearby negation language, and the test suite checks that this warning is not classified as credential harvesting.

Candidate verification: run `pytest -q`, inspect the rule behaviour on additional examples, and update this entry if the observed development history differs. Do not claim a test or correction that you have not personally verified.

## Candidate completion checklist

- [ ] Add every AI tool/model actually used, including coding assistants.
- [ ] Confirm the example issue and correction against the code/test history.
- [ ] Record any additional AI-generated defects and their fixes.
- [ ] Review and understand all submitted code.
