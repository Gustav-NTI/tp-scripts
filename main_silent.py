"""
Network Configuration Automation - Main Script WITHOUT LOGGING

Purpose:
    Automate the configuration of a Cisco router and DHCP server
    to enable DHCP distribution across two separate networks via IP-helper.

Features:
    - Minimal console output
    - Fast execution for production use
    - Silent operation mode
    - Configuration generation from templates
    - Device deployment orchestration
    - Verification and basic reporting

Network Architecture:
    Network 1 (Server):     192.168.1.0/24
    - DHCP Server:          192.168.1.10
    - Router ({interface_0}):        192.168.1.1
    
    Network 2 (Clients):    192.168.2.0/24
    - Router ({interface_1}):        192.168.2.1
    - DHCP Pool:            192.168.2.100-200
    - Client PCs:           DHCP-enabled

IP-Helper Flow:
    1. Client PC sends DHCP request on 192.168.2.0/24
    2. Router receives on eth1, forwards to DHCP server via ip-helper
    3. DHCP server responds with IP from pool
    4. Router forwards response back to client
    5. Client configures network interface with assigned IP

Usage:
    python main_silent.py

Output:
    - Console: Minimal progress messages
    - Files: config_output/*.txt (generated configurations)
    - Return code: 0 for success, 1 for failure

Author: Network Automation Lab
Date: 2026-01-16
"""

import sys
import os
from datetime import datetime
from typing import Dict, List

# Import custom modules
from config_generator import ConfigGenerator
from device_manager import CiscoRouter, DHCPServer, ClientPC, DeviceManager


# ============================================================================
# CONFIGURATION PARAMETERS
# ============================================================================
# IMPORTANT: Update interface names if your router uses different names
# Examples: fa0/0, fa0/1, Gi0/1, Gi0/2, eth0, eth1
# ============================================================================

class NetworkConfig:
    """Network configuration parameters."""
    
    # ========== INTERFACE NAMES - CUSTOMIZE FOR YOUR ROUTER ==========
    # Change these to match your router's actual interface names
    ROUTER_INTERFACE_0 = "Gig0/0"  # Connection to DHCP Server Network
    ROUTER_INTERFACE_1 = "Gig0/1"  # Connection to Client PC Network
    
    # Router configuration
    ROUTER_NAME = "Router1"  # Changed to match PT topology
    ROUTER_ETH0_IP = "192.168.1.1"
    ROUTER_ETH0_MASK = "255.255.255.0"
    ROUTER_ETH1_IP = "192.168.2.1"
    ROUTER_ETH1_MASK = "255.255.255.0"
    ROUTER_DHCP_HELPER = "192.168.1.10"
    
    # DHCP Server configuration
    DHCP_SERVER_NAME = "Server1"  # Changed to match PT topology
    DHCP_STATIC_IP = "192.168.1.10"
    DHCP_POOL_START = "192.168.2.100"
    DHCP_POOL_END = "192.168.2.200"
    DHCP_GATEWAY = "192.168.2.1"
    DHCP_LEASE_TIME = "86400"  # 24 hours
    DHCP_DNS_PRIMARY = "8.8.8.8"
    DHCP_DNS_SECONDARY = "8.8.4.4"
    
    # Client PCs (match PT device names)
    CLIENT_PCS = [
        {"name": "PC0", "mac": "00:11:22:33:44:55"},
        {"name": "PC1", "mac": "00:11:22:33:44:66"},
        {"name": "PC2", "mac": "00:11:22:33:44:77"},
    ]


# ============================================================================
# SILENT DEPLOYMENT CLASS
# ============================================================================

