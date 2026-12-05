"""
DeFi RiskGuard - Smart Collateral Valuation and Risk Detection System
=====================================================================
Streamlit prototype for Assignment 4 (Financial Innovation and Technology).

Fintech model (from Assignment 3): RegTech. DeFi RiskGuard is a business-to-
business risk and compliance checking service for DeFi lending platforms. It
compares the price a platform reports for a collateral token with a trusted
reference price, blocks loans built on manipulated prices, and caps borrowing
at 50% of the collateral's reference value.

All data in this app is simulated. The worked example is modelled on the
Mango Markets price-manipulation event of October 2022.

This app is an educational prototype and is NOT financial advice.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Risk rules and business constants.
# These are exactly the rules and numbers used in the Assignment 3 report.
# ---------------------------------------------------------------------------
MAX_PRICE_DIFFERENCE = 20.0        # Block if prices differ by more than 20%
MAX_SINGLE_PERIOD_INCREASE = 50.0  # Flag if the price jumps more than 50% at once
LOAN_TO_VALUE_RATIO = 0.50         # Borrow at most 50% of reference collateral value

# Revenue model (Assignment 3, Section 7)
MONTHLY_SUBSCRIPTION = 999.0       # USD per client platform per month
FEE_PER_CHECK = 0.15               # USD per loan check
MONTHLY_COSTS = 1400.0             # Cloud $350 + data feeds $600 + support $450

st.set_page_config(page_title="DeFi RiskGuard", page_icon="🛡️", layout="wide")


# ---------------------------------------------------------------------------
# Core logic (taken from the project notebook, unchanged in behaviour)
# ---------------------------------------------------------------------------
def build_market_data():
    """Return the simulated MNGO price dataset with detection columns added.

    Modelled on the Mango Markets event of October 2022. The timestamps are
    illustrative; the price pattern (a sudden spike in the reported price
    while the reference price stays flat) reproduces the attack.
    """
    market_data = pd.DataFrame({
        "Token": ["MNGO"] * 10,
        "Time": pd.date_range("2022-10-11 10:00", periods=10, freq="min"),
        "Reference_Price": [0.020, 0.021, 0.020, 0.022, 0.021,
                            0.023, 0.024, 0.025, 0.024, 0.023],
        "Reported_Price": [0.020, 0.021, 0.020, 0.022, 0.021,
                           0.023, 0.024, 0.050, 0.080, 0.200],
    })

    market_data["Price_Difference_%"] = (
        (market_data["Reported_Price"] - market_data["Reference_Price"])
        / market_data["Reference_Price"]
    ) * 100

    market_data["Price_Increase_%"] = (
        market_data["Reported_Price"].pct_change() * 100
    )

    # A record is flagged if EITHER rule is broken (notebook detection logic).
    market_data["Price_Manipulation_Flag"] = (
        (market_data["Price_Difference_%"] > MAX_PRICE_DIFFERENCE)
        | (market_data["Price_Increase_%"] > MAX_SINGLE_PERIOD_INCREASE)
    )

    market_data["Risk_Status"] = np.where(
        market_data["Price_Manipulation_Flag"], "HIGH RISK", "NORMAL"
    )
    return market_data


def calculate_borrowing_limit(token_quantity, reference_price, reported_price):
    """Value the collateral at both prices and apply the 50% LTV cap."""
    actual_collateral_value = token_quantity * reference_price
    reported_collateral_value = token_quantity * reported_price

    return {
        "Actual Collateral Value ($)": actual_collateral_value,
        "Reported Collateral Value ($)": reported_collateral_value,
        "Safe Borrowing Limit ($)": actual_collateral_value * LOAN_TO_VALUE_RATIO,
        "Reported Borrowing Limit ($)": reported_collateral_value * LOAN_TO_VALUE_RATIO,
    }


def assess_loan(token_quantity, reference_price, reported_price,
                previous_reported_price, requested_loan):
    """Decide APPROVED or BLOCKED for one loan request.

    Both detection rules from the notebook are applied here, in this order:
      1. Price discrepancy above 20%            -> BLOCKED
      2. Single-period price jump above 50%     -> BLOCKED
      3. Loan above the 50% LTV safe limit      -> BLOCKED
      4. Otherwise                              -> APPROVED
    """
    result = calculate_borrowing_limit(
        token_quantity, reference_price, reported_price
    )

    price_difference = abs(
        (reported_price - reference_price) / reference_price
    ) * 100

    if previous_reported_price > 0:
        price_jump = (
            (reported_price - previous_reported_price)
            / previous_reported_price
        ) * 100
    else:
        price_jump = 0.0

    if price_difference > MAX_PRICE_DIFFERENCE:
        status = "BLOCKED"
        reason = "Suspicious price discrepancy detected."
    elif price_jump > MAX_SINGLE_PERIOD_INCREASE:
        status = "BLOCKED"
        reason = "Sudden single-period price jump detected."
    elif requested_loan > result["Safe Borrowing Limit ($)"]:
        status = "BLOCKED"
        reason = "Requested loan exceeds the safe borrowing limit."
    else:
        status = "APPROVED"
        reason = "Loan meets the defined risk checks."

    return {
        "Loan Decision": status,
        "Reason": reason,
        "Price Difference (%)": price_difference,
        "Price Jump (%)": price_jump,
        "Safe Borrowing Limit ($)": result["Safe Borrowing Limit ($)"],
        "Reported Borrowing Limit ($)": result["Reported Borrowing Limit ($)"],
        "Actual Collateral Value ($)": result["Actual Collateral Value ($)"],
        "Reported Collateral Value ($)": result["Reported Collateral Value ($)"],
        "Requested Loan ($)": requested_loan,
    }


def simulate_revenue(number_of_clients, checks_per_client):
    """Apply the Assignment 3 revenue model for a given scale.

    Revenue per client = $999 subscription + $0.15 per loan check.
    Costs are $1,400 per month in total at the prototype's assumed scale.
    """
    checks_total = number_of_clients * checks_per_client
    subscription_revenue = number_of_clients * MONTHLY_SUBSCRIPTION
    usage_revenue = checks_total * FEE_PER_CHECK
    total_revenue = subscription_revenue + usage_revenue
    gross_profit = total_revenue - MONTHLY_COSTS
    return {
        "Total Checks": checks_total,
        "Subscription Revenue ($)": subscription_revenue,
        "Usage Revenue ($)": usage_revenue,
        "Total Revenue ($)": total_revenue,
        "Monthly Costs ($)": MONTHLY_COSTS,
        "Gross Profit ($)": gross_profit,
    }


# ---------------------------------------------------------------------------
# Page header - platform name, tagline, description and disclaimer
# ---------------------------------------------------------------------------
st.title("DeFi RiskGuard")
st.caption("Smart Collateral Valuation and Risk Detection System")
st.write(
    "DeFi RiskGuard is a RegTech service that protects DeFi lending platforms "
    "from price manipulation. Before a platform releases a collateral-backed "
    "loan, RiskGuard compares the platform's price with a trusted reference "
    "price, detects suspicious movements, values the collateral safely and "
    "returns one clear decision: approved or blocked."
)
st.warning(
    "⚠️ Educational prototype only — not financial advice. "
    "All prices, transactions and revenues shown are simulated."
)

with st.sidebar:
    st.header("Risk rules in force")
    st.write(f"• Block if price discrepancy is above **{MAX_PRICE_DIFFERENCE:.0f}%**")
    st.write(f"• Block if a single price jump is above **{MAX_SINGLE_PERIOD_INCREASE:.0f}%**")
    st.write(f"• Safe borrowing limit: **{LOAN_TO_VALUE_RATIO:.0%}** of reference collateral value")
    st.divider()
    st.caption("Fintech model: RegTech (Assignment 3). "
               "Case study: Mango Markets, October 2022.")

tab_assess, tab_monitor, tab_revenue = st.tabs(
    ["🛡️ Risk Assessment", "📈 Market Monitor", "💰 Revenue Simulation"]
)

# ---------------------------------------------------------------------------
# Tab 1 - Risk Assessment: the core loan check
# ---------------------------------------------------------------------------
with tab_assess:
    st.subheader("Check a loan request")
    st.write(
        "Enter a collateral deposit and a loan request. The defaults reproduce "
        "the report's worked example: 1,000,000 MNGO manipulated from $0.02 "
        "to $0.20."
    )

    col_in1, col_in2 = st.columns(2)
    with col_in1:
        token_name = st.text_input("Collateral token", value="MNGO")
        token_quantity = st.number_input(
            "Collateral token quantity",
            min_value=1.0, value=1_000_000.0, step=100_000.0,
        )
        reference_price = st.number_input(
            "Reference price ($) — trusted multi-source price",
            min_value=0.000001, value=0.02, format="%.6f",
        )
    with col_in2:
        reported_price = st.number_input(
            "Reported price ($) — price shown on the platform",
            min_value=0.000001, value=0.20, format="%.6f",
        )
        previous_reported_price = st.number_input(
            "Previous reported price ($) — one period earlier",
            min_value=0.0, value=0.08, format="%.6f",
        )
        requested_loan = st.number_input(
            "Requested loan ($)",
            min_value=0.0, value=80_000.0, step=1_000.0,
        )

    # Basic input validation (number inputs already enforce the ranges above;
    # these guards stop any remaining invalid combination before calculating).
    inputs_valid = True
    if token_quantity <= 0 or reference_price <= 0 or reported_price <= 0:
        st.error("Token quantity and both prices must be positive numbers.")
        inputs_valid = False
    if requested_loan < 0 or previous_reported_price < 0:
        st.error("The requested loan and previous price cannot be negative.")
        inputs_valid = False

    if inputs_valid:
        assessment = assess_loan(
            token_quantity=token_quantity,
            reference_price=reference_price,
            reported_price=reported_price,
            previous_reported_price=previous_reported_price,
            requested_loan=requested_loan,
        )

        st.markdown("#### Collateral and borrowing analysis")
        m1, m2, m3 = st.columns(3)
        m1.metric("Reference collateral value",
                  f"${assessment['Actual Collateral Value ($)']:,.2f}")
        m2.metric("Reported collateral value",
                  f"${assessment['Reported Collateral Value ($)']:,.2f}")
        m3.metric("Safe borrowing limit (50% LTV)",
                  f"${assessment['Safe Borrowing Limit ($)']:,.2f}")

        m4, m5, m6 = st.columns(3)
        m4.metric("Price discrepancy", f"{assessment['Price Difference (%)']:.2f}%")
        m5.metric("Single-period price jump", f"{assessment['Price Jump (%)']:.2f}%")
        m6.metric("Limit at reported price",
                  f"${assessment['Reported Borrowing Limit ($)']:,.2f}")

        st.markdown("#### Decision")
        if assessment["Loan Decision"] == "APPROVED":
            st.success(f"✅ APPROVED — {assessment['Reason']}")
        else:
            st.error(f"🛑 BLOCKED — {assessment['Reason']}")

        excess = (assessment["Reported Borrowing Limit ($)"]
                  - assessment["Safe Borrowing Limit ($)"])
        if excess > 0:
            st.info(
                f"At the reported price the platform would allow "
                f"${assessment['Reported Borrowing Limit ($)']:,.2f} — that is "
                f"**${excess:,.2f} more** than the safe limit. RiskGuard values "
                f"collateral only at the reference price, so this excess can "
                f"never be borrowed."
            )
        st.caption(f"Token checked: {token_name}. Decision recorded for the "
                   f"platform's audit log (simulated).")

# ---------------------------------------------------------------------------
# Tab 2 - Market Monitor: simulated dataset, table and price chart
# ---------------------------------------------------------------------------
with tab_monitor:
    st.subheader("Simulated market data — MNGO")
    st.write(
        "Ten one-minute price records modelled on the Mango Markets event. "
        "The reference price stays almost flat while the reported price is "
        "pushed from $0.024 to $0.20. Both detection rules are applied to "
        "every record."
    )

    market_data = build_market_data()

    display_data = market_data.copy()
    display_data["Time"] = display_data["Time"].dt.strftime("%H:%M")
    display_data[["Reference_Price", "Reported_Price"]] = display_data[
        ["Reference_Price", "Reported_Price"]
    ].round(4)
    display_data[["Price_Difference_%", "Price_Increase_%"]] = display_data[
        ["Price_Difference_%", "Price_Increase_%"]
    ].round(2)
    # st.table renders as plain HTML on the server, so the table always
    # displays - it needs no extra browser downloads (unlike st.dataframe).
    st.table(display_data)

    suspicious_count = int(market_data["Price_Manipulation_Flag"].sum())
    c1, c2, c3 = st.columns(3)
    c1.metric("Total price records", len(market_data))
    c2.metric("Suspicious records", suspicious_count)
    c3.metric("Normal records", len(market_data) - suspicious_count)

    # Price chart (the same chart as the project notebook, Cell 6)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(market_data["Time"], market_data["Reference_Price"],
            marker="o", label="Reference Price")
    ax.plot(market_data["Time"], market_data["Reported_Price"],
            marker="o", label="Reported Price")
    suspicious_data = market_data[market_data["Price_Manipulation_Flag"]]
    ax.scatter(suspicious_data["Time"], suspicious_data["Reported_Price"],
               color="red", s=100, label="Suspicious Price")
    ax.set_title("DeFi RiskGuard: Price Manipulation Monitoring")
    ax.set_xlabel("Time")
    ax.set_ylabel("Token Price ($)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate(rotation=45)
    fig.tight_layout()
    st.pyplot(fig)

    st.caption("Simulated data created in code for this prototype, modelled "
               "on Mango Markets (October 2022). No real market data is used.")

# ---------------------------------------------------------------------------
# Tab 3 - Revenue Simulation: the Assignment 3 revenue model, made interactive
# ---------------------------------------------------------------------------
with tab_revenue:
    st.subheader("How RiskGuard earns money")
    st.write(
        "RiskGuard charges each client lending platform a monthly subscription "
        f"of **${MONTHLY_SUBSCRIPTION:,.0f}** plus **${FEE_PER_CHECK:.2f} per "
        f"loan check**. Monthly costs are **${MONTHLY_COSTS:,.0f}** (cloud "
        "hosting $350, market and oracle data $600, customer support $450). "
        "Move the sliders to test the model at different scales. The defaults "
        "reproduce the worked example in the Assignment 3 report."
    )

    number_of_clients = st.slider(
        "Number of client platforms", min_value=1, max_value=50, value=1
    )
    checks_per_client = st.slider(
        "Loan checks per client, per month",
        min_value=0, max_value=100_000, value=20_000, step=1_000,
    )

    revenue = simulate_revenue(number_of_clients, checks_per_client)

    r1, r2, r3 = st.columns(3)
    r1.metric("Monthly revenue", f"${revenue['Total Revenue ($)']:,.2f}")
    r2.metric("Monthly costs", f"${revenue['Monthly Costs ($)']:,.2f}")
    r3.metric("Monthly gross profit", f"${revenue['Gross Profit ($)']:,.2f}")

    breakdown = pd.DataFrame({
        "Item": ["Subscription revenue", "Usage revenue (per-check fees)",
                 "Total revenue", "Monthly costs", "Gross profit"],
        "Calculation": [
            f"{number_of_clients} client(s) × ${MONTHLY_SUBSCRIPTION:,.0f}",
            f"{revenue['Total Checks']:,} checks × ${FEE_PER_CHECK:.2f}",
            "Subscription + usage",
            "Cloud + data + support",
            "Total revenue − costs",
        ],
        "Amount ($)": [
            revenue["Subscription Revenue ($)"],
            revenue["Usage Revenue ($)"],
            revenue["Total Revenue ($)"],
            -revenue["Monthly Costs ($)"],
            revenue["Gross Profit ($)"],
        ],
    })
    st.table(breakdown.assign(**{"Amount ($)": breakdown["Amount ($)"].map("${:,.2f}".format)}))

    st.write(
        f"At this scale the service would earn "
        f"**${revenue['Total Revenue ($)'] * 12:,.2f} per year**. "
        "Break-even is reached with a single client performing roughly "
        "2,700 checks a month, so the first client already covers all costs."
    )

st.divider()
st.caption(
    "DeFi RiskGuard — educational prototype built for a university assignment. "
    "Not financial advice. All data is simulated; no real funds, wallets or "
    "personal data are used."
)
