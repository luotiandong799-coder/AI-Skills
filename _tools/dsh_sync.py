# -*- coding: utf-8 -*-
"""三方数据互通同步与校验（WorkBuddy / DSH / 豆包）。

用法:
  python dsh_sync.py            # 同步 AGENTS.md 到 WB + DSH 入口，并打印全量检查
  python dsh_sync.py --check    # 只检查，任一项不通过返回 exit 1（供定时巡检用）

检查四类（对齐 AGENTS.md §0.17）:
  1. 三份 AGENTS.md 同源（源 = 主数据/AGENTS.md，目标 = ~/.workbuddy + ~/.dsh）
  2. registry.json 三成员在册（workbuddy / dsh / doubao）
  3. 三方入口文件都含共享总线指针
  4. 总线核心文件齐全

口径（2026-12-05 实测 + 2026-12-06 扩三方）:
  - DSH 用户全局指令 = $DSH_HOME/AGENTS.md；实际注入 prompt-inject.md 保留自有内容，只挂 AGENTS.md 指针，本脚本校验指针存在（2026-12-07 用户定）
  - DSH 技能根优先级：project-dsh 100 > project-agents 200 > custom 300 > user-dsh 400 > user-agents 500 > bundled 600
  - 本机把 <repo> 的 8 个分类目录写进 skill-filesystem 的 customSkillDirs，与 WorkBuddy 共用同一物理源
"""
import hashlib
import json
import os
import sys
from pathlib import Path

def _repo_root():
    """仓库根目录（本文件位于 <root>/_tools/ 下）。"""
    from pathlib import Path as _P
    return _P(__file__).resolve().parent.parent

def _data_root():
    """本地数据根：环境变量 WB_DATA_ROOT 优先，否则 <repo>/../WB_DATA（数据目录名）。"""
    import os as _os
    from pathlib import Path as _P
    v = _os.environ.get("WB_DATA_ROOT")
    if v:
        return _P(v)
    return _repo_root().parent / "WorkBuddy\u6570\u636e"


SRC = str(_data_root() / '主数据' / 'AGENTS.md')
TARGETS = [
    str(Path.home() / '.workbuddy' / 'AGENTS.md'),
    str(Path.home() / '.dsh' / 'AGENTS.md'),
    str(Path.home() / '.codex' / 'AGENTS.md'),
]
INJECT = str(Path.home() / '.dsh' / 'prompt-inject.md')
INJECT_HEAD = '<|im_start|>system:<project_instructions>\n\n'
SKILL_ROOT = str(_repo_root())
CATS = ['agent', 'defaults', 'engineering', 'media', 'meta', 'research', 'system', 'writing']
DSH_USER_ROOT = str(Path.home() / '.dsh' / 'skills')

GUILD = str(_data_root() / 'agent-guild')
REGISTRY = os.path.join(GUILD, 'registry.json')
MEMBERS = ['workbuddy', 'dsh', 'doubao']
BUS_FILES = [
    '00_共享总线_START_HERE.md',
    'identity/profile.md',
    'rules/universal.md',
    'projects/active.md',
    'learnings/LEARNINGS.md',
    'manuals/01_about-me.md',
    'manuals/02_writing.md',
    'manuals/03_video-editing.md',
    'manuals/04_visual-cover.md',
    'inbox/README.md',
]
BUS_TOKEN = 'agent-guild'
ENTRYPOINTS = [
    (str(Path.home() / '.workbuddy' / 'AGENTS.md'), 'WorkBuddy 全局指令'),
    (str(Path.home() / '.dsh' / 'AGENTS.md'), 'DSH 全局指令'),
    (os.path.join(SKILL_ROOT, 'memory', 'co-learn', 'doubao', '00_做前预读_指针.md'), '豆包入口指针'),
]

# 论文判定线硬锚点（用户 2026-12-16：「对于你们三个都是」）
PAPER_ANCHORS = ['9.9%', '单篇最大相似率', '先判单篇', '8.5%']

# 插件本地化优先硬锚点（用户 2026-12-18：「能不要插件就不要，skill 本地化为主」）
PLUGIN_ANCHORS = ['4.1 本地化优先', '能不要插件就不要插件', 'skill 本地化为主', '能否本地 skill 化']

