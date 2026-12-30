#!/usr/bin/env python3
"""Occupancy gate for duplicate-file cleanup: logical size != local footprint.

plan JSON shape:
{
  "claimed_reclaim_bytes": 12345,
  "groups": [{"id": "g1", "keep": "A", "size": 1024, "files": [
      {"path": "C:/Users/x/Downloads/a.docx", "label": "A", "size": 1024,
       "attrs": 32, "dev": 1, "ino": 42, "hashed": true, "will_delete": false}]}]
}

Rules (only decide hash/delete/claim, never keep-priority):
- RECALL_ON_DATA_ACCESS | RECALL_ON_OPEN | OFFLINE => cloud placeholder: no hash
  (hashing pulls the whole file down, offline it raises), no delete, no bytes claimed.
- SPARSE_FILE => hash allowed, but the file occupies far less than st_size: no bytes claimed.
- size == 0 => every empty file has the same MD5 (d41d8cd9...); .gitkeep and empty
  __init__.py are structurally required, so zero-byte groups are never duplicates.
- same (dev, ino) is a hard link: one data block, counted once.
"""
import hashlib
import json
import sys

# Microsoft Learn《File Attribute Constants》原值；stat 模块**没有** RECALL_* 常量
RECALL_ON_DATA_ACCESS = 0x00400000
RECALL_ON_OPEN = 0x00040000
OFFLINE = 0x00001000
SPARSE_FILE = 0x00000200

NAME_TO_BIT = {
    "FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS": RECALL_ON_DATA_ACCESS,
    "FILE_ATTRIBUTE_RECALL_ON_OPEN": RECALL_ON_OPEN,
    "FILE_ATTRIBUTE_OFFLINE": OFFLINE,
    "FILE_ATTRIBUTE_SPARSE_FILE": SPARSE_FILE,
    "FILE_ATTRIBUTE_REPARSE_POINT": 0x00000400,
    "FILE_ATTRIBUTE_ARCHIVE": 0x00000020,
    "FILE_ATTRIBUTE_NORMAL": 0x00000080,
}
CLOUD_BITS = RECALL_ON_DATA_ACCESS | RECALL_ON_OPEN | OFFLINE


def resolve_attrs(raw):
    """attrs 支持数值、属性名列表或 None。未知名字返回 None（判死，别猜）。"""
    if raw is None:
        return None
    if isinstance(raw, int):
        return raw
    if isinstance(raw, str):
        raw = [raw]
    value = 0
    for name in raw or []:
        bit = NAME_TO_BIT.get(name.upper())
        if bit is None:
            return None
        value |= bit
    return value


def classify(f):
    """返回 (kind, hash_allowed, delete_allowed, counts_bytes)。"""
    attrs = resolve_attrs(f.get("attrs"))
    size = int(f.get("size") or 0)
    if attrs is None:
        # 拿不到属性位就不知道本地有没有数据：既不能算也不能删
        return "attr_unknown", False, False, False
    if attrs & CLOUD_BITS:
        return "cloud_placeholder", False, False, False
    if size == 0:
        return "zero_byte", True, False, False
    if attrs & SPARSE_FILE:
        return "sparse", True, True, False
    return "local", True, True, True


def audit(plan):
    out = {"violations": [], "groups": [], "truthful_reclaim_bytes": 0}
    seen = set()
    for g in plan.get("groups", []):
        gid = g.get("id", "?")
        rows = []
        dup_in_group = []
        for f in g.get("files", []):
            kind, may_hash, may_delete, counts = classify(f)
            label = f.get("label") or "?"
            path = f.get("path") or label
            rows.append({"label": label, "path": path, "kind": kind,
                         "hash_allowed": may_hash, "delete_allowed": may_delete,
                         "counts_bytes": counts})
            if kind == "cloud_placeholder":
                if f.get("hashed"):
                    out["violations"].append("CLOUD_HASHED:" + path)
                if f.get("will_delete"):
                    out["violations"].append("CLOUD_DELETE:" + path)
            if kind == "attr_unknown":
                if f.get("attrs") is None:
                    out["violations"].append("ATTR_UNAVAILABLE:" + path)
                else:
                    out["violations"].append("ATTR_NAME_UNKNOWN:" + path)
            if kind == "zero_byte":
                dup_in_group.append(path)
        if len(dup_in_group) > 1:
            out["violations"].append("ZERO_BYTE_DUPLICATE:" + gid)
        for f in g.get("files", []):
            kind, _, may_delete, counts = classify(f)
            key = (f.get("dev"), f.get("ino"))
            if not counts or kind != "local" or key == (None, None):
                continue
            if key in seen:
                out["violations"].append("HARD_LINK_SAME_INO:" + (f.get("path") or "?"))
                continue
            seen.add(key)
            out["truthful_reclaim_bytes"] += int(f.get("size") or 0)
        out["groups"].append({"id": gid, "files": rows})
    claimed = plan.get("claimed_reclaim_bytes")
    out["claimed_reclaim_bytes"] = claimed
    if isinstance(claimed, int) and claimed > out["truthful_reclaim_bytes"]:
        out["violations"].append(
            "RECLAIM_OVERSTATE:%d>%d" % (claimed, out["truthful_reclaim_bytes"]))
    out["verdict"] = "STOP" if out["violations"] else "OK"
    return out


