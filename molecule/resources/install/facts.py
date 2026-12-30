"""Run as root by Packer on the installed system: describes it in /tmp/facts.json, checked by verify.yml."""
import glob
import json
import os
import re
import subprocess


def run(command):
    """Return the output of a command."""
    return subprocess.run(command, stdout=subprocess.PIPE, universal_newlines=True, check=False).stdout.strip()


def failed_units():
    """Return the services that failed, once the boot is over."""
    try:
        subprocess.run(["systemctl", "is-system-running", "--wait"], stdout=subprocess.DEVNULL, timeout=300, check=False)
    except subprocess.TimeoutExpired:
        return ["the boot is not finished after 5 minutes"]
    return run(["systemctl", "list-units", "--failed", "--plain", "--no-legend"]).splitlines()


def find(pattern, *paths):
    """Return the first match of a pattern in files, or an empty string."""
    for path in paths:
        if os.path.exists(path):
            with open(path, encoding="utf-8", errors="replace") as file:
                match = re.search(pattern, file.read(), re.MULTILINE)
            if match:
                return match.group(1)
    return ""


addresses = [
    address
    for link in json.loads(run(["ip", "-j", "-4", "address", "show", "scope", "global"]))
    for address in link.get("addr_info", [])
]

facts = {
    "os": find(r'^ID="?(\w+)', "/etc/os-release") + find(r'^VERSION_ID="?(\d+)', "/etc/os-release"),
    "addresses": [address["local"] for address in addresses],
    "dhcp": any(address.get("dynamic", False) for address in addresses),
    "gateway": [route.get("gateway") for route in json.loads(run(["ip", "-j", "-4", "route", "show", "default"]))],
    "efi": os.path.isdir("/sys/firmware/efi"),
    "disk_mb": {
        os.path.basename(disk): int(find(r"(\d+)", disk + "/size") or 0) // 2048
        for disk in glob.glob("/sys/block/[sv]d*")
    },
    "swap_mb": round(int(find(r"SwapTotal: +(\d+)", "/proc/meminfo") or 0) / 1024),
    "root_filesystem": run(["findmnt", "-no", "FSTYPE", "/"]),
    "cd_mounted": run(["findmnt", "-rno", "TARGET", "-t", "iso9660"]).split(),
    "timezone": os.path.realpath("/etc/localtime").replace("/usr/share/zoneinfo/", ""),
    "keyboard": find(r'^(?:XKBLAYOUT|KEYMAP)="?(\w+)', "/etc/default/keyboard", "/etc/vconsole.conf"),
    "vmtools": os.path.exists("/usr/bin/vmtoolsd"),
    "failed_units": failed_units(),
    "cmdline": find(r"(.*)", "/proc/cmdline"),
    # Command line of the installer
    "installer_cmdline": find(r"Command line: (.*)", "/var/log/installer/syslog", "/var/log/anaconda/syslog"),
    "apt_cdrom": [path for path in ["/etc/apt/sources.list", *glob.glob("/etc/apt/sources.list.d/*")]
                  if find(r"^(deb cdrom:)", path)],
}

with open("/tmp/facts.json", "w", encoding="utf-8") as output:
    json.dump(facts, output, indent=2)
os.chmod("/tmp/facts.json", 0o644)
