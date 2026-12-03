# Hypothesis Analysis Log

Generated: 2026-12-03

## Methodology

- Metal pairs are NOT independent samples. Group by DOI + ligand pair.
- Evidence grade: L2 (Liu 2022: 28/28 verified; Mowafy 2014: 80/80 verified)
- Only L2+ data used for testing

## H01: 两端酰胺取代基分布均衡有利重稀土选择性

**Verdict:** PENDING

**n_independent_doi:** 1

**n_units:** 14金属对数（1个独立DOI）

**Evidence grade:** L2

**Key statistic:** 14个金属中12个logD_LI > logD_LII（La/Ce例外）；logD差中位数 +0.772；n_independent_doi=1，不做检验

**Limitation:** 仅1个独立DOI（Liu 2022），1对异构体；虽然方向与H01一致（LI symmetrical > LII for heavy REs），但跨结构留出不足（test_plan要求≥3对）。条件不匹配：LI条件来自ref.16，LII条件来自本文，不能直接比较logβ。

### Test Details

```json
{
  "paired_ttest": {
    "n": 14,
    "mean_diff": 333.73999999999995,
    "std_diff": 418.8624461011588,
    "t_stat": 2.981266876239255,
    "p_value": 0.010614421425465061,
    "cohens_d": 0.7967770878160773,
    "sign_n_pos": 12,
    "sign_n_neg": 2,
    "sign_p": 0.012939453125,
    "common_metals": [
      "La",
      "Ce",
      "Pr",
      "Nd",
      "Sm",
      "Eu",
      "Gd",
      "Tb",
      "Dy",
      "Ho",
      "Er",
      "Tm",
      "Yb",
      "Lu"
    ],
    "diffs": [
      -0.09999999999999998,
      -0.8099999999999998,
      0.9200000000000004,
      0.8799999999999994,
      24.580000000000002,
      41.13,
      71.63000000000001,
      130.04,
      189.04999999999998,
      487.06,
      841.44,
      873.57,
      855.3699999999999,
      1157.6000000000001
    ]
  },
  "slope_model": {
    "LI_slope": 0.2575867985235728,
    "LI_intercept": -14.733451646064074,
    "LI_r2": 0.9577641533437325,
    "LI_p_slope": 1.304400732560354e-09,
    "LII_slope": 0.17970517544962697,
    "LII_intercept": -10.324126821588301,
    "LII_r2": 0.9480481044220969,
    "LII_p_slope": 0.005206249288487008,
    "interaction_coeff": -0.07788162307394524,
    "interaction_t": -3.4943142556049964,
    "interaction_p": 0.0018684546046956463,
    "n": 14
  },
  "heavy_light_ratio": {
    "LI_heavy_light_ratio": NaN,
    "LII_heavy_light_ratio": NaN,
    "ratio_reduction": NaN
  }
}
```

## H04: 正构链长存在最优区间而非无条件单调

**Verdict:** PENDING

**n_independent_doi:** 1

**n_units:** 4个链长点（1个DOI）

**Evidence grade:** L2

**Key statistic:** 0/8金属二次项显著；3/8在C4-C10区间内有顶点；Fisher合并p=0.9619（合并多个金属，非独立检验）；不支持最优区间假说

**Limitation:** 仅1个独立DOI（Mowafy 2014），5个正构链长（C4/C6/C8/C10）的同条件系列；TDDGA为C10（tetradecyl）；方向一致（THDGA C6常为最优），但最优位置偏左端；缺乏第二来源留出；仅覆盖1.5 M HNO3/toluene条件。

### Test Details

