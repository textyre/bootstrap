# python_bootstrap

Python on the target. Ansible runs on the control plane, but its modules run on the target and need
Python there; a bare Arch clone may have none. The role uses only the `raw` module and no facts, so
every playbook runs it before it gathers facts. A target that has Python is left as it is; on a bare
Arch target the role upgrades the system and installs Python; any other bare target stops the run.

| Variable | Default |
|---|---|
| `python_bootstrap_interpreter` | `/usr/bin/python3` |
