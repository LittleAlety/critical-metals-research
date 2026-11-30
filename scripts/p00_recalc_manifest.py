#!/usr/bin/env python3
"""
P00 §1: 重算 BASELINE_MANIFEST.json
- 统计当前仓库文件数/字节数
- 保留原文件，新增 snapshot 字段
- 不改动任何原始数据
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

REPO = Path(__file__).parent.parent
OUT_DIR = REPO / 'outputs' / 'p00'
MANIFEST_PATH = OUT_DIR / 'BASELINE_MANIFEST.json'

# 排除规则
EXCLUDE_DIRS = {'.git', '__pycache__', '.pytest_cache', '.dsh', 'node_modules'}
EXCLUDE_FILES = {'.gitignore', '.DS_Store', 'Thumbs.db'}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def should_exclude(path):
    parts = path.parts
    for excl in EXCLUDE_DIRS:
        if excl in parts:
            return True
    if path.name in EXCLUDE_FILES:
        return True
    # 排除 outputs 下的审计产物（可选：manifest 自身不参与统计）
    if path == MANIFEST_PATH:
        return True
    return False

def main():
    # 1. 统计当前仓库
    file_count = 0
    total_bytes = 0
    by_ext = defaultdict(lambda: {'count': 0, 'bytes': 0})
    sample_hashes = []
    
    all_files = sorted(REPO.rglob('*'))
    for p in all_files:
        if not p.is_file():
            continue
        if should_exclude(p):
            continue
        file_count += 1
        size = p.stat().st_size
        total_bytes += size
        by_ext[p.suffix.lower()]['count'] += 1
        by_ext[p.suffix.lower()]['bytes'] += size
        # 采样前 10 个文件的 hash
        if len(sample_hashes) < 10:
            try:
                sample_hashes.append({
                    'path': str(p.relative_to(REPO)),
                    'sha256': sha256_file(p),
                    'bytes': size
                })
            except Exception:
                pass
    
    # 2. 读取原 manifest（保留旧声明）
    old_manifest = {}
    if MANIFEST_PATH.exists():
        try:
            with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
                old_manifest = json.load(f)
        except Exception:
            pass
    
    old_file_count = old_manifest.get('file_count')
    old_total_bytes = old_manifest.get('total_bytes')
    
    # 3. 构造新 manifest
    now_utc = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    
    new_manifest = {
        "phase": "P00",
        "snapshot_at": now_utc,
        "snapshot_scope": "仓库全量（含 C210–C218 产出），基于当前 working tree 扫描",
        "git_head": old_manifest.get('git_head', 'unknown'),
        "git_tag": old_manifest.get('git_tag', 'p00-baseline (claimed; local tag -l empty)'),
        "file_count": file_count,
        "total_bytes": total_bytes,
        "file_count_previous_claim": old_file_count,
        "total_bytes_previous_claim": old_total_bytes,
        "known_prior_error": (
            f"此前记录 file_count={old_file_count}, total_bytes={old_total_bytes}；"
            f"实测 file_count={file_count}, total_bytes={total_bytes}；"
            f"差异原因：未明确排除规则、或扫描时点不同"
        ),
        "exclusion_rules": [
            ".git/",
            "__pycache__/",
            ".pytest_cache/",
            ".dsh/",
            "node_modules/",
            "BASELINE_MANIFEST.json（自身不参与统计）"
        ],
        "by_extension": {
            ext: {
                "count": stats['count'],
                "bytes": stats['bytes']
            }
            for ext, stats in sorted(by_ext.items())
        },
        "sample_sha256": sample_hashes,
        "blocked_items": [
            "git tag p00-baseline 本地不存在（git tag -l 为空）",
            "MANIFEST.sha256 历史存在 9 处不匹配（P00 审计时记录）",
            "sympy 未安装，公式验证仅采样执行"
        ],
        "known_defects": [
            "CALIBER_CARD missing in early audit scripts (w1-w23)",
            "无 CI/CD (.github/workflows 缺失)",
            "无 requirements.txt / environment.yml",
            "datasets/raw/ 排除在版本控制外，无来源元数据",
            "FORMULA_AUDIT.md 历史仅覆盖 169/448 条（见 FORMULA_AUDIT 修复）"
        ],
        "manifest_sha256": None  # 将在写入后计算
    }
    
    # 4. 写入
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(new_manifest, f, indent=2, ensure_ascii=False)
    
    # 5. 计算自身 hash
    manifest_sha256 = sha256_file(MANIFEST_PATH)
    new_manifest['manifest_sha256'] = manifest_sha256
    with open(MANIFEST_PATH, 'w', encoding='utf-8') as f:
        json.dump(new_manifest, f, indent=2, ensure_ascii=False)
    
    print(f"=== BASELINE_MANIFEST.json 重算完成 ===")
    print(f"文件数: {file_count}")
    print(f"总字节: {total_bytes}")
    print(f"原声称: {old_file_count} 文件 / {old_total_bytes} 字节")
    print(f"差异: {file_count - (old_file_count or 0)} 文件, {total_bytes - (old_total_bytes or 0)} 字节")
    print(f"Top 5 扩展名:")
    for ext, stats in sorted(by_ext.items(), key=lambda x: x[1]['bytes'], reverse=True)[:5]:
        print(f"  {ext or '(无)'}: {stats['count']} 文件, {stats['bytes']:,} 字节")
    print(f"\nWrote {MANIFEST_PATH}")
    print(f"SHA256: {manifest_sha256}")

if __name__ == '__main__':
    main()
