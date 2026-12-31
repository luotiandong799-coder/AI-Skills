#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jcr_helper 期刊影响因子匹配回归测试（离线、确定性、只用自带 journal_if_map.json）。

锁住 2027-01-01 修掉的真实缺陷：旧版 match() 第 3 步用「表键是查询串子串」兜底，
表里 180+ 个短键（CELL/MED/SCI/CHEM/META/DIABETES…）会把常见缩写期刊抢走：
  "Nat Metab" → 'META'（IF 0.1，文学类）；"N Engl J Med" → 'MED'（13.3）；
  "Sci Rep" → 'SCI'（4.1）；"Cell Metab" → 'CELL'（45.1）；"Lancet Infect Dis" → 'LANCET'（109）。
现在：缩写必须能归一到正式刊名（去虚词词序列 / 歧义缩写候选全集 / 同词数前缀容忍），
拿不准一律返回 None 进「未匹配」清单，绝不拿短表键的 IF 冒充。

用法（仓库根目录）：python3 research/paper-close-reading/scripts/litlib/test_jcr_helper.py
退出码 0 = 全过；非 0 = 有断言失败。
"""
import os
import sys
import unittest
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import jcr_helper as j  # noqa: E402

TABLE = j._load()

# (查询串, 表中正式刊名) — 常见 NLM/ISO 缩写与其正式刊名，期望 match(缩写) == 表中该正式刊名的记录
ABBREV_PAIRS = [
    ("N Engl J Med", "NEW ENGLAND JOURNAL OF MEDICINE"),
    ("J Clin Endocrinol Metab", "JOURNAL OF CLINICAL ENDOCRINOLOGY & METABOLISM"),
    ("Cell Metab", "CELL METABOLISM"),
    ("Nat Metab", "NATURE METABOLISM"),
    ("Mol Metab", "MOLECULAR METABOLISM"),
    ("J Biol Chem", "JOURNAL OF BIOLOGICAL CHEMISTRY"),
    ("Sci Rep", "SCIENTIFIC REPORTS"),
    ("Proc Natl Acad Sci U S A", "PROCEEDINGS OF THE NATIONAL ACADEMY OF SCIENCES OF THE UNITED STATES OF AMERICA"),
    ("Diabetes Obes Metab", "DIABETES OBESITY & METABOLISM"),
    ("J Mol Biol", "JOURNAL OF MOLECULAR BIOLOGY"),
    ("J Am Chem Soc", "JOURNAL OF THE AMERICAN CHEMICAL SOCIETY"),
    ("Nat Hum Behav", "NATURE HUMAN BEHAVIOUR"),
    ("Lancet Infect Dis", "LANCET INFECTIOUS DISEASES"),
    ("CLIN INFECT DIS", "CLINICAL INFECTIOUS DISEASES"),
    ("Small Rumin Res", "SMALL RUMINANT RESEARCH"),
    ("Ann Oncol", "ANNALS OF ONCOLOGY"),
    ("Nat Commun", "NATURE COMMUNICATIONS"),
    ("Adv Sci", "ADVANCED SCIENCE"),
    ("Nat Med", "NATURE MEDICINE"),
    ("Lancet Oncol", "LANCET ONCOLOGY"),
    ("Nucleic Acids Res", "NUCLEIC ACIDS RESEARCH"),
    ("Sci Transl Med", "SCIENCE TRANSLATIONAL MEDICINE"),
    ("Eur Heart J", "EUROPEAN HEART JOURNAL"),
    ("Cell Rep", "CELL REPORTS"),
    ("Nat Rev Drug Discov", "NATURE REVIEWS DRUG DISCOVERY"),
    ("J Antimicrob Chemother", "JOURNAL OF ANTIMICROBIAL CHEMOTHERAPY"),
    ("J Clin Invest", "JOURNAL OF CLINICAL INVESTIGATION"),
    ("J Exp Med", "JOURNAL OF EXPERIMENTAL MEDICINE"),
    ("EMBO J", "EMBO JOURNAL"),
    ("Nat Rev Mol Cell Biol", "NATURE REVIEWS MOLECULAR CELL BIOLOGY"),
]


def _norm_k(k):
    return j._norm(k)


def _entry(full_name):
    """按正式刊名从表里取期望记录（期望值来自表本身，映射表更新不用改数字）。"""
    want = _norm_k(full_name)
    for k in TABLE:
        if _norm_k(k) == want:
            return TABLE[k]
    raise AssertionError("映射表里找不到正式刊名: %r" % full_name)


class JcrHelperTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 非恒真前置：映射表真的加载出来了
        assert isinstance(TABLE, dict) and len(TABLE) > 20000, "journal_if_map.json 未加载"

    def test_abbrev_resolves_to_official_entry(self):
        for q, full in ABBREV_PAIRS:
            exp = _entry(full)
            got = j.match(q)
            self.assertIsNotNone(got, "缩写未命中: %s" % q)
            self.assertEqual(got, exp, "缩写 %r 没归一到 %r（拿到 IF=%s）" % (q, full, got.get("if")))

    def test_old_short_key_false_positives_are_gone(self):
        # 旧版会命中这些短表键；现在必须落到正确刊名（或 None），绝不能是短键那一条
        traps = [
            ("Nat Metab", "META"),
            ("J Clin Endocrinol Metab", "META"),
            ("N Engl J Med", "MED"),
            ("Cell Metab", "CELL"),
            ("J Biol Chem", "CHEM"),
            ("J Am Chem Soc", "CHEM"),
            ("Sci Rep", "SCI"),
            ("Proc Natl Acad Sci U S A", "SCI"),
            ("Diabetes Obes Metab", "DIABETES"),
            ("Lancet Infect Dis", "LANCET"),
        ]
        for q, trap_key in traps:
            got = j.match(q)
            self.assertNotEqual(got, TABLE[trap_key], "%s 仍被短键 %s 抢走" % (q, trap_key))
            if trap_key == "META":
                self.assertNotEqual((got or {}).get("cas_big_class"), "文学", "%s 仍拿到文学类 IF" % q)

    def test_unlisted_names_containing_short_keys_return_none(self):
        # 表里没有的刊名哪怕包含 CELL/SCI/BRAIN/SMALL 等短键，也不许被当成短键那条期刊
        for q in [
            "Journal of Fictional Cell Studies",
            "Imaginary Brain Surgery Reports",
            "Small Unicorn Methods",
            "Sci Fi Quarterly Review",
            "J Small Bus Manag",  # 已知安全未命中：MANAG 不在缩写表，宁可 None 也不猜
        ]:
            self.assertIsNone(j.match(q), "虚构/未收录刊名被误匹配: %s" % q)

    def test_stopwords_case_and_parentheticals(self):
        self.assertEqual(j.match("The Lancet"), _entry("LANCET"))
        self.assertEqual(j.match("Journal of Clinical Endocrinology and Metabolism"),
                         _entry("JOURNAL OF CLINICAL ENDOCRINOLOGY & METABOLISM"))
        self.assertEqual(j.match("new england journal of medicine"), _entry("NEW ENGLAND JOURNAL OF MEDICINE"))
        self.assertEqual(j.match("Lancet (London, England)"), _entry("LANCET"))
        self.assertEqual(j.match("Science (New York, N.Y.)"), _entry("SCIENCE"))

    def test_parenthetical_part_of_official_name_still_matches(self):
        for name in [
            "IEEE TRANSACTIONS ON VERY LARGE SCALE INTEGRATION (VLSI) SYSTEMS",
            "JOURNAL OF AGRICULTURAL ENGINEERING (INDIA)",
        ]:
            self.assertEqual(j.match(name), _entry(name), "自带括号的正式刊名被剥括号误伤: %s" % name)

    def test_whole_table_self_consistent(self):
        # 表里每个归一化后唯一的正式刊名，match() 必须原样返回它自己（不串刊）
        cnt = Counter(_norm_k(k) for k in TABLE)
        uniq = [k for k in TABLE if cnt[_norm_k(k)] == 1]
        self.assertGreater(len(uniq), 20000)
        bad = [k for k in uniq if j.match(k) != TABLE[k]]
        self.assertEqual(bad, [], "正式刊名自匹配串刊 %d 条，例: %r" % (len(bad), bad[:3]))

    def test_garbage_and_resolve_contract(self):
        self.assertIsNone(j.match(""))
        self.assertIsNone(j.match(None))
        self.assertIsNone(j.match("Zzzz Unknown Journal"))
        self.assertIsNone(j.match("Journal of Imaginary Results"))
        ok, info = j.resolve("N Engl J Med")
        self.assertTrue(ok)
        self.assertEqual(info, _entry("NEW ENGLAND JOURNAL OF MEDICINE"))
        ok2, info2 = j.resolve("Zzzz Unknown Journal")
        self.assertFalse(ok2)
        self.assertIsNone(info2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
