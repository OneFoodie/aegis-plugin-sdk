# Python 示例：voltage_check

按 `measures.channel0`（mV）判断是否在 4750~5250 内，返回 `pass/message/measures.value`。

## 运行

```bash
echo '{"measures":{"channel0":5000}}' | python check.py
```

## 部署

把本目录整体复制到上位机的插件根目录（默认 `<exe>/plugins/`），
在 `configs/station.json` 的 `plugins.enabled` 加入 `voltage_check`，
然后在流程中使用：

```json
{ "id": "chk", "name": "电压检查", "action": "plugin",
  "params": { "name": "voltage_check" } }
```

## 自检

```bash
python ../../../tools/selftest.py .
```
