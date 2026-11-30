# ewwii

ewwii, the status bar's widget system (Ewwii/NBCL), built from the head of its `main` branch on Arch.
On the other supported distributions the role does nothing.

The AUR's `ewwii-git` builds `main`, but its `pkgver()` runs `git describe --tags`, and `main` no
longer shares history with any tag, so the package does not build as published. The `yay` role's
`build-aur-package.yml` builds that AUR package (pinned to `ewwii_aur_ref`) with `pkgver()` replaced
by `files/pkgver.sh` (the crate's version, the commit count and the commit, e.g.
`0.10.0.r1387.g84eb7a1`) and the source set to the commit read from `ewwii_repository`.

- `main`'s current commit is read with `git ls-remote`; when the installed package is of that commit,
  nothing is built.
- `ewwii-bin` and `ewwii`, which conflict with it, are removed once the replacement is built.
- The GTK libraries, git and base-devel are the `packages` role's.

| Variable | Default | Description |
|---|---|---|
| `ewwii_enabled` | `true` | Run the role |
| `ewwii_repository` | Ewwii-sh/ewwii | Source repository |
| `ewwii_branch` | `main` | Branch built |
| `ewwii_aur_url`, `ewwii_aur_ref` | `ewwii-git`, pinned | The PKGBUILD |
