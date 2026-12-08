# Lab 5 Reflective Learning

## Why did you choose this application?
As a student I can judge whether a lesson and a quiz are actually right, so I could check the agents' work instead of trusting it. Teaching, testing and reviewing are also clearly separate jobs, which suits separate agents.

## Why use several agents instead of one prompt?
Each agent has a short, focused instruction, and the review is a separate step that can send work back. With one prompt there is no point where the output is challenged. The cost is more tokens, because every agent reads the whole conversation.

## How do the agents communicate?
Through an AutoGen `SelectorGroupChat`: one shared message history. A speaker rule written in code picks who goes next from the last message, and the Evaluator's verdict line decides whether work goes back to the Tutor or the Quiz_Generator.

## How did you stop the conversation from running forever?
Three conditions: approval by the Evaluator, a `NEED_INFO:` reply from the Tutor, and a limit of 10 messages. The limit mattered: with my first instructions the Evaluator kept asking for extras and only the limit ended the chat.

## What challenges did you face and how did you handle them?
- The Quiz_Generator once repeated the lesson instead of writing a quiz, after the lesson was revised. I told it to reply with the quiz only.
- The Evaluator kept finding new optional improvements. I limited it to errors and missed requirements.
- It approved a wrong p-value and a question with three correct answers. I made it check every option separately, which caught an ambiguous question in a later run.
- It still approved a wrong p-value calculation afterwards. Instructions alone did not solve this.

## What did you learn about agent evaluation?
An agent saying "all calculations are correct" is not evidence that they are. The reviewer uses the same model as the writer and can share its mistakes. Testing has to include reading the output and checking the numbers myself.

## What would you improve?
Give the Evaluator a tool that runs Python so it can compute numbers instead of estimating them, try a different or stronger model for the reviewer, save past sessions so the quiz can adapt to the student's weak areas, and add a simple web interface.
