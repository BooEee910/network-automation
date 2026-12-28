from netmiko import ConnectHandler
from getpass import getpass
from datetime import date

device = {
    "device_type": "mikrotik_routeros",
    "host": "192.168.50.213",
    "username": "admin",
    "password": getpass("Password: "),
}

with ConnectHandler(**device) as conn:
    resources = conn.send_command("/system resource print")
    ip_addresses = conn.send_command("/ip address print")

print(resources)
print(ip_addresses)

filename = f"{device['host']}_{date.today()}.txt"

with open(filename, "w", encoding="utf-8") as file:
    file.write("=== SYSTEM RESOURCES ===\n")
    file.write(resources + "\n\n")
    file.write("=== IP ADDRESSES ===\n")
    file.write(ip_addresses + "\n")

print(f"Saved to {filename}")