```json
{
  "linear_fits": {
    "Dy": {
      "slope": -0.11599999999999996,
      "intercept": 5.771999999999999,
      "r2": 0.2979627989371124,
      "p_slope": 0.45414031204245126,
      "n": 4
    },
    "Er": {
      "slope": -0.12199999999999993,
      "intercept": 6.449,
      "r2": 0.48191678808483057,
      "p_slope": 0.30579773258449333,
      "n": 4
    },
    "Eu": {
      "slope": -0.15650000000000003,
      "intercept": 3.8979999999999997,
      "r2": 0.6274634130720209,
      "p_slope": 0.20787411791305482,
      "n": 4
    },
    "Gd": {
      "slope": -0.396,
      "intercept": 5.442,
      "r2": 0.6608065399688172,
      "p_slope": 0.18709992005854914,
      "n": 4
    },
    "La": {
      "slope": -0.027499999999999986,
      "intercept": 1.04,
      "r2": 0.672969966629588,
      "p_slope": 0.17965253299008233,
      "n": 4
    },
    "Lu": {
      "slope": -0.15700000000000003,
      "intercept": 7.394,
      "r2": 0.31226958890226125,
      "p_slope": 0.4411891295775813,
      "n": 4
    },
    "Nd": {
      "slope": -0.21749999999999997,
      "intercept": 3.495,
      "r2": 0.9396648044692735,
      "p_slope": 0.030636907825930537,
      "n": 4
    },
    "Sm": {
      "slope": -0.36849999999999994,
      "intercept": 5.146999999999999,
      "r2": 0.7186533741722511,
      "p_slope": 0.15226574082897243,
      "n": 4
    }
  },
  "quadratic_fits": {
    "Dy": {
      "coeffs": [
        -0.0025000000000001145,
        -0.0809999999999986,
        5.661999999999997
      ],
      "r2": 0.29840566873339336,
      "f_stat": 0.0006312334301234421,
      "p_quadratic": 0.9840087002844324,
      "vertex_x": -16.19999999999898,
      "has_max_in_range": false,
      "n": 4
    },
    "Er": {
      "coeffs": [
        -0.006250000000000193,
        -0.034499999999997255,
        6.173999999999992
      ],
      "r2": 0.4859640602234091,
      "f_stat": 0.007873519778281863,
      "p_quadratic": 0.9436584687807215,
      "vertex_x": -2.759999999999695,
      "has_max_in_range": false,
      "n": 4
    },
    "Eu": {
      "coeffs": [
        -0.041875000000000065,
        0.42975000000000096,
        2.0554999999999986
      ],
      "r2": 0.7712172158708808,
      "f_stat": 0.6283418717281132,
      "p_quadratic": 0.5732981651258423,
      "vertex_x": 5.131343283582093,
      "has_max_in_range": true,
      "n": 4
    },
    "Gd": {
      "coeffs": [
        -0.11625000000000024,
        1.2315000000000034,
        0.3269999999999902
      ],
      "r2": 0.8430365344907506,
      "f_stat": 1.1609707643158218,
      "p_quadratic": 0.47626710626566315,
      "vertex_x": 5.296774193548391,
      "has_max_in_range": true,
      "n": 4
    },
    "La": {
      "coeffs": [
        0.008124999999999988,
        -0.1412499999999999,
        1.3975000000000002
      ],
      "r2": 0.8609566184649609,
      "f_stat": 1.352000000000002,
      "p_quadratic": 0.45218213501256566,
      "vertex_x": null,
      "has_max_in_range": false,
      "n": 4
    },
    "Lu": {
      "coeffs": [
        0.041250000000000044,
        -0.7345000000000014,
        9.209000000000007
      ],
      "r2": 0.38125039589535625,
      "f_stat": 0.11148420384512925,
      "p_quadratic": 0.7948469081988088,
      "vertex_x": null,
      "has_max_in_range": false,
      "n": 4
    },
    "Nd": {
      "coeffs": [
        0.009375000000000008,
        -0.3487500000000002,
        3.9075000000000015
      ],
      "r2": 0.9452513966480447,
      "f_stat": 0.10204081632653007,
      "p_quadratic": 0.8031614184036905,
      "vertex_x": null,
      "has_max_in_range": false,
      "n": 4
    },
    "Sm": {
      "coeffs": [
        -0.11312500000000038,
        1.2152500000000044,
        0.16949999999998688
      ],
      "r2": 0.935379689474276,
      "f_stat": 3.3538420589258937,
      "p_quadratic": 0.31818378841738093,
      "vertex_x": 5.371270718232045,
      "has_max_in_range": true,
      "n": 4
    }
  },
  "combined_quadratic": {
    "fisher_chi2": 7.519677880658374,
    "combined_p": 0.9618978383673388,
    "n_significant_quadratic": 0,
    "n_metals_with_max_in_range": 3,
    "n_metals": 8,
    "c8_is_max_count": 0,
    "c8_is_max_ratio": 0.0
  }
}
```

