# yay

AUR helper installation and AUR package management backend for Arch Linux.

## What this role does

- [x] Creates a dedicated `aur_builder` system user (UID < 1000, shell `/usr/bin/nologin`)
- [x] Grants `aur_builder` passwordless `sudo` access to `/usr/bin/pacman` only (`/etc/sudoers.d/yay-aur-builder`, mode `0440`)
- [x] Installs build dependencies (`base-devel`, `git`, `go`)
- [x] Checks if yay is already usable by `aur_builder` and validates shared libraries (`ldd`) to detect breakage after Go upgrades
- [x] Builds yay from source via `makepkg` as `aur_builder` (clones from AUR, compiles, installs via `pacman -U`)
- [x] Cleans up build artifacts (`/var/tmp/yay_build_*`) in an `always:` block
- [x] Supports split execution: setup-only or AUR-install-only via role flags
- [x] Optionally installs AUR packages via `kewlfft.aur.aur` with `use: yay`
- [x] Forces unattended AUR installs through yay menu answers
  (`--answerclean None`, `--answerdiff None`, `--answeredit None`,
  `--answerupgrade None`, `--removemake`)
- [x] Optionally removes conflicting official packages before AUR installs
- [x] Validates AUR vs official package conflicts via `validate-aur-conflicts.sh`

## Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `yay_source_url` | `https://aur.archlinux.org/yay.git` | AUR git repo URL |
| `yay_aur_ref` | a commit | AUR commit of the PKGBUILD yay is built from |
| `yay_manage_setup` | `true` | Run setup phase (`aur_builder`, sudoers, yay binary) |
| `yay_manage_aur_packages` | `true` | Run AUR package installation phase |
| `yay_builder_user` | `aur_builder` | Dedicated non-root build user name |
| `yay_aur_build_user` | `aur_build` | Builds the AUR packages of other roles; no sudo |
| `yay_builder_sudoers_file` | `yay-aur-builder` | Sudoers drop-in filename in `/etc/sudoers.d/` |
| `yay_build_deps` | `[base-devel, git, go]` | Packages required to build yay from source |
| `yay_packages_aur` | `[]` | AUR packages to install (empty = skip AUR package management) |
| `yay_packages_aur_remove_conflicts` | `[]` | Official packages to remove before AUR installs |
| `yay_packages_official` | `[]` | Official packages list (used for conflict validation) |

## Supported platforms

Arch Linux only. The role asserts `os_family == Archlinux` and fails on any other distribution.
`makepkg`, `pacman`, and the AUR are Arch-specific tools with no equivalent on other distros.

## Tags

`aur`, `setup`, `install`

## External dependencies

- `community.general.pacman` — package installation
- `kewlfft.aur.aur` — AUR package management (required only when `yay_packages_aur` is non-empty)

Install collections: `ansible-galaxy collection install -r ansible/requirements.yml`

## Testing

Three Molecule scenarios:

| Scenario | Driver | Coverage |
|----------|--------|---------|
| `default` | delegated (localhost) | Full: yay build + AUR package install (`rofi-greenclip`) |
| `docker` | Docker (`arch-systemd`) | yay build only (no AUR packages; skips `kewlfft.aur`) |
| `vagrant` | Vagrant + libvirt | yay build only (full VM, `generic/arch` box) |

```bash
# Localhost (requires Arch Linux VM — take a snapshot first!)
molecule test -s default

# Docker (requires Docker + arch-systemd image)
molecule test -s docker

# Vagrant (requires libvirt + vagrant-libvirt plugin, ~10 min)
molecule test -s vagrant
```

Verify assertions (14 total):

