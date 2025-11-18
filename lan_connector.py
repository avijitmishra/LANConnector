#!/usr/bin/env python3
"""
LAN Data Gateway Connector

This script connects to the LAN Data Gateway at 192.168.1.167:8501 to collect
and forward network data to a central monitoring system.

import json
import logging
import sys
import os
import argparse
from datetime import datetime
from typing import Dict, Any, Optional
from requests.auth import HTTPBasicAuth
import requests
from urllib.parse import urljoin

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('lan_connector.log')
    ]
)
logger = logging.getLogger(__name__)

class ChatbotAPI:
    """Handles all API communications with the chatbot server"""
    
    def __init__(self, base_url: str = "http://156.67.110.254:8001"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'LANConnector/1.0',
            'Accept': 'application/json'
        })
        self.timeout = 10  # seconds
    
    def send_scan_results(self, scan_data: Dict[str, Any]) -> bool:
        """
        Send scan results to the chatbot API
        
        Endpoint: POST /api/scan/results
        
        Request Body:
        {
            "timestamp": "2025-11-17T13:30:00.123456",
            "scanner_info": {
                "name": "LANConnector",
                "version": "1.0.0"
            },
            "network_info": {
                "local_ip": "192.168.1.100",
                "gateway": "192.168.1.1",
                "subnet": "192.168.1.0/24"
            },
            "devices": [
                {
                    "ip": "192.168.1.1",
                    "hostname": "router.local",
                    "status": "up",
                    "mac": "00:11:22:33:44:55",
                    "vendor": "Vendor Name",
                    "open_ports": [
                        {"port": 80, "service": "http"},
                        {"port": 443, "service": "https"}
                    ],
                    "last_seen": "2025-11-17T13:30:00.123456"
                }
            ]
        }
        
        Response:
        {
            "success": true,
            "message": "Scan results received",
            "scan_id": "unique-scan-id-12345"
        }
        """
        endpoint = f"{self.base_url}/api/scan/results"
        try:
            response = self.session.post(
                endpoint,
                json=scan_data,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error sending data to chatbot: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"Response: {e.response.text}")
            return {"success": False, "error": str(e)}
    
    def get_scan_status(self, scan_id: str) -> Dict[str, Any]:
        """
        Get the status of a previous scan
        
        Endpoint: GET /api/scan/status/{scan_id}
        """
        endpoint = f"{self.base_url}/api/scan/status/{scan_id}"
        try:
            response = self.session.get(endpoint, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting scan status: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def health_check(self) -> bool:
        """Check if the chatbot API is reachable"""
        try:
            response = self.session.get(
                f"{self.base_url}/api/health",
                timeout=5
            )
            return response.status_code == 200
        except:
            return False

class LANConnector:
    def __init__(self, chatbot_url: str, target_ip: str = '192.168.1.167'):
        """
        Initialize the LAN Connector
        
        Args:
            chatbot_url: Base URL of the chatbot server
            target_ip: Specific IP address to scan (default: 192.168.1.167)
        """
        self.chatbot_api = ChatbotAPI(chatbot_url)
        self.target_ip = target_ip
        self.scan_results = {
            "timestamp": "",
            "local_ip": "",
            "gateway": "",
            "target_device": None,
            "scan_status": "pending"
        }
        logger.info(f"Initialized LANConnector with network: {network_prefix or 'auto-detect'}")

    def get_local_network_info(self):
        """Get local network information"""
        try:
            # Get default gateway
            gateways = netifaces.gateways()
            if 'default' in gateways and netifaces.AF_INET in gateways['default']:
                default_gateway = gateways['default'][netifaces.AF_INET][0]
                self.scan_results["gateway"] = default_gateway
                
                # Get local IP
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                try:
                    s.connect((default_gateway, 0))
                    local_ip = s.getsockname()[0]
                    self.scan_results["local_ip"] = local_ip
                    
                    # Update network prefix based on local IP
                    self.network_prefix = ".".join(local_ip.split('.')[:-1]) + "."
                except Exception as e:
                    logger.warning(f"Could not determine local IP: {str(e)}")
                finally:
                    s.close()
            else:
                logger.warning("Could not determine default gateway")
                
        except Exception as e:
            logger.error(f"Error getting network info: {str(e)}")
            # Continue even if network info can't be determined

    def scan_single_device(self):
        """Scan a specific IP address for details"""
        logger.info(f"Scanning target IP: {self.target_ip}")
        nm = nmap.PortScanner()
        
        try:
            # First do a ping scan to check if host is up
            logger.debug(f"Ping scanning {self.target_ip}...")
            nm.scan(hosts=self.target_ip, arguments='-sn')
            
            if self.target_ip not in nm.all_hosts() or nm[self.target_ip].state()["status"]["state"] != "up":
                self.scan_results["target_device"] = {
                    "ip": self.target_ip,
                    "status": "down",
                    "last_checked": datetime.now().isoformat()
                }
                logger.warning(f"Target {self.target_ip} is not responding to ping")
                return
            
            # Host is up, perform a more detailed scan
            logger.debug(f"Performing detailed scan on {self.target_ip}...")
            nm.scan(hosts=self.target_ip, arguments='-sV -T4')
            
            # Get host information
            host_info = {
                "ip": self.target_ip,
                "hostname": socket.getfqdn(self.target_ip),
                "status": "up",
                "mac": "",
                "vendor": "",
                "last_seen": datetime.now().isoformat()
            }
            
            # Get MAC and vendor if available
            if 'mac' in nm[self.target_ip]['addresses']:
                host_info["mac"] = nm[self.target_ip]['addresses'].get('mac', '')
                
            if 'vendor' in nm[self.target_ip] and nm[self.target_ip]['vendor']:
                host_info["vendor"] = list(nm[self.target_ip]['vendor'].values())[0]
            
            # Get open ports and services
            open_ports = []
            for proto in nm[self.target_ip].all_protocols():
                ports = nm[self.target_ip][proto].keys()
                for port in ports:
                    if nm[self.target_ip][proto][port]['state'] == 'open':
                        port_info = {
                            "port": port,
                            "protocol": proto,
                            "service": nm[self.target_ip][proto][port].get('name', 'unknown'),
                            "version": nm[self.target_ip][proto][port].get('version', '')
                        }
                        open_ports.append(port_info)
            
            if open_ports:
                host_info["open_ports"] = open_ports
            
            self.scan_results["target_device"] = host_info
            logger.info(f"Successfully scanned {self.target_ip}")
            
        except Exception as e:
            logger.error(f"Error scanning {self.target_ip}: {str(e)}")
            self.scan_results["target_device"] = {
                "ip": self.target_ip,
                "status": "error",
                "error": str(e),
                "last_checked": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error scanning ports on {host}: {str(e)}")
    
    def get_system_info(self):
        """Get system information"""
        return {
            "system": platform.system(),
            "node": platform.node(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor()
        }
    
    def send_to_chatbot(self):
        """Send the scan results to the chatbot endpoint using the API client"""
        # Prepare the data in the expected format
        scan_data = {
            "timestamp": self.scan_results.get("timestamp"),
            "scanner_info": {
                "name": "LANConnector",
                "version": "1.0.0"
            },
            "network_info": {
                "local_ip": self.scan_results.get("local_ip"),
                "gateway": self.scan_results.get("gateway"),
                "subnet": f"{self.network_prefix}0/24" if hasattr(self, 'network_prefix') else "unknown"
            },
            "target_device": self.scan_results.get("target_device"),
            "scan_status": self.scan_results.get("scan_status", "completed"),
            "system_info": self.scan_results.get("system", {})
        }
        
        try:
            # Send the scan results
            response = self.chatbot_api.send_scan_results(scan_data)
            
            if response and response.get("success"):
                logger.info(f"Successfully sent data to {self.chatbot_api.base_url}")
                if "scan_id" in response:
                    logger.debug(f"Scan ID: {response['scan_id']}")
                return True
            else:
                error = response.get('error', 'Unknown error') if response else 'No response from server'
                logger.error(f"Failed to send data to chatbot: {error}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending data to chatbot: {str(e)}")
            return False
    
    def run_scan(self):
        """Run the scan on the target IP and return results"""
        logger.info(f"Starting scan of {self.target_ip}")
        self.scan_results["timestamp"] = datetime.now().isoformat()
        
        try:
            # Get network information
            self.get_local_network_info()
            
            # Scan the target IP
            self.scan_single_device()
            
            # Add system information
            self.scan_results["system"] = self.get_system_info()
            
            # Send results to chatbot
            logger.info("Sending results to chatbot...")
            if self.send_to_chatbot():
                logger.info("Results sent to chatbot successfully")
            else:
                logger.warning("Failed to send results to chatbot")
            
            return self.scan_results
            
        except Exception as e:
            error_msg = f"Error during scan: {str(e)}"
            logger.error(error_msg, exc_info=True)
            self.scan_results["error"] = error_msg
            self.scan_results["scan_status"] = "failed"
            return self.scan_results


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='LAN Network Scanner')
    parser.add_argument('--chatbot-url', 
                       default='http://156.67.110.254:8001',
                       help='URL of the chatbot server')
    parser.add_argument('--target-ip',
                       default='192.168.1.167',
                       help='Specific IP address to scan (default: 192.168.1.167)')
    parser.add_argument('--log-level',
                       default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                       help='Set the logging level')
    return parser.parse_args()

def main():
    # Parse command line arguments
    args = parse_arguments()
    
    # Set log level
    logger.setLevel(args.log_level)
    
    logger.info("=" * 50)
    logger.info("Starting LAN Connector")
    logger.info(f"Chatbot URL: {args.chatbot_url}")
    if args.scan_network:
        logger.info(f"Scanning network: {args.scan_network}")
    logger.info("-" * 50)
    
    try:
        # Initialize the scanner
        scanner = LANConnector(
            chatbot_url=args.chatbot_url,
            target_ip=args.target_ip
        )
        
        # Run the scan
        start_time = time.time()
        logger.info(f"Starting scan of target IP: {args.target_ip}...")
        
        results = scanner.run_scan()
        
        # Save results to a file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f'scan_results_{args.target_ip.replace(".", "-")}_{timestamp}.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Print summary
        elapsed = time.time() - start_time
        logger.info("-" * 50)
        logger.info(f"Scan completed in {elapsed:.2f} seconds")
        logger.info(f"Results saved to: {filename}")
        if results.get('target_device'):
            logger.info(f"Device found: {results['target_device'].get('ip')} ({results['target_device'].get('hostname', 'unknown')})")
            logger.info(f"Status: {results['target_device'].get('status', 'unknown')}")
        logger.info("=" * 50)
        
    except KeyboardInterrupt:
        logger.warning("\nScan interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Fatal error during scan: {str(e)}", exc_info=True)
        sys.exit(1)
    
    logger.info("LAN Connector finished successfully")


if __name__ == "__main__":
    main()