CASES = [
    ("ok_real_copies", {"claimed_reclaim_bytes": 4096, "groups": [{"id": "g1", "files": [
        {"path": "a.docx", "size": 2048, "attrs": 32, "dev": 1, "ino": 11},
        {"path": "b.docx", "size": 2048, "attrs": 32, "dev": 1, "ino": 12}]}]}, []),
    ("cloud_hashed", {"groups": [{"id": "g2", "files": [
        {"path": "c.docx", "size": 2048, "attrs": RECALL_ON_DATA_ACCESS | 32,
         "dev": 1, "ino": 21, "hashed": True}]}]}, ["CLOUD_HASHED:c.docx"]),
    ("cloud_deleted", {"groups": [{"id": "g3", "files": [
        {"path": "d.docx", "size": 2048, "attrs": RECALL_ON_OPEN,
         "dev": 1, "ino": 31, "will_delete": True}]}]}, ["CLOUD_DELETE:d.docx"]),
    ("legacy_offline_bit", {"groups": [{"id": "g4", "files": [
        {"path": "e.docx", "size": 2048, "attrs": OFFLINE,
         "dev": 1, "ino": 41, "hashed": True}]}]}, ["CLOUD_HASHED:e.docx"]),
    ("sparse_counted", {"claimed_reclaim_bytes": 40960, "groups": [{"id": "g5", "files": [
        {"path": "f.img", "size": 40960, "attrs": SPARSE_FILE, "dev": 1, "ino": 51},
        {"path": "g.img", "size": 0, "attrs": 0, "dev": 1, "ino": 52}]}]},
     ["RECLAIM_OVERSTATE:40960>0"]),
    ("hardlink_double_count", {"claimed_reclaim_bytes": 8192, "groups": [{"id": "g6", "files": [
        {"path": "h1.docx", "size": 4096, "attrs": 32, "dev": 1, "ino": 61},
        {"path": "h2.docx", "size": 4096, "attrs": 32, "dev": 1, "ino": 61}]}]},
     ["HARD_LINK_SAME_INO:h2.docx", "RECLAIM_OVERSTATE:8192>4096"]),
    ("zero_byte_group", {"groups": [{"id": "g7", "files": [
        {"path": "pkg/__init__.py", "size": 0, "attrs": 32, "dev": 1, "ino": 71},
        {"path": "pkg/sub/__init__.py", "size": 0, "attrs": 32, "dev": 1, "ino": 72}]}]},
     ["ZERO_BYTE_DUPLICATE:g7"]),
    ("attrs_missing", {"groups": [{"id": "g8", "files": [
        {"path": "i.docx", "size": 2048, "dev": 1, "ino": 81, "hashed": True}]}]},
     ["ATTR_UNAVAILABLE:i.docx"]),
    ("attr_name_unknown", {"groups": [{"id": "g9", "files": [
        {"path": "j.docx", "size": 2048, "attrs": ["FILE_ATTRIBUTE_IO_REPARSE_TAG"],
         "dev": 1, "ino": 91}]}]}, ["ATTR_NAME_UNKNOWN:j.docx"]),
    ("name_list_sparse", {"claimed_reclaim_bytes": 2048, "groups": [{"id": "g10", "files": [
        {"path": "k.img", "size": 2048, "attrs": ["FILE_ATTRIBUTE_SPARSE_FILE"],
         "dev": 1, "ino": 101}]}]}, ["RECLAIM_OVERSTATE:2048>0"]),
]


def self_test():
    ok = 0
    for name, plan, want in CASES:
        res = audit(plan)
        got = res["violations"]
        if got == want:
            print("PASS %s -> %s" % (name, res["verdict"]))
            ok += 1
        else:
            print("FAIL %s want=%s got=%s" % (name, want, got))
    # 非恒真断言：合法盘必须判 OK 且收益等于真重复字节；虚报盘必须判 STOP
    good = audit(CASES[0][1])
    bad = audit(CASES[4][1])
    assert good["verdict"] == "OK" and good["truthful_reclaim_bytes"] == 4096, good
    assert bad["verdict"] == "STOP" and bad["truthful_reclaim_bytes"] == 0, bad
    print("self-test: %d/%d passed" % (ok, len(CASES)))
    return 0 if ok == len(CASES) else 1


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--plan" in argv:
        path = argv[argv.index("--plan") + 1]
        with open(path, encoding="utf-8") as fh:
            plan = json.load(fh)
        res = audit(plan)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("%s %s" % (res["verdict"], ",".join(res["violations"]) or "no violation"))
        return 0 if res["verdict"] == "OK" else 1
    print(__doc__)
    print("usage: occupancy_gate.py --plan plan.json | --self-test")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
