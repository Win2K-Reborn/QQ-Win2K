# QQ-Win2K（腾讯 QQ 9.7.25.29417 原版 Win2000 适配）

**中文** | [English](README_EN.md)

属于 [**Win2K-Reborn**](https://github.com/Win2K-Reborn) 项目子项。  
让 **腾讯 QQ 9.7.25.29417** 在**纯净原版 Windows 2000 SP4（5.00.2195）**上原生运行——无需扩展内核，不修改 `system32`。

## ✅ 已验证功能
- 账号密码登录与二维码登录（已修复密码框概率卡死与验证码加载失败）
- 好友、群聊、文字/表情/图片/文件收发正常
- 内置图片查看器窗口正常弹出显示
- 支持打包为原版 QQ 蓝风格的 Win2000 原生安装/卸载程序

## 🔧 文件说明
- `patch_common_inet.py` — 将 HTTPS/验证码请求路由至 `w2kinet.dll`，解决 Win2000 原生 TLS 版本过低问题。
- `patch_libuv.py` — 适配 `libuv` 异步 I/O 与套接字调用至 Windows 2000 SP4。
- `patch_sso.py` — 修复密码输入框偶发卡死并移除不兼容弹窗。
- `pack_vanilla2k.py` / `build_releases.py` — 组装与打包已验证的 Win2000 版本。

## 🛠️ 构建步骤
1. 克隆并编译 [**Win2K-Core**](https://github.com/Win2K-Reborn/Win2K-Core)（运行 `shims\build_all_shims.bat`），或直接从 Release 下载预编译好的 `w2k_*.dll`。
2. 准备一份官方原版 **QQ 9.7.25.29417**（本仓库不包含闭源程序）以及微软官方 Win2000 版 `GDIPLUS.DLL`（放入 `Bin\` 目录，无需放 `system32`）。
3. 使用 `Win2K-Core/shims/apply_shims.py` 应用兼容层，再运行 `patch_common_inet.py`、`patch_libuv.py` 和 `patch_sso.py`。
4. 使用 `Win2K-Core/shims/verify_vanilla2k.py` 校验所有导入函数在原版 Win2000 SP4 上零缺失。
5. （可选）使用 `Win2K-Core/installer/pack_installers.py` 打包为单文件安装程序。

## ⚖️ 协议与免责声明
本仓库源码与脚本基于 [MIT License](LICENSE) 开源，不包含任何腾讯或微软闭源二进制文件。
