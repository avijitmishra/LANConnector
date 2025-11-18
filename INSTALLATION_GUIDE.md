# LAN Connector - Installation and Usage Guide

## Overview
This guide provides step-by-step instructions for installing and configuring the LAN Connector tool on a local network to monitor and scan the device at 192.168.1.167.

## Prerequisites
- Windows/Linux/macOS operating system
- Python 3.7 or higher
- Administrator/root privileges (for Nmap installation)
- Network access to 192.168.1.167

## Installation Steps

### 1. Install Required Dependencies

#### Windows Installation Guide

1. **Install Python**
   - Open a web browser and go to [python.org/downloads](https://www.python.org/downloads/)
   - Click the yellow "Download Python" button (it will automatically select the correct version for Windows)
   - Run the downloaded installer (e.g., `python-3.11.0-amd64.exe`)
   - **Important**: On the first screen, check the box that says "Add Python to PATH"
   - Click "Install Now" and wait for the installation to complete
   - Verify the installation by opening a new Command Prompt and running:
     ```powershell
     python --version
     pip --version
     ```

2. **Install Nmap**
   - Download the Windows installer from [nmap.org/download.html](https://nmap.org/download.html)
   - Run the installer (e.g., `nmap-7.94-setup.exe`)
   - Accept the license agreement
   - On the "Choose Components" screen, ensure these are checked:
     - Nmap core files
     - Register Nmap Path
     - Npcap (required for packet capture)
   - Complete the installation with default settings
   - Verify installation by opening a new Command Prompt and running:
     ```powershell
     nmap --version
     ```

3. **Install Python Dependencies**
   Open Command Prompt as Administrator and run:
   ```powershell
   # Upgrade pip to the latest version
   python -m pip install --upgrade pip
   
   # Install required packages
   pip install python-nmap netifaces requests
   
   # Verify installations
   pip list | findstr "python-nmap netifaces requests"
   ```

4. **Download the LAN Connector**
   ```powershell
   # Create a directory for the project
   mkdir C:\LANConnector
   cd C:\LANConnector
   
   # Download the script (replace with actual URL)
   curl -O https://your-repository/lan_connector.py
   ```

5. **Run the Scanner**
   ```powershell
   # Navigate to the script directory
   cd C:\LANConnector
   
   # Run with default settings (will scan 192.168.1.167)
   python lan_connector.py
   
   # Or specify a different IP
   # python lan_connector.py --target-ip 192.168.1.100
   ```

#### Linux (Debian/Ubuntu):
```bash
# Update package list
sudo apt update

# Install Python and pip
sudo apt install -y python3 python3-pip

# Install Nmap and other dependencies
sudo apt install -y nmap

# Install Python dependencies
pip3 install python-nmap netifaces requests
```

#### macOS:
```bash
# Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python and Nmap
brew install python3 nmap

# Install Python dependencies
pip3 install python-nmap netifaces requests
```

### 2. Download the LAN Connector

1. Create a directory for the LAN Connector:
   ```bash
   mkdir -p ~/lan-connector
   cd ~/lan-connector
   ```

2. Download the required files:
   ```bash
   # Download the main script
   curl -O https://raw.githubusercontent.com/your-repo/lan-connector/main/lan_connector.py
   
   # (Optional) Download requirements.txt if available
   curl -O https://raw.githubusercontent.com/your-repo/lan-connector/main/requirements.txt
   ```

### 3. Configuration

#### Chatbot Server URL
By default, the tool sends data to `http://156.67.110.254:8001`. If you need to change this, you can:

1. Edit the default URL in `lan_connector.py` (look for `default='http://156.67.110.254:8001'`)
2. Or specify it when running the script using the `--chatbot-url` parameter

#### Target IP
The default target IP is already set to `192.168.1.167`. You can change this by:
- Using the `--target-ip` parameter when running the script
- Or modifying the default value in the script

### 4. Running the LAN Connector

#### Basic Usage
```bash
python3 lan_connector.py
```

#### Advanced Options
```bash
# Specify a different target IP
python3 lan_connector.py --target-ip 192.168.1.167

# Use a different chatbot server
python3 lan_connector.py --chatbot-url http://156.67.110.254:8001

# Enable debug logging
python3 lan_connector.py --log-level DEBUG
```

### 5. Verifying the Installation

1. Run a test scan:
   ```bash
   python3 lan_connector.py --target-ip 192.168.1.167
   ```

2. Check the output for success messages:
   ```
   INFO: Starting scan of 192.168.1.167
   INFO: Successfully scanned 192.168.1.167
   INFO: Sending results to chatbot...
   INFO: Results sent to chatbot successfully
   ```

3. Verify the results file was created:
   ```
   scan_results_192-168-1-167_TIMESTAMP.json
   ```

### 6. Setting Up as a Scheduled Task (Optional)

#### Windows:
1. Open Task Scheduler
2. Create a new task
3. Set trigger to "At log on" or "Daily"
4. Action: Start a program
   - Program/script: `pythonw.exe`
   - Arguments: `"C:\path\to\lan_connector.py" --target-ip 192.168.1.167`

#### Linux/macOS:
Add to crontab to run every hour:
```bash
(crontab -l 2>/dev/null; echo "0 * * * * cd /path/to/lan-connector && /usr/bin/python3 lan_connector.py --target-ip 192.168.1.167 >> /var/log/lan-connector.log 2>&1") | crontab -
```

## Troubleshooting

### Common Issues

1. **Nmap not found**
   - Ensure Nmap is installed and added to system PATH
   - On Windows, try reinstalling Nmap with "Add to PATH" option enabled

2. **Permission Denied**
   - On Linux/macOS, use `sudo` for Nmap installation
   - Ensure the script has write permissions in the current directory

3. **Connection Refused**
   - Verify the target IP (192.168.1.167) is reachable
   - Check if the chatbot server is running and accessible

### Logs
- Check `lan_connector.log` in the script directory for detailed error messages
- Enable debug logging with `--log-level DEBUG` for more verbose output

## Security Considerations

1. **Network Access**
   - The tool requires network access to the target IP and chatbot server
   - Ensure firewall rules allow outbound connections to the chatbot server

2. **Credentials**
   - If your chatbot server requires authentication, update the `ChatbotAPI` class to include credentials

3. **Sensitive Data**
   - The tool collects network information; ensure this data is handled according to your organization's security policies


