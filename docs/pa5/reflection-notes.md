# Notes for the reflective report

This is not the report. The course rules do not allow an AI tool to write a whole report, and only the members know their own experience. It lists facts from the repository that the report can use, and questions to answer. Write the report as `docs/management/reflective_report.md`, then delete this file.

## Facts to use as examples

| Topic | Fact | Source |
| --- | --- | --- |
| Challenge | Documents and code drifted apart; points were lost for it in PA2 and PA3 | `docs/management/feedback-lessons.md` |
| Challenge | Start-up migrations blocked sign-in on the hosted app | SCRUM-103, PRs #95 and #98 |
| Challenge | Two versions of the connections feature had to be merged | PRs #119, #121, #122 |
| Went well | A check in CI now refuses outdated PDFs and missing reviewers | `scripts/doccheck.py` |
| Spec Kit benefit | Limits and alternative flows written down could be tested one by one | `docs/test/test_cases.md` |
| Spec Kit limit | Some specs were written after the code (`001`, `013`), so they could not guide it | `specs/001-session-booking/`, `specs/013-reviews-reputation/` |
| AI limit | A generated test accepted 2,000 characters because the code did; the requirement was 1,000 | BUG-06 |
| AI limit | Generated tests used only English data, so Vietnamese file names and requests failed | BUG-07, BUG-09 |

## Questions for the team

1. Which week was the hardest, and what did you change because of it?
2. Name one feature where writing the spec first saved time, and one where it did not.
3. When did an AI tool mislead you, and how did you notice?
4. Which PA would you move, merge or shorten, and why?

## Each member, 3–5 sentences in your own words

1. What did you build or decide yourself?
2. What was the most difficult moment?
3. What can you do now that you could not do in October?
