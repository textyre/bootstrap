"""What is wrong with an unpacked package, from the entries ansible.builtin.find read of it."""
import posixpath
import re

METADATA = (".BUILDINFO", ".MTREE", ".PKGINFO")   # data; .INSTALL would be run as root


def aur_package_problems(entries, root, paths, contents):
    """Return "reason: path" for every entry that root must not install.

    paths: regular expressions for the files the package may hold: of the whole path, or, ending with
    /, of the directory they are in.
    contents: {path: sha256} of files root runs or reads; one the package does not hold is fine.
    """
    allowed = [re.compile(path + ".*" if path.endswith("/") else path, re.DOTALL) for path in paths]

    def is_allowed(name):
        return any(path.fullmatch(name) for path in allowed)

    prefix = root.rstrip("/") + "/"
    problems, parents = [], set()
    named = [(entry["path"][len(prefix):], entry) for entry in entries]

    for name, entry in named:
        if not entry["isdir"] and is_allowed(name):
            while name:
                name = posixpath.dirname(name)
                parents.add(name)

    for name, entry in named:
        if not name.isprintable():
            problems.append("characters: " + repr(name))
        if entry["isdir"]:
            if name not in parents and not is_allowed(name + "/"):
                problems.append("directory: " + name)
        elif name in METADATA:
            # Root reads it, so it must not lead anywhere else.
            if not entry["isreg"]:
                problems.append("metadata: " + name)
        elif not is_allowed(name):
            problems.append("outside: " + name)
        if not (entry["isdir"] or entry["isreg"] or entry["islnk"]):
            problems.append("type: " + name)
        if entry["isreg"] and entry["nlink"] != 1:
            problems.append("hardlink: " + name)
        if entry["uid"] != 0 or entry["gid"] != 0:
            problems.append("owner: " + name)
        # A link has no permissions of its own.
        if not entry["islnk"]:
            if entry["isuid"] or entry["isgid"]:
                problems.append("setuid: " + name)
            if entry["wgrp"] or entry["woth"]:
                problems.append("writable: " + name)
        if name in contents and (not entry["isreg"] or entry.get("checksum") != contents[name]):
            problems.append("content: " + name)
    return problems


class FilterModule:
    """Ansible's filters of the role."""

    def filters(self):
        return {"aur_package_problems": aur_package_problems}
