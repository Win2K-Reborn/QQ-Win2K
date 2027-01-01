import os, struct, zipfile, shutil, hashlib, subprocess

MAGIC = b"W2KINST_CFG_V2\x00\x00"

def encode_wstr(s, count):
    b = s.encode('utf-16le')
    max_bytes = (count - 1) * 2
    b = b[:max_bytes]
    return b + b'\x00' * (count * 2 - len(b))

def build_installer(stub_path, src_dir, out_exe, app_name, default_dir, launch_rel, shortcut_name, reg_key, theme):
    print(f"=== Packing {out_exe} ===")
    stub_data = bytearray(open(stub_path, 'rb').read())
    off = stub_data.find(MAGIC)
    assert off != -1, f"Config magic not found in {stub_path}!"

    cfg = (
        MAGIC
        + encode_wstr(app_name, 64)
        + encode_wstr(default_dir, 128)
        + encode_wstr(launch_rel, 64)
        + encode_wstr(shortcut_name, 48)
        + encode_wstr(reg_key, 48)
        + struct.pack('<I', theme)
    )
    stub_data[off:off+len(cfg)] = cfg

    tmp_zip = out_exe + ".tmp.zip"
    file_count = 0
    with zipfile.ZipFile(tmp_zip, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for dp, dirs, fns in os.walk(src_dir):
            for fn in fns:
                full = os.path.join(dp, fn)
                rel = os.path.relpath(full, src_dir).replace('\\', '/')
                zf.write(full, rel)
                file_count += 1

    with open(out_exe, 'wb') as out:
        out.write(stub_data)
        with open(tmp_zip, 'rb') as z:
            shutil.copyfileobj(z, out, 1024 * 1024)
    os.remove(tmp_zip)
    sz_mb = os.path.getsize(out_exe) / (1024 * 1024)
    print(f"  [OK] Packed {file_count} files -> {out_exe} ({sz_mb:.1f} MiB)")

def verify_installer(exe_path, orig_dir, test_dir):
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    env = dict(os.environ)
    env["__COMPAT_LAYER"] = "RunAsInvoker"
    rc = subprocess.call([exe_path, f"/D={test_dir}"], env=env)
    assert rc == 0, f"Silent extract failed with code {rc}"
    checked = 0
    for dp, _, fns in os.walk(orig_dir):
        for fn in fns:
            p1 = os.path.join(dp, fn)
            rel = os.path.relpath(p1, orig_dir)
            p2 = os.path.join(test_dir, rel)
            assert os.path.isfile(p2), f"Missing extracted file: {rel}"
            assert os.path.getsize(p1) == os.path.getsize(p2), f"Size mismatch: {rel}"
            h1 = hashlib.sha256(open(p1, 'rb').read()).digest()
            h2 = hashlib.sha256(open(p2, 'rb').read()).digest()
            assert h1 == h2, f"SHA256 mismatch: {rel}"
            checked += 1
    shutil.rmtree(test_dir)
    print(f"  [VERIFIED] 100% bit-exact SHA256 match across all {checked} files!")

def pack_7z(src_dir, out_7z):
    seven_z = r"C:\Program Files\7-Zip\7z.exe"
    if not os.path.exists(seven_z):
        seven_z = shutil.which("7z") or ""
    if not seven_z:
        print("  [SKIP] 7z.exe not found")
        return
    if os.path.exists(out_7z):
        os.remove(out_7z)
    rc = subprocess.call([seven_z, "a", "-t7z", "-mx=5", "-mmt=on", out_7z, os.path.join(src_dir, "*")], stdout=subprocess.DEVNULL)
    assert rc == 0, f"7z failed with code {rc}"
    sz_mb = os.path.getsize(out_7z) / (1024 * 1024)
    print(f"  [OK] Packed 7z -> {out_7z} ({sz_mb:.1f} MiB)")

def main():
    out_dir = r"G:\2000Reborn\Release_Vanilla2K"

    # 1. WeChat 3.2.1.156 Vanilla Win2000 SP4
    wx_src = os.path.join(out_dir, "WeChat_3.2.1.156_Vanilla2K")
    wx_exe = os.path.join(out_dir, "WeChat_3.2.1.156_Win2000SP4_Setup.exe")
    wx_7z  = os.path.join(out_dir, "WeChat_3.2.1.156_Win2000SP4_Portable.7z")
    build_installer(
        stub_path=r"G:\2000Reborn\tools\w2k_setup_wechat.exe",
        src_dir=wx_src,
        out_exe=wx_exe,
        app_name="微信 3.2.1.156",
        default_dir=r"C:\Program Files\Tencent\WeChat",
        launch_rel=r"WeChat.exe",
        shortcut_name="微信",
        reg_key="WeChat_321156_Win2000SP4",
        theme=0
    )
    verify_installer(wx_exe, wx_src, r"G:\2000Reborn\tools\_verify_wx_v2k")
    pack_7z(wx_src, wx_7z)

    # 2. QQ 9.7.25.29417 Vanilla Win2000 SP4
    qq_src = os.path.join(out_dir, "QQ_9.7.25_Vanilla2K")
    qq_exe = os.path.join(out_dir, "QQ_9.7.25_Win2000SP4_Setup.exe")
    qq_7z  = os.path.join(out_dir, "QQ_9.7.25_Win2000SP4_Portable.7z")
    build_installer(
        stub_path=r"G:\2000Reborn\tools\w2k_setup_qq.exe",
        src_dir=qq_src,
        out_exe=qq_exe,
        app_name="腾讯QQ 9.7.25",
        default_dir=r"C:\Program Files\Tencent\QQ",
        launch_rel=r"Bin\QQ.exe",
        shortcut_name="腾讯QQ",
        reg_key="QQ_9725_Win2000SP4",
        theme=1
    )
    verify_installer(qq_exe, qq_src, r"G:\2000Reborn\tools\_verify_qq_v2k")
    pack_7z(qq_src, qq_7z)

if __name__ == '__main__':
    main()
