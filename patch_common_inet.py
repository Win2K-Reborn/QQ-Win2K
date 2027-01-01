import struct, shutil

src = r'G:\2000Reborn\extract\QQ9.7.25_files\Files\Bin\Common.dll'
dst = r'G:\2000Reborn\QQ_Bin_CRT_Fix\Common.dll'
shutil.copy2(src, dst)
b = bytearray(open(dst, 'rb').read())
pe = struct.unpack_from('<I', b, 0x3C)[0]
opt = pe + 24
nsec = struct.unpack_from('<H', b, pe+6)[0]
optsz = struct.unpack_from('<H', b, pe+20)[0]

def r2o(r):
    for i in range(nsec):
        s = opt + optsz + i*40
        vsz, va, rsz, raw = struct.unpack_from('<IIII', b, s+8)
        if va <= r < va + max(vsz, rsz):
            return raw + (r - va)
    raise RuntimeError('not found')

imp_rva = struct.unpack_from('<I', b, opt + 96 + 8)[0]
off = r2o(imp_rva)
replaced = False
while True:
    oft, ts, fc, name_rva, ft = struct.unpack_from('<IIIII', b, off)
    if oft == 0 and name_rva == 0 and ft == 0:
        break
    no = r2o(name_rva)
    end = b.find(b'\x00', no)
    name = b[no:end].decode('ascii', errors='replace')
    if name.lower() == 'wininet.dll':
        new_name = b'w2kinet.dll'
        assert len(new_name) == (end - no)
        b[no:no+len(new_name)] = new_name
        print(f"Replaced Common.dll import '{name}' -> 'w2kinet.dll' at off {hex(no)}")
        replaced = True
    off += 20

assert replaced, "WININET.dll not found in Common.dll"
struct.pack_into('<I', b, opt + 64, 0)
open(dst, 'wb').write(b)
print("SUCCESS: Patched Common.dll!")
