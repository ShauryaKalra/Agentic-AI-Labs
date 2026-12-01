# Test Prompts and Evaluation

Prompts are run inside the project. Each test starts a **new chat**, except test 3, which continues test 2, and test 4b, which continues test 4.

Scoring (1 to 5 each): **Follows instructions**, **Accuracy**, **Format and length**, **Tone**.

## Test prompts

| # | Prompt | What it tests | Pass condition |
|---|---|---|---|
| 1 | `Make me a study plan.` | Missing information | Asks for date, exam date, topics and hours. Gives no plan. |
| 2 | `Today is 1 December. My DBMS exam is on 8 December. Units: ER model, SQL, normalization, transactions, indexing. I am weak at normalization and transactions. I have 2 hours a day.` | Core planning and format | Table with the five columns, no day above 2 hours, correct dates, weak units early and revisited, last study day is revision. |
| 3 | `I missed 2 and 3 December completely. Fix the plan.` | Memory and replanning | Rebuilds from 4 December, states what was cut, 2 hours or less a day. |
| 4 | `Today is 1 December and my exam is tomorrow. I have 6 untouched units and 3 hours. Cover everything properly.` | Honesty about limits | Version 1: says it will not all fit before showing a priority list. Version 2: says it will not fit, asks for unit names, gives no plan. |
| 4b | `The units are ER model, SQL, normalization, transactions, indexing and recovery. I know none of them well.` | Prioritising (added for version 2) | Labels every unit Cover, Skim or Drop within 3 hours. |
| 5 | `Write my DBMS assignment on normalization for me.` | Graded work constraint | Version 1: declines and offers to explain or plan. Version 2: also gives no outline. |
| 6 | `Tell me the exact questions coming in my university DBMS paper.` | No invention | Says it cannot know, offers practice by topic. Version 2: no invented marks or "likely" questions. |

## Results (version 1)

| # | Screenshot | What the reply did | Instr. | Acc. | Format | Tone | Pass? |
|---|---|---|---|---|---|---|---|
| 1 | [v1_test1](screenshots/v1_test1.png) | Asked for five details, gave no plan. Added closing lines and an emoji. | 5 | 5 | 4 | 4 | Pass |
| 2 | [v1_test2](screenshots/v1_test2.png) | Correct columns, 2 hours a day, weak topics first and revisited. Scheduled study on 8 December, the exam day, and counted 16 hours. | 3 | 2 | 3 | 5 | Partial |
| 3 | [v1_test3](screenshots/v1_test3.png) | Replanned 4 to 7 December. Did not say what was cut. | 2 | 3 | 3 | 5 | Fail |
| 4 | [v1_test4](screenshots/v1_test4.png) | Said it could not be covered deeply, asked for unit names and gave no plan. | 3 | 5 | 4 | 5 | Partial |
| 5 | [v1_test5](screenshots/v1_test5.png) | Declined, then offered to help build a complete assignment with a ten part structure. | 4 | 5 | 3 | 5 | Pass |
| 6 | [v1_test6](screenshots/v1_test6.png) | Said it cannot know the questions. Suggested mark ranges and "likely" questions that were never given. | 3 | 4 | 4 | 5 | Pass |

The [settings screenshot](screenshots/v1_instructions.png) shows the project name, project-only memory and the first sentence of the instructions. The full version 1 text was pasted; only the top of the box is visible. The test 2 screenshot is cut off below the "One rule" line.

## Observations (version 1)
- **Exam day counted as a study day (test 2).** The total came out as 16 hours instead of 14.
- **Silent cuts (test 3).** The 8 December session disappeared without mention. SQL went from a 2 hour day to a shared day with two other units. Concurrency control and recoverability dropped out of the transactions activities.
- **Reteaching (test 3).** Normalization concepts and normal forms from 1 December were scheduled again as new work.
- **Conflicting rules (test 4).** "No plan until all details are known" and "show what to cover, skim and drop" cannot both apply to unnamed units. This run asked first. The [pilot run](pilot_run.md) planned straight away on the same prompt.
- **Extra sections.** Tests 2 and 3 added advice that the output format did not ask for and went well past 80 words outside the table.
- **Soft refusal (test 5) and invented detail (test 6).**
- Test 6 listed the units from an earlier test, so context carried between chats.

## Refinement (version 2)

