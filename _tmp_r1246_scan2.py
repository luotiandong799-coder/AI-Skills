import os
roots = [r"D:\腾讯AI\skills", r"D:\腾讯AI\WorkBuddy数据\module-memory"]
terms = ["TOCTOU", "race condition", "竞态条件", "CSWSH", "WebSocket hijack", "跨站WebSocket",
         "HTTP parameter pollution", "参数污染", "deserialization", "反序列化", "host header",
         "Host头攻击", "email header", "CRLF", "clickjack", "XS-Leak", "cross-site leak",
         "Prototype Pollution", "原型污染", "open redirect", "开放重定向", "blind SSRF",
         "GraphQL batching", "HTTP method override", "CORS misconfig", "CSP bypass",
         "session hijack", "会话劫持", "BOLA", "BFLA", "mass assignment", "massassignment",
         "subdomain", "CNAME takeover", "cookie bomb", "cookie tossing"]
files = []
for root in roots:
    for dp, dns, fns in os.walk(root):
        if ".git" in dp.split(os.sep):
            continue
        for fn in fns:
            if fn.lower().endswith(".md"):
                files.append(os.path.join(dp, fn))
data = []
for p in files:
    try:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            data.append((p, f.read().splitlines()))
    except Exception:
        pass
for t in terms:
    tl = t.lower()
    hf = 0; titles = []; sample = []
    for p, lines in data:
        n = 0
        for ln in lines:
            if tl in ln.lower():
                n += 1
                if ln.lstrip().startswith("#") and len(titles) < 3:
                    titles.append(os.path.basename(p) + "::" + ln[:60])
        if n:
            hf += 1
            if len(sample) < 2:
                sample.append(os.path.basename(p))
    flag = "COVERED" if titles else ("VACUUM" if hf == 0 else "THIN")
    print("[%s] %-24s files=%-4d" % (flag, t, hf))
    if titles:
        print("      ", titles[0])
    elif sample:
        print("       F:", ", ".join(sample))
