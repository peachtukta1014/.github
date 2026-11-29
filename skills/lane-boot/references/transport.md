# Transport boundaries

Resolve transport by capability from `registry/transports.json` and the registered MCP surface:

- `wo.lifecycle`, `vm.command.small`, and `vm.command.structured`: WS primary.
- `vm.command.large`, `vm.file.bulk`, `vm.command.raw`, and `vm.interactive`: Tailscale direct SSH primary.
- `vm-hq-gate`: primary typed VM gateway.
- `minis-tools`: device/WS adapter and transitional entrypoint.

Typed work is not shell: `boot.lifecycle`, `tool.find`, `tool.run`, `skill.read`,
`skill.run` in `registry/transports.json` > `operations` name the MCP server/tool that
carries them (rendered into `system/TOOL_CRIB.md` > 0 by `bin/gen_route_card.py`).
Call the registered tool; write the raw command only when no tool is registered.

`wo-loop` owns lifecycle/bookkeeping semantics. `bridge-check` owns health, recovery, and push-wake only. The VM owns durable execution and state; device files are adapters/projections.

Never invent endpoints, hostnames, tokens, SSH targets, or implementation paths. If live registration or deployment paths are not verified, keep the command logical and report `runtime verification pending`.
