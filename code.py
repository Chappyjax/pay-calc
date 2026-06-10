import streamlit as st
import pandas as pd
import numpy as np

# Set up page configurations
st.set_page_config(page_title="JM&A F&I Pay Plan Simulator", layout="wide")

st.title("📊 F&I Manager Compensation Engine")
st.caption("Based on JM&A Group Pay Plan Architecture")

# ---------------------------------------------------------
# CORE LOGIC & MATRICES
# ---------------------------------------------------------
pvr_tiers = [450, 500, 550, 600, 650, 700, 750]
vpi_tiers = [0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5]

# Commission Rate Grid Matrix
commission_matrix = np.array([
    [0.120, 0.125, 0.130, 0.135, 0.140, 0.145, 0.150],  # 0.9 VPI
    [0.125, 0.130, 0.135, 0.140, 0.145, 0.150, 0.155],  # 1.0 VPI
    [0.130, 0.135, 0.140, 0.145, 0.150, 0.155, 0.160],  # 1.1 VPI
    [0.13499999999999998, 0.13999999999999999, 0.145, 0.150, 0.155, 0.160, 0.165],  # 1.2 VPI
    [0.13999999999999999, 0.145, 0.150, 0.155, 0.160, 0.165, 0.170],  # 1.3 VPI
    [0.145, 0.150, 0.155, 0.160, 0.165, 0.170, 0.175],  # 1.4 VPI
    [0.150, 0.155, 0.160, 0.165, 0.170, 0.175, 0.180]   # 1.5 VPI
])

# Year-End Bonus Percentage Matrix (Only targets PVR 600+ and VPI 1.2+)
bonus_matrix = np.array([
    [0.150, 0.155, 0.160, 0.165],  # 1.2 VPI
    [0.155, 0.160, 0.165, 0.170],  # 1.3 VPI
    [0.160, 0.165, 0.170, 0.175],  # 1.4 VPI
    [0.165, 0.170, 0.175, 0.180]   # 1.5 VPI
])
bonus_pvr_tiers = [600, 650, 700, 750]
bonus_vpi_tiers = [1.2, 1.3, 1.4, 1.5]

def lookup_tier_rate(pvr, vpi, matrix, p_tiers, v_tiers):
    """Finds matching rate tier using standard fallback rounding rules."""
    pvr_idx = len([t for t in p_tiers if pvr >= t]) - 1
    vpi_idx = len([t for t in v_tiers if vpi >= t]) - 1
    
    if pvr_idx < 0 or vpi_idx < 0:
        return 0.0  # Missed minimum benchmarks entirely
        
    pvr_idx = min(pvr_idx, len(p_tiers) - 1)
    vpi_idx = min(vpi_idx, len(v_tiers) - 1)
    return matrix[vpi_idx][pvr_idx]

# ---------------------------------------------------------
# SIDEBAR / PAGE 1: CONFIGURATION ASSUMPTIONS
# ---------------------------------------------------------
st.sidebar.header("Step 1: Base Pay Plan Setup")

target_payout_pct = st.sidebar.slider("Target Payout Rate (%)", 5.0, 25.0, 15.0, step=0.5) / 100.0
target_pay_monthly = st.sidebar.number_input("Target Pay Per Month ($)", value=7000.0, step=500.0)
draw_amount = st.sidebar.number_input("Monthly Draw Allocation ($)", value=3500.0, step=100.0)

st.sidebar.markdown("---")
st.sidebar.subheader("Dealership Target Benchmarks")
target_cars = st.sidebar.number_input("Target Cars Sold / Month", value=100.0, step=10.0)
target_pvr = st.sidebar.number_input("Target PVR ($)", value=600.0, step=25.0)
target_vpi = st.sidebar.number_input("Target VPI Index", value=1.2, step=0.05)

# Calculate Benchmarks
est_monthly_gross = target_cars * target_pvr
est_chargebacks = est_monthly_gross * 0.10
est_monthly_net = est_monthly_gross - est_chargebacks
est_monthly_payout = est_monthly_net * target_payout_pct

# ---------------------------------------------------------
# MAIN INTERFACE TABS
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📋 Plan Assumptions Summary", "🏁 Matrix Structure", "🎮 Performance Sandbox Simulator"])

with tab1:
    st.subheader("Plan Baseline Architecture")
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Annualized Target Pay", f"${target_pay_monthly * 12:,.2f}")
    col2.metric("Est. Monthly Net Income", f"${est_monthly_net:,.2f}")
    col3.metric("Calculated Target Payout", f"${est_monthly_payout:,.2f}")
    col4.metric("Imposed Base Draw", f"${draw_amount:,.2f}")

    st.markdown("---")
    st.subheader("Plan Mechanics Framework")
    st.markdown(f"""
    * **Draw Policy:** Each production month, a rolling draw of **${draw_amount:,.2f}** is assessed against gross commission allocations and secondary bonuses.
    * **True-Up Calculations:** End-of-month settlements are calculated dynamically based on trailing true-up milestones. 
    * **Negative Carryovers:** Unrecovered draw balances automatically cascade forward into subsequent monthly ledger processing.
    * **Chargeback Capping Rules:** Monthly Net income reflects standard deductions capped at a maximum ceiling of **10%** of aggregate F&I gross processing lines.
    """)

