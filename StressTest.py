import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# CONFIGURATION: THE "RISK" PARAMETERS
# ==========================================
SIMULATIONS = 2000  # We will simulate 2,000 different "years"
BASE_SAVINGS = 438.68  # From your Phase 1 result

# Risk Ranges (Min, Max)
SOLAR_DROP_RANGE = (0.20, 0.60)   # Monsoon eats 20% to 60% of solar
DEMAND_DROP_RANGE = (0.30, 0.50)  # Monsoon reduces AC load by 30% to 50%
WHEELING_HIKE_PROB = 0.30         # 30% chance Govt increases tax
WHEELING_HIKE_VAL = (1.50, 3.00)  # Tax could jump to INR 1.50 - INR 3.00

# ==========================================
# THE MONTE CARLO ENGINE
# ==========================================
results = []

print(f"Running {SIMULATIONS} scenarios... please wait.")

for i in range(SIMULATIONS):
    # 1. ROLL THE DICE (Generate Random Scenario)
    # -------------------------------------------
    # Is this a "Bad Monsoon" year?
    solar_penalty = np.random.uniform(*SOLAR_DROP_RANGE)
    # Does demand drop because it's raining?
    demand_reduction = np.random.uniform(*DEMAND_DROP_RANGE)
    
    # Policy Shock: Does the Govt raise prices?
    if np.random.random() < WHEELING_HIKE_PROB:
        # Policy Shift Happened!
        new_wheeling = np.random.uniform(*WHEELING_HIKE_VAL)
        policy_status = "Policy Shock"
    else:
        # Status Quo
        new_wheeling = 1.00
        policy_status = "Stable"

    # 2. CALCULATE NEW SAVINGS (Simplified Logic)
    # -------------------------------------------
    # Logic: 
    # - Less Solar = Less P2P Trade Volume (Linearly scaled for simplicity)
    # - Less Demand = Less Grid Buy (Saves money) BUT also less P2P Buy (Loses revenue)
    # - Higher Wheeling = Lower Margin for Consumers
    
    # Adjust P2P Volume based on Solar Drop (supply constraint)
    # We estimate P2P volume drops proportional to solar drop
    adjusted_p2p_volume = 109.67 * (1 - solar_penalty)
    
    # Calculate Financials
    # Savings = (P2P_Vol * (Grid_Price - P2P_Price - Wheeling))
    # We use a simplified formula relative to the baseline to keep code fast
    
    # The Margin per Unit = (Grid_Buy(8) - Grid_Sell(3)) - Wheeling
    # Baseline Margin = (8 - 3) - 1 = INR 4.00 per unit of arbitrage
    # New Margin = (8 - 3) - new_wheeling
    
    new_margin = 5.00 - new_wheeling
    
    # Net Savings for the Community
    scenario_savings = adjusted_p2p_volume * new_margin
    
    results.append({
        'Scenario_ID': i,
        'Solar_Drop': solar_penalty,
        'Wheeling_Charge': new_wheeling,
        'Policy_Status': policy_status,
        'Daily_Savings': scenario_savings
    })

df_mc = pd.DataFrame(results)

# ==========================================
# ==========================================
# PART 3: THE "MONEY SHOT" GRAPHS
# ==========================================

# 1. PROBABILITY DISTRIBUTION (Histogram)
plt.figure(figsize=(10, 5))
sns.histplot(data=df_mc, x='Daily_Savings', hue='Policy_Status', multiple="stack", bins=30)

# Create the label string separately to avoid syntax errors
label_text = f"Baseline (Ideal): INR {BASE_SAVINGS:.0f}"
plt.axvline(BASE_SAVINGS, color='red', linestyle='--', label=label_text)

plt.title("Stress Test: Likelihood of Daily Savings")
plt.xlabel("Daily Savings (INR)")
plt.ylabel("Count of Scenarios")
plt.legend()
plt.show()

# 2. THE RISK HEATMAP (Portfolio Gold)
# Pivot the data for heatmap
heatmap_data = df_mc.pivot_table(
    index=pd.cut(df_mc['Wheeling_Charge'], bins=5),
    columns=pd.cut(df_mc['Solar_Drop'], bins=5),
    values='Daily_Savings',
    aggfunc='mean'
)

plt.figure(figsize=(8, 6))
sns.heatmap(heatmap_data, annot=True, fmt=".0f", cmap="RdYlGn", cbar_kws={'label': 'Avg Daily Savings (INR)'})
plt.title("Risk Heatmap: Weather vs. Policy")
plt.xlabel("Solar Drop (Monsoon Severity)")
plt.ylabel("Wheeling Charge (Policy Risk)")
# Flip Y axis so high cost is at top
plt.gca().invert_yaxis()
plt.show()

# ==========================================
# REPORT CARD
# ==========================================
avg_savings = df_mc['Daily_Savings'].mean()
# Count how many scenarios fail (make less than 100 rupees)
failures = len(df_mc[df_mc['Daily_Savings'] < 100])
risk_of_loss = (failures / SIMULATIONS) * 100

print(f"--- MONTE CARLO RESULTS ({SIMULATIONS} Runs) ---")
print(f"Baseline Savings (Ideal): INR {BASE_SAVINGS:.2f}")
print(f"Real-World Avg Savings:   INR {avg_savings:.2f}")
drop_pct = ((BASE_SAVINGS - avg_savings)/BASE_SAVINGS)*100
print(f"The 'Reality Check': Savings dropped by {drop_pct:.1f}% on average.")
print(f"Risk of Project Failure (Savings < INR 100/day): {risk_of_loss:.1f}%")