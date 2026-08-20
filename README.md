@"
# ⚛️ Quantum Portfolio Optimizer

### Explainable Hybrid QAOA-Based Portfolio Selection

A research and educational portfolio optimization system that compares **classical portfolio optimization** with a **Quantum Approximate Optimization Algorithm (QAOA)** approach.

The system transforms portfolio selection into a **Quadratic Unconstrained Binary Optimization (QUBO)** problem and uses QAOA to search for candidate asset combinations.

> ⚠️ **Disclaimer:** This project is for educational and research purposes only. It does not guarantee investment returns and does not provide personalized financial advice.

---

# 🎯 Project Objective

Traditional portfolio optimization can become computationally difficult as the number of assets and constraints increases.

This project explores how a **hybrid quantum-classical optimization workflow** can be applied to portfolio selection.

The project compares:

- Classical portfolio optimization
- Financial risk and return analysis
- Correlation analysis
- QUBO formulation
- QAOA-based optimization
- Portfolio allocation
- Sharpe ratio
- Quantum vs classical performance

The objective is **not to assume quantum advantage**, but to experimentally compare both approaches using the same financial data and evaluation framework.

---

# 🏗️ System Architecture

```mermaid
flowchart TD

    A["📊 Market Data<br/>Yahoo Finance / CSV"]

    A --> B["🧹 Data Processing<br/>Pandas + NumPy"]

    B --> C["📈 Financial Analysis"]

    C --> C1["Annual Return"]
    C --> C2["Annual Volatility"]
    C --> C3["Correlation Matrix"]
    C --> C4["60-Day Momentum"]

    C --> D{"⚙️ Optimization Engine"}

    D --> E["🟢 Classical Optimization"]
    D --> F["⚛️ Quantum Optimization"]

    E --> E1["Portfolio Optimization"]
    E1 --> E2["Portfolio Weights"]

    F --> F1["QUBO Formulation"]
    F1 --> F2["QAOA"]
    F2 --> F3["Quantum Measurement"]
    F3 --> F4["Binary Solution"]
    F4 --> F5["Selected Assets"]

    E2 --> G["📊 Portfolio Evaluation"]
    F5 --> G

    G --> G1["Expected Return"]
    G --> G2["Portfolio Risk"]
    G --> G3["Sharpe Ratio"]
    G --> G4["Allocation"]

    G --> H["⚖️ Classical vs Quantum Benchmark"]

    H --> I["🖥️ Streamlit Dashboard"]

    I --> J["👤 Investor / Researcher"]
    Market Data
     │
     ▼
Data Cleaning
     │
     ▼
Historical Returns
     │
     ├───────────────┐
     ▼               ▼
Financial        Correlation
Analysis         Analysis
     │               │
     └───────┬───────┘
             ▼
      Optimization Engine
             │
       ┌─────┴─────┐
       ▼           ▼
   Classical     Quantum
 Optimization   Optimization
       │           │
       │         QUBO
       │           │
       │          QAOA
       │           │
       │      Binary Solution
       │           │
       └─────┬─────┘
             ▼
      Portfolio Evaluation
             │
             ▼
     Return / Risk / Sharpe
             │
             ▼
   Classical vs Quantum
             │
             ▼
      Streamlit Dashboard
      Core Concepts
1. Financial Analysis

Historical market prices are converted into daily returns.

The system calculates:

Annual Return
Annual Return = Mean Daily Return × 252
Annual Volatility
Annual Volatility = Daily Standard Deviation × √252
Correlation

Correlation measures how assets historically move relative to each other.

+1  → Strong positive relationship
 0  → Weak relationship
-1  → Strong negative relationship
Momentum

The system calculates 60-day historical momentum:

Momentum = Current Price / Price 60 Days Ago - 1
⚛️ Quantum Optimization

The portfolio selection problem is converted into a binary optimization problem.

Each asset is represented by a binary variable:

xᵢ ∈ {0,1}

Example:

10010101

can represent:

AAPL  → 1
MSFT  → 0
NVDA  → 0
AMZN  → 1
GOOGL → 0
META  → 1
SPY   → 0
QQQ   → 1

Therefore:

Selected Assets


AAPL
AMZN
META
QQQ
🔢 QUBO Formulation

The portfolio selection problem is formulated as a Quadratic Unconstrained Binary Optimization (QUBO) problem.

The objective combines:

Expected return
Portfolio risk
Asset correlation
Asset selection constraints
Risk preference

Conceptually:

Objective
    =
    Risk Penalty
    - Return Reward
    + Correlation Penalty
    + Selection Penalty

The QUBO is then passed to the quantum optimization layer.

⚛️ QAOA

The Quantum Approximate Optimization Algorithm (QAOA) is used to search for good binary portfolio configurations.

The workflow is:

QUBO
  │
  ▼
Quantum Circuit
  │
  ▼
QAOA
  │
  ▼
Quantum Measurement
  │
  ▼
Bitstring
  │
  ▼
Selected Assets

The project uses Qiskit and Qiskit Aer for local simulation.

🔬 Hybrid Quantum-Classical Architecture

This is a hybrid system.

Classical Layer

Python performs:

Data loading
Data cleaning
Return calculation
Risk calculation
Correlation analysis
Portfolio evaluation
Classical optimization
Result comparison
Quantum Layer

Qiskit performs:

QUBO representation
Quantum circuit construction
QAOA execution
Quantum simulation
Measurement
Binary solution generation

This architecture reflects the current practical approach to quantum computing, where classical computers control and evaluate quantum algorithms.

📊 Example Portfolio

One QAOA experiment produced:

Quantum Binary Solution:


10010101

Selected assets:

AAPL
AMZN
META
QQQ

Example equal-weight model allocation:

Asset	Allocation
AAPL	25%
AMZN	25%
META	25%
QQQ	25%

Example historical evaluation:

Metric	Quantum
Historical Return	12.61%
Historical Risk	20.74%
Sharpe Ratio	0.61

These values are historical/model outputs and are not predictions of future performance.

⚖️ Classical vs Quantum Benchmark

The project evaluates both approaches using the same market universe.

Example experiment:

Portfolio	Return	Risk	Sharpe
Classical	37.40%	19.02%	1.97
Quantum	12.61%	20.74%	0.61
Interpretation

In this particular experiment, the classical optimizer produced the higher historical risk-adjusted result.

This is an important finding because the project does not assume that quantum optimization automatically performs better.

Instead, it demonstrates how quantum and classical approaches can be experimentally compared.

🖥️ Streamlit Dashboard

The project includes an interactive Streamlit application.

The dashboard displays:

Investor preferences
Market universe
Selected quantum assets
Portfolio allocation
Investment amount
Historical return
Historical risk
Sharpe ratio
Portfolio allocation chart
Historical price performance
60-day momentum
Classical vs quantum comparison
QAOA objective value
QAOA solution probability
QAOA candidate comparison
Explainability section
Quantum-Portfolio-Optimizer/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── data/
│   └── market_prices.csv
│
└── src/
    ├── data_loader.py
    ├── financial_analysis.py
    ├── classical_optimizer.py
    ├── quantum_optimizer.py
    └── evaluation.py
    🧩 Module Description
data_loader.py

Responsible for:

Downloading market data
Loading historical prices
Cleaning missing values
Saving market data

Data source:

Yahoo Finance
financial_analysis.py

Calculates:

Daily returns
Annual returns
Annual volatility
Momentum
Correlation matrix
classical_optimizer.py

Performs classical portfolio optimization.

Produces:

Selected assets
Portfolio weights
Expected return
Portfolio risk
Sharpe ratio
quantum_optimizer.py

Responsible for:

Creating the QUBO
Creating the quantum optimization problem
Running QAOA
Measuring quantum states
Extracting binary solutions
Selecting portfolio assets
evaluation.py

Compares classical and quantum results.

Metrics include:

Return
Risk
Sharpe ratio
Return difference
Risk difference
Portfolio comparison
app.py

Provides the Streamlit user interface.

🛠️ Technology Stack
Technology	Purpose
Python	Core programming
Pandas	Data processing
NumPy	Numerical computation
Scikit-learn	Machine learning utilities
yfinance	Market data
Matplotlib	Visualization
Streamlit	Web dashboard
Qiskit	Quantum computing
Qiskit Aer	Quantum simulation
Qiskit Algorithms	QAOA
Qiskit Optimization	Optimization modeling
🚀 Installation

Clone the repository:

git clone https://github.com/BhairavDataFlow/Quantum-Portfolio-Optimizer.git

Move into the project:

cd Quantum-Portfolio-Optimizer

Create virtual environment:

python -m venv venv

Activate it:

.\venv\Scripts\Activate.ps1

Install dependencies:

pip install -r requirements.txt
▶️ Run the Project
Download market data
python src/data_loader.py
Run financial analysis
python src/financial_analysis.py
Run classical optimizer
python src/classical_optimizer.py
Run quantum optimizer
python src/quantum_optimizer.py
Compare results
python src/evaluation.py
Launch dashboard
streamlit run app.py
🧪 Experimental Nature

This project is primarily a learning and research project focused on understanding:

Quantum computing
QAOA
QUBO
Portfolio optimization
Hybrid quantum-classical algorithms
Financial risk modeling
Quantum simulation

The project does not claim quantum advantage.

Actual quantum advantage would require rigorous benchmarking against strong classical algorithms under controlled conditions and, ultimately, evaluation on suitable quantum hardware.

🔮 Future Improvements

Potential future development includes:

Real-time market data
More financial assets
User authentication
PostgreSQL database
Cloud deployment
Portfolio backtesting
Transaction costs
Portfolio constraints
Tax considerations
Multiple risk models
Efficient frontier visualization
Monte Carlo simulation
Advanced classical optimizers
Quantum hardware execution
IBM Quantum integration
More advanced QAOA parameter optimization
Larger QUBO problems
Experiment tracking
API layer
Production monitoring
Multi-user architecture
🌍 Production-Scale Vision

A future production architecture could look like:

                🌍 Global Users
                      │
                      ▼
              Web / Mobile UI
                      │
                      ▼
                 API Gateway
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
    Portfolio Service       User Service
          │                       │
          ▼                       ▼
    Optimization Engine       PostgreSQL
          │
     ┌────┴─────┐
     ▼          ▼
 Classical    Quantum
 Engine       Engine
     │          │
     └────┬─────┘
          ▼
   Backtesting Engine
          │
          ▼
    Risk Analytics
          │
          ▼
 Monitoring / Logging

A production system would require significantly more engineering, testing, security, regulatory review, infrastructure, and financial-domain validation than this educational prototype.

📚 Learning Outcomes

This project demonstrates practical understanding of:

Classical Finance
Portfolio optimization
Return
Risk
Volatility
Correlation
Momentum
Sharpe ratio
Quantum Computing
QUBO
Binary optimization
Quantum circuits
QAOA
Quantum measurement
Quantum simulation
Software Engineering
Python project structure
Modular architecture
Virtual environments
Dependency management
Git/GitHub
Streamlit
Data pipelines
👨‍💻 Author

Arvind Kumar Pandey

GitHub:

https://github.com/BhairavDataFlow

Project:

https://github.com/BhairavDataFlow/Quantum-Portfolio-Optimizer
