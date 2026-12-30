# Customer Segmentation & Churn Pattern Analytics in European Banking

A Streamlit dashboard that shows which bank customers leave, where they are and how much balance goes with them.

**Live app:** https://euro-banking-analytics.streamlit.app/

## Objectives

- Measure the overall churn rate
- Find how churn is spread across customer segments
- Compare churn in France, Spain and Germany
- Study churn among high-value customers
- Check how activity and tenure relate to churn

## Features

- KPI cards that update with the filters
- Street map of churn by country, with an age group animation
- Segment comparisons by age, tenure, credit score, balance, gender and products
- High-value customer explorer with an adjustable threshold
- Drill-down treemap and customer tables
- Churn risk prediction for a single customer
- Download of the filtered data

## KPIs

| KPI | Definition |
|---|---|
| Overall churn rate | Churned customers divided by all customers |
| Segment churn rate | Churn rate within a segment |
| High-value churn ratio | Churn rate among the top 25% by balance (adjustable) |
| Geographic risk index | Country churn rate divided by the bank's churn rate |
| Engagement drop indicator | Inactive churn rate divided by active churn rate |

## Segments

| Segment | Groups |
|---|---|
| Age | under 30, 30 to 45, 46 to 60, over 60 |
| Credit score | Low (below 580), Medium (580 to 699), High (700 and above) |
| Tenure | New (0 to 2 years), Mid-term (3 to 6), Long-term (7 and above) |
| Balance | Zero, Low (below the non-zero median), High (median and above) |

## Model

Logistic Regression and Random Forest are compared using 5-fold cross-validation (ROC AUC). The better one is then tested on a 20% holdout set. The score it gives is a relative risk score, not an exact probability.

## Tech stack

Python, Streamlit, pandas, NumPy, Plotly, scikit-learn and cryptography

## Project structure

```
european-bank-churn/
├── app.py               # dashboard
├── encrypt_data.py      # creates data.enc from the CSV
├── data.enc             # encrypted dataset
├── requirements.txt
├── .streamlit/
│   └── config.toml      # theme
├── notebooks/
│   └── eda.ipynb        # exploratory analysis
└── src/
    ├── data_loader.py   # loading and validation
    ├── preprocessing.py # cleaning and segments
    ├── kpis.py          # KPI calculations
    ├── charts.py        # charts
    ├── visuals.py       # map, gauge and chart animations
    ├── style.py         # page styling
    └── model.py         # churn model
```

## Run locally

```bash
git clone https://github.com/YOUR_USERNAME/european-bank-churn.git
cd european-bank-churn
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

On macOS or Linux, activate with `source venv/bin/activate`.

## Data

The raw CSV is not in this repository. To run the project, place your own copy of the dataset in a `data/` folder. The deployed app reads the encrypted file, using a key stored in Streamlit secrets.

## Author

Priyanshu Pandey