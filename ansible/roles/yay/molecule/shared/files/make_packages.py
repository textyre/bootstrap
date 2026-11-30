"""Test packages for install-aur-package.yml: one clean, the others with one thing wrong."""
import io
import os
import sys
import tarfile

out = sys.argv[1]
os.makedirs(out)
INFO = "pkgname = yay-test\npkgbase = yay-test\npkgver = 1-1\npkgdesc = test\nbuilddate = 1\nsize = 8\narch = any\n"
CAP_SETUID = b"\x01\x00\x00\x02\x80\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"


def make(name, extra=(), content=b"content\n", mode=0o644, pax=None):
    with tarfile.open(os.path.join(out, name + ".pkg.tar"), "w", format=tarfile.PAX_FORMAT) as tar:
        def add(path, data, m=0o644, headers=None):
            entry = tarfile.TarInfo(path)
            entry.size, entry.mode, entry.mtime = len(data), m, 1
            if headers:
                entry.pax_headers = headers
            tar.addfile(entry, io.BytesIO(data))
        add(".PKGINFO", INFO.encode())
        add("usr/share/yay-test/file", content, mode, pax)
        for path, data in extra:
            add(path, data)


make("clean")
make("install-script", extra=[(".INSTALL", b"post_install() { :; }\n")])
make("dotdot", extra=[("usr/share/yay-test/../../../etc/yay-test", b"x\n")])
make("outside", extra=[("etc/yay-test", b"x\n")])
make("setuid", mode=0o4755)
make("content", content=b"other\n")
make("capability", pax={"SCHILY.xattr.security.capability": CAP_SETUID.decode("utf-8", "surrogateescape")})
