# Quick Start Guide - 5 Minutes to Run Your First Deployment

## TL;DR (Just run it!)

```powershell
# Navigate to project directory
cd c:\Users\Gustav.Hornlund\code\tp-script

# Run with detailed logging (recommended first time)
python main.py

# Or run silent/fast version
python main_silent.py

# View generated configurations
dir config_output\
type config_output\router_config.txt
type config_output\dhcp_config.txt

# View logs (if using main.py)
dir logs\
type logs\deployment_*.log
```

---

## What Just Happened? (2-Minute Explanation)

### The Script Did This:

1. **Created devices** in memory:
   - 1 Cisco Router
   - 1 DHCP Server
   - 3 Client PCs

2. **Generated configurations** from templates:
   - Router config with IP-helper
   - DHCP server config with IP pool
   - Client PC DHCP configs

3. **Simulated deployment**:
   - Connected to each device
   - Applied configurations
   - Assigned IPs to clients

4. **Verified everything**:
   - Checked router interfaces
   - Verified DHCP pool
   - Confirmed client IPs

5. **Generated output**:
   - Configuration files ready for real deployment
   - Detailed log file (if using main.py)
   - Deployment report

---

## File Structure (What You Just Created)

```
After running the script, you'll have:

config_output/                    ← Generated configs here
├── router_config.txt            ← Ready for Cisco router
├── dhcp_config.txt              ← Ready for DHCP server
├── pc_pc-01.txt                 ← Ready for PC-01
├── pc_pc-02.txt                 ← Ready for PC-02
└── pc_pc-03.txt                 ← Ready for PC-03

logs/                            ← Deployment logs here (if using main.py)
└── deployment_YYYYMMDD_HHMMSS.log
```

---

## Key Network Addresses

```
Router:
  - eth0 (Server Network):  192.168.1.1/24
  - eth1 (Client Network):  192.168.2.1/24

DHCP Server:
  - Static IP:              192.168.1.10/24
  - DHCP Pool:              192.168.2.100 - 192.168.2.200
  - Gateway for clients:    192.168.2.1
  - DNS:                    8.8.8.8 and 8.8.4.4

Client PCs:
  - Automatic (DHCP):       192.168.2.100 - 192.168.2.200

IP-Helper:
  - Router eth1 forwards DHCP to: 192.168.1.10 (DHCP server)
```

---

## Customizing Network Parameters

### Want different IP addresses?

**Edit `main.py` (around line 90):**

```python
class NetworkConfig:
    # Change these values:
    ROUTER_ETH0_IP = "10.0.1.1"        # Was 192.168.1.1
    ROUTER_ETH1_IP = "10.0.2.1"        # Was 192.168.2.1
    DHCP_STATIC_IP = "10.0.1.10"       # Was 192.168.1.10
    DHCP_POOL_START = "10.0.2.100"     # Was 192.168.2.100
    DHCP_POOL_END = "10.0.2.200"       # Was 192.168.2.200
    DHCP_GATEWAY = "10.0.2.1"          # Was 192.168.2.1
```

Then re-run:
```powershell
python main.py
```

New configs will be generated with your custom IPs!

---

## Understanding the Two Script Versions

### Version 1: `main.py` (WITH Logging)

**Use when:**
- Testing/troubleshooting
- First deployment
- Need detailed audit trail

**Output:**
```
[Console] Real-time status updates
[logs/deployment_*.log] Detailed timestamp logs for every action
```

**Run:**
```powershell
python main.py
```

**Advantages:**
- See exactly what's happening
- Troubleshoot errors easily
- File-based log for audit trail

---

### Version 2: `main_silent.py` (WITHOUT Logging)

**Use when:**
- Production deployment
- Automated/scheduled execution
- Fast execution needed

**Output:**
```
[Console] Minimal progress indicators
[No log files created]
[Exit code: 0 for success, 1 for failure]
```

**Run:**
```powershell
python main_silent.py
```

**Advantages:**
- Fast execution
- Minimal output
- Clean for automation

---

## Viewing Generated Configurations

### View Router Config

```powershell
type config_output\router_config.txt
```

**Example output:**
```cisco
! Auto-generated configuration
! Generated: 2026-01-16 10:30:00

hostname CISCO-ROUTER-1

interface eth0
 ip address 192.168.1.1 255.255.255.0
 no shutdown

interface eth1
 ip address 192.168.2.1 255.255.255.0
 ip helper-address 192.168.1.10
 no shutdown

ip routing
end
```

### View DHCP Config

```powershell
type config_output\dhcp_config.txt
```

**Example output:**
```bash
subnet 192.168.2.0 netmask 255.255.255.0 {
    range 192.168.2.100 192.168.2.200;
    option routers 192.168.2.1;
    option domain-name-servers 8.8.8.8 8.8.4.4;
    default-lease-time 86400;
}
```

### View PC Config

```powershell
type config_output\pc_pc-01.txt
```

**Example output:**
```yaml
network:
 version: 2
 ethernets:
  eth0:
   dhcp4: true
   dhcp4-overrides:
    use-dns: true
    use-routes: true
```

