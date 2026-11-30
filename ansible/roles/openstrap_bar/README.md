# openstrap_bar

[OpenStrap Bar](https://github.com/textyre/openstrap-bar), the i3 status bar, from its release. i3
starts it (dotfiles). The release is built on Arch Linux by the bar's CI and links Arch's libraries,
so on the other supported distributions the role does nothing.

## Execution flow

1. **Deploy** - when the program is missing or the checksum in `openstrap_bar_artifact_marker` is not
   the configured artifact's: download the release tar (checksum-verified) into a directory only root
   can enter, install its program as `/usr/bin/openstrap-bar`, record the checksum.
2. **Verify** - the program and the marker are root's, the recorded checksum is the configured one,
   and every library the program links is installed.
3. **Report** - the deployed version.

The role has no handlers or init-system branches. WebKitGTK 4.1 is the `packages` role's.

## Variables

| Variable | Default | Description |
|---|---|---|
| `openstrap_bar_enabled` | `true` | Run the role |
| `openstrap_bar_version` | `0.1.1` | Released version to install |
| `openstrap_bar_artifact_url` | GitHub Release URL from the version | Download location of `openstrap-bar.tar` |
| `openstrap_bar_artifact_checksum` | pinned `sha256:...` | Checksum the artifact must match |
| `openstrap_bar_artifact_marker` | `/usr/lib/openstrap-bar/artifact` | Records the deployed artifact |
| `openstrap_bar_download_root` | `/var/tmp` | Where the download directory is created |

A new version changes `openstrap_bar_version` and `openstrap_bar_artifact_checksum` together (the
release publishes `openstrap-bar.tar.sha256`).

## Tags

`openstrap_bar`, `desktop`, `report`
