# greeter

Deploys the released ctOS greeter artifact from the standalone
[textyre/ctos-greeter](https://github.com/textyre/ctos-greeter) repository.

## Contract

The role downloads the pinned release artifact and deploys it onto the target
host; on Arch it also builds the greeter engine, nody-greeter. It does not build
the frontend, interpret the artifact contents, collect machine information, or configure individual
greeter features.

The artifact owns everything required by the ctOS greeter, including its theme,
runtime configuration, metadata, and machine-information helper.
The `packages` and `lightdm` roles remain responsible for installing the greeter
runtime and managing the display manager.
The ctOS system-information helper uses `/usr/bin/env node`. That is the
root-owned Node the `nvm` role installs and links as `/usr/local/bin/node`; the role
stops before any change when root has no node.

## nody-greeter (Arch)

The role builds nody-greeter from the AUR itself. nody-greeter is no longer
developed and is Electron 27, which builds only with Node 20 or older (`nodejs<21`),
and no pacman package provides that Node any more. The build user (`aur_build`)
gets Node `greeter_nody_build_node` (20) from nvm, `makepkg --nodeps` builds the
package with it, pacman installs the result, and that Node is removed again
(`greeter_nody_keep_build_node: false`). The installed greeter runs on Electron's
own Node. A package already at `greeter_nody_package_version` is not rebuilt.

Known risks: Electron 27 (Chromium 118) has had no support since 2024-04-16
(https://releases.electronjs.org/schedule.json), and the login screen runs it; it
loads only the local theme. Node 20 has had no support since 2026-04-30
(https://github.com/nodejs/Release/blob/main/schedule.json); the build runs its
npm dependencies' scripts as `aur_build`, which has no sudo. Both stay until
nody-greeter is replaced by a supported greeter.

## Execution flow

1. **Validate** - the OS family, and that root has a Node.
2. **nody-greeter** (`tasks/archlinux/`, Arch) - build and install it when the installed
   version is another one. The `yay` role's `build-aur-package.yml` builds it.
3. **Deploy** - when the checksum in `greeter_artifact_marker` is not the
   configured artifact's: download the release tar (checksum-verified) into a
   directory only root can enter, remove the older theme, extract it onto the
   target filesystem, record the checksum.
4. **Verify** - the theme, the helper and the recorded checksum.
5. **Report** - record that the ctOS greeter artifact was deployed.

The role has no handlers or init-system branches.

## Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `greeter_version` | `1.0.1` | Released ctos-greeter version to deploy. |
| `greeter_artifact_url` | GitHub Release URL derived from `greeter_version` | Download location of `ctos-greeter.tar`. |
| `greeter_artifact_checksum` | pinned `sha256:...` | Checksum the downloaded artifact must match. |
| `greeter_theme_dir` | `/usr/share/web-greeter/themes/ctos` | The theme directory, replaced whole when the artifact changes. |
| `greeter_artifact_marker` | `/usr/lib/ctos-greeter/artifact` | File holding the checksum of the deployed artifact. |
| `greeter_download_root` | `/var/tmp` | Where the private download directory is created. |
| `greeter_nody_enabled` | `true` | Build nody-greeter (Arch). |
| `greeter_nody_package_version` | `1.6.2-2` | Version of the AUR package. |
| `greeter_nody_aur_url`, `greeter_nody_aur_ref` | AUR, pinned | The PKGBUILD. |
| `greeter_nody_build_user` | `yay_aur_build_user` (`aur_build`, no sudo) | Who builds it. |
| `greeter_nody_build_node` | `20` | Node it is built with. |
| `greeter_nody_keep_build_node` | `false` | Keep that Node after the build. |

Bumping the version requires updating both `greeter_version` and
`greeter_artifact_checksum` together.

## Machine information

Machine information displayed on the login screen belongs to the greeter
artifact. Its LightDM setup helper refreshes `system-info.json` when the greeter
starts. Ansible does not collect or render those values.

## Testing

Docker and Vagrant scenarios run on Arch Linux and Ubuntu. Each scenario
converges the role with its defaults, downloading the pinned release artifact
from GitHub, and runs the idempotence pass. The tests cover building nody-greeter
(Arch) and artifact deployment; starting LightDM belongs to the workstation
integration tests.

Ansible, Molecule, package, and build commands run only on the remote VM or in
CI.

## Troubleshooting

| Symptom | Cause | Resolution |
|---------|-------|------------|
| Download fails | Release or network unavailable from the target | Check `greeter_artifact_url` and network access; releases are published by the ctos-greeter repository CI. |
| Checksum mismatch | `greeter_version` and `greeter_artifact_checksum` are out of sync | Update both values together from the release. |
