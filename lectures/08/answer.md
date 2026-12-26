# Lecture 08 answers

## Exercise

- STEP 1–3 decisions (pass / fail):
  - STEP 1: The first run failed 1 of 3 cases (lec02-lora). The answer cited "Lecture 02 (slide 52)", a form the citation rule does not recognize. A rerun with no changes passed 3 of 3.
  - STEP 2: Fail. All 3 cases failed the Citation and Expected lecture rules (exit code 1), although all 30 tests passed.
  - STEP 3: Pass. All 3 cases passed after restoring the line (exit code 0).
- Why STEP 2 failed, based on the runs and traces:
  - I deleted the citation instruction from INSTRUCTIONS in app/agent.py, so instructions_sha changed from 28311a20723b to 189ff346c6ad.
  - Compared with the passing STEP 1 run, citation_rate and pass_rate fell from 1.00 to 0.00, while search_error_rate stayed at 0.00.
  - In the no-citation trace for lec02-lora, search_materials returned five Lecture 2 pages (51, 52, 54, 60, 61), each with lecture, page and citation. The answer still had no page citation, so the cause was the missing instruction, not the search.
- Notes or questions:
  - The tests use a fake model with fixed responses, so they could not detect that the citations were gone.
  - The first STEP 1 run shows that a single gate run can fail an unchanged agent. Repeated runs would separate normal variation from a real drop.

## Homework

<!-- Complete one level. -->

- Level (Basic / Implementation / Advanced):
- What you did:
- Results:
- Notes or questions:
