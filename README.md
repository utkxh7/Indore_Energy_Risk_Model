# ⚡ Indore Micro-Grid: Financial Stress Test Engine

### 🔍 Project Overview
This repository contains the **Monte Carlo Risk Simulation** engine developed for the *Indore Decentralized Energy Market* project. 

The goal of this tool is to validate the financial viability of Peer-to-Peer (P2P) energy trading clusters (50 households) under stochastic real-world conditions, including weather variability and policy shifts.

### 📊 What It Does
The script (`stress_test.py`) runs **2,000 parallel simulations** of a 365-day operating year. In each iteration, it introduces random variables to test the system's "Bankruptcy Risk":

1.  **Stochastic Weather Model:** Simulates the impact of "Bad Monsoons" (Solar generation drops of 20% - 60%).
2.  **Policy Shock Generator:** Randomly triggers regulatory fee hikes (Wheeling Charge increases from ₹1.00 to ₹3.00).
3.  **Demand Response:** Adjusts community cooling loads based on simulated weather patterns.

### 📈 Key Results
The simulation proved that the P2P model is financially solvent with **99% confidence**.
* **Base Case Savings:** ₹439 / day (Ideal Conditions).
* **Risk-Adjusted Savings:** ~₹250 / day (Mean of 2,000 runs).
* **Survival Rate:** The system maintained positive cash flow in >99% of adverse scenarios.

### 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Libraries:** `pandas` (Data handling), `numpy` (Stochastic logic), `seaborn` & `matplotlib` (Visualization).

### 🚀 How to Run
1.  Clone the repository:
    ```bash
    git clone [https://github.com/YOUR-USERNAME/indore-energy-market.git](https://github.com/YOUR-USERNAME/indore-energy-market.git)
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Run the simulation:
    ```bash
    python stress_test.py
    ```

### 📷 Visualization
_Output includes a Probability Distribution Histogram and a Risk Heatmap quantifying the correlation between Policy Risk and Weather Risk._

---
*Developed by Utkarsh Gupta | Electrical Engineering, SGSITS Indore*