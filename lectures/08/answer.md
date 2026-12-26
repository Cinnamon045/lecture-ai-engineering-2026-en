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

- Level (Basic / Implementation / Advanced): Implementation
- What you did:
  - Added a rule, cited_pages_retrieved (shown as "Cited pages"), to check_answer in app/gate.py. It passes only if every (lecture, page) pair cited in the answer is among the pages returned by search.
  - Added extract_cited_pages, because the existing CITATION regex captures only the first page. It also reads lists (p.51, p.52) and ranges (p.51-52).
  - Added 12 test cases to tests/test_gate.py. I used an AI tool to write the code and tests, then ran and checked them myself.
- Results:
  - With only page 52 retrieved, the rule returned True for p.52 and False for p.99. For p.99, the four original rules all passed, so only the new rule caught the invented page.
  - All 42 tests passed. The full gate (run name: new-rule) passed 3 of 3 cases in two separate runs, both with exit code 0.
- Notes or questions:
  - The rule checks that a cited page was retrieved, not that the page supports the claim. That needs LLM-based or human grading.
  - It misses a bare number in a list. "p.52, 99" returned True even though page 99 was not retrieved.
  - Some pages have two numbers. Lecture 2 page 52 is also translated PDF p.75, and the rule compares only the first number, so citing only p.75 returned False.
  - Adding a rule changes the grader, so pass_rate from this run is not strictly comparable with the earlier runs.