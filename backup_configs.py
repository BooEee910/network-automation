# backup_configs.py
# Backs up the configuration of every device listed in a CSV file.
# Each config is saved to a text file in a "backups" folder next to this script.
# Usage:  python backup_configs.py            (uses devices.csv)
#         python backup_configs.py other.csv  (uses a different CSV file)

# --- Imports: tools this script borrows from Python and from Netmiko ---
import argparse  # reads the optional file name typed after the script name
import csv  # reads the device list from the CSV file
import sys  # lets the script exit with a success/failure code
from datetime import date  # gives today's date for the backup file names
from getpass import getpass  # asks for the password without showing it
from pathlib import Path  # builds file and folder paths safely on Windows

from netmiko import ConnectHandler  # opens an SSH session to a device
from netmiko.exceptions import (  # the two most common connection problems
    NetmikoAuthenticationException,  # wrong username or password
    NetmikoTimeoutException,  # device unreachable or too slow to answer
)


# --- Function: back up ONE device ---
# Takes one CSV row (a dictionary with "host" and "device_type"), connects,
# exports the config, and saves it to a file. Returns the path of the file.
def backup_device(row, username, password):
    # Connection settings that Netmiko needs. The host and device type come
    # from the CSV row, so the same code works for any listed device.
    device = {
        "device_type": row["device_type"],
        "host": row["host"],
        "username": username,
        "password": password,
        "conn_timeout": 10,  # give up after 10 seconds if the device doesn't answer
    }

    # Connect over SSH and run the export command. The "with" block closes
    # the connection automatically when it finishes, even if an error happens.
    # read_timeout is longer because big configs take a while to print.
    with ConnectHandler(**device) as conn:
        output = conn.send_command("/export", read_timeout=30)

    # Work out where to save the file: a "backups" folder next to this script.
    # mkdir creates the folder if it's missing and does nothing if it exists.
    backup_dir = Path(__file__).resolve().parent / "backups"
    backup_dir.mkdir(exist_ok=True)

    # File name is the device IP plus today's date, e.g. 192.168.50.213_2026-12-29.txt
    file_path = backup_dir / f"{row['host']}_{date.today()}.txt"
    file_path.write_text(output, encoding="utf-8")
    return file_path


# --- Function: the main program ---
# Loads the device list, asks for credentials, backs up each device,
# and prints a summary of what worked and what didn't.
def main():
    # Find the folder this script lives in, so devices.csv is found
    # no matter which folder you run the command from.
    script_dir = Path(__file__).resolve().parent

    # Set up the optional command-line argument: the CSV file to use.
    # If you don't type one, it defaults to devices.csv next to the script.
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

    # Read the CSV into a list of dictionaries, one per device row.
    # The first line of the CSV (host,device_type) becomes the dictionary keys.
    # utf-8-sig handles CSV files saved by Excel.
    with args.csv_file.open(newline="", encoding="utf-8-sig") as csv_file:
        devices = list(csv.DictReader(csv_file))

    # Stop with a clear message if the file has no device rows.
    if not devices:
        raise SystemExit(f"No device rows found in {args.csv_file}")

    # Ask for the login once; it is used for every device in the list.
    # getpass hides what you type, and the password is never saved to disk.
    username = input("Username [admin]: ") or "admin"
    password = getpass("Password: ")

    # Two lists to track results: hosts that worked, and (host, error) pairs
    # for the ones that failed.
    succeeded, failed = [], []

    # Loop through every device. The try/except means one bad device is
    # recorded as a failure instead of stopping the whole run.
    for row in devices:
        try:
            backup_device(row, username, password)
            succeeded.append(row["host"])
        # Known problems: wrong login or device not responding.
        except (NetmikoTimeoutException, NetmikoAuthenticationException) as err:
            failed.append((row["host"], type(err).__name__))
        # Anything unexpected (typo in device_type, dropped connection, blank
        # CSV row). This must stay AFTER the specific errors above.
        except Exception as err:
            failed.append((row.get("host", "unknown"), type(err).__name__))

    # Print the summary: how many succeeded, then each host name.
    print(f"\nSucceeded: {len(succeeded)}")
    for host in succeeded:
        print(f"  {host}")

    # Print the failures; each item is a (host, error name) pair.
    print(f"Failed: {len(failed)}")
    for host, error in failed:
        print(f"  {host} - {error}")

    # Exit with code 1 if anything failed, so other tools can detect a bad run.
    if failed:
        sys.exit(1)


# --- Entry point ---
# Runs main() only when you run this file directly (python backup_configs.py),
# not when another script imports it.
if __name__ == "__main__":
    main()