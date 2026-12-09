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

# Recalculate all values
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

# Show column analysis with correct calibration
print("=== COLUMN POSITIONS WITH CORRECT CALIBRATION ===\n")
for metal in ['Nd', 'Pr', 'Dy']:
    metal_df = df[df['metal'] == metal].copy()
    metal_df['x_group'] = (metal_df['x_px'] / 5).round() * 5
    
    print(f"{metal} panel:")
    groups = metal_df.groupby('x_group')
    col_num = 0
    for x_grp, group in sorted(groups):
        col_num += 1
        logTODGA_vals = group['logTODGA'].values
        logD_vals = group['logD_new'].values
        print(f"  Column {col_num}: x_px≈{x_grp:.0f}, log[TODGA]={logTODGA_vals.mean():.3f}±{logTODGA_vals.std():.3f}, "
              f"log D={logD_vals.mean():.3f}±{logD_vals.std():.3f}, n={len(group)}")
    print()

# Now update the main CSV with corrected values
# Create the updated dataframe
df_updated = df.copy()
df_updated['logD'] = df_updated['logD_new']
df_updated['log[TODGA]'] = df_updated['logTODGA']
df_updated['D_value'] = 10 ** df_updated['logD']

# Round to reasonable precision
df_updated['logD'] = df_updated['logD'].round(4)
df_updated['log[TODGA]'] = df_updated['log[TODGA]'].round(4)
df_updated['D_value'] = df_updated['D_value'].round(4)

# Create the absolute_d CSV format
# Fields: record_id, source_id, experiment_id, metal, ligand_M, diluent, temperature_K, phase_ratio_org_aq, D_value, D_type, uncertainty_type, uncertainty_value, lower, upper, data_status, figure_table, page, extractor, reviewer, raw_file_sha256, notes

df_updated['record_id'] = ['G3_B_' + str(i).zfill(3) for i in range(1, len(df_updated)+1)]
df_updated['source_id'] = 'chalmers520335_TODGA_SF'
df_updated['experiment_id'] = 'Gergoric2017_Fig3'
df_updated['ligand_M'] = 10 ** df_updated['log[TODGA]']
df_updated['temperature_K'] = 298
df_updated['phase_ratio_org_aq'] = 1.0
df_updated['D_type'] = 'D'
df_updated['uncertainty_type'] = 'digitization'
# Estimate uncertainty from within-column SD
within_col_sd = df_updated.groupby(['metal', 'x_px'])['logD'].transform('std')
df_updated['uncertainty_value'] = (within_col_sd * 1.96).round(4)  # 95% CI
df_updated['lower'] = (df_updated['D_value'] - df_updated['uncertainty_value']).round(4)
df_updated['upper'] = (df_updated['D_value'] + df_updated['uncertainty_value']).round(4)
df_updated['data_status'] = 'extracted'
df_updated['figure_table'] = 'Fig.3'
df_updated['page'] = 7
df_updated['extractor'] = 't28_auditor'
df_updated['reviewer'] = 't28_independent'
df_updated['raw_file_sha256'] = 'N/A'
df_updated['notes'] = 'Independent digitization by t28 (auditor). Calibration verified from text-layer ticks. Y-axis scale differs per panel.'

# Select and reorder columns for absolute_d
abs_cols = ['record_id', 'source_id', 'experiment_id', 'metal', 'ligand_M', 'diluent', 
            'temperature_K', 'phase_ratio_org_aq', 'D_value', 'D_type', 'uncertainty_type',
            'uncertainty_value', 'lower', 'upper', 'data_status', 'figure_table', 'page',
            'extractor', 'reviewer', 'raw_file_sha256', 'notes']

# We don't have diluent info yet - placeholder
df_updated['diluent'] = 'UNASSIGNED'

df_abs = df_updated[abs_cols].copy()
df_abs.to_csv('gregoric_absolute_d_B.csv', index=False)
print(f"Saved gregoric_absolute_d_B.csv with {len(df_abs)} rows")

# Update digitization_replicates_B.csv
rep_cols = ['point_id', 'extractor', 'source_image_sha256', 'page', 'figure', 'curve_label',
            'x_pixel', 'y_pixel', 'x_value', 'y_value', 'axis_calibration_id',
            'read_uncertainty', 'software', 'version', 'timestamp', 'notes']

df_updated['point_id'] = ['G3_B_' + str(i).zfill(3) for i in range(1, len(df_updated)+1)]
df_updated['source_image_sha256'] = 'N/A'
df_updated['figure'] = 'Fig.3'
df_updated['curve_label'] = df_updated['metal']
df_updated['x_value'] = df_updated['log[TODGA]']
df_updated['y_value'] = df_updated['logD']
df_updated['axis_calibration_id'] = df_updated['metal']
df_updated['read_uncertainty'] = df_updated['uncertainty_value']
df_updated['software'] = 'PyMuPDF'
df_updated['version'] = '1.23.0'
import datetime
df_updated['timestamp'] = datetime.datetime.now().isoformat()
df_updated['notes'] = 'Updated calibration: x=log[TODGA] (-2.5 to 0.0), y=log D with panel-specific scales'

df_rep = df_updated[['point_id', 'extractor', 'source_image_sha256', 'page', 'figure', 'curve_label',
                     'x_px', 'y_px', 'x_value', 'y_value', 'axis_calibration_id',
                     'read_uncertainty', 'software', 'version', 'timestamp', 'notes']].copy()
df_rep.columns = ['point_id', 'extractor', 'source_image_sha256', 'page', 'figure', 'curve_label',
                  'x_pixel', 'y_pixel', 'x_value', 'y_value', 'axis_calibration_id',
                  'read_uncertainty', 'software', 'version', 'timestamp', 'notes']

df_rep.to_csv('digitization_replicates_B.csv', index=False)
print(f"Saved digitization_replicates_B.csv with {len(df_rep)} rows")

# Summary statistics
print("\n=== SUMMARY STATISTICS ===")
for metal in ['Nd', 'Pr', 'Dy']:
    metal_df = df_updated[df_updated['metal'] == metal]
    print(f"{metal}: n={len(metal_df)}, logD range=[{metal_df['logD'].min():.2f}, {metal_df['logD'].max():.2f}], "
          f"mean={metal_df['logD'].mean():.2f}")
