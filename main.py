"""
Network Configuration Automation - Main Script WITH LOGGING

Purpose:
    Automate the configuration of a Cisco router and DHCP server
    to enable DHCP distribution across two separate networks via IP-helper.

Features:
    - Detailed logging with timestamps
    - Step-by-step progress tracking
    - Configuration generation from templates
    - Device deployment orchestration
    - Verification and reporting
    - Comprehensive error handling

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
    2. Router receives on fa0/1, forwards to DHCP server via ip-helper
    3. DHCP server responds with IP from pool
    4. Router forwards response back to client
    5. Client configures network interface with assigned IP

Usage:
    python main.py

Output:
    - Console: Detailed execution log
    - File: logs/deployment.log
    - Files: config_output/*.txt (generated configurations)

Author: Network Automation Lab
Date: 2026-01-16
"""

import sys
import os
import logging
from datetime import datetime
from typing import Dict, List, Tuple
from pathlib import Path

# Import custom modules
from config_generator import ConfigGenerator
from device_manager import CiscoRouter, DHCPServer, ClientPC, DeviceManager


# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

class LoggerSetup:
    """Setup and configure logging for the deployment process."""
    
    @staticmethod
    def setup_logging(log_dir: str = "logs") -> logging.Logger:
        """
        Configure logging to both file and console.
        
        Args:
            log_dir: Directory for log files
        
        Returns:
            logging.Logger: Configured logger instance
        """
        # Create log directory if it doesn't exist
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Create logger
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.DEBUG)
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)-8s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # File handler (DEBUG level - most detailed)
        log_file = os.path.join(log_dir, f"deployment_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)
        
        # Console handler (INFO level)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(detailed_formatter)
        logger.addHandler(console_handler)
        
        logger.info(f"Logging initialized - Log file: {log_file}")
        return logger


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
    ROUTER_INTERFACE_0 = "fa0/0"  # Connection to DHCP Server Network
    ROUTER_INTERFACE_1 = "fa0/1"  # Connection to Client PC Network
    
    # Router configuration
    ROUTER_NAME = "R1"
    ROUTER_ETH0_IP = "192.168.1.1"
    ROUTER_ETH0_MASK = "255.255.255.0"
    ROUTER_ETH1_IP = "192.168.2.1"
    ROUTER_ETH1_MASK = "255.255.255.0"
    ROUTER_DHCP_HELPER = "192.168.1.10"
    
    # DHCP Server configuration
    DHCP_SERVER_NAME = "d-dhcp-sr"
    DHCP_STATIC_IP = "192.168.1.10"
    DHCP_POOL_START = "192.168.2.100"
    DHCP_POOL_END = "192.168.2.200"
    DHCP_GATEWAY = "192.168.2.1"
    DHCP_LEASE_TIME = "86400"  # 24 hours
    DHCP_DNS_PRIMARY = "8.8.8.8"
    DHCP_DNS_SECONDARY = "8.8.4.4"
    
    # Client PCs
    CLIENT_PCS = [
        {"name": "DPC10", "mac": "00:11:22:33:44:55"},
        {"name": "DPC11", "mac": "00:11:22:33:44:66"},
        {"name": "DPC12", "mac": "00:11:22:33:44:77"},
    ]


# ============================================================================
# MAIN DEPLOYMENT CLASS
# ============================================================================

class NetworkDeployment:
    """
    Orchestrates the complete network deployment process.
    
    Handles:
    - Configuration generation
    - Device management
    - Deployment execution
    - Verification and reporting
    """
    
    def __init__(self, logger: logging.Logger, working_dir: str = "."):
        """
        Initialize deployment manager.
        
        Args:
            logger: Logger instance
            working_dir: Base working directory
        """
        self.logger = logger
        self.working_dir = working_dir
        self.start_time = datetime.now()
        
        # Initialize components
        self.config_gen = ConfigGenerator(
            template_dir=working_dir,
            output_dir=os.path.join(working_dir, "config_output")
        )
        self.device_manager = DeviceManager()
        
        self.logger.info("Deployment manager initialized")
    
    def log_section(self, title: str):
        """Log a section header."""
        self.logger.info("=" * 70)
        self.logger.info(f" {title}")
        self.logger.info("=" * 70)
    
    def step_1_initialize_devices(self) -> bool:
        """
        Step 1: Create and initialize network devices.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 1: INITIALIZE DEVICES")
        
        try:
            # Create router
            self.logger.info("Creating Cisco Router...")
            router = CiscoRouter(
                name=NetworkConfig.ROUTER_NAME,
                ip_address=NetworkConfig.ROUTER_ETH0_IP
            )
            self.device_manager.add_device(router)
            self.logger.info(f"  ✓ Router created: {NetworkConfig.ROUTER_NAME}")
            
            # Create DHCP server
            self.logger.info("Creating DHCP Server...")
            dhcp_server = DHCPServer(
                name=NetworkConfig.DHCP_SERVER_NAME,
                ip_address=NetworkConfig.DHCP_STATIC_IP
            )
            self.device_manager.add_device(dhcp_server)
            self.logger.info(f"  ✓ DHCP Server created: {NetworkConfig.DHCP_SERVER_NAME}")
            
            # Create client PCs
            self.logger.info("Creating Client PCs...")
            for pc_info in NetworkConfig.CLIENT_PCS:
                pc = ClientPC(name=pc_info["name"], mac_address=pc_info["mac"])
                self.device_manager.add_device(pc)
                self.logger.info(f"  ✓ Client PC created: {pc_info['name']} ({pc_info['mac']})")
            
            self.logger.info("Step 1 completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in Step 1: {e}", exc_info=True)
            return False
    
    def step_2_generate_configurations(self) -> bool:
        """
        Step 2: Generate configuration files from templates.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 2: GENERATE CONFIGURATIONS")
        
        try:
            # Generate router configuration
            self.logger.info("Generating Cisco Router configuration...")
            router_params = {
                'router_name': NetworkConfig.ROUTER_NAME,
                'interface_0': NetworkConfig.ROUTER_INTERFACE_0,
                'interface_1': NetworkConfig.ROUTER_INTERFACE_1,
                'eth0_ip': NetworkConfig.ROUTER_ETH0_IP,
                'eth0_mask': NetworkConfig.ROUTER_ETH0_MASK,
                'eth1_ip': NetworkConfig.ROUTER_ETH1_IP,
                'eth1_mask': NetworkConfig.ROUTER_ETH1_MASK,
                'dhcp_helper_ip': NetworkConfig.ROUTER_DHCP_HELPER
            }
            router_config_file = self.config_gen.generate_router_config(router_params)
            self.logger.info(f"  ✓ Router config generated: {router_config_file}")
            
            # Generate DHCP configuration
            self.logger.info("Generating DHCP Server configuration...")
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
            dhcp_config_file = self.config_gen.generate_dhcp_config(dhcp_params)
            self.logger.info(f"  ✓ DHCP config generated: {dhcp_config_file}")
            
            # Generate PC configurations
            self.logger.info("Generating Client PC configurations...")
            for pc_info in NetworkConfig.CLIENT_PCS:
                pc_config_file = self.config_gen.generate_pc_config(pc_info['name'], output_file=f"pc_{pc_info['name'].lower()}.txt")
                self.logger.info(f"  ✓ PC config generated: {pc_config_file}")
            
            self.logger.info("Step 2 completed successfully")
            self.logger.debug(f"Generated files: {self.config_gen.get_generated_files()}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error in Step 2: {e}", exc_info=True)
            return False
    
    def step_3_connect_devices(self) -> bool:
        """
        Step 3: Establish connections to all devices.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 3: CONNECT TO DEVICES")
        
        try:
            self.logger.info("Connecting to all devices...")
            connection_results = self.device_manager.connect_all()
            
            all_connected = True
            for device_name, success in connection_results.items():
                if success:
                    self.logger.info(f"  ✓ Connected to {device_name}")
                else:
                    self.logger.warning(f"  ✗ Failed to connect to {device_name}")
                    all_connected = False
            
            if all_connected:
                self.logger.info("Step 3 completed successfully")
            else:
                self.logger.warning("Step 3 completed with warnings")
            
            return all_connected
            
        except Exception as e:
            self.logger.error(f"Error in Step 3: {e}", exc_info=True)
            return False
    
    def step_4_deploy_configurations(self) -> bool:
        """
        Step 4: Deploy configurations to devices.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 4: DEPLOY CONFIGURATIONS")
        
        try:
            # Deploy DHCP server configuration
            self.logger.info("Deploying DHCP Server configuration...")
            dhcp_server = self.device_manager.devices.get(NetworkConfig.DHCP_SERVER_NAME)
            
            if dhcp_server:
                config_file = os.path.join(self.working_dir, "config_output", "dhcp_config.txt")
                success = dhcp_server.deploy_config(config_file)
                if success:
                    self.logger.info(f"  ✓ DHCP Server configuration deployed")
                else:
                    self.logger.warning(f"  ✗ DHCP Server configuration deployment failed")
                    return False
            
            self.logger.info("Step 4 completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in Step 4: {e}", exc_info=True)
            return False
    
    def step_5_configure_router(self) -> bool:
        """
        Step 5: Configure router interfaces and ip-helper.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 5: CONFIGURE ROUTER")
        
        try:
            router = self.device_manager.devices.get(NetworkConfig.ROUTER_NAME)
            
            if not router:
                self.logger.error("Router not found in device manager")
                return False
            
            # Configure eth0
            self.logger.info(f"Configuring {NetworkConfig.ROUTER_NAME} eth0...")
            success = router.configure_interface(
                "eth0",
                NetworkConfig.ROUTER_ETH0_IP,
                NetworkConfig.ROUTER_ETH0_MASK
            )
            if success:
                self.logger.info(f"  ✓ eth0 configured: {NetworkConfig.ROUTER_ETH0_IP}/{NetworkConfig.ROUTER_ETH0_MASK}")
            else:
                self.logger.error("Failed to configure eth0")
                return False
            
            # Configure eth1
            self.logger.info(f"Configuring {NetworkConfig.ROUTER_NAME} eth1...")
            success = router.configure_interface(
                "eth1",
                NetworkConfig.ROUTER_ETH1_IP,
                NetworkConfig.ROUTER_ETH1_MASK
            )
            if success:
                self.logger.info(f"  ✓ eth1 configured: {NetworkConfig.ROUTER_ETH1_IP}/{NetworkConfig.ROUTER_ETH1_MASK}")
            else:
                self.logger.error("Failed to configure eth1")
                return False
            
            # Configure IP-helper
            self.logger.info(f"Configuring IP-helper on eth1...")
            success = router.configure_ip_helper(
                "eth1",
                NetworkConfig.ROUTER_DHCP_HELPER
            )
            if success:
                self.logger.info(f"  ✓ IP-helper configured: {NetworkConfig.ROUTER_DHCP_HELPER}")
            else:
                self.logger.error("Failed to configure IP-helper")
                return False
            
            self.logger.info("Step 5 completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error in Step 5: {e}", exc_info=True)
            return False
    
    def step_6_configure_clients(self) -> bool:
        """
        Step 6: Enable DHCP on client PCs.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 6: CONFIGURE CLIENT PCs")
        
        try:
            all_success = True
            
            for pc_info in NetworkConfig.CLIENT_PCS:
                pc_name = pc_info['name']
                pc = self.device_manager.devices.get(pc_name)
                
                if not pc:
                    self.logger.warning(f"PC {pc_name} not found")
                    continue
                
                self.logger.info(f"Configuring {pc_name}...")
                
                # Enable DHCP
                success = pc.enable_dhcp()
                if success:
                    self.logger.info(f"  ✓ DHCP enabled on {pc_name}")
                else:
                    self.logger.error(f"  ✗ Failed to enable DHCP on {pc_name}")
                    all_success = False
                    continue
                
                # Request IP
                assigned_ip = pc.request_ip()
                if assigned_ip:
                    self.logger.info(f"  ✓ {pc_name} assigned IP: {assigned_ip}")
                else:
                    self.logger.error(f"  ✗ Failed to obtain IP for {pc_name}")
                    all_success = False
            
            if all_success:
                self.logger.info("Step 6 completed successfully")
            else:
                self.logger.warning("Step 6 completed with errors")
            
            return all_success
            
        except Exception as e:
            self.logger.error(f"Error in Step 6: {e}", exc_info=True)
            return False
    
    def step_7_verify_deployment(self) -> bool:
        """
        Step 7: Verify all configurations and network connectivity.
        
        Returns:
            bool: True if all verifications pass
        """
        self.log_section("STEP 7: VERIFY DEPLOYMENT")
        
        try:
            self.logger.info("Verifying all devices...")
            verification_results = self.device_manager.verify_all()
            
            all_verified = True
            for device_name, result in verification_results.items():
                status = result.get('status', 'unknown')
                if status == 'verified':
                    self.logger.info(f"  ✓ {device_name} verification passed")
                else:
                    self.logger.warning(f"  ✗ {device_name} verification failed or incomplete")
                    all_verified = False
            
            if all_verified:
                self.logger.info("Step 7 completed successfully")
            else:
                self.logger.warning("Step 7 completed with warnings")
            
            return all_verified
            
        except Exception as e:
            self.logger.error(f"Error in Step 7: {e}", exc_info=True)
            return False
    
    def step_8_disconnect_devices(self) -> bool:
        """
        Step 8: Disconnect from all devices.
        
        Returns:
            bool: True if successful
        """
        self.log_section("STEP 8: DISCONNECT DEVICES")
        
        try:
            self.logger.info("Disconnecting from all devices...")
            disconnect_results = self.device_manager.disconnect_all()
            
            all_disconnected = True
            for device_name, success in disconnect_results.items():
                if success:
                    self.logger.info(f"  ✓ Disconnected from {device_name}")
                else:
                    self.logger.warning(f"  ✗ Failed to disconnect from {device_name}")
                    all_disconnected = False
            
            self.logger.info("Step 8 completed successfully")
            return all_disconnected
            
        except Exception as e:
            self.logger.error(f"Error in Step 8: {e}", exc_info=True)
            return False
    
    def generate_report(self) -> str:
        """
        Generate deployment summary report.
        
        Returns:
            str: Report text
        """
        elapsed_time = datetime.now() - self.start_time
        
        report = f"""
{'=' * 70}
 DEPLOYMENT SUMMARY REPORT
{'=' * 70}

Deployment Time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}
Elapsed Time: {elapsed_time.total_seconds():.2f} seconds

NETWORK CONFIGURATION:
  Network 1 (Server):
    - IP Range: 192.168.1.0/24
    - Router eth0: {NetworkConfig.ROUTER_ETH0_IP}
    - DHCP Server: {NetworkConfig.DHCP_STATIC_IP}
  
  Network 2 (Client):
    - IP Range: 192.168.2.0/24
    - Router eth1: {NetworkConfig.ROUTER_ETH1_IP}
    - DHCP Pool: {NetworkConfig.DHCP_POOL_START}-{NetworkConfig.DHCP_POOL_END}
  
  IP-Helper Configuration:
    - Router: {NetworkConfig.ROUTER_NAME}
    - DHCP Server: {NetworkConfig.ROUTER_DHCP_HELPER}

DEVICES:
  Router:
    - Name: {NetworkConfig.ROUTER_NAME}
    - Status: Configured
  
  DHCP Server:
    - Name: {NetworkConfig.DHCP_SERVER_NAME}
    - IP: {NetworkConfig.DHCP_STATIC_IP}
    - Status: Deployed
  
  Client PCs:
"""
        
        for pc_info in NetworkConfig.CLIENT_PCS:
            report += f"    - {pc_info['name']} ({pc_info['mac']})\n"
        
        report += f"""
GENERATED CONFIGURATION FILES:
"""
        for config_file in self.config_gen.get_generated_files():
            report += f"  - {config_file}\n"
        
        report += f"""
{'=' * 70}
 END OF REPORT
{'=' * 70}
"""
        return report
    
    def run_deployment(self) -> bool:
        """
        Execute complete deployment process.
        
        Returns:
            bool: True if all steps completed successfully
        """
        self.logger.info("=" * 70)
        self.logger.info(" NETWORK CONFIGURATION DEPLOYMENT - WITH LOGGING")
        self.logger.info("=" * 70)
        
        steps = [
            ("Initialize Devices", self.step_1_initialize_devices),
            ("Generate Configurations", self.step_2_generate_configurations),
            ("Connect to Devices", self.step_3_connect_devices),
            ("Deploy Configurations", self.step_4_deploy_configurations),
            ("Configure Router", self.step_5_configure_router),
            ("Configure Clients", self.step_6_configure_clients),
            ("Verify Deployment", self.step_7_verify_deployment),
            ("Disconnect Devices", self.step_8_disconnect_devices),
        ]
        
        step_results = {}
        
        for step_num, (step_name, step_func) in enumerate(steps, 1):
            self.logger.info(f"\n[Step {step_num}/{len(steps)}] {step_name}")
            success = step_func()
            step_results[step_name] = success
            
            if not success:
                self.logger.error(f"Step {step_num} failed. Continuing with next steps...")
        
        # Generate and log report
        report = self.generate_report()
        self.logger.info(report)
        
        # Summary
        self.logger.info("\nDEPLOYMENT SUMMARY:")
        for step_name, success in step_results.items():
            status = "✓ PASS" if success else "✗ FAIL"
            self.logger.info(f"  {status}: {step_name}")
        
        all_success = all(step_results.values())
        
        if all_success:
            self.logger.info("\n" + "=" * 70)
            self.logger.info(" DEPLOYMENT COMPLETED SUCCESSFULLY!")
            self.logger.info("=" * 70)
        else:
            self.logger.warning("\n" + "=" * 70)
            self.logger.warning(" DEPLOYMENT COMPLETED WITH ERRORS!")
            self.logger.warning("=" * 70)
        
        return all_success


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Main entry point for the deployment script.
    
    Execution Flow:
    1. Setup logging
    2. Initialize deployment manager
    3. Execute deployment steps
    4. Generate report
    5. Exit with appropriate status code
    """
    
    # Setup logging
    logger = LoggerSetup.setup_logging()
    
    try:
        # Initialize deployment
        deployment = NetworkDeployment(logger, working_dir=".")
        
        # Run deployment
        success = deployment.run_deployment()
        
        # Exit with appropriate code
        sys.exit(0 if success else 1)
        
    except Exception as e:
        logger.critical(f"Fatal error in main: {e}", exc_info=True)
        sys.exit(2)


if __name__ == "__main__":
    main()
