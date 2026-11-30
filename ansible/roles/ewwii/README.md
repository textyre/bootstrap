# ewwii

ewwii, the status bar's widget system (Ewwii/NBCL), built from a reviewed commit of `main` on Arch.
On the other supported distributions the role does nothing.

The AUR's `ewwii-git` builds `main`, but its `pkgver()` runs `git describe --tags`, and `main` no
longer shares history with any tag, so the package does not build as published. The `yay` role's
`build-aur-package.yml` builds that AUR package (pinned to `ewwii_aur_ref`) with `pkgver()` replaced
by `files/pkgver.sh` (the crate's version, the commit count and the commit, e.g.
`0.10.0.r1387.g84eb7a1`) and the source set to `ewwii_ref` of `ewwii_repository`.

- When the installed package is of `ewwii_ref`, nothing is built. A branch or tag can move, a commit
  cannot: a newer ewwii is a new reviewed commit in `ewwii_ref`.
- The verify reads the package version; it does not run the freshly built program as root.
- `ewwii-bin` and `ewwii`, which conflict with it, are removed once the replacement is built.
- The GTK libraries, git and base-devel are the `packages` role's.

| Variable | Default | Description |
|---|---|---|
| `ewwii_enabled` | `true` | Run the role |
| `ewwii_repository` | Ewwii-sh/ewwii | Source repository |
| `ewwii_ref` | a commit of `main` | Commit built |
| `ewwii_aur_url`, `ewwii_aur_ref` | `ewwii-git`, pinned | The PKGBUILD |
