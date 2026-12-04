import pandas as pd
import numpy as np

# Read current digitization
df = pd.read_csv('digitization_replicates_B.csv')
df_abs = pd.read_csv('gregoric_absolute_d_B.csv')

# The 6th column is at x_px ≈ 490 for all panels
# These are legend markers, not data points
# Remove points where x_px is in the legend range (475-495)

legend_mask = (
    ((df['metal'] == 'Nd') & (df['x_px'] >= 475) & (df['x_px'] <= 495)) |
    ((df['metal'] == 'Pr') & (df['x_px'] >= 475) & (df['x_px'] <= 495)) |
    ((df['metal'] == 'Dy') & (df['x_px'] >= 465) & (df['x_px'] <= 475))
)

n_removed = legend_mask.sum()
print(f"Removing {n_removed} legend markers:")
print(df[legend_mask][['fig_id', 'metal', 'x_px', 'y_px', 'logD']])

# Remove legend markers
df_clean = df[~legend_mask].copy()
df_abs_clean = df_abs[~legend_mask].copy()

# Update record IDs
df_clean['point_id'] = ['G3_B_' + str(i).zfill(3) for i in range(1, len(df_clean)+1)]
df_abs_clean['record_id'] = ['G3_B_' + str(i).zfill(3) for i in range(1, len(df_abs_clean)+1)]

# Update notes
df_clean['notes'] = 'Legend markers removed (6th column at x≈490 confirmed as legend, not data)'
df_abs_clean['notes'] = 'Legend markers removed. Independent digitization by t28 (auditor). Calibration verified from text-layer ticks. Y-axis scale differs per panel.'

# Save cleaned files
df_clean.to_csv('digitization_replicates_B.csv', index=False)
df_abs_clean.to_csv('gregoric_absolute_d_B.csv', index=False)

print(f"\nSaved cleaned files:")
print(f"  digitization_replicates_B.csv: {len(df_clean)} rows")
print(f"  gregoric_absolute_d_B.csv: {len(df_abs_clean)} rows")

# Summary by metal
print("\n=== FINAL SUMMARY ===")
for metal in ['Nd', 'Pr', 'Dy']:
    metal_df = df_clean[df_clean['metal'] == metal]
    print(f"{metal}: {len(metal_df)} points, logD range [{metal_df['logD'].min():.2f}, {metal_df['logD'].max():.2f}]")
