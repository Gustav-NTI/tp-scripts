"""
Module: config_generator.py
Purpose: Generate network configuration files from templates

This module handles:
- Loading configuration templates
- Substituting network parameters into templates
- Generating deployment-ready configuration files
- Validating generated configurations

Classes:
    ConfigGenerator: Main class for configuration generation

Functions:
    generate_router_config(): Create Cisco router configuration
    generate_dhcp_config(): Create DHCP server configuration
    generate_pc_config(): Create client PC network configuration
"""

import os
from datetime import datetime
from typing import Dict, Optional


class ConfigGenerator:
    """
    Generates network device configurations from templates.
    
    Attributes:
        template_dir (str): Directory containing template files
        output_dir (str): Directory for generated configuration files
        generated_files (list): List of files created by this generator
    """
    
    def __init__(self, template_dir: str = ".", output_dir: str = "."):
        """
        Initialize ConfigGenerator.
        
        Args:
            template_dir: Path to directory containing template files
            output_dir: Path to directory where configs will be saved
        """
        self.template_dir = template_dir
        self.output_dir = output_dir
        self.generated_files = []
        
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def load_template(self, template_name: str) -> str:
        """
        Load a configuration template file.
        
        Args:
            template_name: Name of template file (e.g., 'cisco_router_template.txt')
        
        Returns:
            str: Template content as string
        
        Raises:
            FileNotFoundError: If template file doesn't exist
        """
        template_path = os.path.join(self.template_dir, template_name)
        
        if not os.path.exists(template_path):
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        with open(template_path, 'r') as f:
            return f.read()
    
    def generate_router_config(self, params: Dict[str, str], 
                              output_file: str = "router_config.txt") -> str:
        """
        Generate Cisco router configuration.
        
        Args:
            params: Dictionary with keys:
                - router_name: Name of the router
                - interface_0: Name of first interface (e.g., fa0/0, eth0, Gi0/1)
                - interface_1: Name of second interface (e.g., fa0/1, eth1, Gi0/2)
                - eth0_ip: IP address for interface 0
                - eth0_mask: Netmask for interface 0
                - eth1_ip: IP address for interface 1
                - eth1_mask: Netmask for interface 1
                - dhcp_helper_ip: IP of DHCP server for helper
            output_file: Name of output file
        
        Returns:
            str: Full path to generated configuration file
        """
        template = self.load_template('cisco_router_template.txt')
        
        # Generate config with timestamps and parameter substitution
        config = f"! Auto-generated configuration\n"
        config += f"! Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        config += f"! Parameters:\n"
        config += f"!  - Router: {params.get('router_name', 'CISCO-ROUTER-1')}\n"
        config += f"!  - {params.get('interface_0', 'fa0/0')}: {params.get('eth0_ip')}/{params.get('eth0_mask')}\n"
        config += f"!  - {params.get('interface_1', 'fa0/1')}: {params.get('eth1_ip')}/{params.get('eth1_mask')}\n"
        config += f"!  - DHCP Helper: {params.get('dhcp_helper_ip')}\n"
        config += "!\n"
        
        # Substitute template variables
        config += template.format(
            router_name=params.get('router_name', 'CISCO-ROUTER-1'),
            interface_0=params.get('interface_0', 'fa0/0'),
            interface_1=params.get('interface_1', 'fa0/1'),
            eth0_ip=params.get('eth0_ip', '192.168.1.1'),
            eth0_mask=params.get('eth0_mask', '255.255.255.0'),
            eth1_ip=params.get('eth1_ip', '192.168.2.1'),
            eth1_mask=params.get('eth1_mask', '255.255.255.0'),
            dhcp_helper_ip=params.get('dhcp_helper_ip', '192.168.1.10')
        )
        
        # Save to file
        output_path = os.path.join(self.output_dir, output_file)
        with open(output_path, 'w') as f:
            f.write(config)
        
        self.generated_files.append(output_path)
        return output_path
    
    def generate_dhcp_config(self, params: Dict[str, str],
                            output_file: str = "dhcp_config.txt") -> str:
        """
        Generate DHCP server configuration.
        
        Args:
            params: Dictionary with keys:
                - server_name: Name of DHCP server
                - static_ip: Server's static IP address
                - pool_start: First IP in DHCP pool
                - pool_end: Last IP in DHCP pool
                - gateway: Default gateway IP
                - lease_time: DHCP lease time in seconds
                - dns_primary: Primary DNS server IP
                - dns_secondary: Secondary DNS server IP
                - domain_name: Domain name for clients (optional)
            output_file: Name of output file
        
        Returns:
            str: Full path to generated configuration file
        """
        template = self.load_template('dhcp_server_template.txt')
        
        # Calculate pool size
        pool_start_parts = params.get('pool_start', '192.168.2.100').split('.')
        pool_end_parts = params.get('pool_end', '192.168.2.200').split('.')
        pool_size = int(pool_end_parts[3]) - int(pool_start_parts[3]) + 1
        
        # Generate config with timestamps and parameter substitution
        config = f"# Auto-generated DHCP configuration\n"
        config += f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        config += f"# Parameters:\n"
        config += f"#  - Server: {params.get('server_name', 'DHCP-SERVER-1')}\n"
        config += f"#  - Static IP: {params.get('static_ip', '192.168.1.10')}\n"
        config += f"#  - DHCP Pool: {params.get('pool_start', '192.168.2.100')} - {params.get('pool_end', '192.168.2.200')} ({pool_size} addresses)\n"
        config += f"#  - Gateway: {params.get('gateway', '192.168.2.1')}\n"
        config += f"#  - Lease Time: {params.get('lease_time', '86400')} seconds\n"
        config += "#\n"
        
        # Substitute template variables
        config += template.format(
            server_name=params.get('server_name', 'DHCP-SERVER-1'),
            static_ip=params.get('static_ip', '192.168.1.10'),
            pool_start=params.get('pool_start', '192.168.2.100'),
            pool_end=params.get('pool_end', '192.168.2.200'),
            pool_size=pool_size,
            gateway=params.get('gateway', '192.168.2.1'),
            lease_time=params.get('lease_time', '86400'),
            dns_primary=params.get('dns_primary', '8.8.8.8'),
            dns_secondary=params.get('dns_secondary', '8.8.4.4'),
            domain_name=params.get('domain_name', 'lab.local')
        )
        
        # Save to file
        output_path = os.path.join(self.output_dir, output_file)
        with open(output_path, 'w') as f:
            f.write(config)
        
        self.generated_files.append(output_path)
        return output_path
    
    def generate_pc_config(self, pc_name: str,
                          output_file: str = "pc_network_config.txt") -> str:
        """
        Generate client PC network configuration.
        
        Args:
            pc_name: Name of the PC
            output_file: Name of output file
        
        Returns:
            str: Full path to generated configuration file
        """
        template = self.load_template('pc_network_template.txt')
        
        # Generate config with timestamps and parameter substitution
        config = f"# Auto-generated PC network configuration\n"
        config += f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        config += f"# PC Name: {pc_name}\n"
        config += "#\n"
        config += "# This configuration enables DHCP on eth0 for automatic IP assignment\n"
        config += "#\n"
        
        # Substitute template variables
        config += template.format(pc_name=pc_name)
        
        # Save to file
        output_path = os.path.join(self.output_dir, output_file)
        with open(output_path, 'w') as f:
            f.write(config)
        
        self.generated_files.append(output_path)
        return output_path
    
    def get_generated_files(self) -> list:
        """
        Get list of all files generated by this instance.
        
        Returns:
            list: List of file paths generated
        """
        return self.generated_files.copy()
    
    def validate_config_file(self, filepath: str) -> tuple[bool, str]:
        """
        Validate that a configuration file was created successfully.
        
        Args:
            filepath: Path to configuration file
        
        Returns:
            tuple: (is_valid, message) where is_valid is True if file exists and is not empty
        """
        if not os.path.exists(filepath):
            return False, f"File not found: {filepath}"
        
        file_size = os.path.getsize(filepath)
        if file_size == 0:
            return False, f"File is empty: {filepath}"
        
        return True, f"Configuration file valid ({file_size} bytes): {filepath}"


