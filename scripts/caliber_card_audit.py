#!/usr/bin/env python3
"""
P00 §4: CALIBER_CARD 覆盖率检查
检查 scripts/*.py 文件头是否包含 7 项 CALIBER_CARD：
目的/输入/输出/单位/口径/局限/可复现
"""

import re
from pathlib import Path

REPO = Path(__file__).parent.parent
SCRIPTS_DIR = REPO / 'scripts'

# 7 个必需字段（支持中英文混用）
REQUIRED_FIELDS = ['目的', '输入', '输出', '单位', '口径', '局限', '可复现']

def check_caliber_card(file_path):
    """检查单个脚本的 CALIBER_CARD"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read(3000)  # 只读前 3000 字节（文件头）
    except Exception as e:
        return {
            'file': file_path.name,
            'has_card': False,
            'found_fields': [],
            'missing_fields': REQUIRED_FIELDS,
            'error': str(e)
        }
    
    # 查找 CALIBER_CARD 块（支持多种格式）
    # 格式 1: 标准 CALIBER_CARD 标记
    card_match = re.search(r'CALIBER_CARD[:\s]*\n(.*?)(?:\n\n|\Z)', content, re.DOTALL | re.IGNORECASE)
    if not card_match:
        # 格式 2: 在注释中查找 7 个字段
        card_match = re.search(r'#[:\s]*\n(.*?)(?:\n\n|\Z)', content[:1500], re.DOTALL)
    
    card_text = card_match.group(1) if card_match else content[:1500]
    
    found = []
    missing = []
    for field in REQUIRED_FIELDS:
        if field in card_text:
            found.append(field)
        else:
            missing.append(field)
    
    has_card = len(missing) == 0
    
    return {
        'file': file_path.name,
        'has_card': has_card,
        'found_fields': found,
        'missing_fields': missing,
        'coverage': f"{len(found)}/{len(REQUIRED_FIELDS)}"
    }

def main():
    py_files = sorted(SCRIPTS_DIR.glob('*.py'))
    results = []
    
    for py in py_files:
        result = check_caliber_card(py)
        results.append(result)
    
    # 统计
    total = len(results)
    with_card = sum(1 for r in results if r['has_card'])
    without_card = total - with_card
    
    print(f"=== CALIBER_CARD 覆盖率检查 ===")
    print(f"总脚本数: {total}")
    print(f"有 CALIBER_CARD: {with_card}")
    print(f"无 CALIBER_CARD: {without_card}")
    print(f"覆盖率: {with_card/total*100:.1f}%")
    
    print(f"\n=== 有 CALIBER_CARD 的脚本 ===")
    for r in results:
        if r['has_card']:
            print(f"  [OK] {r['file']}")
    
    print(f"\n=== 无 CALIBER_CARD 的脚本 ===")
    for r in results:
        if not r['has_card']:
            print(f"  [MISS] {r['file']} (缺少: {', '.join(r['missing_fields'])})")
    
    # 保存详细结果
    import json
    output_path = REPO / 'outputs' / 'p00' / 'CALIBER_CARD_AUDIT.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump({
            'summary': {
                'total_scripts': total,
                'with_caliber_card': with_card,
                'without_caliber_card': without_card,
                'coverage_ratio': f"{with_card/total*100:.1f}%"
            },
            'details': results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\nWrote {output_path}")

if __name__ == '__main__':
    main()
