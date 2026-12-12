**14‑Day Study Plan for Riya**  
*Goal: Close high‑priority gaps (SQL GROUP BY & window functions, Python pandas, a BI tool) and build a small portfolio. 4 hrs / day.*

---

## Week 1 – Foundations & Core Skills  

| Day | Topic | What to Study (≈2 hrs) | Free Resource (type) | Small Practice Task (≈1 hr) |
|-----|-------|------------------------|----------------------|------------------------------|
| **Day 1** | **SQL GROUP BY basics** | • Review aggregation functions (COUNT, SUM, AVG, MIN, MAX) <br>• GROUP BY syntax, HAVING clause <br>• Grouping by multiple columns | Interactive tutorial – **SQLZoo** “SELECT FROM” & “GROUP BY” sections | Write queries on the **Chinook** sample database: <br>1. Total sales per artist <br>2. Number of tracks per genre with a HAVING filter > 10 |
| **Day 2** | **SQL window functions – fundamentals** | • ROW_NUMBER, RANK, DENSE_RANK <br>• PARTITION BY vs. ORDER BY <br>• Use‑cases for running totals | Free video series – **YouTube (Corey Schaffer) “SQL Window Functions”** (first 2 videos) | On the Chinook DB, create a query that shows each track’s sales rank within its album using `RANK()` |
| **Day 3** | **Advanced window functions** | • SUM() OVER (ORDER BY … ROWS BETWEEN …) <br>• LAG/LEAD <br>• Percentile & NTILE | Written guide – **Mode Analytics “Window Functions Cheat Sheet”** (PDF) | Compute a running total of invoice amounts per customer and add a column showing the previous invoice amount (LAG) |
| **Day 4** | **Python pandas – data structures** | • Series & DataFrame basics <br>• Importing CSV/Excel <br>• Indexing, slicing, .loc/.iloc | Interactive notebook – **Kaggle “Python Pandas” micro‑course** (first two lessons) | Load a sample CSV (e.g., Titanic dataset) and: <br>• Show first 5 rows <br>• Select passengers aged > 30 and only columns *Name* & *Fare* |
| **Day 5** | **pandas – cleaning & transformation** | • Handling missing values <br>• Data types, `astype` <br>• `apply`, `map`, `replace` <br>• Merging & concatenating | Free article – **Real Python “Pandas Basics”** (sections on cleaning) | Clean the Titanic data: fill missing ages with median, drop rows with missing Embarked, and create a new column “FamilySize” = SibSp + Parch |
| **Day 6** | **pandas – aggregation & grouping** | • `groupby` syntax <br>• Aggregation functions, `agg` with multiple ops <br>• Pivot tables | Video tutorial – **freeCodeCamp “Pandas Tutorial”** (chapter on groupby) | Using the cleaned Titanic data, compute: <br>• Average fare per passenger class <br>• Survival rate per gender and class (multiple aggregations) |
| **Day 7** | **Basic statistics for data analysis** | • Descriptive stats (mean, median, std, IQR) <br>• Correlation & covariance <br>• Intro to hypothesis testing (t‑test) | Free e‑book chapter – **“Think Stats” by Allen B. Downey** (Ch. 2 & 3, PDF) | In Python, calculate summary stats for numeric columns of Titanic, and compute Pearson correlation between Age and Fare |

---

## Week 2 – BI Tool, Integration & Portfolio  

| Day | Topic | What to Study (≈2 hrs) | Free Resource (type) | Small Practice Task (≈1 hr) |
|-----|-------|------------------------|----------------------|------------------------------|
| **Day 8** | **Introduction to Power BI (Desktop, free)** | • Installing Power BI Desktop <br>• Interface tour, loading data <br>• Simple visualizations (bar, line, table) | Official Microsoft **Power BI Guided Learning** – “Get started” module (video + text) | Import the cleaned Titanic CSV, create a report with: <br>• Bar chart of passenger count by class <br>• Card visual showing overall survival rate |
| **Day 9** | **Power BI – data modeling & DAX basics** | • Relationships, star schema <br>• Intro to DAX: calculated columns, measures, `CALCULATE`, `FILTER` | Free PDF – **SQLBI “DAX Basics” cheat sheet** | Add a DAX measure “Survival %” = DIVIDE(SUM(Survived), COUNTROWS(Titanic)) and use it in a slicer by gender |
| **Day 10** | **Power BI – advanced visuals & storytelling** | • Drill‑through, tooltips, bookmarks <br>• Designing a dashboard layout | YouTube playlist – **Guy in a Cube “Power BI Dashboard Design”** (first 2 videos) | Build a 2‑page dashboard: <br>1. Overview (key KPIs) <br>2. Detailed view with slicers for Class & Age group |
| **Day 11** | **Integrating SQL & pandas with Power BI** | • Using DirectQuery to a SQLite/SQL Server <br>• Exporting pandas DataFrame to CSV for Power BI <br>• Refresh concepts | Blog post – **Radacad “Using Python scripts in Power BI”** (free article) | Write a Python script that runs the window‑function query from Day 3, save result to CSV, then load into Power BI and add a visual of the ranking per album |
| **Day 12** | **Mini‑project: End‑to‑end analysis** | • Define a business question (e.g., “Which passenger segments were most likely to survive?”) <br>• Pull data via SQL, transform with pandas, visualise in Power BI | No new resource – reuse previous ones | Deliverable: a 3‑page Power BI report + a short (≈200‑word) write‑up describing insights and methodology |
| **Day 13** | **Portfolio building & GitHub basics** | • Creating a GitHub repo <br>• Adding Jupyter notebooks, SQL scripts, Power BI .pbix file <br>• Writing a README with project summary | Free tutorial – **GitHub Learning Lab “Introduction to GitHub”** (first lesson) | Publish the Titanic project: <br>• Notebook with pandas analysis <br>• .sql file with window‑function query <br>• Link to Power BI file (or screenshot) |
| **Day 14** | **Mock interview & portfolio review** | • Review common data‑analysis interview questions (SQL, pandas, BI) <br>• Practice explaining the mini‑project <br>• Get feedback on README & visual design | Free mock‑interview sheet – **DataCamp “Data Analyst Interview Questions”** (PDF) | Simulate a 30‑min interview with a friend or mentor: <br>1. Explain GROUP BY & window function use‑cases <br>2. Walk through pandas cleaning steps <br>3. Demo the Power BI dashboard <br>4. Receive feedback and note improvements for the portfolio |

---

### How to Use This Plan
1. **Stick to the 4‑hour daily block** – 2 hrs learning, 1 hr practice, 1 hr review/notes.  
2. **Keep a learning log** (Google Doc or notebook) to capture key take‑aways and any questions.  
3. **After each practice task, commit your code/notebook to the GitHub repo** – this builds the portfolio incrementally.  
4. **Day 14** is your “show‑case” – treat it as a real interview; record yourself if possible to evaluate body language and clarity.

Good luck, Riya! 🎓🚀