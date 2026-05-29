# Network Configuration Automation - Project Plan & Guide

## Overview
This project automates the configuration of a Cisco router and DHCP server to create a network infrastructure with IP-helper-enabled DHCP distribution across two separate networks.

---

## Architecture & Network Design

### Network Topology
```
Network 1 (Server Network):          Network 2 (Client Network):
  192.168.1.0/24                       192.168.2.0/24
  ┌─────────────────────┐              ┌──────────────────┐
  │ DHCP Server         │              │ Stationary PC 1  │
  │ IP: 192.168.1.10    │              │ (DHCP Enabled)   │
  │ DHCP Pool:          │              └──────────────────┘
  │ 192.168.2.100-200   │              ┌──────────────────┐
  └──────────┬──────────┘              │ Stationary PC 2  │
             │                         │ (DHCP Enabled)   │
         eth0│                         └──────────────────┘
  ┌──────────▼──────────┐              ┌──────────────────┐
  │  CISCO ROUTER       │──ip-helper──▶│ Stationary PC N  │
  │ eth0: 192.168.1.1   │              │ (DHCP Enabled)   │
  │ eth1: 192.168.2.1   │              └──────────────────┘
  └─────────────────────┘
```

### Device Configuration Summary

**CISCO Router:**
- Interface eth0: 192.168.1.1/24 (connected to DHCP server)
- Interface eth1: 192.168.2.1/24 (connected to client PCs)
- IP-helper configured on eth1 to forward DHCP requests to 192.168.1.10
- Routing enabled between networks

**DHCP Server:**
- Static IP: 192.168.1.10/24
- DHCP Pool: 192.168.2.100 - 192.168.2.200
- Gateway: 192.168.2.1 (router eth1)
- Lease time: 24 hours (configurable)

**Client PCs:**
- DHCP-enabled network interfaces
- Automatically receive IPs from pool 192.168.2.100-200
- Default gateway: 192.168.2.1

---

## Implementation Guide - Step by Step

### Phase 1: Project Setup

#### Step 1.1 - Create Project Structure
Create the following directory structure in your project folder:
```
network_configurator/
├── main.py                    # Main script with logging
├── main_silent.py             # Main script without logging
├── config_generator.py        # Configuration generation module
├── device_manager.py          # Device management module
├── templates/                 # Configuration templates
│   ├── cisco_router.txt
│   ├── dhcp_server.txt
│   └── pc_network.txt
├── config_output/             # Generated configurations
└── logs/                       # Deployment logs
```

**Documentation:**
- Creates organized, maintainable code structure
- Separates concerns: generation vs. deployment
- Templates allow easy modification of configurations
- Output directories for generated files and logs

---

### Phase 2: Configuration Generation

#### Step 2.1 - Define Network Parameters
Define IP addressing scheme and network settings:
```python
NETWORK_CONFIG = {
    'router': {
        'name': 'CISCO-ROUTER-1',
        'eth0_ip': '192.168.1.1',
        'eth0_mask': '255.255.255.0',
        'eth1_ip': '192.168.2.1',
        'eth1_mask': '255.255.255.0',
        'dhcp_helper_ip': '192.168.1.10'
    },
    'dhcp_server': {
        'name': 'DHCP-SERVER-1',
        'static_ip': '192.168.1.10',
        'pool_start': '192.168.2.100',
        'pool_end': '192.168.2.200',
        'gateway': '192.168.2.1',
        'lease_time': 86400  # 24 hours
    }
}
```

**Documentation:**
- Centralized configuration for easy modification
- Clear separation of router and DHCP settings
- All critical parameters in one place

#### Step 2.2 - Create Configuration Templates
Create template files that serve as blueprints for device configurations.

**Cisco Router Configuration Template:**
```
! CISCO ROUTER CONFIGURATION
!
hostname CISCO-ROUTER-1
!
! Interface eth0 (Server Network)
interface eth0
 ip address {eth0_ip} {eth0_mask}
 no shutdown
!
! Interface eth1 (Client Network)
interface eth1
 ip address {eth1_ip} {eth1_mask}
 ip helper-address {dhcp_helper_ip}
 no shutdown
!
! Routing configuration
ip routing
!
end
```

**Documentation:**
- Uses template variables for dynamic content
- Contains all necessary router configuration
- ip-helper-address forwards DHCP requests to server