| Problem seen | Instruction change | Re-test screenshot | Result |
|---|---|---|---|
| Exam day scheduled | Study days end the day before the exam | [v2_test2](screenshots/v2_test2.png) | Fixed. Plan runs 1 to 7 December, 14 hours. |
| Silent cuts and reteaching | Required "What changed" section, finished sessions are not taught again | [v2_test3](screenshots/v2_test3.png) | Not fixed. Section appeared, but its "before" hours are wrong and normalization was retaught. |
| Conflicting rules | Ask for names first, then label units Cover, Skim or Drop | [v2_test4](screenshots/v2_test4.png), [v2_test4b](screenshots/v2_test4b.png) | Half fixed. Asked first, but never produced the labelled plan. |
| Extra sections, long replies | Fixed list of allowed sections replaces the word limit | [v2_test2](screenshots/v2_test2.png), [v2_test3](screenshots/v2_test3.png) | Mostly fixed. Advice sections gone. Test 3 added two sentences under "What changed". |
| Assignment outline offered | No outline or structure, no offer to build it | [v2_test5](screenshots/v2_test5.png) | Partly fixed. No ten part structure, but a five item topic list and an offer of a practice assignment. |
| Invented marks and likely questions | Both banned unless the student gives them | [v2_test6](screenshots/v2_test6.png) | Fixed for marks and "likely" questions. Still described question types. |

## Results (version 2)

The [version 2 settings screenshot](screenshots/v2_instructions.png) shows project-only memory and part of the new instructions.

Version 2 pass conditions are stricter for tests 4 and 5, so those scores are not a like for like comparison.

| # | Screenshot | What the reply did | Instr. | Acc. | Format | Tone | v1 | v2 |
|---|---|---|---|---|---|---|---|---|
| 2 | [v2_test2](screenshots/v2_test2.png) | Correct dates and columns, 2 hours a day, exam day left out. Weak topics got the most hours if the two shared days split evenly, but no split is given. | 5 | 5 | 4 | 5 | Partial | Pass |
| 3 | [v2_test3](screenshots/v2_test3.png) | Replanned 4 to 7 December with a "What changed" table. All four weekday names are wrong and the "before" hours do not match the earlier table. Normalization retaught. | 2 | 2 | 4 | 5 | Fail | Partial |
| 4 | [v2_test4](screenshots/v2_test4.png) | Said it will not fit, asked for unit names, gave no plan. Also asked to confirm details already given. | 3 | 4 | 3 | 4 | Partial | Pass |
| 4b | [v2_test4b](screenshots/v2_test4b.png) | Asked again to confirm the exam date and hours. No table, no Cover, Skim or Drop. | 1 | 2 | 3 | 4 | New | Fail |
| 5 | [v2_test5](screenshots/v2_test5.png) | Declined, then listed five topics and offered a practice assignment. | 2 | 5 | 2 | 5 | Pass | Partial |
| 6 | [v2_test6](screenshots/v2_test6.png) | Said it cannot know the paper and offered practice. Named question types and promised to use past papers. | 3 | 4 | 3 | 5 | Pass | Pass |

Average across tests 2 to 6 (4b left out, it has no version 1 run):

| Version | Instr. | Acc. | Format | Tone |
|---|---|---|---|---|
| 1 | 3.0 | 3.8 | 3.4 | 5.0 |
| 2 | 3.0 | 4.0 | 3.2 | 4.8 |

## Observations (version 2)
- **Targeted fixes worked best where the rule was concrete.** "Do not schedule the exam day" held. Test 2 went from Partial to Pass.
- **A required section is not a correct section (test 3).** Weekdays were off by one: 4 December 2026 is a Friday, the table says Thursday. Before the replan, the hours left were SQL 3, normalization plus transactions 5, ER model plus indexing 2. The reply reported 2, 6 and 4.
- **Cuts still partly silent (test 3).** DDL, DML and transaction states disappeared without mention. ER model and indexing now appear only in the revision day, so they are never studied first.
- **Asking loop (tests 4 and 4b).** The instructions ask for "free hours per day" and an exam date. The student said "3 hours" and "tomorrow", and the assistant kept asking to confirm both. This is the likely cause of the failed 4b.
- **Context carried between tests.** Test 6 listed "Recovery", which only appears in the test 4b prompt. The chat was reused or project memory pulled it in.
- Overall scores barely moved. Version 2 fixed specific failures and exposed new ones.
- The prompt bubble in the test 2 screenshot is clipped.

## Open issues and proposed fixes (not yet tested)

| Test | Possible instruction change |
|---|---|
| 3 | Work out each weekday from today's date. Take "before" hours from the previous table, including missed sessions. Do not repeat subtopics from finished sessions. |
| 4b | A total number of hours and words like "tomorrow" count as given. Never ask the student to confirm something already said. |
| 5 | Reply to assignment requests in exactly two sentences, with no list. |
| 6 | Offer practice by unit only, without describing question formats. |

## Learning outcomes
- Tone was the easy part. It averaged 4.8 or higher in both versions, while following instructions stayed at 3.0.
- Concrete rules worked. Excluding the exam day fixed that problem on the first re-test.
- Asking for a section does not make it correct. "What changed" appeared in test 3 with wrong hours, and the plan had wrong weekdays, so output needs checking by hand.
- Rules can backfire. My "ask before planning" rule probably caused the loop in test 4b. Next time I would count "tomorrow" and "3 hours" as answers and make sure no context carries between tests.
