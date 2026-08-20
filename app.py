# ============================================================
# ⚛️ QUANTUM PORTFOLIO OPTIMIZER
# Chapter 12: Explainable Quantum Dashboard
# ============================================================
#
# Architecture:
#
# Market Data
#      ↓
# QUBO
#      ↓
# QAOA × 3
#      ↓
# Candidate Portfolios
#      ↓
# Classical Evaluation
#      ↓
# Best Quantum Portfolio
#      ↓
# Streamlit Visualization
#
# IMPORTANT:
# This is an educational/research application.
# It is NOT personalized financial advice.
# Historical performance does not guarantee future returns.
# ============================================================


# ------------------------------------------------------------
# IMPORT LIBRARIES
# ------------------------------------------------------------

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from src.quantum_optimizer import (
    load_price_data,
    run_hybrid_optimization
)


# ------------------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------------------

st.set_page_config(
    page_title="Quantum Portfolio Optimizer",
    page_icon="⚛️",
    layout="wide"
)


# ------------------------------------------------------------
# TITLE
# ------------------------------------------------------------

st.title(
    "⚛️ Quantum Portfolio Optimizer"
)

st.subheader(
    "Explainable Hybrid QAOA-Based Portfolio Selection"
)

st.info(
    "Educational/model-based analysis only. "
    "This application does not guarantee returns "
    "and is not personalized financial advice."
)


# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

@st.cache_data
def load_market_data():

    return load_price_data(
        "data/market_prices.csv"
    )


prices = load_market_data()

returns = (
    prices
    .pct_change()
    .dropna()
)


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

st.sidebar.header(
    "⚙️ Investor Preferences"
)


investment_amount = st.sidebar.number_input(
    "Investment Amount (₹)",
    min_value=1000,
    value=100000,
    step=5000
)


risk_level = st.sidebar.selectbox(
    "Risk Level",
    [
        "Conservative",
        "Moderate",
        "Aggressive"
    ]
)


number_of_assets = st.sidebar.slider(
    "Number of Assets",
    min_value=2,
    max_value=6,
    value=4
)


# ------------------------------------------------------------
# RISK WEIGHT
# ------------------------------------------------------------

if risk_level == "Conservative":

    risk_weight = 0.8

elif risk_level == "Moderate":

    risk_weight = 0.5

else:

    risk_weight = 0.2


# ------------------------------------------------------------
# MARKET UNIVERSE
# ------------------------------------------------------------

st.header(
    "📊 Market Universe"
)

st.write(
    "Assets currently analyzed:"
)

market_df = pd.DataFrame({
    "Ticker": prices.columns
})

st.dataframe(
    market_df,
    width="stretch"
)


# ------------------------------------------------------------
# RUN OPTIMIZATION
# ------------------------------------------------------------

if st.button(
    "⚛️ Run Quantum Optimization",
    type="primary"
):

    with st.spinner(
        "Running QAOA trials and evaluating portfolios..."
    ):

        try:

            best_candidate, candidates = (
                run_hybrid_optimization(

                    prices,

                    number_to_select=(
                        number_of_assets
                    ),

                    risk_weight=(
                        risk_weight
                    ),

                    correlation_weight=0.2,

                    trials=3
                )
            )


            # Save result.
            st.session_state[
                "best_candidate"
            ] = best_candidate


            st.session_state[
                "candidates"
            ] = candidates


        except Exception as error:

            st.error(
                "Quantum optimization failed."
            )

            st.exception(
                error
            )

            st.stop()


# ------------------------------------------------------------
# DISPLAY RESULTS
# ------------------------------------------------------------

