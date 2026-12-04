import pandas as pd

# Read current digitization
df_rep = pd.read_csv('digitization_replicates_B.csv')
df_abs = pd.read_csv('gregoric_absolute_d_B.csv')

# Legend markers are at x_pixel ≈ 490 (Nd/Pr) or 470 (Dy)
legend_mask = (
    ((df_rep['curve_label'] == 'Nd') & (df_rep['x_pixel'] >= 475) & (df_rep['x_pixel'] <= 495)) |
    ((df_rep['curve_label'] == 'Pr') & (df_rep['x_pixel'] >= 475) & (df_rep['x_pixel'] <= 495)) |
    ((df_rep['curve_label'] == 'Dy') & (df_rep['x_pixel'] >= 465) & (df_rep['x_pixel'] <= 475))
)

n_removed = legend_mask.sum()
print(f"Removing {n_removed} legend markers from replicates:")
print(df_rep[legend_mask][['point_id', 'curve_label', 'x_pixel', 'y_pixel', 'x_value', 'y_value']])

# Remove legend markers
df_rep_clean = df_rep[~legend_mask].copy()
df_abs_clean = df_abs[~legend_mask].copy()

# Update IDs
df_rep_clean['point_id'] = ['G3_B_' + str(i).zfill(3) for i in range(1, len(df_rep_clean)+1)]
df_abs_clean['record_id'] = ['G3_B_' + str(i).zfill(3) for i in range(1, len(df_abs_clean)+1)]

# Update notes
df_rep_clean['notes'] = 'Legend markers removed (6th column at x≈490 confirmed as legend, not data)'
df_abs_clean['notes'] = 'Legend markers removed. Independent digitization by t28 (auditor). Calibration verified from text-layer ticks. Y-axis scale differs per panel.'

# Save cleaned files
df_rep_clean.to_csv('digitization_replicates_B.csv', index=False)
df_abs_clean.to_csv('gregoric_absolute_d_B.csv', index=False)

print(f"\nSaved cleaned files:")
print(f"  digitization_replicates_B.csv: {len(df_rep_clean)} rows")
print(f"  gregoric_absolute_d_B.csv: {len(df_abs_clean)} rows")

# Summary by metal
print("\n=== FINAL SUMMARY ===")
for metal in ['Nd', 'Pr', 'Dy']:
    metal_df = df_rep_clean[df_rep_clean['curve_label'] == metal]
    if len(metal_df) > 0:
        print(f"{metal}: {len(metal_df)} points, logD range [{metal_df['y_value'].min():.2f}, {metal_df['y_value'].max():.2f}]")
