#!/usr/bin/env python3
"""回归测试：resume_parse.py 时间归一化必须校验月份 1-12。

旧实现仅用正则捕获 (\\d{1,2}) 并直接格式化，2023.13 / 2023-00 会被归一化成
"2023-13" / "2023-00" 写入 finalized.json；本测试锁定月份越界一律返回空串，
并通过 finalize 子命令验证落盘结果。
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import resume_parse as rp  # noqa: E402


class NormalizeMonthTests(unittest.TestCase):
    def test_valid_months_still_normalize(self):
        self.assertEqual(rp.normalize_month("2023-9"), "2023-09")
        self.assertEqual(rp.normalize_month("2023.12"), "2023-12")
        self.assertEqual(rp.normalize_month("2023年1月"), "2023-01")
        self.assertEqual(rp.normalize_month("202309"), "2023-09")
        self.assertEqual(rp.normalize_month("6", "2023"), "2023-06")
        self.assertEqual(
            rp.normalize_month("至今"), rp.datetime.now().strftime("%Y-%m")
        )

    def test_out_of_range_month_returns_empty(self):
        for raw in ("2023-13", "2023-00", "2023-99", "2023年13月", "2023.0"):
            self.assertEqual(rp.normalize_month(raw), "", f"raw={raw!r}")
        # 结束时间只写 1-2 位月份时先拼 start 年份，再做同一月份校验
        self.assertEqual(rp.normalize_month("13", "2023"), "")
        self.assertEqual(rp.normalize_month("0", "2023"), "")

    def test_finalize_cli_drops_invalid_months(self):
        cfg = {
            "moduleConfig": {
                "havingWorkExperience": [
                    {
                        "moduleCode": "workExperience",
                        "moduleName": "工作经历",
                        "hidden": False,
                        "dataFieldList": [
                            {"dataFieldCode": "companyName", "dataFieldName": "公司名称",
                             "showOnPage": True, "canHidden": False},
                            {"dataFieldCode": "workStartTime", "dataFieldName": "开始时间",
                             "showOnPage": True, "canHidden": False},
                            {"dataFieldCode": "workEndTime", "dataFieldName": "结束时间",
                             "showOnPage": True, "canHidden": False},
                        ],
                    }
                ]
            },
            "visibleModuleMap": {"havingWorkExperience": ["workExperience"]},
        }
        filled = {
            "resumeType": "havingWorkExperience",
            "modules": [
                {
                    "moduleCode": "workExperience",
                    "records": [
                        {"companyName": "甲公司", "workStartTime": "2023.13", "workEndTime": "0"},
                        {"companyName": "乙公司", "workStartTime": "2021.9", "workEndTime": "6"},
                    ],
                }
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            cfg_p, filled_p, out_p = tdp / "cfg.json", tdp / "filled.json", tdp / "out.json"
            cfg_p.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
            filled_p.write_text(json.dumps(filled, ensure_ascii=False), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS / "resume_parse.py"), "finalize",
                 "--resume-type", "havingWorkExperience",
                 "--module-config", str(cfg_p), "--filled", str(filled_p), "--out", str(out_p)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            out = json.loads(out_p.read_text(encoding="utf-8"))

        mod = out["modules"][0]
        by_sort = {}
        for rec in mod["records"]:
            by_sort.setdefault(rec["dataSort"], {})[rec["dataFieldCode"]] = rec["value"]
        self.assertEqual(by_sort[1]["workStartTime"], "")
        self.assertEqual(by_sort[1]["workEndTime"], "")
        self.assertEqual(by_sort[1]["companyName"], "甲公司")
        self.assertEqual(by_sort[2]["workStartTime"], "2021-09")
        self.assertEqual(by_sort[2]["workEndTime"], "2021-06")


if __name__ == "__main__":
    unittest.main(verbosity=2)
