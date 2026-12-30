# network-automation

Python scripts for network automation using [Netmiko](https://github.com/ktbyers/netmiko). Built and tested in a home lab against MikroTik CHR routers running in GNS3.

## Scripts

| Script | What it does |
| --- | --- |
| `show_info.py` | Connects to one router over SSH, prints its system resources and IP addresses, and saves the output to a dated text file. |
| `backup_configs.py` | Reads a list of devices from a CSV file, backs up each device's configuration, and prints a summary of which devices succeeded and which failed. |

## Features

- Device inventory in a simple CSV file (`host,device_type`)
- One failed device never stops the run; errors are recorded and reported at the end
- Handles timeouts, bad logins, and unexpected errors separately
- Backups saved to a `backups/` folder, named `<host>_<date>.txt`
- Password is entered at run time and is never stored in the code or on disk
- Exits with code 1 if any device failed, so other tools can detect a bad run

## Requirements

- Python 3.10 or newer
- Netmiko

```
pip install netmiko
```

## Usage

### Back up multiple devices

1. Copy `devices.example.csv` to `devices.csv` and list your devices:

   ```
   host,device_type
   192.0.2.10,mikrotik_routeros
   192.0.2.11,mikrotik_routeros
   ```

   `device_type` must be a [Netmiko platform name](https://github.com/ktbyers/netmiko/blob/develop/PLATFORMS.md) such as `mikrotik_routeros`, `cisco_ios`, or `fortinet`. The backup command in the script (`/export`) is for MikroTik RouterOS, so change it for other platforms.

2. Run the script:

   ```
   python backup_configs.py
   ```

   Or use a different CSV file:

   ```
   python backup_configs.py my_devices.csv
   ```

3. Enter the username (default `admin`) and password when prompted.

Example output:

```
Username [admin]:
Password:

Succeeded: 2
  192.0.2.10
  192.0.2.11
Failed: 1
  192.0.2.12 - NetmikoTimeoutException
```

Backups are saved in `backups/`, for example `backups/192.0.2.10_2026-12-29.txt`.

### Show info from one device

Edit the `host` value in `show_info.py`, then run:

```
python show_info.py
```

## Lab environment

- Intel NUC running Proxmox VE
- GNS3 server running as a VM on Proxmox
- MikroTik CHR routers, with an Ethernet switch, VLANs, and a firewall rule
- Scripts run from a Windows PC over SSH

## Security notes

- Credentials are prompted for at run time. Never put passwords in the code.
- `devices.csv`, `backups/`, and `*.txt` are listed in `.gitignore`, so real device details and config backups are not committed.
- Backups can contain sensitive network information. Do not commit them or share them publicly.
- Only run these scripts on devices you are authorized to manage.

## Roadmap

- Compare today's backup with the previous one to detect configuration changes
- Support more device platforms (Fortinet, Cisco, HP/Aruba)
- Optional per-device credentials
- Schedule automatic daily backups