## H02: 支化越靠近酰胺氮，重稀土选择性抑制越强

**Verdict:** PENDING

**n_independent_doi:** 1

**n_units:** 5个支化配体（1个独立DOI）

**Evidence grade:** L2

**Key statistic:** Branch distance vs Dy/La: slope=1.050, p=0.4232, r2=0.222; n_branched=5

**Limitation:** 仅1个独立DOI；支化类型混杂（甲基、异丁基、2-乙基己基、苯基）；TIBDGA/T2EHGGA/DMDPhDGA结构差异大，不能直接比较距离；Chen 2020仅有TODGA/TBDGA/THDGA/T2EHDGA部分数据，未提供完整14金属。

### Test Details

```json
{
  "selectivity_by_branch": {
    "ligand_ratios": {
      "TBDGA": {
        "D_La": 0.95,
        "D_Dy": 5.12,
        "D_Lu": 6.71,
        "Dy_La_ratio": 5.389473684210527,
        "Lu_La_ratio": 7.063157894736842,
        "branch_dist": null,
        "branch_type": "linear"
      },
      "THDGA": {
        "D_La": 0.88,
        "D_Dy": 5.62,
        "D_Lu": 6.95,
        "Dy_La_ratio": 6.386363636363637,
        "Lu_La_ratio": 7.8977272727272725,
        "branch_dist": null,
        "branch_type": "linear"
      },
      "TODGA": {
        "D_La": 0.75,
        "D_Dy": 4.32,
        "D_Lu": 5.31,
        "Dy_La_ratio": 5.760000000000001,
        "Lu_La_ratio": 7.079999999999999,
        "branch_dist": null,
        "branch_type": "linear"
      },
      "TDDGA": {
        "D_La": 0.81,
        "D_Dy": 4.78,
        "D_Lu": 6.21,
        "Dy_La_ratio": 5.901234567901234,
        "Lu_La_ratio": 7.666666666666666,
        "branch_dist": null,
        "branch_type": "linear"
      },
      "TIBDGA": {
        "D_La": 0.81,
        "D_Dy": 4.63,
        "D_Lu": 6.62,
        "Dy_La_ratio": 5.716049382716049,
        "Lu_La_ratio": 8.172839506172838,
        "branch_dist": 2.0,
        "branch_type": "iso-butyl"
      },
      "T2EHDGA": {
        "D_La": 0.72,
        "D_Dy": 4.93,
        "D_Lu": 6.35,
        "Dy_La_ratio": 6.847222222222222,
        "Lu_La_ratio": 8.819444444444445,
        "branch_dist": 2.0,
        "branch_type": "2-ethylhexyl"
      },
      "DMDPhDGA": {
        "D_La": 0.65,
        "D_Dy": 2.8,
        "D_Lu": 4.88,
        "Dy_La_ratio": 4.3076923076923075,
        "Lu_La_ratio": 7.507692307692308,
        "branch_dist": null,
        "branch_type": "aryl"
      },
      "DMDODGA": {
        "D_La": 0.55,
        "D_Dy": 2.53,
        "D_Lu": 3.95,
        "Dy_La_ratio": 4.6,
        "Lu_La_ratio": 7.181818181818182,
        "branch_dist": 1.0,
        "branch_type": "methyl"
      },
      "DIBDODGA": {
        "D_La": 0.88,
        "D_Dy": 3.84,
        "D_Lu": 4.23,
        "Dy_La_ratio": 4.363636363636363,
        "Lu_La_ratio": 4.8068181818181825,
        "branch_dist": 2.0,
        "branch_type": "iso-butyl"
      },
      "D2EHDODGA": {
        "D_La": 0.52,
        "D_Dy": 2.95,
        "D_Lu": 3.4,
        "Dy_La_ratio": 5.673076923076923,
        "Lu_La_ratio": 6.538461538461538,
        "branch_dist": 2.0,
        "branch_type": "2-ethylhexyl"
      }
    },
    "branched_n": 5,
    "slope_dy_la": 1.0499962229128899,
    "p_dy_la": 0.42322527412955346,
    "r2_dy_la": 0.2218873633901998,
    "slope_lu_la": -0.09742726409393061,
    "p_lu_la": 0.9643582071623336,
    "r2_lu_la": 0.0007838127707644059
  }
}
```

