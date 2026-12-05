# -*- coding: utf-8 -*-
"""DSH(DeepSeek Harness) 与 WorkBuddy 的指令/技能一致性同步检查。

用法:
  python dsh_sync.py            # 同步 AGENTS.md 到 DSH 入口 + 打印技能一致性
  python dsh_sync.py --check    # 只检查，不一致返回 exit 1（供定时巡检用）

口径（2026-12-05 实测）:
  - DSH 用户全局指令 = $DSH_HOME/AGENTS.md（其后 ~/.agents/AGENTS.md，再项目链）
  - DSH 技能根优先级：project-dsh 100 > project-agents 200 > custom 300 > user-dsh 400 > user-agents 500 > bundled 600
  - 本机把 D:\\腾讯AI\\skills 的 8 个分类目录写进 skill-filesystem 的 customSkillDirs，与 WorkBuddy 共用同一物理源
"""
import hashlib
import os
import sys

SRC = r'D:\腾讯AI\WorkBuddy数据\主数据\AGENTS.md'
TARGETS = [r'C:\Users\26719\.dsh\AGENTS.md']
SKILL_ROOT = r'D:\腾讯AI\skills'
CATS = ['agent', 'defaults', 'engineering', 'media', 'meta', 'research', 'system', 'writing']
DSH_USER_ROOT = r'C:\Users\26719\.dsh\skills'


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def sync_agents(check_only=False):
    if not os.path.isfile(SRC):
        return ['[ERR] 源 AGENTS.md 不存在: %s' % SRC], False
    src = md5(SRC)
    lines = ['AGENTS.md 源 md5=%s size=%d' % (src, os.path.getsize(SRC))]
    ok = True
    for t in TARGETS:
        if os.path.isfile(t) and md5(t) == src:
            lines.append('[OK] %s 已一致' % t)
            continue
        if check_only:
            lines.append('[DRIFT] %s 与源不一致，需同步' % t)
            ok = False
            continue
        with open(SRC, 'rb') as fi, open(t, 'wb') as fo:
            fo.write(fi.read())
        same = md5(t) == src
        lines.append('[%s] 已同步 %s' % ('OK' if same else 'FAIL', t))
        ok = ok and same
    return lines, ok


def scan_skills():
    found = {}
    for c in CATS:
        d = os.path.join(SKILL_ROOT, c)
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            if os.path.isfile(os.path.join(d, name, 'SKILL.md')):
                found.setdefault(name, []).append(c)
    return found


def main():
    check_only = '--check' in sys.argv
    lines, ok = sync_agents(check_only)

    skills = scan_skills()
    dup = {k: v for k, v in skills.items() if len(v) > 1}
    lines.append('customSkillDirs 可见技能: %d 个（8 类）' % len(skills))
    lines.append('重名冲突: %d %s' % (len(dup), list(dup) if dup else ''))

    shadow = []
    if os.path.isdir(DSH_USER_ROOT):
        for name in sorted(os.listdir(DSH_USER_ROOT)):
            if os.path.isfile(os.path.join(DSH_USER_ROOT, name, 'SKILL.md')):
                shadow.append(name)
    lines.append('user-dsh 根(~/.dsh/skills) 遮蔽候选: %d %s' % (len(shadow), shadow))

    if dup or shadow:
        ok = False
    print('\n'.join(lines))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
