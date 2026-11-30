"""Test packages for install-aur-package.yml: one clean, the others with one thing wrong."""
import io
import os
import sys
import tarfile

out = sys.argv[1]
os.makedirs(out)
INFO = "pkgname = {}\npkgbase = yay-test\npkgver = 1-1\npkgdesc = test\nbuilddate = 1\nsize = 8\narch = any\n"
CAP_SETUID = b"\x01\x00\x00\x02\x80\x00\x00\x00" + b"\x00" * 12
FILE = "usr/share/yay-test/file"


def make(name, extra=(), content=b"content\n", mode=0o644, pax=None, uid=0, info="yay-test", info_link=""):
    with tarfile.open(os.path.join(out, name + ".pkg.tar"), "w", format=tarfile.PAX_FORMAT) as tar:
        def add(path, data=b"", m=0o644, kind=tarfile.REGTYPE, link="", headers=None, owner=0):
            entry = tarfile.TarInfo(path)
            entry.size, entry.mode, entry.mtime, entry.type = len(data), m, 1, kind
            entry.linkname, entry.uid = link, owner
            entry.pax_headers = headers or {}
            tar.addfile(entry, io.BytesIO(data))
        if info_link:
            add(".PKGINFO", kind=tarfile.SYMTYPE, link=info_link, m=0o777)
        else:
            add(".PKGINFO", INFO.format(info).encode())
        add(FILE, content, mode, headers=pax, owner=uid)
        for arguments in extra:
            add(**arguments)


make("clean")
make("clean-directory", extra=[dict(path="usr/share/yay-test/dir", m=0o755, kind=tarfile.DIRTYPE)])
make("install-script", extra=[dict(path=".INSTALL", data=b"post_install() { :; }\n")])
make("outside", extra=[dict(path="etc/yay-test", data=b"x\n")])
make("dotdot", extra=[dict(path="usr/share/yay-test/../../../etc/yay-test", data=b"x\n")])
make("slash-link", extra=[dict(path="etc/profile.d/x.sh/", m=0o777, kind=tarfile.SYMTYPE, link="/usr/share/yay-test/file")])
make("through-link", extra=[dict(path="usr/share/yay-test/d", m=0o777, kind=tarfile.SYMTYPE, link="/etc"),
                            dict(path="usr/share/yay-test/d/yay-test", data=b"x\n")])
make("hardlink", extra=[dict(path="usr/share/yay-test/hard", kind=tarfile.LNKTYPE, link=FILE)])
make("fifo", extra=[dict(path="usr/share/yay-test/fifo", kind=tarfile.FIFOTYPE)])
make("setuid", mode=0o4755)
make("writable", mode=0o666)
make("writable-directory", extra=[dict(path="usr/share/yay-test/dir", m=0o777, kind=tarfile.DIRTYPE)])
make("directory", extra=[dict(path="etc/cron.d", m=0o755, kind=tarfile.DIRTYPE)])
make("owner", uid=1234)
make("capability", pax={"SCHILY.xattr.security.capability": CAP_SETUID.decode("utf-8", "surrogateescape")})
make("content", content=b"other\n")
make("name", info="other")
make("second-name", info="yay-test\npkgname = other")
make("metadata-link", info_link="/etc/shadow")
make("newline", extra=[dict(path=FILE + "\n", data=b"x\n")])
make("suffix", extra=[dict(path="usr/bin/yay-test-more", data=b"x\n")])
