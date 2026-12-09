#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ocr_tool.py — 独立 OCR 引擎（离线）
====================================
补 multimodal-intelligence「仅靠模型原生视觉、无独立 OCR 引擎」的缺口。
图片不出本机，不上传、不联网（模型随包内置）。

后端优先级（自动探测，装了哪个用哪个）：
  A) rapidocr-onnxruntime   ← 推荐：纯 pip、内置中英模型、无外部二进制
  B) paddleocr              ← 中文效果更佳但体积大（需 paddlepaddle）
  C) pytesseract + PIL      ← 需系统另装 Tesseract 二进制

用法：
  python ocr_tool.py <image_path> [lang=ch]
  加 --json-only 只输出 JSON（默认已是 JSON）
"""
import sys
import json

BACKEND = None
try:
    from rapidocr_onnxruntime import RapidOCR  # noqa: F401
    BACKEND = "rapidocr"
except Exception:
    try:
        from paddleocr import PaddleOCR  # noqa: F401
        BACKEND = "paddle"
    except Exception:
        try:
            import pytesseract  # noqa: F401
            from PIL import Image  # noqa: F401
            BACKEND = "tesseract"
        except Exception:
            BACKEND = None

MIN_SCORE = 0.5


def ocr(image_path: str, lang: str = "ch") -> dict:
    if BACKEND is None:
        return {"status": "dependency_missing",
                "hint": "pip install rapidocr-onnxruntime pillow  -i https://mirrors.aliyun.com/pypi/simple"}

    if BACKEND == "rapidocr":
        from rapidocr_onnxruntime import RapidOCR
        engine = RapidOCR()
        result, _elapse = engine(image_path)
        if not result:
            return {"status": "ok", "backend": "rapidocr", "lines": [], "text": "",
                    "note": "未识别到文字（检查是否空白图/极度模糊/旋转）"}
        rows = [{"text": r[1], "score": round(float(r[2]), 3)} for r in result]
        kept = [r for r in rows if r["score"] >= MIN_SCORE]
        return {"status": "ok", "backend": "rapidocr",
                "lines": [r["text"] for r in kept],
                "text": "\n".join(r["text"] for r in kept),
                "dropped_low_score": len(rows) - len(kept)}

    if BACKEND == "paddle":
        from paddleocr import PaddleOCR
        engine = PaddleOCR(use_angle_cls=True, lang=lang, show_log=False)
        res = engine.ocr(image_path)
        lines = [line[1][0] for block in res for line in (block or [])]
        return {"status": "ok", "backend": "paddle", "lines": lines, "text": "\n".join(lines)}

    import pytesseract
    from PIL import Image
    txt = pytesseract.image_to_string(Image.open(image_path), lang=lang)
    return {"status": "ok", "backend": "tesseract", "text": txt}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"hint": "ocr_tool.py <image_path> [lang]",
                          "backends": ["rapidocr", "paddleocr", "pytesseract"],
                          "current": BACKEND}, ensure_ascii=False))
        sys.exit(1)
    out = ocr(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ch")
    print(json.dumps(out, ensure_ascii=False, indent=2))
