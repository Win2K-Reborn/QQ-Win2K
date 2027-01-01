# QQ-Win2K (Tencent QQ 9.7.25.29417)

[中文](README.md) | **English**

Part of the [**Win2K-Reborn**](https://github.com/Win2K-Reborn) project.  
Run **Tencent QQ 9.7.25.29417** natively on **pure vanilla Windows 2000 SP4 (5.00.2195)** — no Extended Kernel, no `system32` modifications.

## ✅ Verified Features
- Password & QR code login (fixed Win2000 password box freeze & captcha loading)
- Full chat, contacts, groups & file transfer
- Built-in Image Viewer (`QQExternal` / image window visibility fixed)
- Native QQ-blue Win32 GUI installer & uninstaller

## 🔧 Files
- `patch_common_inet.py` — Routes HTTPS/captcha requests through `w2kinet.dll` for modern TLS compatibility on Win2000.
- `patch_libuv.py` — Adapts `libuv` async I/O and socket behavior for Windows 2000 SP4.
- `patch_sso.py` — Fixes intermittent password input freeze and removes unsupported OS popups.
- `pack_vanilla2k.py` / `build_releases.py` — Assembles and packages the verified Win2000 build.

## 🛠️ How to Build
1. Clone and build [**Win2K-Core**](https://github.com/Win2K-Reborn/Win2K-Core) (`shims\build_all_shims.bat`), or download pre-built `w2k_*.dll` from Releases.
2. Obtain an official installation of **QQ 9.7.25.29417** (not included in this repo) and Microsoft's official `GDIPLUS.DLL` redistributable for Windows 2000 (place in `Bin\`, not `system32`).
3. Apply shims with `Win2K-Core/shims/apply_shims.py`, then run `patch_common_inet.py`, `patch_libuv.py`, and `patch_sso.py`.
4. Verify zero missing Win2000 SP4 imports using `Win2K-Core/shims/verify_vanilla2k.py`.
5. (Optional) Package into a single-file installer using `Win2K-Core/installer/pack_installers.py`.

## ⚖️ License & Disclaimer
MIT License (source scripts only). No proprietary Tencent or Microsoft binaries are included.
