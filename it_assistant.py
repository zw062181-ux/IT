#!/usr/bin/env python3
"""IT Assistant CLI for common day-to-day operational checks."""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import socket
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


def run_command(command: list[str], timeout: int = 15) -> tuple[int, str, str]:
    """Run a shell command safely and return exit code, stdout, stderr."""
    process = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    return process.returncode, process.stdout.strip(), process.stderr.strip()


def system_info() -> dict[str, str]:
    """Collect basic host system information."""
    return {
        "hostname": socket.gethostname(),
        "os": platform.system(),
        "os_release": platform.release(),
        "python_version": platform.python_version(),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }


def disk_usage(path: str = "/") -> dict[str, Any]:
    """Return disk usage stats for a given path."""
    usage = shutil.disk_usage(path)
    total_gb = round(usage.total / (1024**3), 2)
    used_gb = round(usage.used / (1024**3), 2)
    free_gb = round(usage.free / (1024**3), 2)
    used_percent = round((usage.used / usage.total) * 100, 2)
    return {
        "path": str(Path(path).resolve()),
        "total_gb": total_gb,
        "used_gb": used_gb,
        "free_gb": free_gb,
        "used_percent": used_percent,
    }


def ping_host(host: str, count: int = 4) -> dict[str, Any]:
    """Ping a host and return summarized status."""
    code, out, err = run_command(["ping", "-c", str(count), host], timeout=20)
    return {
        "host": host,
        "success": code == 0,
        "exit_code": code,
        "output": out,
        "error": err,
    }


def list_top_processes(limit: int = 5) -> list[dict[str, str]]:
    """List top processes by memory usage via ps."""
    code, out, err = run_command(
        ["ps", "-eo", "pid,comm,%cpu,%mem", "--sort=-%mem"],
        timeout=10,
    )
    if code != 0:
        raise RuntimeError(f"Unable to list processes: {err}")

    lines = [line for line in out.splitlines() if line.strip()]
    # Drop header and keep requested rows.
    rows = lines[1 : limit + 1]
    result: list[dict[str, str]] = []
    for row in rows:
        parts = row.split(maxsplit=3)
        if len(parts) == 4:
            result.append(
                {
                    "pid": parts[0],
                    "command": parts[1],
                    "cpu_percent": parts[2],
                    "mem_percent": parts[3],
                }
            )
    return result


def health_report(path: str, ping_target: str, process_limit: int) -> dict[str, Any]:
    """Build a consolidated report for daily IT checks."""
    return {
        "system": system_info(),
        "disk": disk_usage(path),
        "ping": ping_host(ping_target),
        "top_processes": list_top_processes(process_limit),
    }


def print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="IT Assistant: Quick daily checks for system operations."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("system-info", help="Show system information")

    disk_parser = subparsers.add_parser("disk", help="Show disk usage for a path")
    disk_parser.add_argument("--path", default="/", help="Path to inspect")
    disk_parser.add_argument(
        "--threshold",
        type=float,
        default=85.0,
        help="Warn if used percentage is above this threshold",
    )

    ping_parser = subparsers.add_parser("ping", help="Ping a host")
    ping_parser.add_argument("host", help="Target host/IP")
    ping_parser.add_argument("--count", type=int, default=4, help="Packet count")

    proc_parser = subparsers.add_parser(
        "top-procs", help="Show top memory-consuming processes"
    )
    proc_parser.add_argument("--limit", type=int, default=5)

    report_parser = subparsers.add_parser(
        "report", help="Generate full health report (JSON)"
    )
    report_parser.add_argument("--path", default="/", help="Disk path to inspect")
    report_parser.add_argument(
        "--ping-target", default="8.8.8.8", help="Host/IP to test connectivity"
    )
    report_parser.add_argument("--process-limit", type=int, default=5)
    report_parser.add_argument(
        "--output",
        help="Optional output file path for JSON report",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "system-info":
        print_json(system_info())
        return 0

    if args.command == "disk":
        report = disk_usage(args.path)
        report["warning"] = report["used_percent"] >= args.threshold
        print_json(report)
        return 1 if report["warning"] else 0

    if args.command == "ping":
        report = ping_host(args.host, args.count)
        print_json(report)
        return 0 if report["success"] else 2

    if args.command == "top-procs":
        print_json(list_top_processes(args.limit))
        return 0

    if args.command == "report":
        report = health_report(args.path, args.ping_target, args.process_limit)
        if args.output:
            Path(args.output).write_text(
                json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            print(f"Report written to: {args.output}")
        else:
            print_json(report)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
