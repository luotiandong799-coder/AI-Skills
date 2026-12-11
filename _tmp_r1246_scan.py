import os

roots = [
    r"D:\腾讯AI\skills",
    r"D:\腾讯AI\WorkBuddy数据\module-memory",
]
cands = {
    "SI": ["Clickjacking", "X-Frame-Options", "frame-ancestors", "DNS rebinding", "DNS重绑定",
           "Subdomain takeover", "子域接管", "JWT", "alg none", "PKCE", "redirect_uri",
           "WebSocket", "CSP", "内容安全策略", "点击劫持", "会话固定", "session fixation"],
    "AI": ["TD3", "Twin Delayed", "TRPO", "PPO", "Proximal Policy", "Rainbow", "Dreamer",
           "World Model", "BCQ", "Double DQN", "Dueling", "Prioritized Experience", "PER",
           "决策Transformer", "Decision Transformer", "C51"],
    "PDI": ["Informer", "ProbSparse", "LSTNet", "SCINet", "Autoformer", "FEDformer",
            "Pyraformer", "TiDE", "Time-series Dense", "NLinear", "DLinear", "PatchTST"],
}

files = []
for root in roots:
    for dp, dns, fns in os.walk(root):
        if ".git" in dp.split(os.sep):
            continue
        for fn in fns:
            if fn.lower().endswith(".md"):
                files.append(os.path.join(dp, fn))

# pre-read lines
data = []
for p in files:
    try:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.read().splitlines()
        data.append((p, lines))
    except Exception:
        pass

print("scanned md files:", len(data))
for mod, terms in cands.items():
    print("\n===== %s =====" % mod)
    for t in terms:
        tl = t.lower()
        hit_files = 0
        title_hits = []
        sample = []
        for p, lines in data:
            n = 0
            for ln in lines:
                if tl in ln.lower():
                    n += 1
                    if ln.lstrip().startswith("#") and len(title_hits) < 4:
                        title_hits.append(os.path.basename(p) + " :: " + ln[:70])
            if n:
                hit_files += 1
                if len(sample) < 3:
                    sample.append(os.path.basename(p))
        flag = "VACUUM" if title_hits == [] and hit_files <= 2 else ("THIN" if not title_hits else "COVERED")
        print("[%s] %-22s files=%-4d titles=%d" % (flag, t, hit_files, len(title_hits)))
        for th in title_hits[:2]:
            print("        T:", th)
        if sample and flag != "COVERED":
            print("        F:", ", ".join(sample))
