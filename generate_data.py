import pandas as pd
import numpy as np
import os
from datetime import date, timedelta

np.random.seed(77)

REGIONS = ['Northeast', 'Southeast', 'Midwest', 'Southwest', 'West']
CHANNELS = ['Online', 'In-Store', 'Mobile App', 'Phone']
CATEGORIES = ['Electronics', 'Grocery', 'Apparel', 'Home & Garden', 'Sports', 'Health & Beauty']

SEGMENTS_DEF = {
    'Champions':       {'n': 3000,  'freq_mean': 18, 'recency_max': 30,  'spend_mean': 420},
    'Loyal':           {'n': 6000,  'freq_mean': 10, 'recency_max': 60,  'spend_mean': 280},
    'Potential Loyal': {'n': 8000,  'freq_mean': 5,  'recency_max': 90,  'spend_mean': 180},
    'New Customers':   {'n': 7000,  'freq_mean': 2,  'recency_max': 30,  'spend_mean': 120},
    'Promising':       {'n': 5000,  'freq_mean': 3,  'recency_max': 60,  'spend_mean': 150},
    'At Risk':         {'n': 8000,  'freq_mean': 8,  'recency_max': 180, 'spend_mean': 200},
    'Cant Lose Them':  {'n': 3000,  'freq_mean': 12, 'recency_max': 270, 'spend_mean': 350},
    'Hibernating':     {'n': 6000,  'freq_mean': 4,  'recency_max': 300, 'spend_mean': 130},
    'Lost':            {'n': 4000,  'freq_mean': 2,  'recency_max': 365, 'spend_mean': 80},
}

ANALYSIS_DATE = date(2024, 1, 1)
START_DATE = date(2022, 1, 1)

def generate_customers():
    rows = []
    cust_id = 10000
    for seg, params in SEGMENTS_DEF.items():
        for _ in range(params['n']):
            cust_id += 1
            recency = max(1, int(np.random.uniform(1, params['recency_max'])))
            frequency = max(1, int(np.random.poisson(params['freq_mean'])))
            avg_spend = max(5, np.random.normal(params['spend_mean'], params['spend_mean'] * 0.3))
            monetary = round(avg_spend * frequency, 2)
            acq_days_ago = max(recency, int(np.random.uniform(recency, 730)))
            acq_date = ANALYSIS_DATE - timedelta(days=acq_days_ago)
            acq_date = max(acq_date, START_DATE)
            age = np.random.choice(
                ['18-24','25-34','35-44','45-54','55-64','65+'],
                p=[0.12, 0.25, 0.22, 0.18, 0.13, 0.10]
            )
            rows.append({
                'CUSTOMER_ID': f'C{cust_id}',
                'SEGMENT': seg,
                'REGION': np.random.choice(REGIONS),
                'CHANNEL': np.random.choice(CHANNELS, p=[0.42, 0.28, 0.22, 0.08]),
                'AGE_GROUP': age,
                'GENDER': np.random.choice(['M','F','Other'], p=[0.46, 0.50, 0.04]),
                'ACQUISITION_DATE': acq_date.strftime('%Y-%m-%d'),
                'ACQUISITION_MONTH': acq_date.strftime('%Y-%m'),
                'LAST_PURCHASE_DATE': (ANALYSIS_DATE - timedelta(days=recency)).strftime('%Y-%m-%d'),
                'RECENCY_DAYS': recency,
                'FREQUENCY': frequency,
                'MONETARY': monetary,
                'AVG_ORDER_VALUE': round(avg_spend, 2),
                'PREFERRED_CATEGORY': np.random.choice(CATEGORIES),
                'EMAIL_OPEN_RATE': round(np.random.beta(2, 5) * 100, 1),
                'LOYALTY_MEMBER': int(seg in ['Champions','Loyal','Cant Lose Them'] or np.random.random() < 0.3),
                'CLV_PREDICTED': round(monetary * np.random.uniform(1.5, 4.0), 2),
            })
    return pd.DataFrame(rows)


def assign_rfm_scores(df):
    df = df.copy()
    df['R_SCORE'] = pd.qcut(df['RECENCY_DAYS'], q=5, labels=[5,4,3,2,1]).astype(int)
    df['F_SCORE'] = pd.qcut(df['FREQUENCY'].rank(method='first'), q=5, labels=[1,2,3,4,5]).astype(int)
    df['M_SCORE'] = pd.qcut(df['MONETARY'], q=5, labels=[1,2,3,4,5]).astype(int)
    df['RFM_SCORE'] = df['R_SCORE'] * 100 + df['F_SCORE'] * 10 + df['M_SCORE']
    df['RFM_TOTAL'] = df['R_SCORE'] + df['F_SCORE'] + df['M_SCORE']
    return df


