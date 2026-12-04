import pandas as pd
import numpy as np

# Read the current digitization
df = pd.read_csv('digitization_replicates_B.csv')

# Define the calibration functions based on text-layer verification
# log[TODGA] = (x_px - intercept) / slope

def calc_x_nd(x_px):
    return (x_px - 489.35) / 105.19

def calc_x_pr(x_px):
    return (x_px - 489.90) / 101.92

def calc_x_dy(x_px):
    return (x_px - 477.48) / 97.02

def calc_logd_nd(y_px):
    return (y_px - 170.20) / -21.97

def calc_logd_pr(y_px):
    return (y_px - 396.20) / -30.47

def calc_logd_dy(y_px):
    return (y_px - 661.65) / -46.16

# Recalculate all logD values
for metal in ['Nd', 'Pr', 'Dy']:
    mask = df['metal'] == metal
    if metal == 'Nd':
        df.loc[mask, 'logD_new'] = df.loc[mask, 'y_px'].apply(calc_logd_nd)
        df.loc[mask, 'logTODGA'] = df.loc[mask, 'x_px'].apply(calc_x_nd)
    elif metal == 'Pr':
        df.loc[mask, 'logD_new'] = df.loc[mask, 'y_px'].apply(calc_logd_pr)
        df.loc[mask, 'logTODGA'] = df.loc[mask, 'x_px'].apply(calc_x_pr)
    else:  # Dy
        df.loc[mask, 'logD_new'] = df.loc[mask, 'y_px'].apply(calc_logd_dy)
        df.loc[mask, 'logTODGA'] = df.loc[mask, 'x_px'].apply(calc_x_dy)

# Group by metal and approximate x column
print("=== COLUMN ANALYSIS WITH CORRECT CALIBRATION ===\n")

for metal in ['Nd', 'Pr', 'Dy']:
    metal_df = df[df['metal'] == metal].copy()
    # Round x_px to nearest 10 to group columns
    metal_df['x_group'] = (metal_df['x_px'] / 10).round() * 10
    
    print(f"{metal} panel:")
    groups = metal_df.groupby('x_group')
    for x_grp, group in sorted(groups):
        logTODGA_vals = group['logTODGA'].values
        print(f"  x_px≈{x_grp:.0f}: n={len(group)}, log[TODGA]={logTODGA_vals.mean():.3f}±{logTODGA_vals.std():.3f}, range=[{logTODGA_vals.min():.3f}, {logTODGA_vals.max():.3f}]")
        # Show x_px range
        x_range = f"x_px=[{group['x_px'].min():.1f}, {group['x_px'].max():.1f}]"
        # Compare old vs new logD
        old_logd = group['logD'].values
        new_logd = group['logD_new'].values
        print(f"    {x_range}, old_logD mean={old_logd.mean():.3f}, new_logD mean={new_logd.mean():.3f}, diff={new_logd.mean()-old_logd.mean():.3f}")
    print()

# Save comparison
print("=== SAVING COMPARISON ===")
df[['fig_id', 'metal', 'logD', 'logD_new', 'logTODGA', 'x_px', 'y_px']].to_csv('calibration_comparison.csv', index=False)
print("Saved calibration_comparison.csv")

# Expected concentrations from Table 2 (in log scale)
expected_conc = {
    0.01: -2.0,   # log(0.01)
    0.03: -1.523, # log(0.03)
    0.05: -1.301, # log(0.05)
    0.10: -1.0,   # log(0.10)
    0.30: -0.523, # log(0.30)
}
print("Expected log[TODGA] values from Table 2:")
for conc, logval in expected_conc.items():
    print(f"  {conc:.2f} M → log={logval:.3f}")