class SilentNetworkDeployment:
    """
    Orchestrates network deployment with minimal output.
    
    Designed for:
    - Production environments
    - Automated/scripted execution
    - Minimal console output
    """
    
    def __init__(self, working_dir: str = "."):
        """
        Initialize silent deployment.
        
        Args:
            working_dir: Base working directory
        """
        self.working_dir = working_dir
        self.start_time = datetime.now()
        
        self.config_gen = ConfigGenerator(
            template_dir=working_dir,
            output_dir=os.path.join(working_dir, "config_output")
        )
        self.device_manager = DeviceManager()
    
    def initialize_devices(self) -> bool:
        """Initialize all network devices."""
        try:
            router = CiscoRouter(
                name=NetworkConfig.ROUTER_NAME,
                ip_address=NetworkConfig.ROUTER_ETH0_IP
            )
            self.device_manager.add_device(router)
            
            dhcp_server = DHCPServer(
                name=NetworkConfig.DHCP_SERVER_NAME,
                ip_address=NetworkConfig.DHCP_STATIC_IP
            )
            self.device_manager.add_device(dhcp_server)
            
            for pc_info in NetworkConfig.CLIENT_PCS:
                pc = ClientPC(name=pc_info["name"], mac_address=pc_info["mac"])
                self.device_manager.add_device(pc)
            
            return True
        except Exception as e:
            print(f"Error initializing devices: {e}")
            return False
    
    def generate_configurations(self) -> bool:
        """Generate all configuration files."""
        try:
            # Router config
            router_params = {
                'router_name': NetworkConfig.ROUTER_NAME,
                'interface_0': NetworkConfig.ROUTER_INTERFACE_0,
                'interface_1': NetworkConfig.ROUTER_INTERFACE_1,
                'fa0/0_ip': NetworkConfig.ROUTER_ETH0_IP,
                'fa0/0_mask': NetworkConfig.ROUTER_ETH0_MASK,
                'fa0/1_ip': NetworkConfig.ROUTER_ETH1_IP,
                'fa0/1_mask': NetworkConfig.ROUTER_ETH1_MASK,
                'dhcp_helper_ip': NetworkConfig.ROUTER_DHCP_HELPER
            }
            self.config_gen.generate_router_config(router_params)
            
            # DHCP config
            dhcp_params = {
                'server_name': NetworkConfig.DHCP_SERVER_NAME,
                'static_ip': NetworkConfig.DHCP_STATIC_IP,
                'pool_start': NetworkConfig.DHCP_POOL_START,
                'pool_end': NetworkConfig.DHCP_POOL_END,
                'gateway': NetworkConfig.DHCP_GATEWAY,
                'lease_time': NetworkConfig.DHCP_LEASE_TIME,
                'dns_primary': NetworkConfig.DHCP_DNS_PRIMARY,
                'dns_secondary': NetworkConfig.DHCP_DNS_SECONDARY
            }
            self.config_gen.generate_dhcp_config(dhcp_params)
            
            # PC configs
            for pc_info in NetworkConfig.CLIENT_PCS:
                self.config_gen.generate_pc_config(pc_info['name'], output_file=f"pc_{pc_info['name'].lower()}.txt")
            
            return True
        except Exception as e:
            print(f"Error generating configurations: {e}")
            return False
    
    def connect_devices(self) -> bool:
        """Connect to all devices."""
        try:
            results = self.device_manager.connect_all()
            return all(results.values())
        except Exception as e:
            print(f"Error connecting to devices: {e}")
            return False
    
    def deploy_configurations(self) -> bool:
        """Deploy configurations to devices."""
        try:
            dhcp_server = self.device_manager.devices.get(NetworkConfig.DHCP_SERVER_NAME)
            if dhcp_server:
                config_file = os.path.join(self.working_dir, "config_output", "dhcp_config.txt")
                return dhcp_server.deploy_config(config_file)
            return False
        except Exception as e:
            print(f"Error deploying configurations: {e}")
            return False
    
    def configure_router(self) -> bool:
        """Configure router interfaces and ip-helper."""
        try:
            router = self.device_manager.devices.get(NetworkConfig.ROUTER_NAME)
            if not router:
                return False
            
            # Configure interfaces
            router.configure_interface(
                "fa0/0",
                NetworkConfig.ROUTER_ETH0_IP,
                NetworkConfig.ROUTER_ETH0_MASK
            )
            
            router.configure_interface(
                "fa0/1",
                NetworkConfig.ROUTER_ETH1_IP,
                NetworkConfig.ROUTER_ETH1_MASK
            )
            
            # Configure ip-helper
            router.configure_ip_helper(
                "fa0/1",
                NetworkConfig.ROUTER_DHCP_HELPER
            )
            
            return True
        except Exception as e:
            print(f"Error configuring router: {e}")
            return False
    
    def configure_clients(self) -> bool:
        """Enable DHCP on client PCs."""
        try:
            all_success = True
            
            for pc_info in NetworkConfig.CLIENT_PCS:
                pc = self.device_manager.devices.get(pc_info['name'])
                if not pc:
                    continue
                
                pc.enable_dhcp()
                assigned_ip = pc.request_ip()
                
                if not assigned_ip:
                    all_success = False
            
            return all_success
        except Exception as e:
            print(f"Error configuring clients: {e}")
            return False
    
    def verify_deployment(self) -> bool:
        """Verify all configurations."""
        try:
            results = self.device_manager.verify_all()
            return all(r.get('status') == 'verified' for r in results.values())
        except Exception as e:
            print(f"Error verifying deployment: {e}")
            return False
    
    def disconnect_devices(self) -> bool:
        """Disconnect from all devices."""
        try:
            results = self.device_manager.disconnect_all()
            return all(results.values())
        except Exception as e:
            print(f"Error disconnecting devices: {e}")
            return False
    
    def run_deployment(self) -> bool:
        """
        Execute complete deployment with minimal output.
        
        Returns:
            bool: True if successful
        """
        print("Network Configuration Deployment - Silent Mode")
        print("=" * 50)
        
        steps = [
            ("Initializing devices", self.initialize_devices),
            ("Generating configurations", self.generate_configurations),
            ("Connecting to devices", self.connect_devices),
            ("Deploying configurations", self.deploy_configurations),
            ("Configuring router", self.configure_router),
            ("Configuring clients", self.configure_clients),
            ("Verifying deployment", self.verify_deployment),
            ("Disconnecting devices", self.disconnect_devices),
        ]
        
        step_results = {}
        
        for step_name, step_func in steps:
            print(f"  {step_name}...", end=" ", flush=True)
            success = step_func()
            step_results[step_name] = success
            
            if success:
                print("✓")
            else:
                print("✗")
        
        print("=" * 50)
        
        if all(step_results.values()):
            print("Deployment completed successfully!")
            return True
        else:
            print("Deployment completed with errors!")
            return False


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Main entry point for silent deployment script.
    
    Execution:
    - Minimal console output
    - Fast execution
    - Exit code 0 for success, 1 for failure
    """
    
    try:
        deployment = SilentNetworkDeployment(working_dir=".")
        success = deployment.run_deployment()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