with tab2:
    st.subheader("Official Commission Tier Grid Lookup Table")
    
    df_comm = pd.DataFrame(commission_matrix, index=[f"VPI: {v}" for v in vpi_tiers], columns=[f"PVR: ${p}" for p in pvr_tiers])
    st.dataframe(df_comm.style.format("{:.2%}"), use_container_width=True)
    
    st.subheader("Year-End Structural Bonus Multipliers")
    df_bonus = pd.DataFrame(bonus_matrix, index=[f"VPI: {v}" for v in bonus_vpi_tiers], columns=[f"PVR: ${p}" for p in bonus_pvr_tiers])
    st.dataframe(df_bonus.style.format("{:.2%}"), use_container_width=True)

with tab3:
    st.subheader("Interactive Performance Ledger & Sandbox")
    st.markdown("Modify values directly in the ledger grid below to project custom F&I compensation distributions:")

    # Seed Baseline Sandbox Log matching historical patterns
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    default_data = {
        "Month": months,
        "# Vehicles Logged": [85.0, 90.0, 95.0, 100.0, 105.0, 110.0, 120.0, 130.0, 120.0, 110.0, 100.0, 100.0],
        "Actual PVR ($)": [580.0, 615.0, 625.0, 660.0, 721.0, 750.0, 750.0, 721.0, 660.0, 625.0, 615.0, 580.0],
        "Actual VPI": [1.10, 1.35, 1.45, 1.13, 1.23, 1.50, 1.50, 1.23, 1.13, 1.45, 1.35, 1.10],
        "Actual Chargebacks ($)": [1223.0, 6000.0, 1000.0, 4000.0, 2650.0, 2465.0, 2131.0, 2135.0, 2155.0, 4153.0, 1405.0, 1548.0]
    }
    df_seed = pd.DataFrame(default_data)
    
    # Render Editable Data Grid Elements
    edited_df = st.data_editor(df_seed, num_rows="fixed", use_container_width=True, key="sandbox_editor")
    
    # Process Outputs Based on Sandbox Alterations
    calculated_rows = []
    
    for _, row in edited_df.iterrows():
        v_count = row["# Vehicles Logged"]
        pvr_val = row["Actual PVR ($)"]
        vpi_val = row["Actual VPI"]
        cbacks = row["Actual Chargebacks ($)"]
        
        gross_inc = v_count * pvr_val
        # Net income formula using the 10% structural ceiling restriction
        net_inc_generated = min((gross_inc - cbacks), (gross_inc * 0.90))
        
        comm_rate = lookup_tier_rate(pvr_val, vpi_val, commission_matrix, pvr_tiers, vpi_tiers)
        comm_earned = net_inc_generated * comm_rate
        
        bonus_rate = lookup_tier_rate(pvr_val, vpi_val, bonus_matrix, bonus_pvr_tiers, bonus_vpi_tiers)
        bonus_accrued = comm_earned * bonus_rate if bonus_rate > 0 else 0.0
        
        calculated_rows.append({
            "Month": row["Month"],
            "Gross Income": gross_inc,
            "Net Income Generated": net_inc_generated,
            "Comm %": comm_rate,
            "Commission Earned": comm_earned,
            "Bonus %": bonus_rate,
            "Bonus Pool Accrual": bonus_accrued
        })
        
    df_results = pd.DataFrame(calculated_rows)
    
    # Summary Dashboard KPIs
    st.markdown("### Total Annual Performance Calculations Summary")
    total_comm = df_results["Commission Earned"].sum()
    total_bonus = df_results["Bonus Pool Accrual"].sum()
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Annual Commissions Earned", f"${total_comm:,.2f}")
    c2.metric("Calculated Year-End Bonus Potential", f"${total_bonus:,.2f}")
    c3.metric("Combined Gross Compensation Profile", f"${total_comm + total_bonus:,.2f}")
    
    # Display Processed Output Grid
    st.markdown("### Processed Accounting Settlement Ledger View")
    st.dataframe(
        df_results.style.format({
            "Gross Income": "${:,.2f}",
            "Net Income Generated": "${:,.2f}",
            "Comm %": "{:.1%}",
            "Commission Earned": "${:,.2f}",
            "Bonus %": "{:.1%}",
            "Bonus Pool Accrual": "${:,.2f}"
        }),
        use_container_width=True
    )