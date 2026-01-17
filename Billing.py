import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==========================================
# PART 1: THE DATA GENERATOR (Create the City)
# ==========================================

# --- CONFIGURATION (The Rules of Indore) ---
NUM_HOUSES = 50
PCT_SOLAR = 0.20  # 20% of houses have solar (10 houses)
DAYS = 1          # Let's look at just 24 hours first
HOURS = 24 * DAYS

# --- CONFIGURATION (Prices in ₹) ---
GRID_BUY_PRICE = 8.00   # Cost to buy from DISCOM (Night)
GRID_SELL_PRICE = 3.00  # Payment for dumping to DISCOM (Day)
P2P_PRICE = 5.50        # Your new internal market price
WHEELING_CHARGE = 1.00  # Rent paid to DISCOM per P2P unit

# Function to create a realistic "Double Peak" daily load (Morning & Evening)
def generate_load_profile(n_hours):
    t = np.linspace(0, 24, n_hours)
    base_load = 0.5 
    morning_peak = 1.5 * np.exp(-0.1 * (t - 8)**2) 
    evening_peak = 2.5 * np.exp(-0.1 * (t - 20)**2) 
    noise = np.random.normal(0, 0.1, n_hours)
    load = base_load + morning_peak + evening_peak + noise
    return np.maximum(load, 0) 

# Function to create a "Bell Curve" solar profile for Indore
def generate_solar_profile(n_hours, peak_kw=5):
    t = np.linspace(0, 24, n_hours)
    solar = peak_kw * np.exp(-0.15 * (t - 13)**2) 
    solar[solar < 0.1] = 0 
    cloud_factor = np.random.uniform(0.8, 1.0, n_hours) 
    return solar * cloud_factor

# --- BUILD THE NEIGHBORHOOD DATAFRAME ---
data = []
for house_id in range(NUM_HOUSES):
    has_solar = house_id < (NUM_HOUSES * PCT_SOLAR)
    load_curve = generate_load_profile(HOURS)
    solar_curve = generate_solar_profile(HOURS) if has_solar else np.zeros(HOURS)
    net_curve = solar_curve - load_curve
    
    for h in range(HOURS):
        data.append({
            'House_ID': house_id,
            'Hour': h,
            'Type': 'Prosumer' if has_solar else 'Consumer',
            'Solar_Gen_kW': round(solar_curve[h], 2),
            'Load_Cons_kW': round(load_curve[h], 2),
            'Net_Power_kW': round(net_curve[h], 2)
        })

df = pd.DataFrame(data)

# ==========================================
# PART 2: THE BILLING ENGINE (Calculate Money)
# ==========================================

market_log = []

for hour in range(24):
    hourly_data = df[df['Hour'] == hour]
    
    sellers = hourly_data[hourly_data['Net_Power_kW'] > 0]
    buyers = hourly_data[hourly_data['Net_Power_kW'] < 0]
    
    total_available_for_sale = sellers['Net_Power_kW'].sum()
    total_needed_by_buyers = abs(buyers['Net_Power_kW'].sum())
    
    # MATCHING LOGIC
    p2p_volume = min(total_available_for_sale, total_needed_by_buyers)
    excess_to_grid = max(0, total_available_for_sale - p2p_volume)
    shortage_from_grid = max(0, total_needed_by_buyers - p2p_volume)
    
    market_log.append({
        'Hour': hour,
        'P2P_Volume_kWh': p2p_volume,
        'Excess_Sold_to_Grid_kWh': excess_to_grid,
        'Shortage_Bought_from_Grid_kWh': shortage_from_grid
    })

market_df = pd.DataFrame(market_log)

# ==========================================
# ==========================================
# PART 3: THE REPORT CARD (SAFE MODE - NO EMOJIS)
# ==========================================

# SCENARIO A: OLD WORLD
total_solar_gen = df[df['Net_Power_kW'] > 0]['Net_Power_kW'].sum()
total_demand_load = abs(df[df['Net_Power_kW'] < 0]['Net_Power_kW'].sum())
old_revenue_sellers = total_solar_gen * GRID_SELL_PRICE
old_cost_buyers = total_demand_load * GRID_BUY_PRICE
old_total_community_cost = old_cost_buyers - old_revenue_sellers

# SCENARIO B: NEW WORLD
p2p_sales_revenue = market_df['P2P_Volume_kWh'].sum() * P2P_PRICE
grid_sales_revenue = market_df['Excess_Sold_to_Grid_kWh'].sum() * GRID_SELL_PRICE
new_revenue_sellers = p2p_sales_revenue + grid_sales_revenue

p2p_buy_cost = market_df['P2P_Volume_kWh'].sum() * (P2P_PRICE + WHEELING_CHARGE)
grid_buy_cost = market_df['Shortage_Bought_from_Grid_kWh'].sum() * GRID_BUY_PRICE
new_cost_buyers = p2p_buy_cost + grid_buy_cost

new_total_community_cost = new_cost_buyers - new_revenue_sellers

# PRINT RESULTS
print(f"--- DAILY FINANCIAL REPORT (50 HOUSES) ---")
print(f"Scenario A (Old): Community Net Spend = INR {old_total_community_cost:,.2f}")
print(f"Scenario B (New): Community Net Spend = INR {new_total_community_cost:,.2f}")
print(f"------------------------------------------------")
print(f"DAILY SAVINGS: INR {old_total_community_cost - new_total_community_cost:,.2f}")
print(f"P2P Energy Traded: {market_df['P2P_Volume_kWh'].sum():.2f} kWh")
print(f"DISCOM Revenue from Wheeling: INR {market_df['P2P_Volume_kWh'].sum() * WHEELING_CHARGE:,.2f}")

# PLOT
plt.figure(figsize=(10, 4))
plt.bar(market_df['Hour'], market_df['P2P_Volume_kWh'], color='green', alpha=0.7, label='P2P Trade (Internal)')
plt.bar(market_df['Hour'], market_df['Shortage_Bought_from_Grid_kWh'], color='red', alpha=0.3, label='Grid Buy (External)', bottom=market_df['P2P_Volume_kWh'])
plt.title("Energy Mix: How much is P2P vs Grid?")
plt.xlabel("Hour of Day")
plt.ylabel("Energy (kWh)")
plt.legend()
plt.show()