import os, shutil, struct

def patch_pe_50_dir(root):
    patched = 0
    for dp, _, fns in os.walk(root):
        for fn in fns:
            fl = fn.lower()
            if not fl.endswith(('.exe', '.dll')):
                continue
            if fl.startswith('api-ms-win-'):
                continue
            p = os.path.join(dp, fn)
            with open(p, 'rb') as f:
                hdr = f.read(4096)
            if len(hdr) < 0x40 or hdr[:2] != b'MZ':
                continue
            pe = struct.unpack_from('<I', hdr, 0x3C)[0]
            if pe + 90 > len(hdr) or hdr[pe:pe+4] != b'PE\x00\x00':
                continue
            magic = struct.unpack_from('<H', hdr, pe + 24)[0]
            if magic != 0x10B:  # only patch 32-bit PE32
                continue
            opt = pe + 24
            os_maj, os_min = struct.unpack_from('<HH', hdr, opt + 40)
            sub_maj, sub_min = struct.unpack_from('<HH', hdr, opt + 48)
            if (os_maj, os_min) > (5, 0) or (sub_maj, sub_min) > (5, 0):
                b = bytearray(open(p, 'rb').read())
                struct.pack_into('<HH', b, opt + 40, 5, 0)
                struct.pack_into('<HH', b, opt + 48, 5, 0)
                struct.pack_into('<I', b, opt + 64, 0)
                with open(p, 'wb') as f:
                    f.write(b)
                patched += 1
    return patched

def rva_to_off(b, rva):
    pe = struct.unpack_from('<I', b, 0x3C)[0]
    opt = pe + 24
    nsec = struct.unpack_from('<H', b, pe + 6)[0]
    optsz = struct.unpack_from('<H', b, pe + 20)[0]
    for i in range(nsec):
        s = opt + optsz + i * 40
        vsz, va, rsz, raw = struct.unpack_from('<IIII', b, s + 8)
        if va <= rva < va + max(vsz, rsz):
            return raw + (rva - va)
    raise RuntimeError(f"RVA {hex(rva)} not found")

rel_root = r"G:\2000Reborn\Release"
wx_out = os.path.join(rel_root, "WeChat_3.2.1.156_Win2000")
qq_out = os.path.join(rel_root, "QQ_9.7.25_Win2000")

for d in (wx_out, qq_out):
    if os.path.exists(d):
        shutil.rmtree(d)
os.makedirs(wx_out, exist_ok=True)
os.makedirs(qq_out, exist_ok=True)

# ---------------- 1. Build WeChat 3.2.1.156 Win2000 ----------------
print("=== Building WeChat 3.2.1.156 Win2000 ===")
src156 = r"G:\2000Reborn\extract\3.2.1.156"
src121 = r"G:\2000Reborn\extract\3.2.1.121"
for item in os.listdir(src156):
    if item in ('$PLUGINSDIR', '$_15_', '$R5'):
        continue
    s = os.path.join(src156, item)
    d = os.path.join(wx_out, item)
    if os.path.isdir(s):
        shutil.copytree(s, d)
    else:
        shutil.copy2(s, d)

# Patch WeChat.exe OS version check: VA 0x40A6AE (RVA 0xA6AE): 77 16 (ja) -> EB 16 (jmp)
wx_exe = os.path.join(wx_out, "WeChat.exe")
b = bytearray(open(wx_exe, 'rb').read())
o = rva_to_off(b, 0xA6AE)
assert bytes(b[o-3:o+2]) == b'\x83\xf8\x05\x77\x16', bytes(b[o-3:o+2]).hex()
b[o] = 0xEB
open(wx_exe, 'wb').write(b)
print("  [OK] Patched WeChat.exe OS check at RVA 0xA6AE (77 16 -> EB 16, no fcwin2k needed!)")

# Patch WeChatWin.dll delay-import VA/RVA bug: RVA 0xB4BE80: 74 70 -> EB 70
wx_win = os.path.join(wx_out, "WeChatWin.dll")
b = bytearray(open(wx_win, 'rb').read())
o = rva_to_off(b, 0xB4BE80)
assert bytes(b[o-2:o+2]) == b'\x85\xc9\x74\x70', bytes(b[o-2:o+2]).hex()
b[o] = 0xEB
open(wx_win, 'wb').write(b)
print("  [OK] Patched WeChatWin.dll delay-import bug at RVA 0xB4BE80 (74 70 -> EB 70)")