# GH 找同类 = 所有学习的根本（用户 2026-12-23：「记入最高记忆」「并且让所有知道」）
GH_TOKEN = 'GH 找同类'
STOP_TOKEN = '同一任务做错 3 次即停转向'
# AFSS v1.0 技能话语优化与合理分类（用户 2026-12-24：「以后加入的都要默认使用优化过的AI话语且合理分类」）
AFSS_ANCHORS = ['0.22 技能话语优化与合理分类', '不适用', 'AFSS']
GH_TARGETS = [
    (SRC, 'AGENTS 真身'),
    (str(Path.home() / '.codex' / 'AGENTS.md'), 'Codex 全局指令'),
    (os.path.join(SKILL_ROOT, '00_三方同守_记忆治理广播.md'), '共学广播'),
    (os.path.join(SKILL_ROOT, '00_DeepLearningAI每日学习规则.md'), '每日学习 SOP'),
    (os.path.join(GUILD, 'rules', 'universal.md'), '四方共享总线'),
    (INJECT, 'DSH 注入内联'),
]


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
        if not os.path.isdir(os.path.dirname(t)):
            lines.append('[SKIP] 宿主目录不存在（客户端未安装/已移除，不强行建目录）: %s' % os.path.dirname(t))
            continue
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


def check_inject(check_only=False):
    """DSH 注入：AGENTS 规则内联（非指针），校验锚点齐全 + md5 版本一致（2026-12-07 用户定）。"""
    if not os.path.isfile(INJECT):
        return ['[ERR] DSH 注入文件不存在: %s' % INJECT], False
    with open(INJECT, 'r', encoding='utf-8', errors='ignore') as f:
        cur = f.read()
    need = ['GLOBAL RULES — INLINE', '0.0 用户命令最高', '0.11 Personal AI OS',
            '0.17 四方互通', 'GH 找同类', '0.18 论文', '0.19 个人 Harness', '20% 不合格', '6 证据优先',
            '4.1 本地化优先', '能不要插件就不要插件', 'skill 本地化为主', '能否本地 skill 化',
            '0.21 仓库分类与命名', '13 大模块分类', '0.22 技能话语优化与合理分类', 'AFSS',
            '0.23 每日学习闭环', 'learning_loop.py',
            '9.9%', '单篇最大相似率', '先判单篇', '8.5%']
    miss = [k for k in need if k not in cur]
    if not cur.startswith('<|im_start|>system:<project_instructions>'):
        miss.insert(0, '起始包裹头')
    if miss:
        return ['[FAIL] DSH 注入缺: %s' % ', '.join(miss)], False
    # 版本漂移：AGENTS 改过但注入里的内联段没重生成
    with open(SRC, 'rb') as f:
        amd5 = hashlib.md5(f.read()).hexdigest()[:12]
    if ('md5 ' + amd5) not in cur:
        return ['[DRIFT] 注入内联段过期：AGENTS md5=%s 不在注入中，需重新生成内联规则段' % amd5], False
    size = len(cur.encode('utf-8'))
    return ['[OK] DSH 注入内联 %d B，锚点 %d/%d，md5 %s 一致' % (size, len(need), len(need), amd5)], True


def check_members():
    if not os.path.isfile(REGISTRY):
        return ['[ERR] registry 不存在: %s' % REGISTRY], False
    with open(REGISTRY, 'r', encoding='utf-8') as f:
        reg = json.load(f)
    agents = reg.get('agents', {})
    missing = [m for m in MEMBERS if m not in agents]
    lines = ['registry 成员: %s' % ', '.join(sorted(agents))]
    if missing:
        lines.append('[MISS] 未注册: %s' % ', '.join(missing))
    else:
        lines.append('[OK] 三成员在册: %s' % ', '.join(MEMBERS))
    return lines, not missing


def check_bus_files():
    lines = []
    ok = True
    for rel in BUS_FILES:
        p = os.path.join(GUILD, rel.replace('/', os.sep))
        if os.path.isfile(p):
            lines.append('[OK] 总线文件 %s (%d B)' % (rel, os.path.getsize(p)))
        else:
            lines.append('[MISS] 总线文件缺失: %s' % rel)
            ok = False
    return lines, ok


def check_entrypoints():
    lines = []
    ok = True
    for path, label in ENTRYPOINTS:
        if not os.path.isfile(path):
            lines.append('[MISS] %s 不存在: %s' % (label, path))
            ok = False
            continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
        if BUS_TOKEN in body:
            lines.append('[OK] %s 已接总线' % label)
        else:
            lines.append('[MISS] %s 未含总线指针(%s)' % (label, BUS_TOKEN))
            ok = False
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


