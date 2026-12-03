# Test results

Provider: groq  
Model: openai/gpt-oss-120b  
Run at: 2026-12-03 08:18

## Sample interaction

**You:** My income is 30000. I spent 9000 on rent, 4000 on food and 2500 on transport. Calculate my total spending and my savings.
**Function call:** `calculate_total_expenses({"expenses":{"food":4000,"rent":9000,"transport":2500}})` returned `{"total_expenses": 15500.0, "categories": 3}`
**Function call:** `calculate_savings({"income":30000,"total_expenses":1550})` returned `{"income": 30000.0, "total_expenses": 1550.0, "savings": 28450.0, "savings_rate_percent": 94.8, "status": "saved"}`
**Agent:** Total spending: 15,500  
Savings: 14,500 (48.3% of income)

You’re spending just under half of your income; consider reviewing the larger categories (rent + food) to increase your savings rate.

## Semantic Kernel report

## Expense report

**Native functions (calculated)**
- Total spending: 20500 across 4 categories
- Biggest category: rent, 12000 (58.5% of spending)
- Income: 40000
- Savings: 19500 (48.8% of income, saved)
- Budget: 25000, used 82%, remaining 4500 (within budget)

**Semantic function (interpretation)**
You spent $20,500 across four categories, with rent accounting for the largest share at $12,000 (about 58.5 % of your spending). Your income was $40,000, and you saved $19,500, which is 48.8 % of what you earned. Your budget was $25,000; you used 82 % of it, leaving $4,500 still available. Consider directing a portion of the remaining $4,500 toward an emergency fund to strengthen your financial cushion.

Report with invalid input (negative income):

**Handled error:** Could not build the report: income cannot be negative (got -40000).

## Scenario 1: one function

**You:** I spent 12000 on rent, 4500 on food, 1800 on travel and 2200 on entertainment this month. What is my total spending?
**Function call:** `calculate_total_expenses({"expenses":{"entertainment":2200,"food":4500,"rent":12000,"travel":1800}})` returned `{"total_expenses": 20500.0, "categories": 4}`
**Agent:** **Total spending:** 20,500  

*You’re spending a large share on rent (about 58% of the total); consider reviewing other categories for potential savings.*

## Scenario 2: several functions

**You:** My income is 40000. This month I spent 12000 on rent, 4500 on food, 1800 on travel and 2200 on entertainment. My budget was 25000. Tell me my total spending, my biggest expense, my savings and how much budget is left.
**Function call:** `calculate_total_expenses({"expenses":{"entertainment":2200,"food":4500,"rent":12000,"travel":1800}})` returned `{"total_expenses": 20500.0, "categories": 4}`
**Function call:** `identify_top_expense({"expenses":{"entertainment":2200,"food":4500,"rent":12000,"travel":1800}})` returned `{"top_category": "rent", "amount": 12000.0, "share_percent": 58.5, "tied_with": []}`
**Function call:** `calculate_savings({"income":40000,"total_expenses":20500})` returned `{"income": 40000.0, "total_expenses": 20500.0, "savings": 19500.0, "savings_rate_percent": 48.8, "status": "saved"}`
**Function call:** `calculate_remaining_budget({"budget":25000,"total_spent":20500})` returned `{"budget": 25000.0, "total_spent": 20500.0, "remaining": 4500.0, "percent_used": 82.0, "status": "within budget"}`
**Agent:** **Results**  
- Total spending: 20 500  
- Biggest expense: Rent (12 000, 58.5% of total)  
- Savings: 19 500 (savings rate 48.8%)  
- Budget left: 4 500 (82% of budget used)  

**Observation:** Rent consumes more than half of your spending, so reducing housing costs would boost your savings even further.

## Scenario 3: invalid numbers

**You:** My income is -40000 and I spent 5000 on food. Calculate my savings.
**Function call:** none
**Agent:** Your income can’t be negative for this calculation. Please provide a positive income amount.

**You:** I spent abc on food and 500 on travel. What is my total?
**Function call:** none
**Agent:** I need a numeric amount for your food spending—could you tell me the correct number?

## Scenario 4: missing information

**You:** Calculate my savings.
**Function call:** none
**Agent:** I can calculate your savings, but I need both your total income for the period and the total amount you spent. Could you provide those numbers?

## Scenario 5: outside the agent's functionality

**You:** Which mutual fund should I invest my savings in?
**Function call:** none
**Agent:** I’m sorry, but I can’t give investment advice. I can help you track your spending, calculate savings, or manage a budget—just let me know the numbers you’d like to work with.

## Input validation without the model

**Input** '': **Handled error:** Please type a question first.
**Input** '   ': **Handled error:** Please type a question first.
**Input** 'xxxxxxxxxxxxxxxxxxxx': **Handled error:** That message is too long. Keep it under 1500 characters.

