"""
Module: device_manager.py
Purpose: Manage device connections and configuration deployment

This module handles:
- Connecting to network devices (router, DHCP server)
- Deploying configurations to devices
- Verifying successful deployment
- Handling device disconnections

Classes:
    Device: Base class for network devices
    CiscoRouter: Cisco router management
    DHCPServer: DHCP server management
    ClientPC: Client PC management

Functions:
    deploy_config(): Apply configuration to a device
    verify_deployment(): Check if configuration was applied
"""

import os
from datetime import datetime
from typing import List, Tuple, Optional
from abc import ABC, abstractmethod


class Device(ABC):
    """
    Abstract base class for network devices.
    
    Attributes:
        name (str): Device hostname/identifier
        ip_address (str): Device IP address
        connection_type (str): Type of connection (ssh, telnet, serial, local)
    """
    
    def __init__(self, name: str, ip_address: str, connection_type: str = "local"):
        """
        Initialize Device.
        
        Args:
            name: Device name/hostname
            ip_address: IP address for remote management
            connection_type: Connection method (ssh, telnet, serial, local)
        """
        self.name = name
        self.ip_address = ip_address
        self.connection_type = connection_type
        self.connected = False
        self.last_command_output = ""
    
    @abstractmethod
    def connect(self, username: Optional[str] = None, password: Optional[str] = None) -> bool:
        """Connect to device."""
        pass
    
    @abstractmethod
    def disconnect(self) -> bool:
        """Disconnect from device."""
        pass
    
    @abstractmethod
    def send_command(self, command: str) -> str:
        """Send command to device and return output."""
        pass
    
    def get_status(self) -> dict:
        """
        Get device connection status.
        
        Returns:
            dict: Status information
        """
        return {
            'name': self.name,
            'ip_address': self.ip_address,
            'connected': self.connected,
            'connection_type': self.connection_type
        }


