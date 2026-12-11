import os, re
root = r"D:\腾讯AI\skills"
cands = {
 "SI": ["JWT算法混淆","alg:none","RS256","HS256","OAuth 2.0","PKCE","SAML","CORS配置","CSRF","CWE-862","CWE-434","竞态条件","race condition","TOCTOU","CWE-798","硬编码凭据","gRPC安全","DNS rebinding","会话固定","session fixation","会话劫持","Log4Shell","XXE","HTTP/2降级","原型污染","prototype pollution"],
 "AI": ["LinUCB","Thompson Sampling","MAML","Reptile","Dyna-Q","ICM好奇心","Go-Explore","Rainbow DQN","Double DQN","Dueling DQN","QR-DQN","IQN","IMPALA","V-trace","Ape-X","R2D2","MPO","AlphaZero","BCQ","Decision Diffuser","Trajectory Transformer","GAE","natural policy gradient","K-FAC","entropy regularization","count-based exploration","pseudocount"],
 "PDI": ["VAR向量自回归","VARMA","TimesFM","iTransformer","Autoformer","FEDformer","N-HiTS","Temporal Fusion","BSTS","change point detection","BOCPD","HMM","Markov switching","conformal prediction","CRPS","MinT","组合预测","INGARCH","PINN","xgboost预测","lightgbm预测","quantile regression forecasting","贝叶斯结构时间序列"],
}
texts=[]
for dp,dn,fn in os.walk(root):
    if ".git" in dp: continue
    for f in fn:
        if f.endswith(".md"):
            p=os.path.join(dp,f)
            try:
                texts.append((p,open(p,encoding="utf-8",errors="ignore").read()))
            except: pass
print("total md:",len(texts))
for mod,words in cands.items():
    print("\n===== "+mod+" =====")
    for w in words:
        hits=[p for p,t in texts if w.lower() in t.lower()]
        tag="USED" if hits else "VACANT"
        print(f"{tag:7} {w:32} {len(hits)}" + (("  eg:"+os.path.basename(hits[0])) if hits else ""))
