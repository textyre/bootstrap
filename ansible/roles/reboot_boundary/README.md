# reboot_boundary

Reboots the machine when the upgrade before it requires that: on Arch when the running kernel's
package files are gone, elsewhere when `/run/reboot-required` exists. Containers are not rebooted for
their kernel, which is the host's.

| Variable | Default |
|---|---|
| `reboot_boundary_timeout` | `900` seconds |