# Replace wcprobe.dll with 3.2.1.121 compatible build
shutil.copy2(os.path.join(src121, "wcprobe.dll"), os.path.join(wx_out, "wcprobe.dll"))
print("  [OK] Replaced wcprobe.dll with 3.2.1.121 compatible build")

n_wx = patch_pe_50_dir(wx_out)
print(f"  [OK] Downgraded PE OS/Subsystem to 5.0 on {n_wx} WeChat binaries")

# ---------------- 2. Build QQ 9.7.25 Win2000 ----------------
print("\n=== Building QQ 9.7.25 Win2000 ===")
qq_src = r"G:\2000Reborn\extract\QQ9.7.25_files\Files"
shutil.copytree(qq_src, qq_out, dirs_exist_ok=True)

qq_bin = os.path.join(qq_out, "Bin")
fix_dir = r"G:\2000Reborn\QQ_Bin_CRT_Fix"
skip_fix = {'common.dll', 'w2kinet.dll'}
copied = 0
for fn in os.listdir(fix_dir):
    if fn.lower() in skip_fix:
        continue
    s = os.path.join(fix_dir, fn)
    if os.path.isfile(s):
        shutil.copy2(s, os.path.join(qq_bin, fn))
        copied += 1
print(f"  [OK] Copied {copied} XP CRT + patched DLLs + Win2000 shims into Bin\\")

# Disable QQSetupEx.exe to prevent 0x80000003 background updater popup
setup_ex = os.path.join(qq_bin, "SetupEx", "QQSetupEx.exe")
if os.path.exists(setup_ex):
    shutil.move(setup_ex, setup_ex + ".disabled")
    print("  [OK] Disabled Bin\\SetupEx\\QQSetupEx.exe")

n_qq = patch_pe_50_dir(qq_out)
print(f"  [OK] Downgraded PE OS/Subsystem to 5.0 on {n_qq} QQ binaries")

# Write README
readme = """Windows 2000 SP4 (黑翼猫扩展内核) 专属绿色免安装版说明
======================================================

一、微信 3.2.1.156 (WeChat_3.2.1.156_Win2000)
  - 直接双击 WeChat.exe 运行（已去除 Windows XP SP3 版本限制弹窗，无需 fcwin2k）。
  - 包含修复：
    1. WeChat.exe: 绕过 Win2000 系统版本检测弹窗；
    2. WeChatWin.dll: 修复 Win2000 延迟导入表 VA/RVA 越界崩溃；
    3. wcprobe.dll: 使用接口完全一致的 3.2.1.121 兼容版，解决 Win2000 SYSENTER 崩溃；
    4. 全部 32 位 PE 头已降级为 5.0 (Windows 2000)。
  - 若首次启动为英文界面，在 Settings -> General -> Language 切为简体中文重启即可。

二、QQ 9.7.25.29417 怀旧版 (QQ_9.7.25_Win2000)
  - 直接双击 Bin\\QQ.exe 运行（内置 PEB 自动伪装 XP SP3，免安装、免 fcwin2k）。
  - 首次登录建议点登录框右上角“设置 -> 网络设置 -> 登录服务器类型”选择【TCP 类型】（尤其在虚拟机 NAT 环境下，可确保正常接收消息）。
  - 包含修复：
    1. 内置 47 个 XP 兼容版 VC++/UCRT 运行库，绕过系统 MSVCP140.dll 缺失 ReleaseSRWLockExclusive；
    2. ucrtbase.dll: 修复 Win2000 加载器不支持 LoadConfig->SecurityCookie 导致的 0xC0000409；
    3. libtcmalloc.dll: 修复 LoadLibraryExW <-> GetModuleHandleExW 无限递归爆栈 (0xC00000FD)；
    4. w2knt.dll + SSOHelpSdk.dll: 原生实现 NtOpenKeyedEvent/NtWaitForKeyedEvent/NtReleaseKeyedEvent；
    5. w2kk32.dll + avif_convert.dll: 原生实现 SRWLock/ConditionVariable/InitOnce；
    6. w2kws2.dll + libuv.dll: 原生实现异步 ConnectEx + IOCP + SO_UPDATE_CONNECT_CONTEXT + IPv4 GetAddrInfoW + PEB XP SP3 自动伪装，全面恢复自定义头像、皮肤、图片与表情包；
    7. 已禁用后台升级组件 QQSetupEx.exe，避免弹出 0x80000003 错误框；
    8. 全部 32 位 PE 头已降级为 5.0 (Windows 2000)。
"""
with open(os.path.join(rel_root, "README_Win2000.txt"), "w", encoding="utf-8") as f:
    f.write(readme)
print("\n=== All release directories prepared! ===")
