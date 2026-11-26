# C++ 示例：voltage_check

最小可编译插件，演示 JSON stdio 协议；不含第三方 JSON 依赖（正则提取 `channel0`）。

## 构建

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

Windows 产物为 `build/voltage_check.exe`，Linux 为 `build/voltage_check`；
MinGW 下 CMake 已加 `-static`，产物可单文件复制，无需目标机安装 MinGW 运行库。
`manifest.json` 的 `entry` 写的是不带扩展名的 `build/voltage_check`，
`tools/selftest.py` 与上位机的进程启动会按平台解析可执行文件。

## 自检

```bash
python ../../../tools/selftest.py .
```

## 部署

把插件目录（含 `build/` 产物）复制到上位机插件根目录，
并在 `configs/station.json` 的 `plugins.enabled` 加入 `voltage_check`。

生产环境建议改用完整 JSON 库解析请求，避免正则的局限性。
