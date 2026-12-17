# CT-SCCS v1 WORK PACKAGE INDEX

| WP | Stage | Title | Deps | Gate |
|---|---|---|---|---|
| WP001 | I | Historical repository, theory and evidence audit | - | G00 |
| WP002 | I | New research branch, directory layout and migration rules | WP001 | G00 |
| WP003 | I | Work-package registry, dependency graph and state machine | WP001 | G00 |
| WP004 | I | Unified experimental, chemical-structure, species and compute data schema | WP003 | G00 |
| WP005 | I | Fixed software versions and reproducible compute environment | WP004 | G00 |
| WP006 | I | Deterministic scheduler, compute budget and model-call management | WP003, WP005 | G00 |
| WP007 | II | Rare-earth extractant literature index | WP001 | G01 |
| WP008 | II | Recover original distribution ratios and separation factors | WP004, WP007 | G01 |
| WP009 | II | Recover temperature, acidity, ligand concentration, phase ratio, contact time | WP008 | G01 |
| WP010 | II | Independent source families and data-reuse graph | WP008 | G10 |
| WP011 | II | Isomer ligand-pair database | WP007 | G01 |
| WP012 | II | Crystal, spectroscopic, EXAFS and solution-species evidence | WP007 | G01 |
| WP013 | II | Experimental error, digitization error and data-quality grade | WP008, WP009 | G08 |
| WP014 | II | Training, retrospective and independent-prediction data freeze protocol | WP008, WP010, WP013 | G12 |
| WP015 | III | Ligand structural identity database | WP007, WP011 | G02 |
| WP016 | III | Lanthanide electronic-state, charge and multiplicity registry | WP004 | G04 |
| WP017 | III | Enumerate physically meaningful coordination stoichiometries | WP012, WP015, WP016 | G02 |
| WP018 | III | Polydentate ligand coordination-geometry templates | WP015 | G02 |
| WP019 | III | LI/LII x La/Lu four-state initial complexes | WP016, WP017, WP018 | G03 |
| WP020 | III | Nitrate, water and competing-coordination candidate species | WP017, WP019 | G03 |
| WP021 | IV | Audit ORCA, xTB, CREST, MD software capability | WP005 | G00 |
| WP022 | IV | Relativistic method, ECP and electron-count validation | WP016, WP021 | G04 |
| WP023 | IV | Electronic state, multiplicity, spin and SCF stability | WP016, WP022 | G04 |
| WP024 | IV | Independent coordination-structure geometry benchmark | WP018, WP012 | G04 |
| WP025 | IV | Coordination relative energy and double-difference method benchmark | WP019, WP022, WP024 | G04 |
| WP026 | IV | Basis set, BSSE, dispersion and numerical sensitivity | WP025 | G04 |
| WP027 | IV | Vibrational frequencies, low-frequency entropy and thermal corrections | WP025 | G05 |
| WP028 | IV | Freeze production method and fallback route | WP025, WP026, WP027 | G04 |
| WP029 | V | Generate joint initial multi-ligand arrangements | WP019, WP020 | G03 |
| WP030 | V | Multi-seed, multi-start conformer search | WP029, WP028 | G06 |
| WP031 | V | Conformer clustering, basin identification and symmetry handling | WP030 | G06 |
| WP032 | V | Batch geometry optimization and species-preservation checks | WP030 | G05 |
| WP033 | V | High-level relative-energy refinement | WP032, WP028 | G05 |
| WP034 | V | Conformer free energy and ensemble partition function | WP031, WP033 | G06 |
| WP035 | V | Ensemble convergence and uncertainty assessment | WP034 | G06 |
| WP036 | V | P6 known four-state retrospective benchmark | WP034, WP025 | G15 |
| WP037 | VI | Standard-state and reference-state conversion | WP028 | G07 |
| WP038 | VI | Implicit solvent model comparison | WP028, WP025 | G07 |
| WP039 | VI | Explicit water and nitrate microsolvation | WP020, WP038 | G07 |
| WP040 | VI | Organic-phase ligand aggregation and multi-ligand interaction | WP020 | G07 |
| WP041 | VI | Aqueous-phase competing-species equilibrium | WP020 | G07 |
| WP042 | VI | Organic-phase multi-species equilibrium | WP040 | G07 |
| WP043 | VI | Full thermodynamic uncertainty propagation | WP035, WP041, WP042 | G08 |
| WP044 | VI | Extraction thermodynamic cycle closure | WP037, WP041, WP042 | G07 |
| WP045 | VII | Non-separable interaction cancellation theorem | WP004 | G15 |
| WP046 | VII | Local and global identifiability calculus | WP004 | G09 |
| WP047 | VII | Multi-species response boundary | WP046 | G09 |
| WP048 | VII | Partial identification and direction certificates | WP046 | G09 |
| WP049 | VII | Thermodynamic cycle gauge degrees of freedom | WP044, WP046 | G07 |
| WP050 | VII | CT-SCCS v0.2 theory integration | WP045, WP046, WP047, WP048, WP049 | G15 |
| WP051 | VIII | Fixed 2D descriptors and naive baselines | WP008, WP011 | G11 |
| WP052 | VIII | Physics features and feature-provenance audit | WP051, WP015 | G11 |
| WP053 | VIII | Low-rank interaction, Ridge and hierarchical models | WP051, WP052 | G11 |
| WP054 | VIII | Physics-feature ablation ladder | WP053 | G11 |
| WP055 | VIII | Uncertainty, applicability domain and abstention | WP053 | G11 |
| WP056 | VIII | Active learning and computational value ranking | WP055 | G11 |
| WP057 | IX | Select truly unseen isomer target | WP011, WP014 | G12 |
| WP058 | IX | Independent answer sealing and access isolation | WP057 | G12 |
| WP059 | IX | Freeze prediction protocol, structures, methods and parameters | WP057, WP058, WP028 | G12 |
| WP060 | IX | Generate formal prediction and full interval | WP059 | G12 |
| WP061 | IX | Unblind and compare with frozen baselines | WP060, WP058 | G13 |
| WP062 | IX | Formal P6 scientific adjudication | WP061 | G15 |
| WP063 | X | P1 species-response monotonicity | WP046, WP047 | G15 |
| WP064 | X | P2 acid-path protection and reversal interval | WP047 | G15 |
| WP065 | X | P3 diluent-path effect | WP047 | G15 |
| WP066 | X | P4 acid, water and aggregate physical explanation increment | WP040, WP041 | G15 |
| WP067 | X | P5 selectivity-reversal risk ranking | WP046, WP048 | G15 |
| WP068 | X | Metal-ligand interaction transferability candidate hypothesis | WP050 | G15 |
| WP069 | X | Species switching and local selectivity change candidate hypothesis | WP050 | G15 |
| WP070 | X | P9-P12 new candidate hypothesis registration and screening | WP050 | G15 |
| WP071 | XI | Source, ligand-family and metal-pair deletion tests | WP053, WP010 | G14 |
| WP072 | XI | Synthetic ground truth and identifiability stress test | WP046 | G14 |
| WP073 | XI | Noise, missingness, bias and condition-mismatch tests | WP051 | G14 |
| WP074 | XI | Electronic-structure method and conformer-ensemble replacement tests | WP028 | G14 |
| WP075 | XI | Adversarial species models and counterexample search | WP050 | G14 |
| WP076 | XI | Independent reproduction and red-team audit | WP074, WP075 | G14 |
| WP077 | XII | Integrate all scientific evidence and domain of validity | WP050, WP076 | G15 |
| WP078 | XII | Manuscript main text, figures and result tables | WP077 | G15 |
| WP079 | XII | Supporting information and reproducible research archive | WP078 | G15 |
| WP080 | XII | Final scientific acceptance and version release | WP079 | G15 |
