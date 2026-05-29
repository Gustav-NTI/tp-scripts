# Interface Configuration Guide

## Overview
The network configuration scripts have been updated to support Cisco's actual interface naming conventions (like `fa0/0`, `fa0/1`) instead of generic names.

## Quick Fix for Interface Names

### Why This Matters
Cisco routers use specific interface names:
- **Fast Ethernet**: `fa0/0`, `fa0/1`, etc.
- **Gigabit Ethernet**: `gi0/0`, `gi0/1`, etc.
- **Serial**: `s0/0`, `s0/1`, etc.

The scripts must use the EXACT names your router has, or configuration will fail.

---

## How to Update Interface Names

### Step 1: Identify Your Router's Interface Names
Run this command on your router:
```
show interfaces brief
```

Look for the interface names (e.g., `FastEthernet0/0`, `GigabitEthernet0/1`).

### Step 2: Update the Configuration

Open either:
- **main.py** (for logging version)
- **main_silent.py** (for silent version)

Find this section (around line 110-115):

```python
class NetworkConfig:
    """Network configuration parameters."""
    
    # ========== INTERFACE NAMES - CUSTOMIZE FOR YOUR ROUTER ==========
    # Change these to match your router's actual interface names
    ROUTER_INTERFACE_0 = "fa0/0"  # Connection to DHCP Server Network
    ROUTER_INTERFACE_1 = "fa0/1"  # Connection to Client PC Network
```

Replace `fa0/0` and `fa0/1` with your actual interface names:

| Your Router Has | Replace With |
|---|---|
| `FastEthernet0/0`, `FastEthernet0/1` | `fa0/0`, `fa0/1` |
| `GigabitEthernet0/0`, `GigabitEthernet0/1` | `gi0/0`, `gi0/1` |
| `Ethernet0/0`, `Ethernet0/1` | `eth0/0`, `eth0/1` |

### Example
If your router has `GigabitEthernet0/1` and `GigabitEthernet0/2`:

```python
ROUTER_INTERFACE_0 = "gi0/1"  # Connection to DHCP Server Network
ROUTER_INTERFACE_1 = "gi0/2"  # Connection to Client PC Network
```

---

## Verification

After updating, run the script:
```bash
python main.py
```

Check the generated configuration file in `config_output/router_config.txt`. Look for your interface names in the output:

```
interface fa0/0
 description Connection to DHCP Server Network
 ip address 192.168.1.1 255.255.255.0
!
interface fa0/1
 description Connection to Client PC Network
 ip address 192.168.2.1 255.255.255.0
 ip helper-address 192.168.1.10
```

If the interface names are correct, you're all set!

---

## Supported Interface Names

The scripts support any valid Cisco interface naming, including:
- `fa0/0` - FastEthernet 0/0
- `fa0/1` - FastEthernet 0/1
- `gi0/0` - GigabitEthernet 0/0
- `gi0/1` - GigabitEthernet 0/1
- `s0/0` - Serial 0/0
- `eth0` - Ethernet 0
- `eth1` - Ethernet 1

---

## Troubleshooting

### Error: "% Invalid input detected at '^' marker"
**Cause**: Interface names don't match your router's actual interfaces
**Solution**: Run `show interfaces brief` and update the names

### Configuration applies but no IP on interface
**Cause**: Interface name is correct but the physical ports aren't connected
**Solution**: Verify physical cables are properly connected

### Need to change other parameters?
Edit the same `NetworkConfig` class in main.py or main_silent.py:
- `ROUTER_ETH0_IP` - First interface IP address
- `ROUTER_ETH1_IP` - Second interface IP address
- DHCP pool, lease time, DNS servers, etc.

