# -*- coding: utf-8 -*-
"""个人 Harness 周蒸馏：只出提案，用户点头才落手册。

用法:
  python harness_distill.py                 # 生成提案（不改任何手册）
  python harness_distill.py --apply 1,3,5   # 只并入提案里选中的编号
  python harness_distill.py --list          # 只列出待处理条目

口径:
  - 收件箱一行一条: - [ ] 日期 | 成员 | 纠正/确认 | 内容 | 目标手册
  - 提案与入选结果都留在 inbox/ 下，可审计
  - 未选中的行保持 [ ]，不删除
"""
import datetime as dt
import json
import os
import re
import sys

def _repo_root():
    from pathlib import Path as _P
    return _P(__file__).resolve().parent.parent

def _data_root():
    import os as _os
    from pathlib import Path as _P
    v = _os.environ.get("WB_DATA_ROOT")
    if v:
        return _P(v)
    return _repo_root().parent / "WorkBuddy\u6570\u636e"


GUILD = str(_data_root() / 'agent-guild')
INBOX = os.path.join(GUILD, 'inbox')
MANUAL_DIR = os.path.join(GUILD, 'manuals')
MANUALS = {
    '01_about-me': '01_about-me.md',
    '02_writing': '02_writing.md',
    '03_video-editing': '03_video-editing.md',
    '04_visual-cover': '04_visual-cover.md',
}
LINE_RE = re.compile(r'^- \[([ xX])\] (.+)$')
SECTION = '## 收件箱蒸馏记录'


def today():
    return dt.date.today().isoformat()


def parse_items():
    items = []
    if not os.path.isdir(INBOX):
        return items
    for name in sorted(os.listdir(INBOX)):
        if not name.endswith('.md') or name == 'README.md':
            continue
        path = os.path.join(INBOX, name)
        with open(path, 'r', encoding='utf-8') as f:
            for lineno, line in enumerate(f, 1):
                m = LINE_RE.match(line.rstrip('\r\n'))
                if not m or m.group(1).lower() == 'x':
                    continue
                parts = [p.strip() for p in m.group(2).split('|')]
                if len(parts) != 5:
                    continue
                date, member, kind, content, target = parts
                if target not in MANUALS or kind not in ('纠正', '确认'):
                    continue
                items.append({
                    'file': path, 'line': lineno, 'date': date, 'member': member,
                    'kind': kind, 'content': content, 'target': target,
                })
    items.sort(key=lambda x: (x['date'], x['file'], x['line']))
    for i, item in enumerate(items, 1):
        item['id'] = i
    return items


def write_proposal(items):
    stamp = today()
    md = os.path.join(INBOX, '_蒸馏提案_%s.md' % stamp)
    js = os.path.join(INBOX, '_蒸馏提案_%s.json' % stamp)
    if not items:
        with open(md, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# 周蒸馏提案 %s\n\n收件箱没有待处理条目。\n' % stamp)
        with open(js, 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'date': stamp, 'items': []}, f, ensure_ascii=False, indent=2)
        return md, js
    lines = ['# 周蒸馏提案 %s' % stamp, '',
             '> 只提案，不自动改手册。用户点头后运行 `--apply 编号`。', '']
    for item in items:
        lines.append('%d. **[%s] %s** — %s（%s / %s，收件箱第 %d 行）' % (
            item['id'], item['target'], item['content'], item['kind'],
            item['member'], item['date'], item['line']))
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    with open(js, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'date': stamp, 'items': items}, f, ensure_ascii=False, indent=2)
    return md, js


def latest_json():
    files = [f for f in os.listdir(INBOX)
             if f.startswith('_蒸馏提案_') and f.endswith('.json')]
    if not files:
        return None
    files.sort()
    return os.path.join(INBOX, files[-1])


def apply(ids):
    js = latest_json()
    if not js:
        print('没有提案文件，先跑一次不带参数的 harness_distill.py')
        return 1
    with open(js, 'r', encoding='utf-8') as f:
        data = json.load(f)
    by_id = {int(x['id']): x for x in data.get('items', [])}
    missing = [i for i in ids if i not in by_id]
    if missing:
        print('编号不存在: %s' % missing)
        return 1
    applied = 0
    for i in ids:
        item = by_id[i]
        manual = os.path.join(MANUAL_DIR, MANUALS[item['target']])
        with open(manual, 'r', encoding='utf-8') as f:
            text = f.read()
        if item['content'] not in text:
            entry = '- %s · %s · %s（来源：%s）\n' % (
                today(), item['kind'], item['content'], item['member'])
            if SECTION in text:
                text = text.rstrip() + '\n' + entry
            else:
                text = text.rstrip() + '\n\n' + SECTION + '\n\n' + entry
            with open(manual, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        # 标记收件箱对应行
        with open(item['file'], 'r', encoding='utf-8') as f:
            lines = f.readlines()
        idx = item['line'] - 1
        if 0 <= idx < len(lines) and lines[idx].startswith('- [ ]'):
            lines[idx] = lines[idx].replace('- [ ]', '- [x]', 1)
            with open(item['file'], 'w', encoding='utf-8', newline='') as f:
                f.writelines(lines)
        applied += 1
    print('已并入 %d 条；其余未选中条目保持待处理。' % applied)
    return 0


def main():
    if '--apply' in sys.argv:
        pos = sys.argv.index('--apply')
        raw = sys.argv[pos + 1] if len(sys.argv) > pos + 1 else ''
        try:
            ids = [int(x) for x in raw.replace('，', ',').split(',') if x.strip()]
        except ValueError:
            print('编号格式示例: --apply 1,3,5')
            return 1
        if not ids:
            print('未给编号。')
            return 1
        return apply(ids)
    items = parse_items()
    if '--list' in sys.argv:
        for item in items:
            print('%d. [%s] %s — %s' % (item['id'], item['target'], item['content'], item['kind']))
        print('待处理 %d 条' % len(items))
        return 0
    md, js = write_proposal(items)
    print('提案: %s' % md)
    print('数据: %s' % js)
    print('待处理 %d 条；未改任何手册。' % len(items))
    return 0


if __name__ == '__main__':
    sys.exit(main())
