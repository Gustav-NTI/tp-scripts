# QUICK START: Cisco Interface Configuration

## 🎯 What Changed?

Your scripts now support **Cisco interface names** (like `fa0/0`, `gi0/1`) instead of generic names.

---

## ⚡ 3-Step Fix

### Step 1: Find Your Interface Names
SSH into your router and run:
```
Router# show interfaces brief
```

You'll see something like:
```
Interface    IP-Address      OK?  Method Status
FastEthernet0/0  192.168.1.1  YES  manual up
FastEthernet0/1  192.168.2.1  YES  manual up
```

### Step 2: Update the Script
Open **main.py** or **main_silent.py** and find this (around line 115):

```python
ROUTER_INTERFACE_0 = "fa0/0"  # Change this line
ROUTER_INTERFACE_1 = "fa0/1"  # Change this line
```

Change to your actual interface names. Examples:

| Router Has | Set To |
|---|---|
| FastEthernet0/0, 0/1 | `fa0/0`, `fa0/1` |
| GigabitEthernet0/0, 0/1 | `gi0/0`, `gi0/1` |

### Step 3: Run & Verify
```bash
python main.py
```

Check the output file:
```bash
cat config_output/router_config.txt
```

Look for your interface names. If you see `interface fa0/0`, you're done! ✅

---

## 🔧 All Interface Names Supported

- `fa0/0`, `fa0/1` - FastEthernet
- `gi0/0`, `gi0/1` - GigabitEthernet  
- `s0/0`, `s0/1` - Serial
- `eth0`, `eth1` - Ethernet
- Any valid Cisco name works!

---

## 📄 Generated Configuration Example

Your script will now generate:
```cisco
interface fa0/0
 description Connection to DHCP Server Network
 ip address 192.168.1.1 255.255.255.0
 no shutdown

interface fa0/1
 description Connection to Client PC Network
 ip address 192.168.2.1 255.255.255.0
 ip helper-address 192.168.1.10
 no shutdown
```

---

## ❌ Troubleshooting

**Error:** "% Invalid input detected at '^' marker"
- Your interface names don't match the router
- Run `show interfaces brief` again
- Update the names in the script

**No IP shows on interface:**
- Interface name is correct ✓
- Physical cables not connected ✗

---

## 📚 Need More Help?

See:
- `INTERFACE_CONFIGURATION.md` - Detailed guide
- `UPDATE_SUMMARY.md` - What was changed
- Your original `IMPLEMENTATION_GUIDE.md` - Full project info