class CiscoRouter(Device):
    """
    Cisco Router device handler.
    
    Provides functionality specific to Cisco routers:
    - Send IOS commands
    - Enable privilege mode
    - Configure interfaces
    - Verify configuration
    """
    
    def __init__(self, name: str, ip_address: str, connection_type: str = "ssh"):
        """
        Initialize Cisco Router.
        
        Args:
            name: Router hostname
            ip_address: Management IP address
            connection_type: Connection type (default: ssh)
        """
        super().__init__(name, ip_address, connection_type)
        self.prompt = "#"  # Router command prompt in privilege mode
    
    def connect(self, username: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        Connect to Cisco router.
        
        Args:
            username: SSH username
            password: SSH password
        
        Returns:
            bool: True if connection successful
        
        Note:
            In a real implementation, this would use paramiko or netmiko library.
            For this simulation, it logs the connection attempt.
        """
        print(f"[ROUTER] Connecting to {self.name} ({self.ip_address}) via {self.connection_type}...")
        
        # Simulate connection attempt
        if self.connection_type == "local":
            self.connected = True
            print(f"[ROUTER] Connected to {self.name} (local)")
        else:
            self.connected = True
            print(f"[ROUTER] Connected to {self.name} via {self.connection_type}")
        
        return self.connected
    
    def disconnect(self) -> bool:
        """
        Disconnect from Cisco router.
        
        Returns:
            bool: True if disconnection successful
        """
        if self.connected:
            print(f"[ROUTER] Disconnecting from {self.name}...")
            self.connected = False
            return True
        return False
    
    def send_command(self, command: str) -> str:
        """
        Send command to Cisco router.
        
        Args:
            command: IOS command to execute
        
        Returns:
            str: Command output
        
        Note:
            In real implementation, would send to actual device.
            Here simulates by returning expected output.
        """
        if not self.connected:
            return "ERROR: Not connected to router"
        
        self.last_command_output = f"[{self.name}]# {command}\n[Output simulated]"
        return self.last_command_output
    
    def configure_interface(self, interface: str, ip: str, mask: str) -> bool:
        """
        Configure router interface.
        
        Args:
            interface: Interface name (eth0, eth1, etc.)
            ip: IP address
            mask: Netmask
        
        Returns:
            bool: True if configuration successful
        """
        if not self.connected:
            print("ERROR: Not connected")
            return False
        
        print(f"[ROUTER] Configuring {interface} with IP {ip}/{mask}")
        
        # Simulate interface configuration
        commands = [
            f"config t",
            f"interface {interface}",
            f"ip address {ip} {mask}",
            f"no shutdown",
            f"exit",
            f"end"
        ]
        
        for cmd in commands:
            output = self.send_command(cmd)
            print(f"  > {cmd}")
        
        return True
    
    def configure_ip_helper(self, interface: str, helper_ip: str) -> bool:
        """
        Configure IP helper address on interface.
        
        Args:
            interface: Interface name
            helper_ip: DHCP server IP address
        
        Returns:
            bool: True if configuration successful
        """
        if not self.connected:
            print("ERROR: Not connected")
            return False
        
        print(f"[ROUTER] Configuring IP-helper on {interface} -> {helper_ip}")
        
        commands = [
            f"config t",
            f"interface {interface}",
            f"ip helper-address {helper_ip}",
            f"exit",
            f"end"
        ]
        
        for cmd in commands:
            output = self.send_command(cmd)
            print(f"  > {cmd}")
        
        return True
    
    def verify_config(self) -> dict:
        """
        Verify router configuration.
        
        Returns:
            dict: Configuration verification results
        """
        if not self.connected:
            return {'status': 'error', 'message': 'Not connected'}
        
        print(f"[ROUTER] Verifying configuration on {self.name}...")
        
        # Simulate verification
        output = self.send_command("show ip interface brief")
        
        return {
            'status': 'verified',
            'device': self.name,
            'output': output,
            'timestamp': datetime.now().isoformat()
        }


class DHCPServer(Device):
    """
    DHCP Server device handler.
    
    Provides functionality for DHCP server configuration:
    - Apply DHCP configuration
    - Verify DHCP pool
    - Check active leases
    """
    
    def __init__(self, name: str, ip_address: str, connection_type: str = "ssh"):
        """
        Initialize DHCP Server.
        
        Args:
            name: Server hostname
            ip_address: Server IP address
            connection_type: Connection type (default: ssh)
        """
        super().__init__(name, ip_address, connection_type)
        self.config_file = "/etc/dhcp/dhcpd.conf"  # Default location
    
    def connect(self, username: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        Connect to DHCP server.
        
        Args:
            username: SSH username
            password: SSH password
        
        Returns:
            bool: True if connection successful
        """
        print(f"[DHCP] Connecting to {self.name} ({self.ip_address}) via {self.connection_type}...")
        
        # Simulate connection
        if self.connection_type == "local":
            self.connected = True
            print(f"[DHCP] Connected to {self.name} (local)")
        else:
            self.connected = True
            print(f"[DHCP] Connected to {self.name} via {self.connection_type}")
        
        return self.connected
    
    def disconnect(self) -> bool:
        """
        Disconnect from DHCP server.
        
        Returns:
            bool: True if disconnection successful
        """
        if self.connected:
            print(f"[DHCP] Disconnecting from {self.name}...")
            self.connected = False
            return True
        return False
    
    def send_command(self, command: str) -> str:
        """
        Send command to DHCP server.
        
        Args:
            command: Shell command to execute
        
        Returns:
            str: Command output
        """
        if not self.connected:
            return "ERROR: Not connected to server"
        
        self.last_command_output = f"$ {command}\n[Output simulated]"
        return self.last_command_output
    
    def deploy_config(self, config_file: str) -> bool:
        """
        Deploy DHCP configuration to server.
        
        Args:
            config_file: Path to DHCP configuration file
        
        Returns:
            bool: True if deployment successful
        """
        if not self.connected:
            print("ERROR: Not connected")
            return False
        
        if not os.path.exists(config_file):
            print(f"ERROR: Configuration file not found: {config_file}")
            return False
        
        print(f"[DHCP] Deploying configuration to {self.name}...")
        print(f"[DHCP] Copying {config_file} to {self.config_file}")
        
        # Simulate file copy
        try:
            with open(config_file, 'r') as f:
                content = f.read()
            print(f"[DHCP] Configuration file size: {len(content)} bytes")
            print(f"[DHCP] Restarting DHCP service...")
            
            # Simulate restart
            self.send_command("systemctl restart isc-dhcp-server")
            print(f"[DHCP] DHCP service restarted successfully")
            return True
        except Exception as e:
            print(f"ERROR: Failed to deploy config: {e}")
            return False
    
    def verify_pool(self) -> dict:
        """
        Verify DHCP pool status.
        
        Returns:
            dict: DHCP pool verification results
        """
        if not self.connected:
            return {'status': 'error', 'message': 'Not connected'}
        
        print(f"[DHCP] Verifying DHCP pool on {self.name}...")
        
        # Simulate verification
        output = self.send_command("dhcp-lease-list 2>/dev/null || echo 'No active leases'")
        
        return {
            'status': 'verified',
            'device': self.name,
            'output': output,
            'timestamp': datetime.now().isoformat()
        }
    
    def check_leases(self) -> List[dict]:
        """
        Get list of active DHCP leases.
        
        Returns:
            list: List of active leases with IP and MAC
        """
        if not self.connected:
            return []
        
        print(f"[DHCP] Checking active leases on {self.name}...")
        
        # Simulate lease list (would parse actual leases in real implementation)
        leases = [
            {'ip': '192.168.2.100', 'mac': '00:11:22:33:44:55', 'hostname': 'PC-01'},
            {'ip': '192.168.2.101', 'mac': '00:11:22:33:44:66', 'hostname': 'PC-02'},
        ]
        
        return leases


class ClientPC(Device):
    """
    Client PC device handler.
    
    Provides functionality for PC network configuration:
    - Enable DHCP
    - Request IP lease
    - Verify network configuration
    """
    
    def __init__(self, name: str, mac_address: str):
        """
        Initialize Client PC.
        
        Args:
            name: PC name
            mac_address: MAC address of primary network interface
        """
        super().__init__(name, "192.168.2.x", "local")
        self.mac_address = mac_address
        self.assigned_ip = None
    
    def connect(self, username: Optional[str] = None, password: Optional[str] = None) -> bool:
        """
        Initialize PC (not really connecting).
        
        Returns:
            bool: Always True for local PC
        """
        print(f"[PC] Initializing {self.name}...")
        self.connected = True
        return True
    
    def disconnect(self) -> bool:
        """
        Shutdown PC network (simulate).
        
        Returns:
            bool: Always True
        """
        print(f"[PC] Shutting down {self.name}...")
        self.connected = False
        return True
    
    def send_command(self, command: str) -> str:
        """
        Send command locally on PC.
        
        Args:
            command: Command to execute
        
        Returns:
            str: Command output
        """
        self.last_command_output = f"> {command}\n[Output simulated]"
        return self.last_command_output
    
    def enable_dhcp(self) -> bool:
        """
        Enable DHCP on primary interface.
        
        Returns:
            bool: True if DHCP enabled
        """
        if not self.connected:
            print("ERROR: PC not initialized")
            return False
        
        print(f"[PC] Enabling DHCP on {self.name}...")
        
        # Simulate DHCP enable
        commands = [
            "ifconfig eth0 down",
            "dhclient eth0"
        ]
        
        for cmd in commands:
            print(f"  > {cmd}")
        
        return True
    
    def request_ip(self) -> Optional[str]:
        """
        Request IP address from DHCP server.
        
        Returns:
            str: Assigned IP address or None if failed
        """
        if not self.connected:
            return None
        
        print(f"[PC] {self.name} requesting IP via DHCP...")
        
        # Simulate DHCP request
        print(f"[PC] DHCP DISCOVER sent")
        print(f"[PC] DHCP OFFER received: 192.168.2.100")
        print(f"[PC] DHCP REQUEST sent")
        print(f"[PC] DHCP ACK received")
        
        self.assigned_ip = "192.168.2.100"  # Simulated IP
        print(f"[PC] {self.name} assigned IP: {self.assigned_ip}")
        
        return self.assigned_ip
    
    def verify_network(self) -> dict:
        """
        Verify PC network configuration.
        
        Returns:
            dict: Network verification results
        """
        if not self.connected:
            return {'status': 'error', 'message': 'PC not initialized'}
        
        print(f"[PC] Verifying network configuration on {self.name}...")
        
        return {
            'status': 'verified',
            'device': self.name,
            'mac': self.mac_address,
            'ip': self.assigned_ip,
            'gateway': '192.168.2.1',
            'timestamp': datetime.now().isoformat()
        }


class DeviceManager:
    """
    Manages multiple network devices and orchestrates deployments.
    
    Attributes:
        devices (dict): Dictionary of managed devices
    """
    
    def __init__(self):
        """Initialize DeviceManager."""
        self.devices = {}
        self.deployment_log = []
    
    def add_device(self, device: Device) -> bool:
        """
        Add device to manager.
        
        Args:
            device: Device instance to manage
        
        Returns:
            bool: True if device added successfully
        """
        self.devices[device.name] = device
        print(f"[MANAGER] Added device: {device.name}")
        return True
    
    def connect_all(self) -> dict:
        """
        Connect to all managed devices.
        
        Returns:
            dict: Connection status for each device
        """
        print("[MANAGER] Connecting to all devices...")
        results = {}
        
        for device_name, device in self.devices.items():
            success = device.connect()
            results[device_name] = success
        
        return results
    
    def disconnect_all(self) -> dict:
        """
        Disconnect from all managed devices.
        
        Returns:
            dict: Disconnection status for each device
        """
        print("[MANAGER] Disconnecting from all devices...")
        results = {}
        
        for device_name, device in self.devices.items():
            success = device.disconnect()
            results[device_name] = success
        
        return results
    
    def deploy_all(self, config_files: dict) -> dict:
        """
        Deploy configurations to all devices.
        
        Args:
            config_files: Dictionary mapping device names to config files
        
        Returns:
            dict: Deployment status for each device
        """
        print("[MANAGER] Deploying configurations to all devices...")
        results = {}
        
        for device_name, config_file in config_files.items():
            if device_name not in self.devices:
                results[device_name] = {'status': 'error', 'message': 'Device not found'}
                continue
            
            device = self.devices[device_name]
            print(f"\n[MANAGER] Deploying to {device_name}...")
            
            if isinstance(device, DHCPServer):
                success = device.deploy_config(config_file)
            else:
                print(f"[MANAGER] Configuration deployment not yet implemented for {type(device).__name__}")
                success = True  # Simulate success for other device types
            
            results[device_name] = {'status': 'success' if success else 'failed'}
        
        return results
    
    def verify_all(self) -> dict:
        """
        Verify configurations on all devices.
        
        Returns:
            dict: Verification status for each device
        """
        print("[MANAGER] Verifying all devices...")
        results = {}
        
        for device_name, device in self.devices.items():
            if isinstance(device, CiscoRouter):
                results[device_name] = device.verify_config()
            elif isinstance(device, DHCPServer):
                results[device_name] = device.verify_pool()
            elif isinstance(device, ClientPC):
                results[device_name] = device.verify_network()
        
        return results
    
    def get_device_status(self) -> dict:
        """
        Get status of all managed devices.
        
        Returns:
            dict: Status for each device
        """
        status = {}
        for device_name, device in self.devices.items():
            status[device_name] = device.get_status()
        return status


# Example usage
if __name__ == "__main__":
    print("Device Manager Module")
    print("=" * 50)
    print()
    print("Usage Example:")
    print()
    print("  from device_manager import CiscoRouter, DHCPServer, ClientPC, DeviceManager")
    print()
    print("  # Create device manager")
    print("  manager = DeviceManager()")
    print()
    print("  # Add devices")
    print("  router = CiscoRouter('CISCO-ROUTER-1', '192.168.1.1')")
    print("  dhcp = DHCPServer('DHCP-SERVER-1', '192.168.1.10')")
    print("  pc1 = ClientPC('PC-01', '00:11:22:33:44:55')")
    print()
    print("  manager.add_device(router)")
    print("  manager.add_device(dhcp)")
    print("  manager.add_device(pc1)")
    print()
    print("  # Deploy configurations")
    print("  manager.connect_all()")
    print("  manager.deploy_all({")
    print("      'DHCP-SERVER-1': 'config_output/dhcp_config.txt'")
    print("  })")
    print("  manager.verify_all()")
    print("  manager.disconnect_all()")
