$csvPath = 'F:\偷偷做点东西\Critical-Metals-Research-v0.2\outputs\c218\EXPERIMENT_MATRIX.csv'
$csv = Import-Csv $csvPath

# Add new columns
$csv | ForEach-Object {
    $_.replicates = '6'
    $_.NaCl_conc_M = '0.09'
    $_.ionic_strength_M = '0.1'
    $_.pH_buffer = '0.01 M HCl + 0.09 M NaCl adjusted with NaOH'
    $_
}

# Reorder columns
$csv = $csv | Select-Object exp_id, ligand_id, metal, metal_conc_single_mM, metal_conc_each_in_mix_mM, total_metal_load_mM, ligand_conc_mM, acid_type, acid_conc_M, NaCl_conc_M, pH_initial, pH_eq, pH_eq_measured, temperature_K, O_A_ratio, ionic_strength_M, pH_buffer, mode, matching_strategy, replicates, analysis_method, purpose

# Duplicate with B01/B02
$newRows = @()
foreach ($row in $csv) {
    foreach ($batch in 'B01','B02') {
        $newRow = $row | Select-Object *
        $newRow | Add-Member -NotePropertyName 'batch_id' -NotePropertyValue $batch -Force
        $newRows += $newRow
    }
}

# Reorder with batch_id after matching_strategy
$newRows = $newRows | Select-Object exp_id, ligand_id, metal, metal_conc_single_mM, metal_conc_each_in_mix_mM, total_metal_load_mM, ligand_conc_mM, acid_type, acid_conc_M, NaCl_conc_M, pH_initial, pH_eq, pH_eq_measured, temperature_K, O_A_ratio, ionic_strength_M, pH_buffer, mode, matching_strategy, batch_id, replicates, analysis_method, purpose

$newRows | Export-Csv -Path $csvPath -NoTypeInformation -Encoding UTF8
Write-Output "Updated: $($newRows.Count) rows, columns: $(($newRows[0].PSObject.Properties.Name).Count)"
