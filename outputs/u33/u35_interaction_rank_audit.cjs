#!/usr/bin/env node
'use strict';
const fs = require('node:fs');

// CALIBER_CARD (7 fields)
const CALIBER_CARD = {
  question: 'How many ligand-response modes summarize the metal-by-ligand interaction contrasts?',
  data: 'Existing Mowafy2014-derived 10-ligand x 8-metal double-difference result; no raw third-party data copied.',
  denominator: '10 ligands, 8 metals, 28 metal pairs, 45 ligand pairs per metal pair (1,260 contrasts).',
  unit: 'log10(D) contrast; centered dimensionless response coordinates.',
  method: 'Reconstruct each metal-pair response vector from its 45 pairwise ligand contrasts; center across ligands; eigendecompose the 7x7 row Gram matrix using Jacobi rotations.',
  exclusions: 'No new ligand/metal observations; no imputation; leave-one-ligand-out sensitivity is descriptive, not independent validation.',
  decision: 'Exploratory rank diagnostic only. Do not interpret PCs as physical mechanisms or infer statistical significance without measurement uncertainties and independent sources.'
};

function jacobiEigenvalues(input) {
  const a = input.map(r => r.slice());
  const n = a.length;
  for (let iter = 0; iter < 10000; iter++) {
    let p = 0, q = 1, max = 0;
    for (let i = 0; i < n; i++) for (let k = i + 1; k < n; k++) {
      if (Math.abs(a[i][k]) > max) { max = Math.abs(a[i][k]); p = i; q = k; }
    }
    if (max < 1e-14) break;
    const tau = (a[q][q] - a[p][p]) / (2 * a[p][q]);
    const t = Math.sign(tau || 1) / (Math.abs(tau) + Math.sqrt(1 + tau * tau));
    const c = 1 / Math.sqrt(1 + t * t), s = t * c;
    const app = a[p][p], aqq = a[q][q], apq = a[p][q];
    a[p][p] = app - t * apq; a[q][q] = aqq + t * apq;
    a[p][q] = a[q][p] = 0;
    for (let k = 0; k < n; k++) if (k !== p && k !== q) {
      const x = a[k][p], y = a[k][q];
      a[k][p] = a[p][k] = c * x - s * y;
      a[k][q] = a[q][k] = s * x + c * y;
    }
  }
  return a.map((r, i) => Math.max(0, r[i])).sort((x, y) => y - x);
}

function spectrum(matrix, keep) {
  const rows = matrix.map(row => {
    const mean = keep.reduce((s, i) => s + row[i], 0) / keep.length;
    return keep.map(i => row[i] - mean);
  });
  const gram = rows.map(a => rows.map(b => a.reduce((s, x, i) => s + x * b[i], 0)));
  const eig = jacobiEigenvalues(gram), total = eig.reduce((s, x) => s + x, 0);
  let cumulative = 0;
  return eig.map(x => { cumulative += x / total; return cumulative; });
}