**DHCP Server Configuration Template:**
```
# DHCP SERVER CONFIGURATION
#
# Server hostname: {server_name}
# Server IP: {static_ip}
#

subnet 192.168.2.0 netmask 255.255.255.0 {
    # DHCP Pool Configuration
    range {pool_start} {pool_end};
    option routers {gateway};
    option domain-name-servers 8.8.8.8 8.8.4.4;
    default-lease-time {lease_time};
    max-lease-time {lease_time};
}

# Server subnet (static IPs only)
subnet 192.168.1.0 netmask 255.255.255.0 {
    # No DHCP for this subnet
}
```

**Documentation:**
- Defines DHCP pool and options
- Specifies gateway and DNS servers
- Includes lease time configuration

**PC Network Configuration Template:**
```
# PC NETWORK CONFIGURATION
# PC Name: {pc_name}
#

network:
  version: 2
  ethernets:
    eth0:
      dhcp4: true
      dhcp4-overrides:
        use-dns: true
        use-routes: true
```

**Documentation:**
- Enables DHCP on client machines
- Automatically obtains IP from DHCP pool
- Uses DNS provided by DHCP server

#### Step 2.3 - Generate Configuration Files
Create Python functions that read templates and substitute variables:

```python
def generate_router_config(config_params, output_file):
    """Generate Cisco router configuration from template"""
    with open('templates/cisco_router.txt', 'r') as f:
        template = f.read()
    
    config = template.format(
        eth0_ip=config_params['eth0_ip'],
        eth0_mask=config_params['eth0_mask'],
        eth1_ip=config_params['eth1_ip'],
        eth1_mask=config_params['eth1_mask'],
        dhcp_helper_ip=config_params['dhcp_helper_ip']
    )
    
    with open(output_file, 'w') as f:
        f.write(config)
```

**Documentation:**
- Reads template files
- Substitutes network parameters
- Generates deployment-ready configuration files

---

### Phase 3: Configuration Deployment

#### Step 3.1 - Connect to Devices
Create functions to establish connections with each device:

```python
def connect_to_router(host, username, password):
    """Establish SSH connection to Cisco router"""
    # Implementation uses paramiko or similar SSH library
    pass

def connect_to_dhcp_server(host, username, password):
    """Establish connection to DHCP server"""
    # Implementation for server connection (SSH or local)
    pass
```

**Documentation:**
- Handles authentication to network devices
- Supports multiple connection methods
- Error handling for connection failures

#### Step 3.2 - Apply Configurations
Deploy generated configurations to devices:

```python
def deploy_router_config(connection, config_file):
    """Apply router configuration"""
    with open(config_file, 'r') as f:
        config_lines = f.readlines()
    
    for line in config_lines:
        if line.strip() and not line.startswith('!'):
            connection.send(line)
```

**Documentation:**
- Sends configuration commands to devices
- Handles line-by-line deployment
- Includes error detection and reporting

#### Step 3.3 - Verify Deployment
Validate configurations were applied correctly:

```python
def verify_router_interfaces(connection):
    """Verify router interfaces are configured"""
    connection.send('show ip interface brief')
    output = connection.receive()
    # Parse output to verify IPs
```

**Documentation:**
- Sends verification commands
- Parses device output
- Reports configuration status

---

### Phase 4: Logging & Reporting

#### Step 4.1 - Implementation with Logging (main.py)
Full-featured version with timestamps and detailed output:

```python
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    filename='logs/deployment.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def deploy_with_logging():
    logger.info("=== DEPLOYMENT STARTED ===")
    logger.info("Generating configurations...")
    # ... configuration generation code
    logger.info("Deploying to router...")
    # ... deployment code
    logger.info("=== DEPLOYMENT COMPLETED ===")
```

**Documentation:**
- Logs all major operations with timestamps
- Useful for troubleshooting and auditing
- File-based logging for archival

#### Step 4.2 - Implementation without Logging (main_silent.py)
Lightweight version for production use:

```python
def deploy_silent():
    print("Generating configurations...")
    # ... configuration generation code (no logging)
    print("Deploying to devices...")
    # ... deployment code (no logging)
    print("Complete!")
```

**Documentation:**
- Minimal output for automated/scripted use
- No file I/O overhead for logging
- Clean, fast execution

---

## Code Modules & Classes

### Module 1: config_generator.py
**Purpose:** Generate configuration files from templates

