# LAN Connector

A Python-based tool to scan local networks and report device information to a chatbot endpoint.

## Features

- Discovers all active devices on the local network
- Collects device information including IP, MAC address, and vendor
- Performs basic port scanning
- Sends results to a specified chatbot endpoint
- Saves scan results to a local JSON file

## Prerequisites

- Python 3.6 or higher
- Administrator/root privileges (for certain network scans)
- Internet connection (for downloading dependencies)
- pip (Python package installer)

## Dependencies

The following Python packages are required and will be installed automatically:

- `requests` - For making HTTP requests to the chatbot endpoint
- `python-nmap` - For network scanning and device discovery
- `netifaces` - For getting network interface information
- `scapy` - For advanced network packet manipulation
- `setuptools` - For package management

## Installation Guide

### Windows

1. **Install Python**
   - Download Python 3.6 or higher from [python.org](https://www.python.org/downloads/)
   - During installation, make sure to check "Add Python to PATH"
   - Verify installation by opening Command Prompt and running:
     ```bash
     python --version
     pip --version
     ```

2. **Install Dependencies**
   Open Command Prompt as Administrator and run:
   ```bash
   # Install required packages
   pip install requests python-nmap netifaces scapy setuptools
   
   # If you encounter any permission issues, try:
   pip install --user requests python-nmap netifaces scapy setuptools
   ```

3. **Install Nmap (Required for Network Scanning)**
   - Download Nmap from [nmap.org](https://nmap.org/download.html)
   - Run the installer with default settings
   - Add Nmap to your system PATH
   - Verify installation by running in Command Prompt:
     ```bash
     nmap --version
     ```

### Linux (Ubuntu/Debian)

```bash
# Update package list
sudo apt update

# Install Python and pip
sudo apt install python3 python3-pip

# Install Nmap
sudo apt install nmap

# Install Python dependencies
pip3 install requests python-nmap netifaces scapy setuptools
```

### MacOS

```bash
# Install Homebrew if not already installed
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python and Nmap
brew install python nmap

# Install Python dependencies
pip3 install requests python-nmap netifaces scapy setuptools
```

## Usage Guide

1. **Configure the Script**
   - Open `lan_connector.py` in a text editor
   - Locate the `main()` function at the bottom of the file
   - Update the `chatbot_url` if different from the default:
     ```python
     chatbot_url = "http://156.67.110.254:8001/"  # Update this if your chatbot URL is different
     ```
   - Save the file

2. **Running the Script**
   - Open a terminal/command prompt
   - Navigate to the script directory:
     ```bash
     cd path/to/LANConnector
     ```
   - Run the script:
     ```bash
     # Windows
     python lan_connector.py
     
     # Linux/MacOS
     python3 lan_connector.py
     ```
   - On first run, you might be prompted to allow network access (Windows Firewall)

3. **Understanding the Output**
   - The script will display a summary of found devices
   - Detailed results are saved to `scan_results.json`
   - The same data is sent to your chatbot endpoint

4. **Troubleshooting**
   - If you get permission errors, try running as administrator/root
   - For network-related errors, ensure your firewall allows Python to access the network
   - Check that Nmap is properly installed and in your system PATH
   - Save the results to `scan_results.json`

## Output Format

The script generates a JSON file with the following structure:

```json
{
  "timestamp": "2025-11-17T13:30:00.123456",
  "local_ip": "192.168.1.100",
  "gateway": "192.168.1.1",
  "system": {
    "system": "Windows",
    "node": "DESKTOP-ABC123",
    "release": "10",
    "version": "10.0.19041",
    "machine": "AMD64",
    "processor": "Intel64 Family 6 Model 158 Stepping 10, GenuineIntel"
  },
  "network_devices": [
    {
      "ip": "192.168.1.1",
      "hostname": "router.local",
      "status": "up",
      "mac": "00:11:22:33:44:55",
      "vendor": "TP-Link Technologies",
      "open_ports": [
        {
          "port": 80,
          "service": "http"
        },
        {
          "port": 443,
          "service": "https"
        }
      ]
    }
  ]
}
```

## Note on Network Scanning

- The script requires root/administrator privileges for certain types of scans
- Some network devices may block ICMP or ARP requests
- The accuracy of device detection depends on network configuration and permissions

## License

This project is open source and available under the MIT License.