if "best_candidate" in st.session_state:

    best = st.session_state[
        "best_candidate"
    ]

    candidates = st.session_state[
        "candidates"
    ]


    # --------------------------------------------------------
    # BEST QUANTUM PORTFOLIO
    # --------------------------------------------------------

    st.header(
        "🏆 Best Quantum Portfolio"
    )


    # --------------------------------------------------------
    # QUANTUM BINARY SOLUTION
    # --------------------------------------------------------

    st.write(
        "**Quantum Binary Solution:**"
    )

    st.code(
        best["bitstring"]
    )


    # --------------------------------------------------------
    # SELECTED ASSETS
    # --------------------------------------------------------

    selected_assets = best[
        "assets"
    ]


    st.subheader(
        "⚛️ Assets Selected by QAOA"
    )


    cols = st.columns(
        len(selected_assets)
    )


    for col, asset in zip(
        cols,
        selected_assets
    ):

        col.metric(
            asset,
            "Selected"
        )


    # --------------------------------------------------------
    # EQUAL WEIGHT ALLOCATION
    # --------------------------------------------------------

    allocation = (
        1 / len(selected_assets)
    )


    portfolio_rows = []


    for asset in selected_assets:

        portfolio_rows.append({

            "Asset": asset,

            "Allocation (%)":
                allocation * 100,

            "Investment (₹)":
                investment_amount
                * allocation

        })


    portfolio_df = pd.DataFrame(
        portfolio_rows
    )


    # --------------------------------------------------------
    # PORTFOLIO TABLE
    # --------------------------------------------------------

    st.subheader(
        "💰 Model Portfolio Allocation"
    )


    st.dataframe(
        portfolio_df,
        width="stretch"
    )


    # --------------------------------------------------------
    # METRICS
    # --------------------------------------------------------

    col1, col2, col3, col4 = (
        st.columns(4)
    )


    col1.metric(
        "Investment",
        f"₹{investment_amount:,.0f}"
    )


    col2.metric(
        "Historical Return",
        f"{best['return'] * 100:.2f}%"
    )


    col3.metric(
        "Historical Risk",
        f"{best['risk'] * 100:.2f}%"
    )


    col4.metric(
        "Sharpe Ratio",
        f"{best['sharpe']:.2f}"
    )


    # ========================================================
    # CHART 1 — ALLOCATION
    # ========================================================

    st.header(
        "📊 Portfolio Allocation"
    )


    allocation_chart = pd.DataFrame({

        "Asset": selected_assets,

        "Allocation": [
            allocation * 100
            for _ in selected_assets
        ]

    })


    fig1, ax1 = plt.subplots()

    ax1.pie(
        allocation_chart["Allocation"],
        labels=allocation_chart["Asset"],
        autopct="%1.1f%%"
    )

    ax1.set_title(
        "Quantum Portfolio Allocation"
    )

    st.pyplot(
        fig1
    )

    plt.close(fig1)


    # ========================================================
    # CHART 2 — HISTORICAL PERFORMANCE
    # ========================================================

    st.header(
        "📈 Historical Price Performance"
    )


    selected_prices = prices[
        selected_assets
    ].copy()


    # Normalize every asset to 100.
    normalized_prices = (
        selected_prices
        / selected_prices.iloc[0]
        * 100
    )


    fig2, ax2 = plt.subplots()


    for asset in selected_assets:

        ax2.plot(
            normalized_prices.index,
            normalized_prices[asset],
            label=asset
        )


    ax2.set_title(
        "Normalized Historical Performance"
    )

    ax2.set_xlabel(
        "Date"
    )

    ax2.set_ylabel(
        "Normalized Price"
    )

    ax2.legend()


    st.pyplot(
        fig2
    )

    plt.close(fig2)


    # ========================================================
    # CHART 3 — RISK / RETURN
    # ========================================================

    st.header(
        "⚖️ Classical vs Quantum"
    )


    # --------------------------------------------------------
    # Classical benchmark
    # --------------------------------------------------------

    classical_assets = [
        "AAPL",
        "NVDA",
        "GOOGL",
        "QQQ"
    ]


    classical_weights = np.array([
        0.30,
        0.10,
        0.30,
        0.30
    ])


    annual_returns = (
        returns.mean()
        * 252
    )


    classical_return = np.dot(
        classical_weights,
        [
            annual_returns[asset]
            for asset in classical_assets
        ]
    )


    classical_covariance = (
        returns[
            classical_assets
        ].cov()
        * 252
    )


    classical_variance = np.dot(
        classical_weights.T,
        np.dot(
            classical_covariance.values,
            classical_weights
        )
    )


    classical_risk = np.sqrt(
        classical_variance
    )


    classical_sharpe = (
        classical_return
        / classical_risk
    )


    # --------------------------------------------------------
    # Comparison dataframe
    # --------------------------------------------------------

    comparison_df = pd.DataFrame({

        "Portfolio": [
            "Classical",
            "Quantum"
        ],

        "Return": [
            classical_return * 100,
            best["return"] * 100
        ],

        "Risk": [
            classical_risk * 100,
            best["risk"] * 100
        ],

        "Sharpe": [
            classical_sharpe,
            best["sharpe"]
        ]

    })


    st.dataframe(
        comparison_df,
        width="stretch"
    )


    # --------------------------------------------------------
    # Risk / return scatter
    # --------------------------------------------------------

    fig3, ax3 = plt.subplots()


    ax3.scatter(
        classical_risk * 100,
        classical_return * 100,
        s=150,
        label="Classical"
    )


    ax3.scatter(
        best["risk"] * 100,
        best["return"] * 100,
        s=150,
        label="Quantum"
    )


    ax3.set_xlabel(
        "Annual Risk (%)"
    )

    ax3.set_ylabel(
        "Annual Return (%)"
    )

    ax3.set_title(
        "Risk vs Return"
    )

    ax3.legend()


    st.pyplot(
        fig3
    )

    plt.close(fig3)


    # ========================================================
    # CHART 4 — MOMENTUM
    # ========================================================

    st.header(
        "📈 60-Day Momentum"
    )


    momentum = (
        prices[selected_assets].iloc[-1]
        /
        prices[selected_assets].iloc[-60]
        - 1
    )


    momentum_df = pd.DataFrame({

        "Asset": selected_assets,

        "Momentum (%)": [
            momentum[asset] * 100
            for asset in selected_assets
        ]

    })


    st.dataframe(
        momentum_df,
        width="stretch"
    )


    fig4, ax4 = plt.subplots()


    ax4.bar(
        momentum_df["Asset"],
        momentum_df["Momentum (%)"]
    )


    ax4.axhline(
        0,
        linewidth=1
    )


    ax4.set_title(
        "60-Day Momentum"
    )

    ax4.set_ylabel(
        "Momentum (%)"
    )


    st.pyplot(
        fig4
    )

    plt.close(fig4)


    # --------------------------------------------------------
    # MOMENTUM SIGNAL
    # --------------------------------------------------------

    average_momentum = (
        momentum.mean()
    )


    if average_momentum > 0.03:

        st.success(
            "🟢 Positive overall momentum"
        )

    elif average_momentum < -0.03:

        st.error(
            "🔴 Negative overall momentum"
        )

    else:

        st.warning(
            "🟡 Neutral overall momentum"
        )


    # ========================================================
    # EXPLAINABILITY
    # ========================================================

    st.header(
        "🧠 Why Were These Assets Selected?"
    )


    volatility = (
        returns.std()
        * np.sqrt(252)
    )


    annual_return = (
        returns.mean()
        * 252
    )


    for asset in selected_assets:

        with st.expander(
            f"Why {asset}?"
        ):

            asset_return = (
                annual_return[asset]
                * 100
            )


            asset_risk = (
                volatility[asset]
                * 100
            )


            asset_momentum = (
                momentum[asset]
                * 100
            )


            st.write(
                f"**Historical annual return:** "
                f"{asset_return:.2f}%"
            )


            st.write(
                f"**Historical annual volatility:** "
                f"{asset_risk:.2f}%"
            )


            st.write(
                f"**60-day momentum:** "
                f"{asset_momentum:.2f}%"
            )


            if asset_momentum > 0:

                st.write(
                    "📈 Recent momentum is positive."
                )

            else:

                st.write(
                    "📉 Recent momentum is negative."
                )


            st.write(
                "⚛️ This asset was included in the "
                "QAOA-selected combination based on "
                "the QUBO objective, risk penalty and "
                "correlation penalty."
            )


    # ========================================================
    # QAOA DETAILS
    # ========================================================

    st.header(
        "⚛️ Quantum Optimization Details"
    )


    col1, col2, col3 = (
        st.columns(3)
    )


    col1.metric(
        "QAOA Trials",
        "3"
    )


    col2.metric(
        "QAOA Objective",
        f"{best['objective']:.4f}"
    )


    col3.metric(
        "Solution Probability",
        f"{best['probability'] * 100:.2f}%"
    )


    # ========================================================
    # CANDIDATE COMPARISON
    # ========================================================

    st.header(
        "🔬 QAOA Candidate Comparison"
    )


    candidate_rows = []


    for candidate in candidates:

        candidate_rows.append({

            "Trial":
                candidate["trial"],

            "Assets":
                ", ".join(
                    candidate["assets"]
                ),

            "Return (%)":
                candidate["return"] * 100,

            "Risk (%)":
                candidate["risk"] * 100,

            "Sharpe":
                candidate["sharpe"],

            "Probability (%)":
                candidate["probability"]
                * 100

        })


    candidate_df = pd.DataFrame(
        candidate_rows
    )


    st.dataframe(
        candidate_df,
        width="stretch"
    )


    # ========================================================
    # FINAL VERDICT
    # ========================================================

    st.header(
        "🏁 Model Verdict"
    )


    if best["sharpe"] > classical_sharpe:

        st.success(
            "⚛️ In this historical experiment, "
            "the Quantum portfolio achieved the "
            "higher risk-adjusted return."
        )

    else:

        st.info(
            "The Classical optimizer achieved the "
            "higher historical risk-adjusted return "
            "in this experiment."
        )


    # --------------------------------------------------------
    # FINAL DISCLAIMER
    # --------------------------------------------------------

    st.warning(
        "⚠️ Past performance does not guarantee "
        "future results. This application is for "
        "educational and research purposes only."
    )
    