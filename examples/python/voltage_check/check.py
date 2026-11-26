"""电压判定示例插件。

协议：stdin 读一行 JSON，stdout 写一行 JSON（见 docs/protocol.md）。
调试：echo '{"measures":{"channel0":5000}}' | python check.py
"""

import json
import sys

LOW_MV = 4750.0
HIGH_MV = 5250.0


def main() -> int:
    line = sys.stdin.readline()
    try:
        request = json.loads(line) if line.strip() else {}
    except json.JSONDecodeError as error:
        # stdout 只允许一行 JSON；诊断信息写 stderr。
        print(f"invalid request json: {error}", file=sys.stderr)
        print(json.dumps({"pass": False, "message": "请求不是合法 JSON"}, ensure_ascii=False))
        return 0

    measures = request.get("measures") or {}
    try:
        value = float(measures.get("channel0", 0.0))
    except (TypeError, ValueError):
        value = 0.0

    ok = LOW_MV <= value <= HIGH_MV
    message = (
        f"电压 {value:.1f} mV 在规格内"
        if ok
        else f"电压 {value:.1f} mV 超出 {LOW_MV:.0f}~{HIGH_MV:.0f} mV"
    )

    print(
        json.dumps(
            {
                "pass": ok,
                "message": message,
                "measures": {"value": value},
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