def generate_transactions(customers_df):
    rows = []
    txn_id = 100000
    for _, cust in customers_df.iterrows():
        acq = date.fromisoformat(cust['ACQUISITION_DATE'])
        last = date.fromisoformat(cust['LAST_PURCHASE_DATE'])
        freq = int(cust['FREQUENCY'])
        if freq == 0:
            continue
        total_days = max(1, (last - acq).days)
        txn_dates = sorted(np.random.choice(
            range(total_days + 1), size=min(freq, total_days + 1), replace=False
        ))
        for d_offset in txn_dates:
            txn_id += 1
            txn_date = acq + timedelta(days=int(d_offset))
            amount = max(5, np.random.normal(cust['AVG_ORDER_VALUE'], cust['AVG_ORDER_VALUE'] * 0.35))
            rows.append({
                'TXN_ID': f'T{txn_id}',
                'CUSTOMER_ID': cust['CUSTOMER_ID'],
                'TXN_DATE': txn_date.strftime('%Y-%m-%d'),
                'TXN_MONTH': txn_date.strftime('%Y-%m'),
                'AMOUNT': round(amount, 2),
                'CATEGORY': np.random.choice(
                    CATEGORIES,
                    p=[0.18, 0.22, 0.18, 0.14, 0.14, 0.14]
                ) if np.random.random() > 0.4 else cust['PREFERRED_CATEGORY'],
                'CHANNEL': np.random.choice(CHANNELS, p=[0.42, 0.28, 0.22, 0.08]),
                'ITEMS': max(1, int(np.random.poisson(3))),
                'RETURNED': int(np.random.random() < 0.04),
                'SEGMENT': cust['SEGMENT'],
                'REGION': cust['REGION'],
            })
    return pd.DataFrame(rows)


def generate_cohort_data(customers_df, transactions_df):
    cust_cohort = customers_df[['CUSTOMER_ID','ACQUISITION_MONTH']].copy()
    txn = transactions_df[['CUSTOMER_ID','TXN_MONTH','AMOUNT']].copy()
    merged = txn.merge(cust_cohort, on='CUSTOMER_ID')
    merged['COHORT_MONTH'] = merged['ACQUISITION_MONTH']

    cohort_months = sorted(merged['COHORT_MONTH'].unique())
    txn_months = sorted(merged['TXN_MONTH'].unique())

    rows = []
    for cohort in cohort_months:
        cohort_custs = set(merged[merged['COHORT_MONTH'] == cohort]['CUSTOMER_ID'].unique())
        cohort_size = len(cohort_custs)
        if cohort_size == 0:
            continue
        for txn_m in txn_months:
            if txn_m < cohort:
                continue
            active = set(merged[(merged['COHORT_MONTH'] == cohort) & (merged['TXN_MONTH'] == txn_m)]['CUSTOMER_ID'].unique())
            month_num = (
                (int(txn_m[:4]) - int(cohort[:4])) * 12 +
                (int(txn_m[5:7]) - int(cohort[5:7]))
            )
            rev = merged[(merged['COHORT_MONTH'] == cohort) & (merged['TXN_MONTH'] == txn_m)]['AMOUNT'].sum()
            rows.append({
                'COHORT': cohort,
                'TXN_MONTH': txn_m,
                'MONTH_NUMBER': month_num,
                'COHORT_SIZE': cohort_size,
                'ACTIVE_CUSTOMERS': len(active),
                'RETENTION_RATE': round(len(active) / cohort_size * 100, 2),
                'REVENUE': round(rev, 2),
            })
    return pd.DataFrame(rows)


if __name__ == '__main__':
    print("Generating customers...")
    cust_df = generate_customers()
    cust_df = assign_rfm_scores(cust_df)
    print(f"  {len(cust_df):,} customers across {cust_df['SEGMENT'].nunique()} segments")

    print("Generating transactions...")
    txn_df = generate_transactions(cust_df)
    print(f"  {len(txn_df):,} transactions | Total: ${txn_df['AMOUNT'].sum()/1e6:.1f}M")

    print("Generating cohort data...")
    cohort_df = generate_cohort_data(cust_df, txn_df)
    print(f"  {len(cohort_df):,} cohort-month records")

    os.makedirs('data', exist_ok=True)
    cust_df.to_csv('data/customers.csv', index=False)
    txn_df.to_csv('data/transactions.csv', index=False)
    cohort_df.to_csv('data/cohorts.csv', index=False)
    print("Saved to data/")