## H03: 亲脂性偏向整体强度，局部位阻偏向选择性曲线

**Verdict:** COUNTEREVIDENCED

**n_independent_doi:** 1

**n_units:** 1对同分异构体（1个独立DOI）

**Evidence grade:** L2

**Key statistic:** LI/LII logP identical (4.64), but mean logD differs (1.807 vs 1.216) and slope differs (0.2576 vs 0.1797); logP不决定曲线形状（反证）

**Limitation:** 仅1对同分异构体（Liu 2022），不能推广到所有配体；Mowafy/Chen系列无logP实测或计算值，无法独立验证；但同分子式clean test已足够反证H03中'亲脂性决定整体强度'部分。

### Test Details

```json
{
  "logp_vs_strength": {
    "LI_logP": 4.6408,
    "LII_logP": 4.6408,
    "LI_mean_logD": 1.8073006305567805,
    "LII_mean_logD": 1.2155126590698873,
    "LI_slope": 0.2575867985235728,
    "LII_slope": 0.17970517544962697,
    "note": "Same molecular formula -> identical logP; different mean logD and slope => logP does not determine selectivity curve shape"
  }
}
```

## H07: 取代基移动选择性平台位置

**Verdict:** NOT_IDENTIFIABLE

**n_independent_doi:** 2

**n_units:** 不可计算（数据不足）

**Evidence grade:** L2

**Key statistic:** Liu 2022: LI platform start Z=59, LII=59; Mowafy: only 8 metals, insufficient for reliable platform detection

**Limitation:** 需要至少10-12个连续金属才能可靠估计平台位置；Mowafy仅8金属，且覆盖La-Lu不连续（缺Tb, Ho, Tm）；跨2个独立DOI仍不足，且仅1对结构（Liu LI/LII），无法验证取代基移动平台的可迁移性。

### Test Details

```json
{
  "platform_detection": {
    "LI_platform_start_Z": 59,
    "LII_platform_start_Z": 59,
    "LI_first_diffs": {
      "58": 0.7318189159509503,
      "59": 0.28789067306094007,
      "60": 0.2152774560197222,
      "62": 0.8296046349711512,
      "63": 0.18030365368909784,
      "64": 0.20026389568839975,
      "65": 0.3193904896842057,
      "66": 0.13589544291930045,
      "67": 0.41310570934973745,
      "68": 0.21488372586200244,
      "69": 0.013723676452225053,
      "70": 0.025988950587978454,
      "71": 0.11540152423812122
    },
    "LII_first_diffs": {
      "58": 0.7857043882740895,
      "59": -0.06229192747041079,
      "60": 0.2911964929549379,
      "62": 0.3037839331222498,
      "63": 0.009234877276909637,
      "64": -0.10055333125576871,
      "65": 0.7087509197156627,
      "66": 0.01060105460718419,
      "67": 0.4247387105577358,
      "68": 0.06570863042280162,
      "69": -0.00750401291449343,
      "70": 0.24732387433396852,
      "71": 0.030338407194909323
    },
    "threshold_used": 0.3
  }
}
```

## H15: 取代基效应依赖改变类型：支化距离、分布不均衡和链长不是同一结构变量

**Verdict:** PENDING

**n_independent_doi:** 1

**n_units:** 10配体（1个独立DOI）

**Evidence grade:** L2

**Key statistic:** 5 structural change types detected; Kruskal-Wallis p=0.1428

