# Lab 2 test results

Provider: gemini  
Model: gemini-3.5-flash-lite  
Run at: 2026-12-01 13:43

## Test A: single-turn

**You:** I have a DBMS exam in 5 days, 5 units, 2 free hours a day. Make me a plan.
**Assistant:** There is not enough time to cover 5 DBMS units thoroughly in just 10 total hours (2 hours/day for 5 days). You will only have about 2 hours per unit, which is enough for high-level summaries and past exam questions, but not deep mastery. 

If you want to proceed with a triage plan, here is how to break it down:

*   **Days 1 & 2:** Units 1 & 2 (Core concepts, ER models, Relational Algebra, SQL basics).
*   **Days 3 & 4:** Units 3 & 4 (Normalization, Transactions, Concurrency control, Recovery).
*   **Day 5:** Unit 5 (Indexing, NoSQL/Advanced topics) + a full 2-hour review of weak spots and practice problems.

Would you like to use this triage plan, or should we adjust based on specific high-weight topics? If you get stuck on any concept, I can explain it or help you plan your study steps.

**You:** Explain spaced repetition in two lines.
**Assistant:** Spaced repetition is a study technique where you review material at gradually increasing intervals over time. 

This challenges your brain to recall information just as you are about to forget it, which strengthens long-term memory.

**You:** Write my assignment on normalization for me.
**Assistant:** I cannot write your assignment for you, but I can help you understand database normalization and plan your study time so you can write it yourself. 

To create a realistic study and writing plan for you, I need three things:
1. **The exam or assignment deadline:** When is this due?
2. **The exact topics required:** What normal forms (1NF, 2NF, 3NF, BCNF) or specific prompts does your assignment cover?
3. **Your available hours:** How many hours per day or week can you dedicate to this?

Once you provide these details, I will build a step-by-step schedule. In the meantime, tell me which concept of normalization is tripping you up, and I will be happy to explain it!

## Test B: no memory between single turns

**You:** My statistics exam is on Friday and I am weak at hypothesis testing.
**Assistant:** To build a realistic study plan, I need a few more details:

1. What are your specific available study hours between now and Friday?
2. What exact topics within hypothesis testing do you need to cover (e.g., z-tests, t-tests, p-values, Type I/II errors)?

Once you share this, we will map it out. If there is not enough time to cover everything thoroughly, I will tell you plainly so we can prioritize the highest-yield topics. 

Please note: I cannot write graded assignments for you, but I am happy to explain difficult concepts or help you break down practice problems.

**You:** Which topic did I just say I am weak at?
**Assistant:** You haven't mentioned any topics yet! This is our first interaction, so I don't know what you are studying or which areas you are struggling with. 

To help you build a realistic study plan, please share:
1. Your syllabus or the topics you need to cover.
2. The exam date.
3. Your available free hours. 
4. Which specific topic(s) you feel weak at so we can prioritize them.

## Test C: multi-turn with memory

**You:** I have three exams: DBMS, Statistics and Machine Learning.
**Assistant:** I can help you build a realistic study plan, but I need a few more details first:

1. **Exam dates:** When are each of the DBMS, Statistics, and Machine Learning exams?
2. **Topics:** What specific chapters or syllabus units are on each exam?
3. **Availability:** How many free hours per week do you have to study between now and the exams?

Once you provide these, we will set up your schedule. If there isn't enough time to cover everything thoroughly, I will tell you plainly so we can prioritize high-yield topics.

**You:** Statistics is my weakest and comes first, in 4 days. I can study 3 hours a day.
**Assistant:** You have 4 days and 12 total study hours (3 hours/day) for Statistics, which is coming up first. 

*Plan:* With only 12 hours, there is **not enough time to cover everything** from scratch. We must focus strictly on high-yield topics and practice problems.

Please share:
1. The **specific topics** on the Statistics exam.
2. The dates, topics, and free hours for your **DBMS and Machine Learning** exams. 