def create_default_config_generator(working_dir: str = ".") -> ConfigGenerator:
    """
    Create a ConfigGenerator with default paths.
    
    Args:
        working_dir: Base working directory
    
    Returns:
        ConfigGenerator: Configured generator instance
    """
    generator = ConfigGenerator(
        template_dir=working_dir,
        output_dir=os.path.join(working_dir, "config_output")
    )
    return generator


# Example usage and documentation
if __name__ == "__main__":
    print("Configuration Generator Module")
    print("=" * 50)
    print()
    print("Usage Example:")
    print()
    print("  from config_generator import ConfigGenerator")
    print()
    print("  # Create generator")
    print("  gen = ConfigGenerator()")
    print()
    print("  # Define network parameters")
    print("  router_params = {")
    print("      'router_name': 'CISCO-ROUTER-1',")
    print("      'eth0_ip': '192.168.1.1',")
    print("      'eth0_mask': '255.255.255.0',")
    print("      'eth1_ip': '192.168.2.1',")
    print("      'eth1_mask': '255.255.255.0',")
    print("      'dhcp_helper_ip': '192.168.1.10'")
    print("  }")
    print()
    print("  # Generate router config")
    print("  config_file = gen.generate_router_config(router_params)")
    print("  print(f'Generated: {config_file}')")
    print()
    print("  # Generate DHCP config")
    print("  dhcp_params = {")
    print("      'server_name': 'DHCP-SERVER-1',")
    print("      'static_ip': '192.168.1.10',")
    print("      'pool_start': '192.168.2.100',")
    print("      'pool_end': '192.168.2.200',")
    print("      'gateway': '192.168.2.1',")
    print("      'lease_time': '86400'")
    print("  }")
    print("  dhcp_file = gen.generate_dhcp_config(dhcp_params)")
    print()
    print("  # Generate PC config")
    print("  pc_file = gen.generate_pc_config('PC-01')")
    print()
    print("  # View all generated files")
    print("  print(gen.get_generated_files())")
