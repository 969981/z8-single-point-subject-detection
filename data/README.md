# data/ 文件说明

| 文件 | 大小 | SHA256 |
|---|---|---|
| `data/af0447-spans.json` | 134626 | `a7782550debcaa643fc85627a88222fa8d501daa916f11a1208ff7cf88408087` |
| `data/core.bin` | 278310 | `a0e501aa17939d57b60abd62a5b1ae6a5fab386f73c88b65a802ba8bae7a8705` |
| `data/core-hooks.json` | 6487 | `498fd3b279625c539130341b0a3ce32d4777bea8b6455cbe7f6fb16ad29faff0` |
| `data/arena_v35.bin` | 7600 | `68f01f1cb9df467ce8a9a8d3dc25545c4d7c3fd85529c8fcf5ffb1fa07b0b86f` |
| `data/patches.json` | 5771 | `17a3370a8f4dbf35be3cbce1123c970a9c8a8bb7fd4e766f8d92243cf41d08f9` |

- `af0447-spans.json`：39 个组合跨度（已按 v35 最终值固化，span 与 core hook 重叠处取 v35 值）。
- `core.bin`：AF 观察器 resident core（278,310 B），写到 VA 0x401A0000。
- `core-hooks.json`：37 个 hook 字（before/after 均按文件字节序）。
- `arena_v35.bin`：7,600 B arena（producer shim + Z9 5.30 slice + 双框 stub + toggle stub）。
- `patches.json`：26 条补丁（11 掩码 + 2 入口 + 1 条件分支 + 1 逻辑立即数 + 1 自然化 + 1 toggle hook + 2 mask 字面量 + 4 载体数据字 + 公开版本 + 2 身份）。
