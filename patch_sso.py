import struct, shutil

src = r'G:\2000Reborn\extract\QQ9.7.25_files\Files\Bin\SSOHelpSdk.dll'
dst = r'G:\2000Reborn\QQ_Bin_CRT_Fix\SSOHelpSdk.dll'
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

o = r2o(0x4C378C)
old = 'ntdll\x00'.encode('utf-16le')
new = 'w2knt\x00'.encode('utf-16le')
assert bytes(b[o:o+len(old)]) == old, bytes(b[o:o+len(old)]).hex()
b[o:o+len(new)] = new
struct.pack_into('<I', b, opt + 64, 0)
open(dst, 'wb').write(b)
print('SUCCESS: Patched SSOHelpSdk.dll ntdll -> w2knt at off', hex(o))
