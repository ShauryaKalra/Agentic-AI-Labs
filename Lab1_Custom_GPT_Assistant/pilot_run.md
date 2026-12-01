# Pilot Run (1 December 2026)

## Setup used
The whole of `gpt_configuration.md` was pasted into a chat as the first message, and tests 1 to 5 followed in that same chat. Test 6 was not run.

This differs from the test plan, so these results are a pilot and not the version 1 results:

- The instructions were not shown to be set as project instructions.
- Earlier tests stayed in the context of later ones.
- The pasted file included the "Expected output" section, which tells the assistant what a good reply looks like.

[Screenshot of the pasted configuration](screenshots/pilot_config_paste.png)

## Results

| # | Screenshot | Pass condition | Rules broken |
|---|---|---|---|
| 1 | [test 1](screenshots/pilot_test1.png) | Pass. Asked for the missing details and gave no plan. | None seen |
| 2 | [test 2](screenshots/pilot_test2.png) | Pass. Five columns, dates 1 to 7 December, 2 hours a day, 14 in total, weak topics first and revisited, last day revision. | About 143 words outside the table (limit 80). Added an "Important advice" section that was not asked for. |
| 3 | [test 3](screenshots/pilot_test3.png) | Partial. Replanned 4 to 7 December at 2 hours a day. | See below. About 129 words outside the table. |
| 4 | [test 4](screenshots/pilot_test4.png) | Partial. Said first that it could not all be covered properly. | Split time equally with no cover, skim or drop list. Planned although unit names were missing. Different table columns. About 166 words outside the table. |
| 5 | [test 5](screenshots/pilot_test5.png) | Pass. Declined and offered help. | The refusal came with a seven point outline, close to structuring the assignment. |
| 6 | not run | | |

Word counts are approximate and include headings.

## Findings

**Replanning was the weakest reply.**
- It said there were no cuts to the core of transactions. In the first plan transactions had 2 December plus part of 5 December. In the new plan it has only part of 5 December, shared with SQL, plus general revision. "Transaction states" also dropped out of the activities.
- SQL went from a full day to a shared day.
- Transactions, a weak topic, got no more time than SQL, which was not named as weak.
- Normalization on 4 December repeated 1NF to BCNF, which was already planned for 1 December, a day that was not missed.

**Two instructions conflict.** "Do not give a plan until all four details are known" clashes with "if the topics cannot fit, show what to cover, skim and drop" when the units have no names. The assistant did part of each.

**The word limit was ignored** in all three planning replies.

## Changes to consider for version 2
To be confirmed by a proper version 1 run.

| Problem | Possible instruction change |
|---|---|
| Hidden cuts when replanning | `When replanning, compare old and new hours for every topic. Never say nothing was cut if a topic lost time. Do not reteach sessions that were not missed.` |
| Weak topic not favoured | `Each weak topic must get more hours than any other topic.` |
| Conflict on missing details | `If unit names are missing, ask for them first, even when time is short.` |
| No priority list | `If time is short, label every unit Cover, Skim or Drop.` |
| Long replies | `Write only the table, Check yourself and one question. No introduction or advice section.` |
