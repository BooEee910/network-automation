# network-automation

Python scripts for network automation using Netmiko.

## What it does
- Connects to a MikroTik router over SSH
- Collects system resources and IP addresses
- Saves the output to a text file named with the device IP and date

## Tested on
- MikroTik CHR in a GNS3 lab on Proxmox

## Usage
pip install netmiko
python show_info.py
(The script prompts for the password at run time.)