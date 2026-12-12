## Week 1 – Building the Core Data‑Engineering Toolkit  

- **Day 1 – SQL GROUP BY fundamentals**  
  *What to study:* GROUP BY syntax, aggregate functions (COUNT, SUM, AVG, MIN, MAX), HAVING clause.  
  *Free resource:* **Khan Academy** – “Intro to SQL: Aggregation” video playlist (free).  
  *Practice task:* Load `sales.csv` (provided below) into an SQLite database and write three queries:  
  1. Total sales amount per `product_id`.  
  2. Average quantity sold per `region`.  
  3. List `product_id`s whose total sales exceed $10,000.

- **Day 2 – GROUP BY with multiple columns & filtering**  
  *What to study:* Grouping by more than one column, using HAVING for post‑aggregation filters, ordering results.  
  *Free resource:* **Mode Analytics** – “SQL Tutorial: GROUP BY & HAVING” (interactive, free).  
  *Practice task:* From the same `sales` table, produce a report of **monthly** total sales per `region` where the month’s total is > $5,000, sorted by month.

- **Day 3 – Intro to Window Functions**  
  *What to study:* Concept of window frames, `OVER()`, `PARTITION BY`, `ROW_NUMBER()`, `RANK()`.  
  *Free resource:* **YouTube** – “SQL Window Functions – Basics” by *Data School* (free).  
  *Practice task:* Write a query that adds a column `row_num` showing the row number of each transaction within its `product_id` partition ordered by `sale_date`.

- **Day 4 – Advanced Window Functions**  
  *What to study:* Cumulative aggregates (`SUM() OVER`), `LAG()` / `LEAD()`, handling NULLs.  
  *Free resource:* **SQLBolt** – “Window Functions” interactive lessons (free).  
  *Practice task:* Create a query that shows, for each transaction, the previous day’s `quantity` (using `LAG`) and a running total of `sales_amount` per `region`.

- **Day 5 – Python + pandas: Getting Started**  
  *What to study:* Installing pandas, `Series` vs `DataFrame`, reading CSV/Excel files, basic indexing.  
  *Free resource:* **pandas documentation** – “10 Minutes to pandas” (free).  
  *Practice task:* Load `sales.csv` into a DataFrame, display the first 5 rows, and print the column data types.

- **Day 6 – Data Cleaning with pandas**  
  *What to study:* Detecting & handling missing values (`isnull`, `fillna`), removing duplicates, type conversion.  
  *Free resource:* **DataCamp** – “Cleaning Data with pandas” (first chapter free).  
  *Practice task:* In the `sales` DataFrame, identify rows with missing `region` values, fill them with “Unknown”, and drop duplicate `transaction_id`s.

- **Day 7 – Data Manipulation & Aggregation in pandas**  
  *What to study:* `groupby`, aggregation (`agg`), merging/joining DataFrames, pivot tables.  
  *Free resource:* **YouTube** – “pandas GroupBy & Merge” by *Corey Schafer* (free).  
  *Practice task:*  
  1. Compute total sales per `product_id`.  
  2. Merge the result with a `products.csv` file (contains `product_id` and `category`).  
  3. Pivot the merged data to show total sales per `category` per `region`.

## Week 2 – Visualisation, Statistics & Communication  

- **Day 8 – Power BI: Connecting & Simple Visuals**  
  *What to study:* Importing CSV/Excel, data model view, creating bar/line charts, slicers.  
  *Free resource:* **Microsoft Learn** – “Get started with Power BI Desktop” (free learning path).  
  *Practice task:* Import the cleaned `sales` DataFrame (exported as CSV) into Power BI, build a dashboard with: total sales by month, sales by region, and a slicer for `product_category`.

- **Day 9 – Power BI: DAX Basics**  
  *What to study:* Calculated columns vs measures, common DAX functions (`SUMX`, `CALCULATE`, `FILTER`).  
  *Free resource:* **SQLBI** – “DAX Basics” article series (free).  
  *Practice task:* Add a DAX measure for **Year‑over‑Year growth** and display it in the dashboard created on Day 8.

- **Day 10 – Tableau: Core Workflow**  
  *What to study:* Connecting to data, creating worksheets, building dashboards, basic calculated fields.  
  *Free resource:* **Tableau Public** – “Free Training Videos” (Intro to Tableau, free).  
  *Practice task:* Replicate the Power BI dashboard in Tableau using the same `sales` CSV, focusing on a stacked bar chart of sales by `category` and a filter for `region`.

- **Day 11 – Descriptive Statistics with Python**  
  *What to study:* Mean, median, variance, standard deviation, quantiles, using `pandas` and `numpy`.  
  *Free resource:* **Khan Academy** – “Statistics and probability” (relevant videos, free).  
  *Practice task:* Compute and print the mean, variance, and standard deviation of `sales_amount` per `region` using pandas.

- **Day 12 – Intro to Hypothesis Testing**  
  *What to study:* Null vs alternative hypothesis, p‑value, t‑test (independent), chi‑square test for categorical data.  
  *Free resource:* **StatQuest** – “Hypothesis Testing” YouTube playlist (free).  
  *Practice task:*  
  1. Test whether the average `sales_amount` differs between two regions (use `scipy.stats.ttest_ind`).  
  2. Perform a chi‑square test to see if `product_category` distribution is independent of `region`.

- **Day 13 – Communicating Data Insights**  
  *What to study:* Structuring a short written report, storytelling with visuals, delivering a 5‑minute oral summary.  
  *Free resource:* **Google’s “Data Storytelling” guide** (PDF, free).  
  *Practice task:* Write a **300‑word** executive summary of the analysis you performed on Days 5‑12, embed two visualizations (one from Power BI, one from Tableau), and record a 2‑minute video explaining the key findings.

- **Day 14 – Mock Interview & Portfolio Review**  
  *What to study:* Common data‑analysis interview questions (SQL, pandas, statistics, BI), portfolio best practices (GitHub README, project screenshots).  
  *Free resource:* **Pramp** – free mock data‑analysis interview platform (free).  
  *Practice task:*  
  1. Complete a 45‑minute mock interview on Pramp (focus on SQL window functions and pandas).  
  2. Review your GitHub repo: add a polished README, include the three projects (SQL queries, pandas cleaning script, Power BI/Tableau dashboard) with screenshots and a brief description.  
  3. Ask a peer or mentor for 5‑minute feedback on your presentation style and portfolio layout.  