# Backs up the config of every device listed in a CSV file (host,device_type,credential).
# Usage: python backup_configs.py [other.csv]

# Tools the script borrows from Python and Netmiko.
import argparse
import csv
import sys
from datetime import date
from getpass import getpass
from pathlib import Path

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

# Maps each device type to the command that prints its config.
BACKUP_COMMANDS = {
    "mikrotik_routeros": "/export",
    "linux": "ip address",
}

# Connects to one device, exports its config, and saves it to a file.
def backup_device(row, username, password):
    device = {
        "device_type": row["device_type"],
        "host": row["host"],
        "username": username,
        "password": password,
        "conn_timeout": 10,
    }
    command = BACKUP_COMMANDS.get(row["device_type"])
    if command is None:
        raise ValueError(f"No backup command for {row['device_type']}")

    with ConnectHandler(**device) as conn:
        output = conn.send_command(command, read_timeout=30)

    backup_dir = Path(__file__).resolve().parent / "backups"
    backup_dir.mkdir(exist_ok=True)

    file_path = backup_dir / f"{row['host']}_{date.today()}.txt"
    file_path.write_text(output, encoding="utf-8")
    return file_path


# Holds the logins typed during this run, keyed by credential label.
credentials = {}


# Asks for a login the first time a label is seen, then reuses it.
def get_credentials(label):
    if label not in credentials:
        username = input(f"Username for {label} [admin]: ") or "admin"
        password = getpass(f"Password for {label}: ")
        credentials[label] = (username, password)
    return credentials[label]


# Runs the whole backup: load devices, back each one up, print a summary.
def main():
    # Choose which CSV file to read (devices.csv unless one is typed).
    script_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Back up device configs listed in a CSV file."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        type=Path,
        default=script_dir / "devices.csv",
        help="CSV file with device details (default: devices.csv)",
    )
    args = parser.parse_args()

    # Read the CSV into a list of dictionaries, one per device.
    with args.csv_file.open(newline="", encoding="utf-8-sig") as csv_file:
        devices = list(csv.DictReader(csv_file))

    if not devices:
        raise SystemExit(f"No device rows found in {args.csv_file}")

    # Lists that track which devices worked and which failed.
    succeeded, failed = [], []

    # Back up each device; one failure doesn't stop the rest.
    for row in devices:
        try:
            username, password = get_credentials(row["credential"])
            backup_device(row, username, password)
            succeeded.append(row["host"])
        except (NetmikoTimeoutException, NetmikoAuthenticationException) as err:
            failed.append((row["host"], type(err).__name__))
        except Exception as err:
            failed.append((row.get("host", "unknown"), type(err).__name__))

    # Print which devices succeeded and which failed.
    print(f"\nSucceeded: {len(succeeded)}")
    for host in succeeded:
        print(f"  {host}")

    print(f"Failed: {len(failed)}")
    for host, error in failed:
        print(f"  {host} - {error}")

    # Exit with code 1 if anything failed, so other tools can detect it.
    if failed:
        sys.exit(1)


# Runs main() only when this file is run directly.
if __name__ == "__main__":
    main()
