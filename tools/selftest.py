#!/usr/bin/env python3
"""通用插件自检工具。

用法：
    python tools/selftest.py <插件目录> [--request <json文件>] [--timeout 秒]

流程：读取 manifest → 启动 entry → 写入一行 JSON → 校验 stdout 一行 JSON。
退出码：0 = 通过；1 = 失败；2 = 清单/参数错误。
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SUPPORTED_API_VERSION = 1


def load_manifest(plugin_dir: Path) -> dict:
    manifest_path = plugin_dir / "manifest.json"
    if not manifest_path.exists():
        raise ValueError(f"缺少 manifest.json：{manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict):
        raise ValueError("manifest.json 根节点必须是对象")

    api_version = int(manifest.get("apiVersion", 1))
    if api_version < 1 or api_version > SUPPORTED_API_VERSION:
        raise ValueError(
            f"不支持的 apiVersion={api_version}（当前支持 {SUPPORTED_API_VERSION}）"
        )

    entry = manifest.get("entry")
    if not isinstance(entry, list) or not entry or not all(isinstance(x, str) and x for x in entry):
        raise ValueError("manifest.json 缺少合法的 entry 数组")
    return manifest


def resolve_command(entry: list[str], plugin_dir: Path) -> list[str]:
    """第一项按插件目录解析；不带扩展名时兼容 Windows 的 .exe。"""
    command = list(entry)
    first = Path(command[0])
    if first.is_absolute():
        return command

    candidate = plugin_dir / first
    if candidate.exists():
        command[0] = str(candidate)
    elif os.name == "nt" and (candidate.parent / (candidate.name + ".exe")).exists():
        command[0] = str(candidate.parent / (candidate.name + ".exe"))
    elif shutil.which(command[0]):
        pass  # 交给 PATH（如 python）
    else:
        raise ValueError(f"找不到入口可执行文件：{entry[0]}")
    return command


def main() -> int:
    parser = argparse.ArgumentParser(description="Aegis 插件协议自检")
    parser.add_argument("plugin_dir", help="插件目录（含 manifest.json）")
    parser.add_argument("--request", help="自定义请求 JSON 文件；缺省使用示例上下文")
    parser.add_argument("--timeout", type=float, default=None, help="覆盖清单超时（秒）")
    args = parser.parse_args()

    plugin_dir = Path(args.plugin_dir).resolve()
    try:
        manifest = load_manifest(plugin_dir)
        command = resolve_command(manifest["entry"], plugin_dir)
    except (ValueError, json.JSONDecodeError) as error:
        print(f"[FAIL] {error}")
        return 2

    timeout_ms = int(manifest.get("timeoutMs", 5000))
    timeout_s = args.timeout if args.timeout is not None else timeout_ms / 1000.0

    if args.request:
        request = json.loads(Path(args.request).read_text(encoding="utf-8"))
    else:
        request = {
            "sn": "SELFTEST",
            "product": "SELFTEST",
            "measures": {"channel0": 5000},
            "source": "plugin-page",
        }

    payload = json.dumps(request, ensure_ascii=False) + "\n"
    print(f"插件：{plugin_dir.name}")
    print(f"命令：{' '.join(command)}")
    print(f"请求：{payload.strip()}")

    try:
        completed = subprocess.run(
            command,
            cwd=str(plugin_dir),
            input=payload,
            text=True,
            capture_output=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        print(f"[FAIL] 执行超时（{timeout_s:.1f}s）")
        return 1
    except OSError as error:
        print(f"[FAIL] 启动失败：{error}")
        return 1

    if completed.stderr.strip():
        print(f"stderr：{completed.stderr.strip()}")

    if completed.returncode != 0:
        print(f"[FAIL] 退出码 {completed.returncode}")
        return 1

    stdout = completed.stdout.strip()
    if not stdout:
        print("[FAIL] 没有 stdout 输出")
        return 1

    try:
        response = json.loads(stdout.splitlines()[0])
    except json.JSONDecodeError as error:
        print(f"[FAIL] stdout 不是 JSON：{error}")
        print(f"原始输出：{stdout[:200]}")
        return 1

    if not isinstance(response, dict):
        print("[FAIL] 响应必须是 JSON 对象")
        return 1
    if "pass" not in response or not isinstance(response["pass"], bool):
        print("[FAIL] 响应缺少布尔字段 pass")
        return 1
    if "measures" in response and not isinstance(response["measures"], dict):
        print("[FAIL] measures 必须是对象")
        return 1

    verdict = "PASS" if response["pass"] else "FAIL(judgement)"
    print(f"[OK] 判定：{verdict}")
    print(f"message：{response.get('message', '')}")
    if response.get("measures"):
        print(f"measures：{json.dumps(response['measures'], ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
