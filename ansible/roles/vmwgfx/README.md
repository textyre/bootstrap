# vmwgfx

`vmwgfx` with the hardware-cursor fix, for VirtualBox guests whose kernel lacks it.

Linux vmwgfx since commit `d5ed8749168a` (Linux 7.2) rejects every cursor image on a VMSVGA device
without cursor-MOB support, such as VirtualBox before 7.2.8: the kernel log shows
`Cursor dimensions (64, 64) exceed device max 0`, and Xorg draws a software cursor into each frame.
Mainline commit `6baeb251d709` (Linux 7.4) fixes it.

## Execution flow

1. **Validate** - the OS family, and whether the fix is for this machine: a guest of
   `vmwgfx_virtualization_types` on a kernel of `vmwgfx_kernel_pattern` (Arch's `linux`, `linux-lts`).
2. **State** - nothing is built while the recorded build is the wanted one.
3. **Source** - git, gcc and make must be there (the `packages` role installs them); the kernel's
   stable tag (`7.3.6-arch1-1` -> `v7.3.6`) is fetched into a directory only root can enter. The tag
   must be signed with a key of `vmwgfx_tag_keys`, name the kernel's version, and be the checkout.
4. **Patch and build** - the patches of `files/` the kernel lacks. When it carries them the patch only
   applies in reverse and the role removes its module; a kernel they apply to in neither direction
   is left as it is.
5. **Install** - `/usr/lib/modules/<kernel>/updates/vmwgfx.ko`, with a note that the initramfs is to
   be refreshed, which stays until that succeeded: a run that failed there repeats it.
6. **Refresh, record** - `depmod`, `mkinitcpio -P`, then `vmwgfx.bootstrap`.
7. **Verify, report**.
8. **Reboot** (`tasks/reboot.yml`, run by `playbooks/vmwgfx.yml`) - while the loaded module is not the
   installed one (their `srcversion` differ). `/run/reboot-required` plays no part in it.

`playbooks/vmwgfx.yml` runs the role alone or, imported by `site.yml`, after `workstation.yml`.

## Variables

| Variable | Default | Description |
|---|---|---|
| `vmwgfx_enabled` | `true` | Run the role |
| `vmwgfx_virtualization_types` | `[virtualbox]` | Guests that need the fix |
| `vmwgfx_kernel` | the running kernel | Kernel the module is built for |
| `vmwgfx_build_root` | `/var/tmp` | Where the private build directory is created |
| `vmwgfx_stable_repo` | kernel.org stable | Where the sources come from |
| `vmwgfx_reboot_timeout` | `900` | Seconds the machine has to come back |

## Testing

Molecule builds the module on Arch for `linux-lts` (Docker) and for the booted `linux` with its real
initramfs (Vagrant), checks that a second run changes nothing, and that a refresh which failed is
repeated by the next run although the module does not change again.