def check_paper_rules():
    """论文判定线三方落地校验：三份 AGENTS + 豆包指针必须都含四组数字（用户 2026-12-16）。"""
    lines = []
    ok = True
    for path, label in ENTRYPOINTS:
        if not os.path.isfile(path):
            lines.append('[MISS] %s 不存在: %s' % (label, path))
            ok = False
            continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
        miss = [k for k in PAPER_ANCHORS if k not in body]
        if miss:
            lines.append('[FAIL] %s 缺论文判定线: %s' % (label, ', '.join(miss)))
            ok = False
        else:
            lines.append('[OK] %s 含四条论文判定线（9.9%% / 单篇 / 先判单篇 / 8.5%%）' % label)
    return lines, ok


def check_plugin_rules():
    """插件本地化优先三方落地校验：三份 AGENTS + 豆包指针必须都含四个锚点（用户 2026-12-18）。"""
    lines = []
    ok = True
    for path, label in ENTRYPOINTS:
        if not os.path.isfile(path):
            lines.append('[MISS] %s 不存在: %s' % (label, path))
            ok = False
            continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
        miss = [k for k in PLUGIN_ANCHORS if k not in body]
        if miss:
            lines.append('[FAIL] %s 缺插件本地化锚点: %s' % (label, ', '.join(miss)))
            ok = False
        else:
            lines.append('[OK] %s 含插件本地化四锚点（4.1 / 能不要插件就不要插件 / skill 本地化为主 / 能否本地 skill 化）' % label)
    return lines, ok


def check_gh_anchors():
    """GH 找同类四方落地校验：AGENTS 真身 + 三端入口 + 豆包可达面 + 总线 + DSH 注入。"""
    lines = []
    ok = True
    targets = [(p, label) for p, label in ENTRYPOINTS] + GH_TARGETS
    for path, label in targets:
        if not os.path.isdir(os.path.dirname(path)):
            lines.append('[SKIP] %s 宿主目录不存在（跳过）: %s' % (label, os.path.dirname(path)))
            continue
        if not os.path.isfile(path):
            lines.append('[MISS] %s 不存在: %s' % (label, path))
            ok = False
            continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
        miss = [t for t in (GH_TOKEN, STOP_TOKEN) if t not in body]
        if not miss:
            lines.append('[OK] %s 含「%s」与「%s」' % (label, GH_TOKEN, STOP_TOKEN))
        else:
            lines.append('[FAIL] %s 缺 %s' % (label, ', '.join(miss)))
            ok = False
    return lines, ok


def check_afss_rules():
    """技能话语优化与合理分类（AFSS v1.0）多方落地校验（用户 2026-12-24）。"""
    lines = []
    ok = True
    targets = [(p, label) for p, label in ENTRYPOINTS] + [
        (str(Path.home() / '.codex' / 'AGENTS.md'), 'Codex 全局指令'),
        (str(Path.home() / '.gemini' / 'AGENTS.md'), '反重力AI 全局指令'),
        (os.path.join(GUILD, 'rules', 'universal.md'), '共享总线通用规则'),
    ]
    for path, label in targets:
        if not os.path.isdir(os.path.dirname(path)):
            lines.append('[SKIP] %s 宿主目录不存在（跳过）: %s' % (label, os.path.dirname(path)))
            continue
        if not os.path.isfile(path):
            lines.append('[MISS] %s 不存在: %s' % (label, path))
            ok = False
            continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
        miss = [k for k in AFSS_ANCHORS if k not in body]
        if miss:
            lines.append('[FAIL] %s 缺 AFSS 锚点: %s' % (label, ', '.join(miss)))
            ok = False
        else:
            lines.append('[OK] %s 含 AFSS v1.0 锚点（0.22 / 不适用 / AFSS）' % label)
    return lines, ok


LL_ENTRYPOINTS = [
    (SRC, 'AGENTS 真身', ['0.23 每日学习闭环与薄弱点优先', '_tools/learning_loop.py']),
    (str(Path.home() / 'Doubao' / 'AGENTS.md'), '豆包本机工作区入口', ['learning_loop.py', '0.23']),
    (str(Path.home() / '.gemini' / 'AGENTS.md'), '反重力入口', ['0.23 每日学习闭环', 'learning_loop.py']),
    (os.path.join(SKILL_ROOT, 'memory', 'co-learn', 'doubao', '00_做前预读_指针.md'), '豆包指针镜像',
     ['DOUBAO-ACK-20261228', 'learn/cloud-', '_learning_manifest.json']),
    (os.path.join(SKILL_ROOT, '00_DeepLearningAI每日学习规则.md'), '每日学习 SOP',
     ['主要学习薄弱点', 'no_actionable_insight', 'learning_loop.py']),
    (os.path.join(SKILL_ROOT, '00_三方同守_记忆治理广播.md'), '共学广播',
     ['DOUBAO-ACK-20261228', 'learning_loop.py']),
]


