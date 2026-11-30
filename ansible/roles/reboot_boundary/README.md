# reboot_boundary

Reboots the machine when what ran before it requires that: on Arch when the running kernel's
package files are gone, and on any system when `/run/reboot-required` exists (the distribution's
tools write it). `site.yml` runs it after the upgrade. Containers are not rebooted for
their kernel, which is the host's.

| Variable | Default |
|---|---|
| `reboot_boundary_timeout` | `900` seconds |