---

## Understanding the Deployment Log

**View the log:**
```powershell
type logs\deployment_20260116_103000.log
```

**What to look for:**

### Success indicators ✓
```
2026-01-16 10:30:01 - INFO -   ✓ Router created: CISCO-ROUTER-1
2026-01-16 10:30:02 - INFO -   ✓ Router config generated
2026-01-16 10:30:03 - INFO -   ✓ eth0 configured: 192.168.1.1/255.255.255.0
```

### Error indicators ✗
```
2026-01-16 10:30:05 - ERROR - Failed to configure eth0
2026-01-16 10:30:06 - ERROR - Connection timeout
2026-01-16 10:30:07 - WARNING - Device not found: PC-01
```

### How to search the log:
```powershell
# Find all errors
findstr "ERROR" logs\deployment_*.log

# Find all successes
findstr "✓" logs\deployment_*.log

# Find specific device
findstr "DHCP-SERVER-1" logs\deployment_*.log

# Count lines
(Get-Content logs\deployment_*.log | Measure-Object -Line).Lines
```

---

## Testing the Generated Configs

### Option 1: Review in Text Editor (Quickest)
```powershell
# Open in your editor
notepad config_output\router_config.txt
```

### Option 2: Use Network Simulator (Most Realistic)
- **Cisco Packet Tracer**: https://www.netacad.com/portal/resources/packet-tracer
- **GNS3**: https://www.gns3.com/
- **Cisco dCloud**: https://dcloud.cisco.com/

**Steps:**
1. Create router, DHCP server, and PCs in simulator
2. Copy generated configs into simulator
3. Run simulated deployment
4. Verify everything works

### Option 3: Deploy to Real Hardware (Production)
1. SSH into Cisco router
2. Paste router config into CLI
3. SSH into DHCP server
4. Apply DHCP config with: `sudo cp config_output/dhcp_config.txt /etc/dhcp/dhcpd.conf`
5. Restart DHCP: `sudo systemctl restart isc-dhcp-server`
6. Enable DHCP on client PCs

---

## Common Next Steps

### Need to add more client PCs?

**Edit `main.py` around line 110:**

```python
CLIENT_PCS = [
    {"name": "PC-01", "mac": "00:11:22:33:44:55"},
    {"name": "PC-02", "mac": "00:11:22:33:44:66"},
    {"name": "PC-03", "mac": "00:11:22:33:44:77"},
    {"name": "PC-04", "mac": "00:11:22:33:44:88"},  # Add this
    {"name": "PC-05", "mac": "00:11:22:33:44:99"},  # Add this
]
```

Then re-run and new configs will be generated!

---

### Need to change DHCP lease time?

**Edit `main.py` around line 100:**

```python
# Change this value (in seconds)
DHCP_LEASE_TIME = "86400"  # 24 hours (was this)
DHCP_LEASE_TIME = "3600"   # 1 hour (change to this)
```

---

### Need to change DNS servers?

**Edit `main.py` around line 100:**

```python
DHCP_DNS_PRIMARY = "8.8.8.8"      # Google DNS
DHCP_DNS_SECONDARY = "8.8.4.4"    # Google DNS secondary

# Change to:
DHCP_DNS_PRIMARY = "1.1.1.1"      # Cloudflare DNS
DHCP_DNS_SECONDARY = "1.0.0.1"    # Cloudflare DNS secondary
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution:** Make sure all `.py` files are in the same directory
```powershell
dir *.py  # Should see: main.py, config_generator.py, device_manager.py, main_silent.py
```

### Issue: "FileNotFoundError: Template not found"
**Solution:** Verify template files exist
```powershell
dir *template*  # Should see: cisco_router_template.txt, dhcp_server_template.txt, pc_network_template.txt
```

### Issue: Script hangs
**Solution:** Exit with Ctrl+C, check the code is using simulation mode (not trying real connections)

### Issue: Generated configs are wrong
**Solution:** Check the NetworkConfig class in main.py has correct IPs

---

## Next Steps

### Want to learn more?

Read these files for detailed information:

1. **`network_config_project_plan.md`** - Complete architecture and design
2. **`IMPLEMENTATION_GUIDE.md`** - Detailed step-by-step guide
3. **Code comments in `main.py`** - Inline documentation

### Want to extend the project?

Possible enhancements:

- [ ] Add NTP server configuration
- [ ] Add DNS server integration
- [ ] Add VLAN support
- [ ] Add IP-based access control lists (ACLs)
- [ ] Add network monitoring
- [ ] Add web interface for configuration
- [ ] Support for multiple routers/DHCP pairs
- [ ] Configuration backup and restore

---

## Summary

You now have a complete network configuration automation system that:

✅ Generates production-ready device configurations
✅ Can simulate deployment for testing
✅ Provides detailed logging for troubleshooting
✅ Works with real Cisco hardware
✅ Is easily customizable for your network

**Happy networking!**

---

**Version:** 1.0  
**Last Updated:** 2026-01-16  
**Questions?** Check the detailed guides or code comments
