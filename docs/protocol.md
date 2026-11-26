# 插件调用协议（JSON stdio）

上位机与插件之间只通过**标准输入/输出**交互，一次调用对应一个插件进程。

## 1. 生命周期

1. 上位机根据 `manifest.json` 的 `entry` 启动子进程，工作目录固定为插件目录；
2. 上位机向 stdin 写入**一行 JSON 请求**，随后关闭 stdin；
3. 插件处理请求，向 stdout 写入**一行 JSON 响应**；
4. 进程退出码为 0 时才解析 stdout；否则按失败处理（stderr 作为错误日志）；
5. 超过 `timeoutMs` 未结束则强制结束进程，按超时失败处理。

## 2. 请求字段

| 字段 | 类型 | 说明 |
|---|---|---|
| sn | string | 产品序列号（可选） |
| workOrder | string | 工单号（可选） |
| product | string | 产品型号（可选） |
| station | object | 工位信息：`stationId` / `lineId` / `fixtureId` 等（可选） |
| measures | object | 已测数据，如 `{"channel0": 5000}`（可选） |
| source | string | 调用来源：`test-step`（流程步骤）/ `plugin-page`（插件页自检） |
| variables | object | 流程变量快照（可选，字符串值） |

请求示例：

```json
{
  "sn": "SN-0001",
  "workOrder": "WO-2026-001",
  "product": "PM-5V-10A",
  "station": { "stationId": "ST-01", "lineId": "L1" },
  "measures": { "channel0": 5000 },
  "source": "test-step"
}
```

## 3. 响应字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| pass | bool | 是 | 插件给出的判定 |
| message | string | 否 | 展示给操作员/报告的说明 |
| measures | object | 否 | 实测值；`value` 会写入测试步骤实测值 |
| logs | array/string | 否 | 结构化日志（可选） |

响应示例：

```json
{
  "pass": false,
  "message": "电压 4600 mV 低于下限 4750 mV",
  "measures": { "value": 4600.0 }
}
```

## 4. 错误处理约定

| 情况 | 上位机行为 |
|---|---|
| 非零退出码 | 步骤失败，stderr 附在错误信息后 |
| stdout 不是 JSON 对象 | 步骤失败，记录前 120 字节用于排查 |
| 缺少 pass 字段 | 视为 `false`（交由流程判定） |
| 超时 | 结束进程，步骤失败 |
| 插件异常崩溃 | 步骤失败，不影响主程序 |

## 5. 调试建议

- 本地调试可直接运行入口命令并手工输入一行 JSON；
- 用仓库内 `tools/selftest.py <插件目录>` 做协议自检；
- 需要日志时写 stderr（stdout 只允许一行 JSON）；
- 涉及耗时操作时注意 manifest 的 `timeoutMs`（默认 5000 ms）。

## 6. 版本兼容

- `apiVersion` 描述清单/协议版本，当前为 `1`；
- 新增可选字段不提升版本；删除/改义字段必须提升版本；
- 上位机会拒绝高于自身支持版本（1）的插件，并在插件管理页显示原因。