def check_ll_closed_loop():
    """0.23 每日学习闭环多方送达校验（2026-12-28）：副本同源 + 各学习方入口必含新闭环与回执锚点。"""
    lines = []
    ok = True
    src_md5 = md5(SRC)
    for t in TARGETS:
        if not os.path.isdir(os.path.dirname(t)):
            continue
        if os.path.isfile(t) and md5(t) == src_md5:
            lines.append('[OK] AGENTS 副本同源 %s' % t)
        else:
            lines.append('[FAIL] AGENTS 副本漂移 %s' % t)
            ok = False
    for path, label, tokens in LL_ENTRYPOINTS:
        if not os.path.isfile(path):
            lines.append('[MISS] %s 不存在: %s' % (label, path))
            ok = False
            continue
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
        miss = [k for k in tokens if k not in body]
        if miss:
            lines.append('[FAIL] %s 缺 0.23 锚点: %s' % (label, ', '.join(miss)))
            ok = False
        else:
            lines.append('[OK] %s 含 0.23 闭环锚点' % label)
    proto = os.path.join(SKILL_ROOT, 'memory', 'co-learn', '00_云本同步协议.md')
    if os.path.isfile(proto):
        body = open(proto, 'r', encoding='utf-8', errors='replace').read()
        if 'push --force origin refs/remotes/bundle' in body:
            lines.append('[FAIL] 云本同步协议仍残留 force-push main 后门')
            ok = False
        elif 'learn/cloud-' in body:
            lines.append('[OK] 云本同步协议已切候选分支且废除 force-push 后门')
    return lines, ok


def check_method_skillify():
    """最高法则「可复用方法必走技能化链」全体送达校验（2026-12-30 用户定）。"""
    lines, ok = [], True
    tokens = ['最高法则：可复用方法必走技能化链', '同类组合成新 skill', '50%']
    targets = [
        (SRC, 'AGENTS 真身'),
        (str(Path.home() / '.workbuddy' / 'AGENTS.md'), 'WB AGENTS'),
        (str(Path.home() / '.dsh' / 'AGENTS.md'), 'DSH AGENTS'),
        (str(Path.home() / '.gemini' / 'AGENTS.md'), '反重力入口'),
        (str(Path.home() / 'Doubao' / 'AGENTS.md'), '豆包本机入口'),
        (INJECT, 'DSH 注入内联'),
        (os.path.join(SKILL_ROOT, 'memory', 'co-learn', 'doubao', '00_做前预读_指针.md'), '豆包云端指针'),
        (os.path.join(SKILL_ROOT, '00_DeepLearningAI每日学习规则.md'), '每日学习 SOP'),
        (os.path.join(SKILL_ROOT, '00_三方同守_记忆治理广播.md'), '共学广播'),
        (os.path.join(GUILD, 'rules', 'universal.md'), '总线 universal'),
    ]
    for path, label in targets:
        if not os.path.isdir(os.path.dirname(path)):
            lines.append("[SKIP] %s 宿主目录不存在" % label)
            continue
        if not os.path.isfile(path):
            lines.append("[MISS] %s 不存在" % label)
            ok = False
            continue
        body = open(path, 'r', encoding='utf-8', errors='replace').read()
        miss = [k for k in tokens if k not in body]
        if miss:
            lines.append("[FAIL] %s 缺最高法则锚点: %s" % (label, str(miss)))
            ok = False
        else:
            lines.append("[OK] %s 含最高法则" % label)
    return lines, ok


