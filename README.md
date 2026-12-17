Markdown
# WiFi Export Lab

An educational and training toolset for **Windows** built with **Python**, a **Batch** launcher, and a **VBScript** background runner to enumerate saved **Wi-Fi** profiles, extract available key material, and export the results to an **Excel-compatible CSV** file when a designated marker file (`usb_ready.flag`) is detected in authorized lab or virtual machine (VM) environments.

---

## ⚠️ Disclaimer & Authorized Use Only

This project is created strictly for **educational, academic, and authorized lab training purposes** (such as testing inside isolated VMs or systems you own and have explicit permission to assess). Do **not** run this tool against unauthorized systems, networks, or devices. You are solely responsible for complying with applicable laws, institutional policies, and ethical guidelines.

---

## Project Structure (`WiFi_Export_Lab`)

```text
WiFi_Export_Lab/
├── export_wifi.bat     # Batch launcher that runs the Python script via pythonw.exe (or python.exe)
├── export_wifi.py      # Core Python script that locates the target folder, queries Wi-Fi profiles, and writes CSV
├── run_hidden.vbs      # VBScript wrapper that launches the batch file without showing a console window
├── usb_ready.flag      # Marker file (0 bytes) indicating the target lab folder/drive is ready
└── wifi_profiles.csv   # Generated CSV output (UTF-8 with BOM) formatted for Excel
Requirements
Operating System: Windows (tested in lab/VM environments with WLAN support).

Python Runtime: Python 3.x installed on the target machine, with pythonw.exe (preferred for windowless execution) and/or python.exe available in PATH or configured in export_wifi.bat.

Permissions: Standard user permissions may show limited or N/A keys depending on Windows policy and profile security settings; running with appropriate lab privileges may be required to read certain stored keys.

Spreadsheet Software (Optional): Microsoft Excel or any UTF-8-aware spreadsheet/text editor to view wifi_profiles.csv.

How It Works
Marker Detection (usb_ready.flag): export_wifi.py searches candidate paths (the script directory, current working directory, and available drive letters with WiFi_Export_Lab or drive root) for usb_ready.flag so drive letter changes (such as D: vs. G:) do not break execution.

Profile Enumeration: Uses netsh wlan show profiles via subprocess to collect saved Wi-Fi profile names.

XML Key Extraction: Exports each profile temporarily (key=clear) into a temporary directory, parses the XML structure for key material, falls back to N/A when unavailable, and cleans up temporary files.

CSV Generation (Overwrite Mode): Opens wifi_profiles.csv in write mode (w) using utf-8-sig (UTF-8 with BOM), replacing previous contents on each run and keeping SSID and Password cleanly separated in Excel.

Hidden Execution (run_hidden.vbs): Invokes the batch launcher with window style 0 (SW_HIDE) through WScript.Shell so no console window flashes on screen.

Usage Guide
1. Prepare the Folder & Marker File
Place export_wifi.py, export_wifi.bat, and run_hidden.vbs inside your lab folder (for example, WiFi_Export_Lab on a VM or removable lab drive).

Ensure an empty marker file named usb_ready.flag exists in the target folder. If usb_ready.flag is missing, export_wifi.py exits safely without writing output.

2. Verify Paths in export_wifi.bat and run_hidden.vbs
Confirm export_wifi.bat points to your export_wifi.py path (or uses %~dp0export_wifi.py when kept in the same folder) and invokes pythonw.exe when available.

Confirm run_hidden.vbs references the exact batch filename in the same folder and is saved with ANSI or UTF-8 encoding.

3. Run the Tool
Hidden execution (no CMD window): Double-click run_hidden.vbs or run:

DOS
wscript.exe "path\to\WiFi_Export_Lab\run_hidden.vbs"
Direct batch execution (useful for debugging): Run export_wifi.bat from Command Prompt or File Explorer:

DOS
export_wifi.bat
4. Inspect the Output (wifi_profiles.csv)
Close any previously open copy of wifi_profiles.csv in Excel before running the script so the file can be overwritten cleanly.

Open wifi_profiles.csv in Excel to verify the SSID and Password columns and ensure non-ASCII characters render properly.

Troubleshooting
No console window appears with run_hidden.vbs, or it fails to run: Verify the target .bat filename inside run_hidden.vbs, ensure there is no double extension such as .vbs.txt, and check whether endpoint security/antivirus in your VM blocked wscript.exe.

Password shows N/A: The profile may be an open network, lack a stored key, or require higher privileges on the test system.

Drive letter changes across VMs or USB ports: Keep usb_ready.flag inside the target folder and ensure find_target_folder() scans available drives and candidate folders rather than hardcoding a single drive letter.

CSV does not update: Make sure wifi_profiles.csv is not locked open by another application and that usb_ready.flag is present.

Defensive Controls & Security Monitoring
From a defensive and blue-team perspective, scenarios involving credential access and export to removable media highlight several essential controls:

Removable Media Control: Enforce USB/removable storage policies and device allowlisting.

Script & Execution Controls: Restrict unauthorized script execution (AppLocker, WDAC, and monitoring wscript.exe / cmd.exe / powershell.exe child processes).

Credential & Data Protection: Protect sensitive files and credentials at rest and in transit, and apply least-privilege access controls.

Logging & Detection: Monitor security event logs and endpoint telemetry (EDR/SIEM) for suspicious network configuration queries and external file writes.