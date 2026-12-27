
import pandas as pd
import numpy as np
from scipy import stats

# STEP 1: Load datasets
experiment = pd.read_csv("experiment_assignment.csv")
orders = pd.read_csv("delivered_orders.csv")

# STEP 2: Parse timestamps consistently in IST
orders["created_ist"] = pd.to_datetime(
    orders["created_ist"], errors="coerce"
)

if orders["created_ist"].dt.tz is None:
    orders["created_ist"] = orders["created_ist"].dt.tz_localize(
        "Asia/Kolkata"
    )
else:
    orders["created_ist"] = orders["created_ist"].dt.tz_convert(
        "Asia/Kolkata"
    )

# STEP 3: Filter orders since launch
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    (orders["created_ist"] >= launch_date)
    & (orders["created_ist"].dt.hour < 4)
].copy()

# STEP 4: Count night orders per customer
night_orders = (
    orders.groupby("customer_id")
    .size()
    .rename("night_order_count")
)

# STEP 5: Include every assigned user
data = experiment.merge(
    night_orders,
    on="customer_id",
    how="left"
)

data["night_order_count"] = data["night_order_count"].fillna(0)

# STEP 6: Separate experiment groups
control = data.loc[
    data["experiment_group"] == "control",
    "night_order_count"
].to_numpy()

treatment = data.loc[
    data["experiment_group"] == "free_delivery",
    "night_order_count"
].to_numpy()

# STEP 7: Calculate averages and lift
control_mean = control.mean()
treatment_mean = treatment.mean()

difference = treatment_mean - control_mean
lift = difference / control_mean * 100

# STEP 8: Welch's independent samples t-test
t_stat, p_value = stats.ttest_ind(
    treatment,
    control,
    equal_var=False
)

# STEP 9: 95% confidence interval
control_var = control.var(ddof=1)
treatment_var = treatment.var(ddof=1)

se = np.sqrt(
    control_var / len(control)
    + treatment_var / len(treatment)
)

df = (
    (control_var / len(control) + treatment_var / len(treatment)) ** 2
    /
    (
        (control_var / len(control)) ** 2 / (len(control) - 1)
        +
        (treatment_var / len(treatment)) ** 2 / (len(treatment) - 1)
    )
)

critical = stats.t.ppf(0.975, df)

lower = difference - critical * se
upper = difference + critical * se

# STEP 10: Display results
print("\n========== EXPERIMENT VALIDATION ==========")
print(f"Control users: {len(control)}")
print(f"Free delivery users: {len(treatment)}")
print(f"Control orders/user: {control_mean:.4f}")
print(f"Free delivery orders/user: {treatment_mean:.4f}")
print(f"Relative lift: {lift:.2f}%")
print(f"Absolute difference: {difference:.4f}")
print(f"95% CI: ({lower:.4f}, {upper:.4f})")
print(f"P-value: {p_value:.8f}")

if p_value < 0.05:
    print("Result: Statistically significant")
else:
    print("Result: Not statistically significant")

print("============================================")