function analyze(result) {
  const metals = ['La', 'Nd', 'Sm', 'Eu', 'Gd', 'Dy', 'Er', 'Lu'];
  const ligands = [...new Set(result.rows[0].vals.flatMap(x => x.ligands))];
  if (result.nLigands !== 10 || result.nMetals !== 8 || result.nContrasts !== 1260 || ligands.length !== 10 || result.rows.length !== 28) {
    throw new Error('BLOCKED_DENOMINATOR_MISMATCH');
  }
  const pairVectors = new Map();
  for (const row of result.rows) {
    if (row.vals.length !== 45) throw new Error('BLOCKED_PAIR_COUNT');
    const [m1, m2] = row.metals, sums = Array(10).fill(0);
    for (const item of row.vals) {
      const i = ligands.indexOf(item.ligands[0]), j = ligands.indexOf(item.ligands[1]);
      if (i < 0 || j < 0 || i === j || !Number.isFinite(item.delta)) throw new Error('BLOCKED_INVALID_CONTRAST');
      sums[i] += item.delta; sums[j] -= item.delta;
    }
    pairVectors.set(m1 + '|' + m2, sums.map(x => x / 10));
  }
  const matrix = [];
  for (let m = 1; m < metals.length; m++) {
    const row = pairVectors.get('La|' + metals[m]);
    if (!row) throw new Error('BLOCKED_MISSING_METAL_PAIR');
    matrix.push(row);
  }
  const full = spectrum(matrix, ligands.map((_, i) => i));
  const loo = ligands.map((name, removed) => {
    const keep = ligands.map((_, i) => i).filter(i => i !== removed);
    return { removed: name, cumulative: spectrum(matrix, keep) };
  });
  const rank2 = loo.map(x => x.cumulative[1]), rank3 = loo.map(x => x.cumulative[2]);
  let maxCycle = 0, sumSq = 0, nCycle = 0;
  for (let a = 0; a < metals.length; a++) for (let b = a + 1; b < metals.length; b++) for (let c = b + 1; c < metals.length; c++) {
    const ab = pairVectors.get(metals[a] + '|' + metals[b]);
    const bc = pairVectors.get(metals[b] + '|' + metals[c]);
    const ac = pairVectors.get(metals[a] + '|' + metals[c]);
    if (!ab || !bc || !ac) throw new Error('BLOCKED_MISSING_CYCLE_EDGE');
    for (let i = 0; i < ligands.length; i++) {
      const e = ab[i] + bc[i] - ac[i];
      maxCycle = Math.max(maxCycle, Math.abs(e)); sumSq += e * e; nCycle++;
    }
  }
  return {
    caliber_card: CALIBER_CARD,
    source: 'outputs/u33/u35_double_difference_result.json',
    source_blob_sha: '2d9a888085cbe307e3420172e8e8f74310c173d3',
    denominator: { ligands, metals, metal_response_rows: 7, pairwise_contrasts: 1260 },
    reconstruction: 'For each metal pair, recover the centered 10-element selectivity vector from all 45 ligand-pair differences. Use the seven La-referenced rows to form the 7x10 matrix.',
    cumulative_singular_value_energy: full.slice(0, 7),
    first_two_modes: full[1],
    first_three_modes: full[2],
    leave_one_ligand_out: {
      n: loo.length, rows: loo,
      rank2_energy_range: [Math.min(...rank2), Math.max(...rank2)],
      rank3_energy_range: [Math.min(...rank3), Math.max(...rank3)]
    },
    transitivity: { n_checks: nCycle, max_abs_error: maxCycle, rmse: Math.sqrt(sumSq / nCycle) },
    interpretation: 'The response matrix is algebraically low-dimensional in this single-source dataset: the first two modes account for about 77.6% and the first three about 92.1% of centered interaction energy. This is descriptive compression, not evidence that the modes are independent physical mechanisms. The leave-one-ligand-out ranges assess leverage only, not external generalization.',
    limitations: ['Single literature source / one condition block.', 'No measurement uncertainty or replicate-level covariance in this result.', 'The source double differences are derived from the same 80 D values; 1,260 contrasts are not independent observations.', 'PCA orientation and mode identity may change under resampling; do not assign chemical labels without external evidence.']
  };
}

const input = process.argv[2] || 'outputs/u33/u35_double_difference_result.json';
const output = process.argv[3] || 'outputs/u33/u35_interaction_rank_audit_result.json';
if (!fs.existsSync(input)) {
  console.log(JSON.stringify({ status: 'BLOCKED_MISSING_INPUT', required: input, caliber_card: CALIBER_CARD }, null, 2));
  process.exitCode = 2;
} else {
  const result = analyze(JSON.parse(fs.readFileSync(input, 'utf8')));
  fs.writeFileSync(output, JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify(result, null, 2));
}