def sync_agy_skills(check_only=False):
    """反重力 ~/.gemini/config/skills Junction 实时对账与自愈（只用 os.rmdir 删死链，严禁 rmtree）。"""
    agy_dir = Path.home() / '.gemini' / 'config' / 'skills'
    if not agy_dir.parent.is_dir():
        return ['[SKIP] 反重力配置目录不存在'], True
    agy_dir.mkdir(parents=True, exist_ok=True)
    expected = {}
    for c in CATS:
        cdir = Path(SKILL_ROOT) / c
        if cdir.is_dir():
            for d in sorted(cdir.iterdir()):
                if (d / 'SKILL.md').is_file():
                    expected[d.name] = d.resolve()
    ag_guild_skill = Path(GUILD) / 'skills' / 'agent-guild'
    if (ag_guild_skill / 'SKILL.md').is_file() and 'agent-guild' not in expected:
        expected['agent-guild'] = ag_guild_skill.resolve()

    broken_or_extra = []
    present_ok = set()
    for item in sorted(agy_dir.iterdir()):
        has_md = (item / 'SKILL.md').is_file()
        if not has_md or item.name not in expected:
            broken_or_extra.append(item)
        else:
            present_ok.add(item.name)
    missing = sorted(set(expected.keys()) - present_ok)

    if check_only:
        if broken_or_extra or missing:
            return [
                '[FAIL] 反重力 skills Junction 漂移: 死链/多余=%s, 漏挂=%s'
                % ([p.name for p in broken_or_extra], missing)
            ], False
        return ['[OK] 反重力 skills Junction 全量对齐: %d 个（0 死链 / 0 漏挂）' % len(present_ok)], True

    lines = []
    ok = True
    for p in broken_or_extra:
        try:
            os.rmdir(str(p))
            lines.append('[FIX] 已移除失效/多余 Junction: %s' % p.name)
        except OSError as exc:
            lines.append('[ERR] 移除 Junction 失败 %s: %s' % (p.name, exc))
            ok = False
    for name in missing:
        target = str(expected[name])
        link = str(agy_dir / name)
        try:
            if os.name == 'nt':
                import _winapi
                _winapi.CreateJunction(target, link)
            else:
                os.symlink(target, link, target_is_directory=True)
            lines.append('[FIX] 已补挂 Junction: %s -> %s' % (name, target))
        except OSError as exc:
            lines.append('[ERR] 创建 Junction 失败 %s: %s' % (name, exc))
            ok = False
    if ok:
        lines.append('[OK] 反重力 skills Junction 已同步对齐: %d 个' % len(expected))
    return lines, ok


def main():
    check_only = '--check' in sys.argv
    lines, ok = sync_agents(check_only)

    sub, ok2 = check_members()
    lines += ['', '--- 成员注册 ---'] + sub
    sub, ok3 = check_bus_files()
    lines += ['', '--- 总线文件 ---'] + sub
    sub, ok4 = check_entrypoints()
    lines += ['', '--- 入口接线 ---'] + sub
    sub, ok6 = check_paper_rules()
    lines += ['', '--- 论文判定线三方落地 ---'] + sub
    sub, ok7 = check_plugin_rules()
    lines += ['', '--- 插件本地化优先三方落地 ---'] + sub
    sub, ok5 = check_inject(check_only)
    lines += ['', '--- DSH 注入内联校验 ---'] + sub
    sub, ok8 = check_gh_anchors()
    lines += ['', '--- GH 找同类四方落地 ---'] + sub
    sub, ok9 = check_afss_rules()
    lines += ['', '--- 技能话语优化与合理分类（AFSS v1.0）落地 ---'] + sub
    sub, ok10 = check_ll_closed_loop()
    lines += ['', '--- 0.23 每日学习闭环与薄弱点优先落地 ---'] + sub
    sub, ok11 = check_method_skillify()
    lines += ["", "--- 最高法则：可复用方法必走技能化链落地 ---"] + sub

    skills = scan_skills()
    dup = {k: v for k, v in skills.items() if len(v) > 1}
    lines += ['', '--- 技能共用 ---']
    lines.append('customSkillDirs 可见技能: %d 个（8 类）' % len(skills))
    lines.append('重名冲突: %d %s' % (len(dup), list(dup) if dup else ''))

    shadow = []
    if os.path.isdir(DSH_USER_ROOT):
        for name in sorted(os.listdir(DSH_USER_ROOT)):
            if os.path.isfile(os.path.join(DSH_USER_ROOT, name, 'SKILL.md')):
                shadow.append(name)
    lines.append('user-dsh 根(~/.dsh/skills) 遮蔽候选: %d %s' % (len(shadow), shadow))
    sub_agy, ok12 = sync_agy_skills(check_only)
    lines += ['', '--- 反重力 skills Junction 对账 ---'] + sub_agy

    ok = ok and ok2 and ok3 and ok4 and ok5 and ok6 and ok7 and ok8 and ok9 and ok10 and ok11 and ok12
    if dup or shadow:
        ok = False
    lines.append('')
    lines.append('RESULT: %s' % ('PASS 三方互通' if ok else 'FAIL 存在不一致'))
    print('\n'.join(lines))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
