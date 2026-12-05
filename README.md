# DeFi RiskGuard

**Smart Collateral Valuation and Risk Detection System**

DeFi RiskGuard is a RegTech service that protects DeFi lending platforms from
price manipulation. Before a platform releases a collateral-backed loan,
RiskGuard compares the platform's price for the collateral token with a
trusted reference price, detects suspicious price movements, values the
collateral safely, and returns one clear decision: approved or blocked.

This prototype was built for a university assignment (Financial Innovation
and Technology, Assignments 3 and 4). It is modelled on the Mango Markets
price-manipulation event of October 2022.

## Risk rules

- **Price discrepancy:** a loan is blocked if the reported price differs from
  the reference price by more than **20%**.
- **Sudden jump:** a loan is blocked if the reported price jumps by more than
  **50%** in a single period.
- **Safe borrowing limit:** borrowing is capped at **50% loan-to-value** of the
  collateral valued at the reference price only.

## The app

The Streamlit app has three tabs:

1. **Risk Assessment** — enter a collateral deposit and a loan request and get
   an approved/blocked decision with the full collateral analysis.
2. **Market Monitor** — a simulated 10-record MNGO price dataset with both
   detection rules applied, plus a price chart with suspicious points marked.
3. **Revenue Simulation** — the Assignment 3 revenue model made interactive:
   $999/month subscription per client platform plus $0.15 per loan check,
   against $1,400/month in costs.

## Run it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Disclaimer

Educational prototype only — **not financial advice**. All prices,
transactions and revenues are simulated. No real funds, wallets or personal
data are used.
