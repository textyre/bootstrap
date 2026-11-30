# nvm

nvm in the target user's home (`~/.nvm`, a pinned tag of nvm-sh/nvm), the newest stable Node
through it as the default, and global npm packages (pnpm) in that Node.

- `nvm_node_version: latest` reads nodejs.org's release index and takes the newest version that is
  not a pre-release; an exact version (`v26.13.1`) pins it.
- nvm is loaded from system files, not the user's dotfiles (chezmoi owns those):
  `/etc/profile.d/nvm.sh` for login shells, and the same file at the top of `/etc/bash.bashrc` and
  `/etc/zsh/zshrc` for interactive shells and commands run over SSH.
- `nvm_root_node: true` installs a pinned Node release (`nvm_root_node_version`, its sha256
  checked against `nvm_root_node_sha256`) from nodejs.org into `/opt/node`, owned by
  root, and links `/usr/local/bin/node` to it, for programs that run outside the user's shell with
  `/usr/bin/env node`. LightDM runs the ctOS greeter helper as root, so that Node must not be a file
  the user can rewrite. Earlier versions in `/opt/node` are removed.
- `nvm_remove_system_node: true` removes the distribution's Node, npm and pnpm, so only nvm's Node
  is on PATH.

- Other roles get their own Node with `tasks_from: user_node.yml` and `remove_user_node.yml`.

| Variable | Default | Description |
|---|---|---|
| `nvm_user` | `target_user` | Whose nvm |
| `nvm_repository`, `nvm_version` | nvm-sh/nvm, the commit of `v0.41.0` | Where nvm comes from |
| `nvm_packages` | `[git, curl]` | What nvm needs |
| `nvm_node_version` | `latest` | The newest stable release, or an exact version |
| `nvm_node_dist_url`, `nvm_node_index_url` | nodejs.org | Where Node comes from |
| `nvm_default_node` | `true` | Make that Node the user's default |
| `nvm_global_packages` | `[pnpm]` | npm packages of that Node |
| `nvm_root_node` | `true` | Install the root-owned Node |
| `nvm_root_node_version`, `nvm_root_node_sha256` | `v26.13.1`, its sums | Its pinned release |
| `nvm_root_node_dir`, `nvm_root_node_link` | `/opt/node`, `/usr/local/bin/node` | Where it is |
| `nvm_profile_file`, `nvm_interactive_shell_files` | `/etc/profile.d/nvm.sh`, bash and zsh | Files that load nvm |
| `nvm_remove_system_node`, `nvm_system_node_packages` | `false`, Node packages | Remove the distribution's Node |
