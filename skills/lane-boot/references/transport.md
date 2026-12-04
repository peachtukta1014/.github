# Transport boundaries — cite the registry

Policy lives in `registry/transports.json`; the capability rules are rendered
into `system/TOOL_CRIB.md` §1 (read at boot) by `bin/gen_route_card.py`.
This file does not restate the tables.

Things to keep in mind:

- `ws` = small / structured (`wo.lifecycle`, `vm.command.small`, `vm.command.structured`).
- `ssh-tailscale` = large / raw / bulk / interactive (`vm.command.large`, `vm.file.bulk`, `vm.command.raw`, `vm.interactive`).
- Typed work is not shell: `boot.lifecycle`, `tool.find`, `tool.run`, `skill.read`,
  `skill.run` in `registry/transports.json` > `operations` name the MCP server/tool
  that carries them. Call the registered tool; write the raw command only when no
  tool is registered.
- `wo-loop` owns lifecycle/bookkeeping semantics. `bridge-check` owns health,
  recovery, and push-wake only.
- Never invent endpoints, hostnames, tokens, SSH targets, or implementation paths.
  If live registration or deployment paths are not verified, keep the command
  logical and report `runtime verification pending`.
