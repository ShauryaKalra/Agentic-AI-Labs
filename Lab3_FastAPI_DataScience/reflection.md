# Lab 3 Reflection

*Draft written from what was actually built. Read it, change anything that is not how you would say it, and be ready to explain it in the demonstration.*

## Why did you select this particular application?
Student performance is a problem I understand well enough to judge whether the answers make sense. The data has a clear question attached (what drives final marks?), it needs cleaning (missing values and outliers), and it supports a simple model, so one small API could show reading data, analysing it and predicting from it.

## How does your API address a data science problem?
It covers the usual path in miniature. `/students` and `/stats` explore the data, `/quality` checks missing values and outliers, `/correlations` shows which features relate to the target, and `/predict` gives an estimate from a regression model. Each step is an endpoint, so anyone can repeat the analysis without opening a notebook.

## What custom actions did you implement?
- `POST /analyze/marks`: statistics, pass rate, grade bands and a short summary for any list of marks.
- `POST /detect/outliers`: IQR or z-score outlier detection on numbers the user supplies.
- `POST /predict`: final marks from study hours, attendance and previous score, using linear regression fitted with NumPy at startup.

## What is the significance of the OpenAPI specification?
It is a machine readable description of the API: paths, methods, inputs, outputs and error codes. FastAPI builds it from the code, so it never drifts out of date. Swagger UI and ReDoc are generated from it, and other tools can use it to produce client code or tests. It also forced me to be precise about request and response shapes.

## What challenges did you encounter, and how did you resolve them?
- **A weak model.** The first regression had an R squared of only 0.37. I checked the data and found two extreme final marks (12 and 99) that I had planted as outliers. Fitting without them raised R squared to 0.59 and cut the error from 7.8 to 5.1 marks. I excluded them from training, kept them visible in `/quality`, and documented the choice rather than hiding it.
- **Missing values in JSON.** `NaN` is not valid JSON, so rows with missing values would have broken the response. I convert them to `null` and added a test for it.
- **Startup order.** The model is trained when the module loads, and it uses the outlier helper, so that helper had to be defined before the training line. Moving it fixed the `NameError`.

## What improvements would you make in the future?
- Replace the CSV with a database and add endpoints to create and update students.
- Use a proper train and test split, cross validation and a stronger model, and report error on unseen data instead of the training rows.
- Add authentication and rate limiting before exposing it beyond localhost.
- Return model versions and save the trained model instead of refitting at every start.
- Use real, anonymised data instead of synthetic data.
