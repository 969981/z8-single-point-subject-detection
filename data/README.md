# data/ 文件说明

| 文件 | 大小 | SHA256 |
|---|---|---|
| data/af0447-spans.json | 134626 | a7782550debcaa643fc85627a88222fa8d501daa916f11a1208ff7cf88408087 |
| data/af0447-spans-lite.json | 134642 | 17a3ef25395b4d6316689089c16c20b218fbbe362375ffcc569983f05658d4ad |
| data/core.bin | 278310 | a0e501aa17939d57b60abd62a5b1ae6a5fab386f73c88b65a802ba8bae7a8705 |
| data/core-hooks.json | 6487 | 498fd3b279625c539130341b0a3ce32d4777bea8b6455cbe7f6fb16ad29faff0 |
| data/core_lite.bin | 1552 | bddb329f746446e61e3641ee7162b5a212a568dddd4689164915db937c4f247a |
| data/core-lite-hooks.json | 5156 | c6870765a1f14892b6545dbcd2caa7804a3c66c80d423c2b20639d3ec6a6491f |
| data/arena_v35.bin | 7600 | 68f01f1cb9df467ce8a9a8d3dc25545c4d7c3fd85529c8fcf5ffb1fa07b0b86f |
| data/patches.json | 5771 | 17a3370a8f4dbf35be3cbce1123c970a9c8a8bb7fd4e766f8d92243cf41d08f9 |
| data/patches-lite.json | 5775 | 27498472ce77cbcd872fda14c9cf2e4ff5d1d0242ef06a2a2f1131e0d9ce38f6 |

- f0447-spans.json：v35 组合跨度（39 个）。
- f0447-spans-lite.json：v36-lite 组合跨度（分支目标指向精简 core）。
- core.bin / core-hooks.json：完整 AF 观察器 core（278,310 B，37 hooks）。
- core_lite.bin / core-lite-hooks.json：精简菜单 UI core（1,552 B，33 hooks）。
- rena_v35.bin：7,600 B arena（producer shim + Z9 5.30 slice + 双框 stub + toggle stub）。
- patches.json：v35 的 26 条补丁（身份 04.47.s8）。
- patches-lite.json：v36-lite 的 26 条补丁（身份 04.47.l1）。
