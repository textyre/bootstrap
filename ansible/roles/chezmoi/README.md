# chezmoi

Applies the standalone dotfiles repository to the project-wide `target_user`
with chezmoi.

The `packages` role installs chezmoi before this role runs. This role does not
install, download, or select a chezmoi version.

## Execution flow

1. **Detect** (`tasks/detect/main.yml`) - resolves the existing `target_user` account.
2. **Configure** (`tasks/configure/main.yml`) - repairs the target user's scoped
   XDG directory ownership, clones the dotfiles repository and creates the
   chezmoi config on first use, sets the selected theme, and applies the desired
   state.
3. **Report** (`tasks/main.yml`) - records the user, source, and theme.

There is no init-system logic, service management, handlers, or role-level
verification. Chezmoi calculates the target state and returns an error if
rendering or deployment fails.

## Variables

### Role variables

| Variable | Default | Description |
|----------|---------|-------------|
| `chezmoi_repo_url` | `https://github.com/textyre/dotfiles.git` | Git repository with the chezmoi source. |
| `chezmoi_repo_ref` | `master` | Branch or tag of the repository; every run brings the clone to it. |
| `chezmoi_source_dir` | `.local/share/chezmoi` | chezmoi's default source directory, in the user's home. |
| `chezmoi_theme_name` | `dracula` | Theme written to chezmoi data. Allowed by the current source template: `dracula`, `monochrome`. |

### Project variables

| Variable | Purpose |
|----------|---------|
| `target_user` | Existing workstation user that receives the dotfiles. |

The role has no user, install-method, version, or enable/disable
aliases.

## Example

```yaml
# inventory/host_vars/workstation/chezmoi.yml
chezmoi_theme_name: monochrome
```

## Managed state

The dotfiles repository owns the resulting user files, including wallpapers
under `~/.local/share/wallpapers/`. Chezmoi applies executable helpers,
desktop configuration, and shell configuration.

Before initializing or applying chezmoi, the role ensures `~/.local`,
`~/.local/bin`, and `~/.local/share` are owned by `target_user`. The apply step
runs with an explicit `umask 027` and `--parent-dirs`, matching the workstation's
owner umask and keeping ordinary managed files at `0640` and directories at
`0750`. `~/.local/share` stays at `0750` through both ownership preparation and
dotfile application; the two stages no longer reset each other's permissions. This is
intentionally scoped to the directories the role writes through, not a recursive
ownership reset of the whole home directory.

The layout-constants script uses chezmoi's `run_onchange_after` attribute. It
runs on first apply and when its rendered layout/theme input changes, rather
than rewriting the generated file on every role run.

On the first run, `chezmoi init <repo-url>` clones the source into the user's
default chezmoi source directory and generates
`~/.config/chezmoi/chezmoi.toml`. Every run then brings the clone to
`chezmoi_repo_ref` (it stops when the clone has local changes), sets the requested theme and
runs `chezmoi apply --verbose --parent-dirs`. The apply task reports `changed`
only when chezmoi reports applied file changes.

## Platform boundary

The configuration process is independent of the distribution and init system.
The complete workstation pipeline currently provides the system-wide chezmoi
executable on Arch Linux and Ubuntu. Fedora, Void Linux, and Gentoo remain
blocked by their unimplemented `packages` backends; this role does not hide
that gap with a private installer.

## Testing

Docker and Vagrant scenarios run on Arch Linux and Ubuntu. Both run convergence
and idempotence.

- Both scenarios build a minimal local git repository as the chezmoi source,
  point `chezmoi_repo_url` at it with a `file://` URL, and verify that its
  neutral marker is deployed to the target user's home. The tests need no
  network access.
- Shared tests first create root-owned `~/.local` directories and then verify
  the role repairs their ownership before running chezmoi as the user.
- The source includes an ordinary `dot_local/share` directory, so convergence
  and idempotence cover its permissions being managed by both stages.
- Docker checks the contract in a container; Vagrant checks the same contract
  with a normal VM user and filesystem.

The tests verify the role's deployment contract. They do not validate the
meaning or runtime behavior of individual project dotfiles.

All Ansible, Molecule, lint, and package operations run on the remote VM or in
CI.

## Troubleshooting

| Symptom | Cause | Resolution |
|---------|-------|------------|
| Chezmoi binary is missing | The `packages` role did not provide chezmoi | Inspect the package stage before running this role. |
| Source cannot be cloned | `chezmoi_repo_url` is unreachable from the target | Check network access and the repository URL; do not add a second source variable to the role. |
| Target account is missing | `target_user` does not identify an existing user | Create the account in the `user` role before this role runs. |
| `chezmoi apply` cannot rename into `~/.local/bin` | A prior privileged task created user XDG directories as root | Rerun the role; it repairs scoped XDG directory ownership before applying dotfiles. |
| Template rendering fails | Source data and templates are inconsistent | Fix the source template or data reported by chezmoi, then rerun the role. |
| Theme does not change | Value is not one of the choices in `.chezmoi.toml.tmpl` | Use `dracula` or `monochrome`, or update the source template and role documentation together. |
