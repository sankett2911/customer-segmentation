# Customer Segmentation & CLV Analytics

**🔴 Live Demo → [customer-segmentation.streamlit.app](https://customer-segmentation-axiaamtcicyv9yg4xpzpv8.streamlit.app)**

An RFM (Recency, Frequency, Monetary) customer segmentation and Customer Lifetime Value analytics dashboard analyzing 50,000+ customers across 9 behavioral segments. The same methodology used by Amazon, Shopify, Salesforce, and every major retail and SaaS analytics team.

**Built by Sanket Patil** — [LinkedIn](https://linkedin.com/in/sanketpatil) | [Tableau](https://public.tableau.com/app/profile/sanket.patil1424/vizzes)

---

## Features

- **Overview** — Segment size, revenue by segment, acquisition trends, channel mix
- **RFM Analysis** — R/F/M score distributions, interactive bubble chart, RFM heatmap
- **Customer Segments** — Deep dive each of 9 segments — age breakdown, preferred category, channel preference, spend distribution, transaction trends
- **Cohort Retention** — Month-by-month retention heatmap, average retention curve, cohort revenue over time
- **CLV Explorer** — Predicted CLV by segment, high-value customer list, CLV by region and age group

---

## What is RFM?

- **Recency** — How recently did the customer buy?
- **Frequency** — How often do they buy?
- **Monetary** — How much do they spend in total?

Each customer scores 1–5 on each dimension and gets assigned to one of 9 behavioral segments: Champions, Loyal, Potential Loyal, New Customers, Promising, At Risk, Can't Lose Them, Hibernating, Lost.

---

## Local Setup

```bash
git clone https://github.com/sankett2911/customer-segmentation
cd customer-segmentation
pip install -r requirements.txt
python generate_data.py
streamlit run app.py
```

---

## Deploy to Streamlit Cloud

1. Push to GitHub
2. Go to share.streamlit.io → Deploy a public app from GitHub
3. Select repo, set main file to `app.py`, deploy

---

## Tech Stack

Python · Pandas · Plotly · Streamlit