**Limitation:** Mowafy系列中三种改变类型相互耦合（链长变化伴随分子量/体积整体变化）；无正交设计分离支化距离/分布/链长；Chen系列仅4配体且缺Dy/Er等重稀土。

### Test Details

```json
{
  "ligand_classification": {
    "TBDGA": {
      "type": "chain_length",
      "mean_D": 3.815,
      "std_D": 1.776499366732226,
      "linearity_r2": 0.9923719225512662
    },
    "THDGA": {
      "type": "chain_length",
      "mean_D": 4.140000000000001,
      "std_D": 1.8938584952419228,
      "linearity_r2": 0.9719812458184156
    },
    "TODGA": {
      "type": "chain_length",
      "mean_D": 3.00875,
      "std_D": 1.5849797908806282,
      "linearity_r2": 0.9752610668346519
    },
    "TDDGA": {
      "type": "chain_length",
      "mean_D": 2.8912500000000003,
      "std_D": 2.0438042806247374,
      "linearity_r2": 0.8895113900170948
    },
    "TIBDGA": {
      "type": "branched_unspecified",
      "mean_D": 3.7812500000000004,
      "std_D": 2.0367525469482053,
      "linearity_r2": 0.9996479666352364
    },
    "T2EHDGA": {
      "type": "branched_unspecified",
      "mean_D": 3.3725,
      "std_D": 2.0250108024403226,
      "linearity_r2": 0.955499719001076
    },
    "DMDPhDGA": {
      "type": "aryl",
      "mean_D": 2.29375,
      "std_D": 1.3205106729973823,
      "linearity_r2": 0.9393200947037033
    },
    "DMDODGA": {
      "type": "methyl_branch",
      "mean_D": 1.9487500000000002,
      "std_D": 1.0982422034779031,
      "linearity_r2": 0.9601446853853204
    },
    "DIBDODGA": {
      "type": "alkyl_branch",
      "mean_D": 2.7225,
      "std_D": 1.3512378584098361,
      "linearity_r2": 0.9397993044889904
    },
    "D2EHDODGA": {
      "type": "alkyl_branch",
      "mean_D": 2.0149999999999997,
      "std_D": 1.0671574391813046,
      "linearity_r2": 0.9481701957045554
    }
  },
  "type_comparison": {
    "kruskal_wallis_h": 6.872727272727268,
    "kruskal_wallis_p": 0.14276882056449874,
    "n_types": 5,
    "type_counts": {
      "chain_length": 4,
      "branched_unspecified": 2,
      "aryl": 1,
      "methyl_branch": 1,
      "alkyl_branch": 2
    }
  }
}
```

## H16: 配体结构决定镧系选择性曲线的交叉位置

**Verdict:** PENDING

**n_independent_doi:** 1

**n_units:** 1对配体（条件不严格匹配）

**Evidence grade:** L2

**Key statistic:** Crossover at Z*=58.53; Z*在La-Ce之间（轻端LII优）或Ce-Pr之间（重端LI优）；LI重稀土优势=0.797, LII=-0.160

**Limitation:** LI条件来自ref.16，LII条件来自本文2022，稀释剂（正辛醇/煤油40/60）、配体浓度等均未严格匹配；仅1对配体，无法验证Z*的可迁移性；test_plan要求≥3个独立结构系列。

### Test Details

```json
{
  "crossover_analysis": {
    "R_Z_values": {
      "57": -0.1326255652745909,
      "58": -0.18651103759773024,
      "59": 0.16367156293362062,
      "60": 0.087752525998405,
      "62": 0.6135732278473063,
      "63": 0.7846420042594947,
      "64": 1.085459231203663,
      "65": 0.6960988011722061,
      "66": 0.8213931894843222,
      "67": 0.8097601882763238,
      "68": 0.9589352837155245,
      "69": 0.9801629730822431,
      "70": 0.7588280493362531,
      "71": 0.8438911663794652
    },
    "crossover_points": [
      58.53261080737514
    ],
    "n_crossings": 1,
    "LI_heavy_light_advantage": 0.7972010962679092,
    "LII_heavy_light_advantage": -0.15956830143616058
  }
}
```

