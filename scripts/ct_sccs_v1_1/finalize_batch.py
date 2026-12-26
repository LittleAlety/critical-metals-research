"""Package a partial scientific recovery without pretending future WPs ran."""
from pathlib import Path
import sys,json,csv,hashlib,re,subprocess
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from ct_sccs.recovery import SPECIES_FIELDS
OUT=ROOT/'outputs/ct_sccs_v1_1'; P=ROOT/'research_program/ct_sccs_v1_1'
NOW=datetime.now(timezone.utc).isoformat()

def dump(p,v):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def text(p,v):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(v,encoding='utf-8')
def table(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(rows)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    summary=json.loads((OUT/'AUDIT_SUMMARY.json').read_text())
    ensemble=json.loads((OUT/'ML1_ENSEMBLE_RECOVERY.json').read_text())
    spread=json.loads((OUT/'METHOD_SPREAD_RECOMPUTED.json').read_text())
    baseline=json.loads((P/'BASELINE_SNAPSHOT.json').read_text())
    candidates=list(csv.DictReader((ROOT/'structures/ct_sccs_v1_1/CANDIDATE_MANIFEST.csv').open()))
    # Archive index is by reference, without copying historical trees.
    index=[]
    for prefix in ['outputs/ct_sccs_v1','structures/ct_sccs_v1','calculations/ct_sccs_v1','scripts/ct_sccs_v1','research_program/ct_sccs_v1']:
        for p in (ROOT/prefix).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                index.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    table(OUT/'EXISTING_ARTIFACT_INDEX.csv',index)
    # Exact textual witnesses are review candidates, not blanket invalidations.
    witnesses=[]
    for prefix in ['scripts/ct_sccs_v1','outputs/ct_sccs_v1','research_program/ct_sccs_v1','theory/ct_sccs_v1','manuscripts/ct_sccs_v1']:
        for p in (ROOT/prefix).rglob('*'):
            if p.suffix not in ['.py','.json','.md','.yaml','.csv']: continue
            for i,line in enumerate(p.read_text(encoding='utf-8',errors='replace').splitlines(),1):
                if re.search(r'shared_n|stoichiometry_n|n=3|ML3|validated within|closest_methods|benchmark_kJ',line):
                    witnesses.append({'path':p.relative_to(ROOT).as_posix(),'line':i,'excerpt':line[:500],
                                      'disposition':'REVIEW_SCOPE; exact meaning must be adjudicated','trigger':'identity or target-dependent method claim'})
    table(OUT/'CLAIM_TEXT_WITNESSES.csv',witnesses)
    schema={'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','required':list(SPECIES_FIELDS),'properties':{}}
    for k in SPECIES_FIELDS:
        if k in ['n_ligand','n_nitrate_total','n_nitrate_inner','n_water','coordination_number']:
            schema['properties'][k]={'type':['integer','null'],'minimum':0}
        elif k=='multiplicity': schema['properties'][k]={'type':['integer','null'],'minimum':1}
        elif k=='formal_charge': schema['properties'][k]={'type':['integer','null']}
        else: schema['properties'][k]={'type':['string','null']}
    schema['description']='Null is unknown, never permission to enter production; Ln(III)/neutral DGA charge balance checked by validate_species_v2.'
    dump(ROOT/'configs/ct_sccs_v1_1/complex_species.schema.json',schema)
    inv=json.loads((OUT/'HISTORICAL_ML1_STRUCTURE_MAP.json').read_text())
    species=[]
    for path,r in inv.items():
        species.append({'structure_path':path,**{k:r.get(k) for k in SPECIES_FIELDS},
                        'ligand_id':'LII' if 'LII' in path else 'LI','phase':'gas_geometry_or_unspecified; inspect input',
                        'reference_state':None,'evidence_grade':'COORDINATE_INVENTORY',
                        'coordination_number':None,'coordination_number_geometric_3A':r['coordination_number_geometric'],
                        'n_nitrate_inner':None,'n_nitrate_inner_geometric_3A':r['n_nitrate_inner_geometric']})
    table(ROOT/'data/ct_sccs_v1_1/species_registry_v2.csv',species)
    accounting=OUT/'raw_hpc/HPC_ACCOUNTING.txt'
    lines=accounting.read_text(encoding='utf-8-sig').strip().splitlines()
    history=list(csv.DictReader(lines,delimiter='|'))
    table(OUT/'HPC_LIVE_STATUS.csv',[{**r,'checked_at_utc':NOW} for r in history])
    # Allocated CPUTime, not measured CPU utilization. Ignore .batch/.extern duplicates.
    def seconds(s):
        days=0
        if '-' in s: d,s=s.split('-'); days=int(d)
        h,m,sec=map(int,s.split(':')); return days*86400+h*3600+m*60+sec
    corehours=sum(seconds(r['CPUTime'])/3600 for r in history if '.' not in r['JobID'])
    dump(OUT/'COMPUTE_COST.json',{'historical_listed_jobs_allocated_core_hours':corehours,
         'scope':'only 11 explicitly queried job IDs, not total project cost',
         'r3_allocated_core_hours':seconds(next(r['CPUTime'] for r in history if r['JobID']=='5236596'))/3600,
         'new_pilot_max_allocated_core_hours':4,'new_pilot_measured_cost':'pending accounting',
         'new_production_jobs_submitted':0})
    literature=[
        {'doi':'10.1021/acscentsci.8b00223','url':'https://acs.figshare.com/articles/journal_contribution/6515942',
         'evidence':'La and Yb TEDGA3(NO3)3 computed coordinates from SI; carbonyl/ether core geometry; outer nitrates',
         'independence':'different ligands and source from historical LI/LII target','limit':'computed template, not experimental geometric validation; not independent blinded target after reading',
         'use':'proposal geometry only','access':'SI full download; sha256 and CC BY-NC 4.0 metadata retained'},
        {'doi':'10.1039/C4DT01775G','url':'https://pubs.rsc.org/en/content/articlelanding/2015/dt/c4dt01775g',
         'evidence':'Eu TODGA 1:3 inner-shell 9 oxygen donor EXAFS evidence',
         'independence':'different source and ligand; does not use LI/LII selection ratio','limit':'Eu/TODGA solid salt, not matched La/Lu LI/LII liquid',
         'use':'coordination motif support; numeric distances not yet extracted','access':'publisher abstract/search record'},
        {'doi':'10.1039/D1RA07020G','url':'https://pmc.ncbi.nlm.nih.gov/articles/PMC8978646/',
         'evidence':'historical LI/LII identity and varying apparent stoichiometry context',
         'independence':'NOT independent: historical target source','limit':'must not qualify methods or new blinded tests',
         'use':'historical context only','access':'indexed primary-paper text'}]
    table(OUT/'COORDINATION_LITERATURE.csv',literature)
    dump(OUT/'SOURCE_REUSE_AUDIT.json',{'sources':literature,'new_blind_target_acquired':False,'target_custody_status':'PROSPECTIVE_BLOCKED','reason':'no independently isolated custodian or target execution environment exists in this run'})
    # Every unexecuted WP stays planned. No artificial success percentage.
    active={81:('PARTIAL','repository/queue snapshot','remaining environment and all branch semantics not certified'),
            82:('PARTIAL','80-WP artifact/content triage','full scientific acceptance audits not complete'),
            83:('PARTIAL','SMILES/InChI/formula and WP019 inferred topology','paper-figure identity correspondence still unverified'),
            84:('PARTIAL','58 local XYZ inventory; WP019 ML1 confirmed','not all historical SDF/output coordinate blocks reconciled'),
            85:('PARTIAL','direct/transitive impact map and exact textual witnesses','claim-by-claim manuscript verdict incomplete'),
            86:('PARTIAL','explicit species schema and legacy inventory registry','full migration of every consumer not complete'),
            87:('PARTIAL','raw output recovery and convergence/electron reparse','SCF stability and all historical settings not certified'),
            88:('PARTIAL','raw five-method/eight-medium and r3 numerical reconciliation','not all source uncertainties audited'),
            89:('PARTIAL','scientific fields preserved; conservative production dependency gates','whole state-transition model not fully migrated'),
            90:('PARTIAL','chemical identity correction published in batch report','WP081-089 full gates not satisfied'),
            91:('PARTIAL','independent coordination motif and SI coordinate recovery','matched experimental distance benchmark absent'),
            92:('PARTIAL','8 ML2 initial proposals','only outer nitrate/deleted-third-ligand topology; not validated'),
            93:('PARTIAL','8 ML3 initial proposals','only outer nitrate motif; Lu borrows Yb geometry; not validated'),
            94:('PARTIAL','independent core conformers with joint steric beam selection','handedness/symmetry/topology coverage not established'),
            95:('WAITING_HPC','2 capped ML3 ORCA capability/cost pilots','not independent method benchmark or low-cost method validation'),
            108:('PARTIAL_CONTROL_ONLY','four ML1 seed proxy and omissions','not ML2/ML3 ensemble; no physical basin weights'),
            121:('PARTIAL','source reuse audit','no new protected target selection; blind target not acquired'),
            122:('PROSPECTIVE_BLOCKED','hash-only custody explicitly rejected','no real independent access isolation'),
            131:('PARTIAL','gauge and rectangle invariants proved algebraically','no novelty verdict'),
            132:('PARTIAL','fixed-reservoir multispecies response identity and numerical checks','no calibrated physical species model'),
            133:('PARTIAL','minimal measurements linked to nonidentifiability','no experiment performed'),
            136:('PARTIAL','separate standard algebra and new application candidates','systematic novelty review incomplete')}
    states=[]
    for i in range(81,141):
        status,work,limit=active.get(i,('PLANNED','not executed','requires upstream scientific evidence'))
        states.append({'id':f'WP{i:03d}','execution_status':status,'actual_work':work,'limitation':limit,
                       'scientific_acceptance':'NOT_CERTIFIED','prediction_qualification':'NOT_QUALIFIED'})
    dump(P/'CURRENT_STATE.json',{'checked_at_utc':NOW,'work_packages':states,'production_gate':'CLOSED',
                                'no_completion_fraction_reported':True,'overall_verdict':'PARTIAL_RECOVERY; THEORY_NOT_SCIENTIFICALLY_CLOSED'})
    # YAML permits JSON syntax and avoids requiring another registry runtime.
    dump(P/'WP_REGISTRY.yaml',{'version':'1.1-recovery','work_packages':states})
    dump(P/'BRANCH_LINEAGE.json',{k:v for k,v in baseline.items() if k.startswith('merge_base') or k in ('head','branches','remote_heads','ancestor_reference_to_head')})
    dump(P/'COMPUTE_BUDGET.yaml',{'new_pilot_jobs':[5407878,5407879],'total_max_allocated_core_hours':4,
                                  'new_production_allowed':False,'paid_resource_expansion_allowed':False})
    dump(P/'ACCEPTANCE_GATES.yaml',{'legacy_gates':'research_program/ct_sccs_v1/ACCEPTANCE_GATES.yaml (unchanged)',
         'gates':{'G16':'actual ligand inventory and formula, no nitrate alias',
                  'G17':'input/output/coordinate identity match','G18':'claim propagation reviewed',
                  'G19':'independent geometry AND energy benchmark; no target-based method choice',
                  'G20':'multiligand geometry validation','G21':'common chemical potentials/reference states',
                  'G22':'explicit physical basin weights and symmetry','G23':'complete uncertainty sources',
                  'G24':'independent externally verified access isolation','G25':'no double counted terms',
                  'G26':'claims match qualified evidence','G27':'systematic novelty review','G28':'actual independent reproduction'},
         'current_numeric_audit_tolerances':{'historical_ddE_reparse_kJ':1e-5,'integer_formula_atom_count':0,
             'bond_scale_sensitivity_grid':[1.1,1.2,1.25],'geometric_contact_cutoff_A':3.,
             'note':'3A is a descriptive inventory threshold, not validated coordination definition'},
         'future_production_tolerances':'UNFROZEN: define independently before production, no retrospective acceptance'})
    dump(OUT/'INVALIDATED_SCOPE.json',{'confirmed_error':'84 atoms represent Ln(L)(NO3)3, not Ln(L)3(NO3)3',
        'withdrawn_scope':['historical geometries as ML3','historical ensemble as multiligand cooperativity','WP028 as independent method qualification'],
        'retained_scope':['ML1 local coordination/method sensitivity control','raw numerical outputs with qualified physical meaning'],
        'historical_data_deleted':False,'physical_predictions_allowed':False})
    report=f'''# CT-SCCS v1.1 首批实证恢复与科学纠偏

检查时间：{NOW}；用户时区 Asia/Shanghai，2026-12-27。状态：部分恢复，尚未科学结题。

## 研究问题与实际方法

本批优先核查历史84原子配合物是否真含3个配体。读取原始XYZ，移除金属后以共价半径连接图识别DGA、硝酸根和水；交叉检查元素组成、不同连接阈值和RDKit推断拓扑。XYZ本身不提供总电荷、多重度或氧化态。3 Å金属–氧接触只作描述，不能代替经过物理验证的配位数。

## A. 改变科学解释的发现

扫描{summary['structure_count']}个本地历史坐标（包含重复输入/输出副本，不是独立样本），默认阈值下全部为 **1个C22H44N2O3配体+3个硝酸根+1个La/Lu**。元素组成无不一致。{len(summary['bond_scale_sensitive'])}个初始结构在共价半径缩放1.10/1.20/1.25下敏感，保留警示，不据此声称稳健结构身份认证。WP019初始及优化结构另外进行中性配体片段的RDKit键级/拓扑复核，详见STRUCTURE_IDENTITY_TEST.json。

因此84原子模型是 **ML1**。它可以检验局部配位/硝酸根竞争和方法敏感性，不能验证ML3多配体协同机制。旧WP019把总氮数5写作硝酸根氮，并用shared_n=3混淆配体和硝酸根。

WP001–WP080的REPORT.md均为“No detailed report supplied.”；这不否定其所有数值，但详细验收证据确实缺失。自动审计只做文件和内容分诊，不冒充80项科学复核完成。现有EXECUTED_PASS与结果缺数/阻塞的直接冲突有{summary['execution_scientific_conflicts']}项。

WP028把与历史目标实验双差的接近程度写入方法选择依据。该冻结不能作为独立验证，不应凭D3BJ远离目标就排除色散。历史冻结文件保留，生产方法V2仍未冻结。

## B. 原始计算恢复与数值结果

从真实超算取回历史ORCA原始输出并按字节哈希、无损gzip归档。r3作业5236596已经COMPLETED；三个输出均SCF收敛、几何收敛并正常结束。恢复的是历史计算，不算本轮新增DFT结果。

符号约定统一为 A=Lu、B=La、I=LI、II=LII；ΔΔG=G(Lu,LI)+G(La,LII)−G(La,LI)−G(Lu,LII)。交换任一标签时应反号。

五种电子能设置完整跨度 **{spread['electronic_five_method_span_kJ']:.9f} kJ/mol**，基组单独跨度 **{spread['basis_only_span_kJ']:.9f} kJ/mol**。水/辛醇/甲苯CPCM结果和气相谐振子Gibbs分别复算，绝不与实验萃取自由能等同。

第4种子补齐四态，其电子能双差 **{ensemble['single_seed_ddE_kJ']['20261220']:+.9f} kJ/mol**；四种子电子能系综代理 **{ensemble['statewise_ddE_proxy_kJ']:.9f} kJ/mol**。逐个状态候选留一的最大变动 **{max(abs(r['change_kJ']) for r in ensemble['leave_one_state_candidate_out']):.9f} kJ/mol**。这些是电子能敏感性代理，未去除对称重复盆地、未获得物理盆地自由能、未包含完整热化学和溶剂化，不能视为可信系综。

r3原始软件版本实际为ORCA 7.0.0，不能照抄旧报告的6.1.1。La ECP替代46电子，364−46=318；Lu替代28电子，378−28=350，与输出一致。此项仅证明电子数记账一致，不证明相对能精度、SCF稳定性或多参考适用性。

## C. 化学结构与代码修复

修复WP019生成器，分开n_ligand/n_nitrate_total/n_water；修复WP017对实验多物种选择性的过度限制；修复build_status.py不再丢失科学状态，并禁止仅凭工程关闭状态解锁生产依赖。历史RESULTS.json未覆盖。

从Baldwin等2018独立公开SI恢复La/Yb三TEDGA配合物几何。该SI样例标题把TMDGA/TEDGA混用，按实际C12H24N2O3片段确定采用TEDGA坐标表，不按标题猜身份。构造16个ML2/ML3候选，覆盖La/Lu×LI/LII×2初始构象：ML2=155原子，ML3=226原子。SDF逐个核验配体连接关系、数量及电荷。

局限：只构造外层硝酸根拓扑；ML2由三配体骨架去掉一个配体提出，未证明其配位完整性；Lu借用Yb几何；长链用固定核心的有机MMFF松弛和跨配体几何排斥筛选，不把其能量当作镧系基准；未证明两个提案属于不同物理盆地。全部PROPOSAL_UNVALIDATED。

## D. 实际验证

21个指定专项测试文件全部已建立并运行，另增加响应界限测试。完整本批+既有ct_sccs测试结果见TEST_RESULTS.json和pytest-results.xml。测试检查化学记账、异常拒绝、原始输出、热力学代数和保守门禁；不证明化学机制成立。当前上下文内的复核只称自我复核，没有独立复现。

## E. 纠正的历史主张

撤回ML1几何作为ML3联合配位证据的解释资格；撤回WP028独立方法验证资格；撤回工程EXECUTED_PASS可直接代表科学完成的推断。保留全部原始数值和负结果。原有形式化代数并不因ML1错误自动失效。

## F. 未解决问题与不可解锁门禁

G19独立几何/相对能基准仍未通过；G20多配体结构尚未验证；G22物理盆地权重与遗漏风险尚不受控；液相物种、活度、标准态和自由能循环未闭合；G24真实隔离的目标保管不存在。P6必须保持PROSPECTIVE_BLOCKED。本批建立的协方差传播、化学势和遗漏配分函数界限只是工具与条件性定理，没有凭空给出物理参数。

## G–H. 实时超算及成本

历史作业5194946和5217027为TIMEOUT，5236596为COMPLETED。运行中的5407234/5407123工作目录属于uer_v1_2，未取消或更改。查询的11个历史作业总分配CPUTime约 **{corehours:.3f}核时**（只统计顶层JobID，不重复计batch/extern，不是全部项目耗时）。r3约26.698核时。

本轮新增两个能力/成本pilot：**5407878（La）、5407879（Lu）**；4核/作业，30分钟上限，最大总4核时，PBE/def2-SVP/CPCM甲苯单点，无优化/频率。输入经远端SHA256核对，协议在提交前保存。它们是SCF成本试验，不是正式生产或方法验证通过。实时排队/运行状态以HPC_PILOT_LIVE.txt为准。

## I. Git谱系

恢复分支research/ct-sccs-v1-1-recovery基于本地178e01c（8a08b5e的后继，含r3提交记录）。远端长期分支仍为8a08b5e，u388参考为052ccca。远端同名u387分支已有另一路历史，未覆盖、未合并、未force-push。原有3个未跟踪日报/周报保持原状，不纳入本批。

## J–K. 下一批与科学裁决

先读取两个pilot的实际SCF成本、结束状态与电子数，决定是否具备继续方法基准计算的资源条件；补齐匹配的Ln–O外部数据、独立小体系相对能基准和ML2混合硝酸根/水拓扑。随后才讨论生产方法冻结和联合系综。独立目标必须由具有真实访问隔离的外部保管流程解决，不能用本上下文中的另一角色或答案哈希替代。

当前裁决：**化学身份纠偏有实证支持；机制与预测未通过；只允许部分恢复结题，不宣告统一理论成立。** 本批WP状态均按实际进展登记PARTIAL/WAITING_HPC/PROSPECTIVE_BLOCKED，未执行工作包仍PLANNED。
'''
    text(P/'CHEMICAL_IDENTITY_RECOVERY_REPORT.md',report)
    text(P/'SESSION_HANDOFF.md',f'''# 下一次继续执行

本批完整结论见CHEMICAL_IDENTITY_RECOVERY_REPORT.md。不要重复提交pilot 5407878/5407879。先通过hpc doctor，再查询队列、sacct、输出；不得取消uer_v1_2的其他作业。

工作目录：~/project/ct_sccs_v1_1/pilot_La 与 pilot_Lu；文件名La_LI_ML3_outer_v0和Lu_LI_ML3_outer_v0。取回.out、.timing.txt和Slurm日志，记录SCF迭代/峰值内存/墙时/CPUTime；按原始输入SHA核对身份。它们没有优化也没有频率，不可宣称稳定几何。

依次复算：audit_recovery.py、reconcile_numerics.py；运行pytest tests/ct_sccs_v1_1 tests/ct_sccs。历史文件保持不动。G19/G20/G22/G24仍关，禁止放大生产。尚未执行WP不得关闭。

现有独立来源仅提供计算模板和Eu/TODGA配位证据，不能据此声称La/Lu LI/LII独立基准通过。数学界限的遗漏配分比上界尚未独立获得，不得认证预测方向。
''')
    text(P/'SPECIES_SCHEMA_MIGRATION.md','''# 计量字段迁移

旧shared_n和stoichiometry_n保留在历史冻结输出中；新记录显式分开配体、硝酸根、水和接触几何。新schema中null表示未知，不默认零或合格。形式电荷需来自输入或明确Ln(III)/中性DGA/硝酸根模型；XYZ中不推定。几何接触与物理内/外配位分类分开存储。所有旧代码消费者迁移尚未完成，因此生产门禁仍关闭。
''')
    text(OUT/'HISTORICAL_CORRECTION_NOTICE.md','''# 历史科学解释纠正

WP019的84原子四态结构确认为Ln(L)(NO3)3，即ML1；3指硝酸根数，并非DGA配体数。历史原始结构和计算保留，可作为ML1对照；不能继续解释为ML3多配体联合配位及萃取自由能预测。WP028目标接近程度选择方法不能作为独立基准。完整证据见COMPLEX_STOICHIOMETRY_AUDIT.csv、STRUCTURE_IDENTITY_TEST.json、CLAIM_IMPACT_MAP.csv及原始输出索引。
''')
    dump(OUT/'PREDICTIVE_CLOSURE_VERDICT.json',{'C1_math':'PARTIAL_ALGEBRA_CHECKED','C2_identity':'ML1_CONFIRMED; ML2_ML3_PROPOSALS_ONLY',
        'C3_methods':'INDEPENDENT_VALIDATION_NOT_PASSED','C4_ensemble':'NOT_CONVERGED',
        'C5_liquid_cycle':'NOT_CLOSED','C6_independent_physical_parameters':'INSUFFICIENT',
        'C7_P6':'PROSPECTIVE_BLOCKED','C8_baselines':'NOT_EVALUATED','C9_transferability':'NOT_EVALUATED',
        'C10_novelty':'NOT_ESTABLISHED','C11_independent_reproduction':'NOT_PERFORMED',
        'C12_domain':'ML1 control and unvalidated proposal domain explicitly restricted',
        'project_complete':False})
    print('Partial scientific recovery packaged; no theory or production acceptance asserted.')

if __name__=='__main__': main()
