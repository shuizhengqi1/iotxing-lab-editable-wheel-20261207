#!/usr/bin/env python3
import importlib.resources
import shop

print(f"shop.__file__={shop.__file__}")
try:
    import shop.receipt as receipt
except ImportError as exc:
    print(f"receipt_import_error={exc}")
    raise SystemExit(0)

shop_root = importlib.resources.files("shop")
template = shop_root / "templates" / "refund_receipt.html"
exists = template.is_file()
print(f"receipt.__file__={receipt.__file__}")
print(f"shop_root={shop_root}")
print(f"template_path={template}")
print(f"template_is_file={exists}")
if exists:
    text = template.read_text(encoding="utf-8")
    print(f"template_chars={len(text)}")
    print("template_has_footer=" + str("本回执不能单独作为退款完成证明" in text))
else:
    print("template_chars=0")
    print("template_has_footer=False")