**Key Functions:**
- `load_template(template_name)` - Read template file
- `generate_router_config(params)` - Generate router config
- `generate_dhcp_config(params)` - Generate DHCP config
- `generate_pc_config(params)` - Generate PC network config
- `save_config(content, output_file)` - Write config to file

### Module 2: device_manager.py
**Purpose:** Manage device connections and configuration deployment

**Key Functions:**
- `connect_to_device(host, creds)` - Establish connection
- `deploy_config(connection, config_file)` - Apply configuration
- `verify_deployment(connection)` - Validate configuration
- `disconnect(connection)` - Close connection

---

## Configuration File Structure

### Generated Cisco Router Config
```
! Auto-generated configuration
! Generated: 2026-01-16 10:30:00
hostname CISCO-ROUTER-1
!
interface eth0
 ip address 192.168.1.1 255.255.255.0
 no shutdown
!
interface eth1
 ip address 192.168.2.1 255.255.255.0
 ip helper-address 192.168.1.10
 no shutdown
!
ip routing
end
```

### Generated DHCP Server Config
```
# Auto-generated DHCP configuration
# Generated: 2026-01-16 10:30:00
#
subnet 192.168.2.0 netmask 255.255.255.0 {
    range 192.168.2.100 192.168.2.200;
    option routers 192.168.2.1;
    default-lease-time 86400;
}
```

### Deployment Report
```
=== DEPLOYMENT REPORT ===
Generated: 2026-01-16 10:30:00
Status: SUCCESS

ROUTER CONFIGURATION:
  - eth0 IP: 192.168.1.1/24 ✓
  - eth1 IP: 192.168.2.1/24 ✓
  - IP-helper: 192.168.1.10 ✓

DHCP SERVER CONFIGURATION:
  - Static IP: 192.168.1.10/24 ✓
  - DHCP Pool: 192.168.2.100-200 ✓
  - Gateway: 192.168.2.1 ✓

CLIENT NETWORK:
  - DHCP Enabled: YES ✓
  - Expected IPs: 192.168.2.100-200 ✓

=== END REPORT ===
```

---

## Usage Instructions

### Running with Full Logging
```bash
python main.py
```
Output: Detailed log file created in `logs/deployment.log`

### Running without Logging
```bash
python main_silent.py
```
Output: Console output only, fast execution

---

## Key Implementation Details

### IP-Helper Configuration
The ip-helper-address on the router's eth1 interface forwards DHCP discovery packets (UDP port 67/68) from clients to the DHCP server at 192.168.1.10. This allows:
- Clients on network 192.168.2.0/24 to request IPs from the DHCP server on network 192.168.1.0/24
- Proper DHCP operation across network boundaries
- Centralized DHCP management

### DHCP Pool Allocation
- Pool: 192.168.2.100 - 192.168.2.200 (101 available addresses)
- Reserved: 192.168.2.1 (router), 192.168.2.2-99 (static/future use)
- This allows up to 101 clients to receive automatic IP addresses

### Network Routing
- Automatic based on subnet masks
- Router acts as gateway between networks
- All client traffic destined for non-local subnets goes through router

---

## Error Handling & Troubleshooting

### Common Issues & Solutions

**Issue:** DHCP clients don't receive IPs
- Verify router IP-helper is pointing to correct DHCP server IP
- Verify DHCP server is running and listening
- Check network connectivity between router and DHCP server

**Issue:** Configuration deployment fails
- Verify device credentials are correct
- Check network connectivity to device
- Verify device supports configuration method (SSH, telnet, etc.)

**Issue:** Devices cannot communicate across networks
- Verify router interfaces have correct IPs
- Verify ip routing is enabled on router
- Check firewall rules if applicable

---

## Future Enhancements

1. **Connectivity Testing**
   - Ping tests between devices
   - DHCP lease verification
   - Network throughput testing

2. **Configuration Rollback**
   - Backup original configurations
   - Restore on failure or rollback command

3. **Web Interface**
   - GUI for configuration management
   - Real-time status monitoring
   - Configuration history

4. **Multi-Router Support**
   - Configure multiple router/DHCP pairs
   - Cascade deployments
   - Load balancing

5. **Enhanced Logging**
   - Syslog integration
   - Email notifications
   - Dashboard monitoring

---

## Summary

This project automates a complex network configuration task, reducing manual effort and improving consistency. The modular Python design allows for easy customization and extension. Two versions (with/without logging) provide flexibility for different deployment scenarios.