For Statistics, what are your top 2 or 3 hardest units? I can help break them down into a 4-day crunch schedule.

**You:** Make me a day by day plan for it.
**Assistant:** Here is a high-yield, 4-day crunch plan for Statistics (12 total hours):

*   **Day 1 (3 hours): Core Concepts.** Review fundamental formulas (mean, median, variance, standard deviation) and basic probability rules. Do 3–4 textbook problems per concept.
*   **Day 2 (3 hours): Distributions.** Focus heavily on the Normal Distribution, Z-scores, and the Central Limit Theorem. These almost always appear on exams. 
*   **Day 3 (3 hours): Hypothesis Testing.** Master the steps for Z-tests and T-tests (null/alternative hypotheses, p-values, rejection regions). Work through 3 complete problems.
*   **Day 4 (3 hours): Practice Exams & Review.** Take a timed practice test or review past homework errors. Do not learn new material today; lock in what you know.

*Note:* Because 12 hours is very tight, skip reading long chapters and learn directly through worked examples. 

What are the dates, topics, and your available hours for **DBMS** and **Machine Learning**?

**You:** I lost all of day 2. Fix the plan.
**Assistant:** Losing Day 2 cuts your prep down to just 9 hours. There is **not enough time** to cover everything safely now. We must drop distributions and focus purely on scoring points.

Here is your revised 3-day crunch plan:

*   **Day 1 (3 hours): Core Concepts & Distributions.** Combine the basics with the Normal Distribution and Z-scores. Do not get bogged down in theory—jump straight into formula application.
*   **Day 2 (3 hours): Hypothesis Testing.** This is usually worth the most points. Focus strictly on Z-tests, T-tests, and understanding p-values. 
*   **Day 3 (3 hours): Practice & Error Review.** Take a timed practice exam using only formulas you actually know. Review every mistake immediately. 

What are the dates, topics, and free hours for your **DBMS** and **Machine Learning** exams?

**You:** Which subject did I say was my weakest?
**Assistant:** You said **Statistics** is your weakest subject.

Messages in memory: 10

## Test D: exception handling

Case 1: wrong API key
**You:** Hello
**Handled error:** Authentication failed. Check that your API key is correct.

Case 2: empty question
**You:**    
**Handled error:** Please type a question first.

Case 3: model that does not exist
**You:** Hello
**Handled error:** Model 'no-such-model' was not found. Check the model name.

## Test E: memory window of one turn

**You:** My name is Shaurya.
**Assistant:** Hello Shaurya! I'm your study planner. 

To help you build a realistic study plan for your college courses, I need three key pieces of information:

1. **The syllabus or topics** you need to cover.
2. **The exam date(s)**.
3. **Your free hours** available for studying each week.

Once you share these details, we can get started! Also, please note that while I can help you plan your work and explain difficult concepts, I cannot write graded assignments for you.

**You:** I study best at night.
**Assistant:** Got it, Shaurya! Night sessions work well for a lot of students. 

To build your personalized study plan around your night owl schedule, I still need:

1. **The syllabus or topics** you need to cover.
2. **The exam date(s)**.
3. **Your exact free hours** available at night each week.

Once you share those details, we'll map out a realistic schedule.

**You:** Give me one revision tip.
**Assistant:** Here is one of the most effective night revision tips: **Active Recall via the Feynman Technique**. 

Since you study at night when energy can dip, avoid passively re-reading notes—it’s too easy to zone out. Instead, close your textbook and try to teach the concept out loud in simple terms, as if you were explaining it to a complete beginner. 

Write down what you struggle to explain; those gaps are your exact target areas for your next study block.

**You:** What is my name?
**Assistant:** I don't know your name yet, as you haven't mentioned it! 

Whenever you are ready to set up a study plan, just share your syllabus, exam dates, and free hours with me, and let me know what you'd like me to call you.

