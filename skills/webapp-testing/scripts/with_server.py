#!/usr/bin/env python3
"""Start one or more servers, wait for them to be ready, run a command, then clean up.

Adapted for the HQ VM (2026-12-10, webhook) from the upstream runner. What changed and why:
  * server output no longer goes to an unread PIPE (a chatty dev server such as vite filled the
    buffer and blocked forever) - it is written to a log file, and printed on failure;
  * servers start in their own process group and the WHOLE group is killed on exit, so an
    `npm run dev` parent cannot leave a vite child alive on the port;
  * readiness polls 127.0.0.1 and ::1, and closes each probe socket;
  * --cwd runs the command inside a project directory (monorepos);
  * the child command's output is passed straight through and its exit code is the exit code;
  * --json prints one machine-readable verdict line for a lane's pad evidence.

Usage:
    python scripts/with_server.py --server "npm run dev" --port 5173 -- python automation.py
    python scripts/with_server.py --cwd apps/app-shell \
        --server "npm run preview -- --port 4173" --port 4173 -- curl -fsS http://127.0.0.1:4173/
    python scripts/with_server.py --server "npm run dev" --port 5173 --json -- python check.py

exit: the child's exit code; 2 when a server never became ready; 1 on usage error.
"""
import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time


def port_open(port, host):
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def is_server_ready(port, timeout=30, process=None):
    """Wait for a listening port. If the process dies first, fail immediately."""
    start = time.time()
    while time.time() - start < timeout:
        if port_open(port, "127.0.0.1") or port_open(port, "::1"):
            return True
        if process is not None and process.poll() is not None:
            return False
        time.sleep(0.4)
    return False


def tail(path, lines=20):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return "".join(f.readlines()[-lines:]).strip()
    except OSError:
        return ""


def main():
    ap = argparse.ArgumentParser(description="Run a command with one or more servers up")
    ap.add_argument("--server", action="append", dest="servers", required=True,
                    help="server command (repeatable, one per --port)")
    ap.add_argument("--port", action="append", dest="ports", type=int, required=True,
                    help="port the matching server must listen on")
    ap.add_argument("--timeout", type=int, default=45, help="seconds to wait per server (default 45)")
    ap.add_argument("--cwd", default=None, help="run servers and the command in this directory")
    ap.add_argument("--json", action="store_true", dest="as_json", help="print one JSON verdict line")
    ap.add_argument("command", nargs=argparse.REMAINDER, help="command to run once servers are up")
    args = ap.parse_args()

    cmd = args.command
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        print("error: no command given after --", file=sys.stderr)
        return 1
    if len(args.servers) != len(args.ports):
        print("error: --server and --port counts differ", file=sys.stderr)
        return 1

    cwd = args.cwd or os.getcwd()
    started, logs = [], []
    verdict = {"ok": False, "servers": [], "command": cmd, "exit": None}

    try:
        for i, (scmd, port) in enumerate(zip(args.servers, args.ports), 1):
            log = tempfile.NamedTemporaryFile(prefix=f"with_server_{i}_", suffix=".log", delete=False)
            logs.append(log.name)
            if not args.as_json:
                print(f"starting server {i}/{len(args.servers)}: {scmd}")
            proc = subprocess.Popen(scmd, shell=True, cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                                    start_new_session=True)
            started.append(proc)
            if not is_server_ready(port, timeout=args.timeout, process=proc):
                reason = "exited" if proc.poll() is not None else f"not listening after {args.timeout}s"
                print(f"error: server {i} {reason} on port {port}\n--- {log.name} ---\n{tail(log)}",
                      file=sys.stderr)
                verdict["error"] = f"server {i} {reason} on port {port}"
                return 2
            verdict["servers"].append({"cmd": scmd, "port": port, "ready": True})
            if not args.as_json:
                print(f"server {i} ready on port {port}")

        if not args.as_json:
            print(f"running: {' '.join(cmd)}\n", flush=True)
        rc = subprocess.call(cmd, cwd=cwd)
        verdict["ok"] = rc == 0
        verdict["exit"] = rc
        return rc

    except KeyboardInterrupt:
        verdict["exit"] = 130
        return 130
    finally:
        for proc in started:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            except OSError:
                proc.terminate()
        deadline = time.time() + 8
        for proc in started:
            try:
                proc.wait(timeout=max(0.1, deadline - time.time()))
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                except OSError:
                    proc.kill()
                proc.wait()
        for path in logs:
            try:
                os.unlink(path)
            except OSError:
                pass
        if args.as_json:
            print(json.dumps(verdict, ensure_ascii=False))
        elif not args.as_json:
            print(f"\nstopped {len(started)} server(s)")


if __name__ == "__main__":
    sys.exit(main())