1. `aur_builder` user exists
2. Shell is `/usr/bin/nologin`
3. UID < 1000 (system user)
4. Sudoers file exists at `/etc/sudoers.d/yay-aur-builder`
5. Sudoers permissions `0440 root:root`
6. Sudoers syntax valid (`visudo -cf`)
7. Sudoers content has `NOPASSWD: /usr/bin/pacman`
8. Build dependencies installed (`base-devel`, `git`, `go`)
9. `yay` binary at `/usr/bin/yay`
10. `aur_builder` can run `yay --version`
11. No broken shared libs (`ldd /usr/bin/yay`)
12. No leftover `/var/tmp/yay_build_*` directories
13. AUR packages installed (`pacman -Q`, conditional)
14. `aur_builder` can execute `yay --version` in the functional check

## Notes

**Why a dedicated build user?**  `makepkg` refuses to run as root with `ERROR: Running makepkg as root is not allowed`. The `aur_builder` system user exists solely for this purpose and has no login shell or home directory access beyond what's needed for builds.

**Go module downloads:**  The build requires internet access to `proxy.golang.org`. In Docker/CI, set `dns_servers: [8.8.8.8, 8.8.4.4]` (already configured in the docker scenario).

**Broken libs detection:**  After major Go upgrades, shared libs can become invalid. The role runs `ldd /usr/bin/yay` before skipping the build — if `"not found"` appears in output, the binary is rebuilt.

**AUR package management is optional:** Leave `yay_packages_aur: []` (the default) to install only yay itself without managing any AUR packages.

**Unattended AUR installs:** The `kewlfft.aur.aur` collection already passes
`--noconfirm`, but yay has separate clean/diff/edit/upgrade menus. The role
adds explicit menu answers so a VM run cannot wait forever after downloading an
AUR package.

**Split role usage:** `package_manager` calls this role with `yay_manage_setup: true` and `yay_manage_aur_packages: false`; `packages` calls it the other way around after official packages are installed.

## Building one AUR package

`tasks_from: build-aur-package.yml` builds one AUR package for another role as `yay_aur_build_user`
(no sudo, created by the entry) in a home of its own, and root installs it once it is checked. The
build directory is always removed. The caller decides whether a build is needed and passes:

| Parameter | Default | Description |
|---|---|---|
| `yay_aur_build_name` | required | Package name |
| `yay_aur_build_url`, `yay_aur_build_ref` | required | The PKGBUILD's repository and commit |
| `yay_aur_build_paths` | required | Regular expressions of the only files the package may hold: of the whole path, or, ending with `/`, of their directory |
| `yay_aur_build_contents` | `{}` | `{path: sha256}` of files root runs or reads |
| `yay_aur_build_user_for` | `yay_aur_build_user` | Who builds it |
| `yay_aur_build_pkgbuild_edits` | `[]` | `{name, regexp, replace}`; each must change the PKGBUILD |
| `yay_aur_build_wrapper`, `yay_aur_build_makepkg_args` | `[]` | Command around makepkg, its arguments |
| `yay_aur_build_environment` | `{}` | Environment of the build |
| `yay_aur_build_conflicts` | `[]` | Packages removed once the replacement is checked |
| `yay_aur_build_pacman_args` | `""` | Arguments of the installation |

Root unpacks the package into a directory only it can enter, checks what was unpacked and installs a
package made of exactly that (`tasks/install-aur-package.yml`, `filter_plugins/aur_package.py`). It
refuses a file outside `yay_aur_build_paths` (an install script is one), metadata that is no plain
file, control characters in a name, a directory that is neither
inside them nor a parent of such a file, anything but files, directories and links, a hard link,
setuid or setgid, write access for the group or others, another owner than root, extended attributes
(file capabilities, ACLs), another package name (as pacman reads it), and content other than `yay_aur_build_contents`.

What stays open:

- The other files are built from code the build downloads (npm and cargo dependencies). Whoever runs
  such a program runs that code: `lightdm` runs nody-greeter, the user runs ewwii. A root that runs
  one of them, or sources a file of theirs, runs it too.
- A process a build leaves running as `yay_aur_build_user` can reach the next build of that user.
- `yay` is built by `yay_builder_user`, who also runs it and may run pacman as root. Its AUR commit is
  pinned, which pins its source archive, whose `go.sum` pins its dependencies.
