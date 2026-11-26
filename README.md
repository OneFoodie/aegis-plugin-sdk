# Aegis 插件项目（独立仓库）

AegisHMI 的**用户插件**独立工程：约定插件与上位机之间的进程内协议（JSON stdio）、
清单格式（manifest v2）、示例实现与自检工具。

- 本仓库**不包含**上位机源码；上位机通过“插件管理页”或流程 `plugin` 步骤调用插件。
- 插件可用任意语言实现；独立进程运行，崩溃/超时不会影响主程序。
- 插件目录可整包复制到其它工位复用，无需重新编译上位机。

## 与上位机的关系

```
Aegis 插件仓库                        AegisHMI（独立仓库）
┌────────────────────┐   复制/部署   ┌──────────────────────────┐
│ examples/…          │ ───────────▶ │ <exe 目录>/plugins/<name>/ │
│ docs/protocol.md    │               │ station.json plugins.dir   │
│ tools/selftest.py   │               │ station.json plugins.enabled│
└────────────────────┘               └──────────────────────────┘
```

上位机运行期约定：

- 插件根目录：`configs/station.json` 的 `plugins.dir`（默认 `plugins`，相对 exe 解析）；
- 白名单：`plugins.enabled`（为空表示不限制；建议生产环境显式列出）；
- 调用方式：流程步骤 `{"action":"plugin","params":{"name":"voltage_check"}}`。

## 快速开始

要求：Python 3.10+（示例与自检脚本）；C++ 示例可选，需 CMake + C++17 编译器。

```bash
# 1) 自检示例插件（不需要上位机）
python tools/selftest.py examples/python/voltage_check

# 2) 部署到工位（示例：复制到上位机 exe 同级的 plugins 目录）
cp -r examples/python/voltage_check <AegisHMI>/plugins/

# 3) 在上位机「插件」页点“刷新”，选中插件点“自检选中插件”
```

C++ 示例：

```bash
cmake -S examples/cpp/voltage_check -B build/examples -DCMAKE_BUILD_TYPE=Release
cmake --build build/examples
python tools/selftest.py examples/cpp/voltage_check
```

## 目录结构

```
aegis-plugin-sdk/
├─ docs/
│  ├─ protocol.md            # JSON stdio 调用协议（请求/响应/错误/超时）
│  └─ manifest.schema.json   # manifest v2 的 JSON Schema
├─ examples/
│  ├─ python/voltage_check/  # Python 示例：读通道值并判定规格
│  └─ cpp/voltage_check/     # C++17 示例：最小可编译插件
├─ tools/
│  └─ selftest.py            # 通用插件自检：启动插件、发送示例请求、校验响应
└─ README.md
```

## manifest v2（摘要）

```json
{
  "apiVersion": 1,
  "version": "1.0.0",
  "description": "按通道电压判断是否在规格内",
  "author": "team",
  "capabilities": ["voltage"],
  "entry": ["python", "check.py"],
  "timeoutMs": 3000
}
```

- `apiVersion`：清单/协议版本，当前仅支持 `1`；主程序会拒绝更高版本并在插件页显示原因。
- `capabilities`：能力标签，用于检索与复用（如 voltage/current/vision/fixture）。
- `entry`：启动命令数组；工作目录固定为插件目录。

完整字段与校验规则见 [docs/manifest.schema.json](docs/manifest.schema.json)。

## 调用协议（摘要）

请求（stdin 一行 JSON）：

```json
{"sn":"SN-0001","workOrder":"WO-001","product":"PM-5V-10A","measures":{"channel0":5000},"source":"test-step"}
```

响应（stdout 一行 JSON）：

```json
{"pass":true,"message":"电压在规格内","measures":{"value":4998.5}}
```

- 退出码 0 才解析 stdout；`measures.value` 会写入测试步骤实测值；
- 超时、非 JSON、崩溃都按失败处理；stderr 作为日志；
- 详细约定与错误处理见 [docs/protocol.md](docs/protocol.md)。

## 开发建议

- 一个插件只做一类能力，便于在多个测试方案中复用；
- 不要直接访问工位数据库/配置文件，只通过请求与响应交互；
- 协议有破坏性变更时提升 `apiVersion`，旧版上位机会拒绝加载并在插件页提示；
- 提交前运行 `python tools/selftest.py <插件目录>`，确保入口与输出格式正确。

## 许可

本仓库暂未声明开源许可证；如需对外分发，请先补充 LICENSE。
