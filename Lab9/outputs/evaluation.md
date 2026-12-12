# Task 4: evaluation (chunk_size 800, overlap 100, k 4, similarity)

Model: gemini-3.1-flash-lite

| # | Question | Expected answer | RAG answer | Source cited | Correct? (Y/N) |
|---|---|---|---|---|---|
| 1 | How many books can an undergraduate student borrow from the library at a time? | Two books (postgraduates can borrow four). | Undergraduate students can borrow two books at a time [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | Y |
| 2 | What is the fine for returning a library book late? | Rs. 5 per day. | For all late return of books, a fine of Rs.5/- per day is charged [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | Y |
| 3 | For how many days can a borrowed library book be kept? | 14 days for undergraduates and postgraduates. | The reading time for borrowed books is as follows: * Undergraduate and postgraduate students: 14 days [christ_student_handbook_2022_23.pdf, page 57] * Law students: 7 days [christ_student_handbook_2022_23.pdf, page 57] * MPhil, PhD, and Postdoctoral scholar... | christ_student_handbook_2022_23.pdf p57 | Y |
| 4 | What are the library timings? | Monday to Saturday, 8:00 am to 9:00 pm. | The library circulation timings are from 08.30 am to 08.30 pm, Monday through Saturday [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | N |
| 5 | How early should students report to the hall before an end semester exam? | 15 minutes before the exam starts. | Students must report to the Examination Hall 15 minutes before the commencement of the examinations [christ_ese_instructions_march_2026.pdf, page 1]. | christ_ese_instructions_march_2026.pdf p1 | Y |
| 6 | When is a student not allowed to leave the exam hall? | In the first 45 minutes and the last 15 minutes of the exam. | You are not permitted to leave the Examination Hall during the first 45 minutes and the last 15 minutes of the examination [christ_ese_instructions_march_2026.pdf, page 1]. | christ_ese_instructions_march_2026.pdf p1 | Y |
| 7 | For how many days can MPhil and PhD scholars keep borrowed library books? | 21 days. | MPhil and PhD scholars can borrow books for 21 days only [christ_student_handbook_2022_23.pdf, page 57]. | christ_student_handbook_2022_23.pdf p57 | Y |
| 8 | What is the campus Wi-Fi password? | Not in the documents. | I could not find this in the documents. | none | Y |
| 9 | Which company gave the highest placement package in 2025? | Not in the documents. | I could not find this in the documents. | none | Y |
| 10 | What is on the canteen menu on Friday? | Not in the documents. | I could not find this in the documents. | none | Y |

**Accuracy: 9 / 10** (automatic grading, checked by hand)

## Same questions without RAG

| Question | Expected | LLM only |
|---|---|---|
| How many books can an undergraduate student borrow from the library at a time? | Two books (postgraduates can borrow four). | To give you an accurate answer, I need to know which university or library you are referring to. Library borrowing policies vary significantly depending on the institution. For example: * Large Research Universities: Often allow undergraduates to borrow an... |
| What are the library timings? | Monday to Saturday, 8:00 am to 9:00 pm. | To provide you with the correct library timings, I need a little more information. Could you please tell me: 1. Which library are you referring to? (Name of the library and the city/town) 2. Is it a public library, a university library, or a private institutio... |
