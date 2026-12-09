# U042 来源冻结报告

**生成**：`scripts/pe_g222_u042_freeze.py`

---

## 一、来源

| 项 | 值 |
|---|---|
| doi | 10.1039/d2nj05663a |
| title | Synthesis and evaluation of new modified diglycolamides with different stereochemistry for extraction of tri- and tetravalent metal ions |
| journal | New Journal of Chemistry |
| volume | 47 |
| issue | 10 |
| pages | [{'page': 1, 'file': 'page01_dpi300.png', 'sha256': '7dc8eee436d50eefda3f9274ff42dc8b2b63b3477e253a7a8da74ad9da9d7187', 'bytes': 2152210}, {'page': 2, 'file': 'page02_dpi300.png', 'sha256': '6a03f82782f40ad2a4a10fa1aceb96f4b8e1481a98344f63eb0c009a388f5a51', 'bytes': 844903}, {'page': 3, 'file': 'page03_dpi300.png', 'sha256': '146071d808781714586c313388db1d360e7515023a764fde4c6e18eb860b7f03', 'bytes': 941814}, {'page': 4, 'file': 'page04_dpi300.png', 'sha256': '35770c7456de3b3ce02957550e8852146243ebcd14ac94ecead82da050182128', 'bytes': 1021691}, {'page': 5, 'file': 'page05_dpi300.png', 'sha256': '8bd825474226065cba93990db3b544842a99a1d98afbb731e6aa1d3868acd8b7', 'bytes': 1101341}, {'page': 6, 'file': 'page06_dpi300.png', 'sha256': '9b8ec949b5ad16a5207eef78477b710d99e532ccb26a5c056b922165d9c097f3', 'bytes': 1119227}, {'page': 7, 'file': 'page07_dpi300.png', 'sha256': '21789dbb132a520d063f1984d8dea8d2b8800a7cff2d4688809618e09caa3ab6', 'bytes': 1118220}, {'page': 8, 'file': 'page08_dpi300.png', 'sha256': '7f05e30959329401951061b709e9346a919cb7962e8c6b7ffc8bdc4204e8c333', 'bytes': 1086879}, {'page': 9, 'file': 'page09_dpi300.png', 'sha256': '355c9671007423167f19131003dc6046d035ad5f62a7017fbf6d4bfceb5fea73', 'bytes': 1059048}, {'page': 10, 'file': 'page10_dpi300.png', 'sha256': 'b6ff06f0d81cac77069f7ebf0aef8870f0e756d7d80278440d6adbf137fd9cb8', 'bytes': 438205}] |
| year | 2023 |
| license | CC BY 3.0 |
| 作者 | Laura Diaz Gomez; Andreas Wilden; Dimitri Schneider; Zaina Paparigas; Giuseppe Modolo; Maria Chiara Gullo; Jurriaan Huskens; Willem Verboom |
| 获取地址 | `https://ris.utwente.nl/ws/portalfiles/portal/349808629/d2nj05663a.pdf` |
| SHA256 | `bead7dd0caef3703b77b812abddcab6030f0f76634f2103974a27d21063fd074` |
| 字节数 | 1454869 |
| 页数 | 10 |

**★ 获取说明**：此前 research.utwente.nl/files/... 返回 403；本路径 /ws/portalfiles/portal/ 可直达

## 二、Figure 4

**位置**：Figure 4（印刷页 4622 = PDF 第 5 页，0-based index 4）

**目标序列**：14 个 Ln（不含 Pm）的 distribution ratio vs 1/r，黄色空心菱形 = syn-Et-Me-TDDGA 5A

**图像对象**：`p5_xref108.png（982x686，目视确认为 Figure 4）`

**★★ 一条必须记录的观察**：**该 PDF 的文本层中【没有「Figure 4」字样**）——图注是**栅格化的**。
**⇒ 因此不能靠文本检索定位图，必须渲染页面目视确认。**

## 三、实验条件

| 项 | 值 |
|---|---|
| extractant | 0.1 mol/L DGA |
| diluent | n-dodecane |
| metal | Ln 各 1e-5 mol/L |
| acidity | 7.4 mol/L HNO3（Figure 4 caption） |
| phase_ratio | O:A = 1:1（各 500 uL） |
| contact | 30 min |
| temperature | 22 C |
| shake | 2200 rpm |
| analysis | ICP-MS (PerkinElmer NexION 2000C) |
| D_definition | [M]org/[M]aq |

## 四、不确定度

- **source**：single measurements（正文 Results）
- **author_statement**：0.01 <= D <= 100 时 +-5%；超出此范围更大
- **warning**：±5% 是测量不确定度，不是重复实验 SD，也不是逐点置信区间

## 五、验收校验

| 检查 | 结果 | 细节 |
|---|---|---|
| PDF 可重复读取 | ✅ | 页数 10 |
| PDF SHA256 可复算 | ✅ | bead7dd0caef3703… |
| 整页渲染齐全 | ✅ | 10/10 |
| 第 5 页含多个图像对象 | ✅ | 4 个 |
| Figure 4 图像对象已落盘 | ✅ | xref=108 |

## 六、未完成项

- **ESI 仍未获取**（RSC suppdata 返回 404；审计文档称其可读但未落盘）⇒ U042 的 `esi.pdf` 一项 **PENDING**
- Figure 4 的**裁剪图**尚未产出（整页渲染已有）—— 将在 U043 中产出
