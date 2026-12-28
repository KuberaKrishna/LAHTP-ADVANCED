# Local Privilege Escalation Detection Tool (Windows 🪟) | PRESENTING MY LAHTP ADVANCED ASSIGNMENT - 2

## ⚠️ Disclaimer
* This toolkit is intended for educational purposes only. Do not use it against systems you do not own or do not have explicit permission to test.

## Table of contents
- 📜 [Tool Introduction](#tool-introduction)
- 🧰 [Requirements](#requirements)
- 👥 [Cloning](#cloning)
- ⚙️ [Setup](#setup)
    - [Command Prompt setup](#command-prompt-setup)
    - [PowerShell setup](#powershell-setup)
- 💡 [Usage](#usage)
- 🎨 [Rich colors](#rich-colors)
- ⛔️ [Limitations](#limitations)
- 👤 [User Privilege Analysis](#user-privilege-analysis)
- 📁 [File and Directory Permissions Analysis](#file-and-directory-permissions-analysis)
- 🔄 [Process Analysis](#process-analysis)
- 📖 [Registry Analysis](#registry-analysis)
- 📝 [Log Analysis](#log-analysis)
- 💯 [All Analysis](#all-analysis)


## Tool Introduction
* This tool runs a fast, general enumeration of your Windows system (user privileges, critical files and folders, processes running as 'SYSTEM', registry, and recent logs) so you can find escalation paths before an attacker does.
* It highlights potential privilege escalation paths from the logged-in user's account.
* It uses the Rich Python module to highlight important information, which makes the output easier to understand.

## Requirements
* Python 3.14 or higher.
* Python packages: `rich`(installed in Setup).
* Tested on: "Windows 11".

## Cloning
* Run `git clone https://github.com/KuberaKrishna/LAHTP-ADVANCED.git` to download the entire Advanced Project.
* To run this program, go to "ADV2": `cd LAHTP-ADVANCED/ADV2/windows`

## Setup
* You need to create a Python virtual environment to install the modules required to run the program.
### Command Prompt setup
* Paste the following commands into your "Command Prompt" to create a virtual environment and install the necessary modules:
```shell
python -m venv .venv
.venv\Scripts\activate.bat
pip install rich
```
* If `pip` is not working, use this instead: `python -m pip install rich`
* Use this command to deactivate the virtual environment (only when you want to exit):
```shell
.venv\Scripts\deactivate.bat
```
### PowerShell setup
* Paste the following commands into your "PowerShell" to create a virtual environment and install the necessary modules:
```shell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install rich
```
* If `pip` is not working, use this instead: `python -m pip install rich`
* If you see the error "Activate.ps1 cannot be loaded because running scripts is disabled on this system", run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.
* Use this command to deactivate the virtual environment (only when you want to exit):
```shell
deactivate
```

## Usage
* Run `python windows.py -h` to display the help menu.
* You can run one analysis at a time, or run all analyses using 'A' or 'ALL'.
* On screen, long results are truncated to 15 items. Use `-sF <output_file>` to save the complete output.
* `-sF` / `--save-file` overwrites an existing file without asking.
* `<ANALYSIS>` is case-insensitive: `USER` (`U`), `FILE` (`F`), `PROCESS` (`P`), `REGISTRY` (`R`), `LOG` (`L`), or `ALL` (`A`).
* **Syntax:** `python windows.py <ANALYSIS> [-sF output_file.txt]`.
* Run from a normal (non-elevated) terminal to see what a standard user can access. Running as Administrator changes the results.
* This tool is a starting point, not a complete audit. Don't rely on it alone.

* Output files may contain sensitive data. Restrict access, and delete the file when you're done:
    * For Command Prompt:
        ```shell
        icacls <output_file> /inheritance:r
        icacls <output_file> /grant:r "%USERNAME%:(M)"
        del <output_file>
        ```
    * For PowerShell:
        ```shell
        icacls <output_file> /inheritance:r
        icacls <output_file> /grant:r "$($env:USERNAME):(M)"
        del <output_file>
        ```

## Rich colors
* Colors used in the output:
    * Bold Red: Very important.
    * Red: Important, not working, errors.
    * Blue: Printing commands.
    * Yellow: Warnings.
    * Dark Orange: File/Folder name.
    * Light Orange: cmd.exe commands.
    * Magenta: Current logged-in user
    * Light Purple: All Groups.

## Limitations
* This tool does not check Kernel version and known local exploits.
* File permission checks cover only the Administrators group, the Users group and the current user.


## User Privilege Analysis
* This analyzes the current user's privileges and the user's current shell and lists all the local user accounts.
* It also checks whether the current user is in the Administrators group.

Example commands|Purpose
----------------|--------
`python windows.py USER`|This enumerates only users.
`python windows.py U -sF user_detect.txt`|This enumerates only users and saves the output to "user_detect.txt".

<img src="output-image/user_privilege_analysis.png" alt="User Privilege Analysis Output" width="800"><br />
* <i>This is an output image of the User Privilege Analysis result.</i>


## File and Directory Permissions Analysis
* Analyses 20+ files and folders, such as 'C:\Windows\System32\config\SAM', 'C:\Users\%username%\Desktop', 'C:\Windows\System32\Tasks','C:\Users\Administrator\Desktop', 'C:\xampp\htdocs' etc.
* If the current user has permission to read a file, its contents are displayed.
* If you see a repeated group name, it's usually not a true duplicate. `icacls` prints one line per access control entry (ACE), and the same group can have several ACEs with different rights or inheritance settings.
* Instead of searching through every file manually, you can simply run this program; it lists all file permissions, owners, and group details in a formatted way.

Example commands|Purpose
----------------|--------
`python windows.py FILE`|This enumerates file and directory permissions.
(recommended)`python windows.py F -sF file_dir_detect.txt`| This enumerates file and directory permissions and saves the output to "file_dir_detect.txt".

<img src="output-image/file_and_dir_permissions_analysis.png" alt="File and Directory Permissions Analysis Output" width="800"><br />
* <i>This is an output image of the File and Directory Permissions Analysis result.</i>


## Process Analysis
* Displays:
    * a list of all currently running processes on the system using `tasklist`.
    * detailed information about running processes, including their status, username, and window title using `tasklist /v`.
    * the services associated with each running process using `tasklist /svc`.
    * all running processes along with the DLL modules loaded by each process using `tasklist /m`
    * active network connections, listening ports, IP addresses, and associated process IDs (PIDs) using `netstat -ano`
* Filters the process list to display only processes running under the SYSTEM account using `tasklist /fi "USERNAME eq SYSTEM"`.
* The output will be too long, so use `-sF` to save the output to a file.

Example commands|Purpose
----------------|--------
`python windows.py PROCESS`| This enumerates running processes and network statistics.
(recommended)`python windows.py P -sF process_detect.txt`| This enumerates running processes and network statistics and saves the output to "process_detect.txt".

<img src="output-image/process_analysis.png" alt="Process Analysis Output" width="800"><br />
* <i>This is an output image of the Process Analysis result.</i>


## Registry Analysis
* Enumerating the registry keys that control which applications or commands automatically execute when Windows starts or when a user logs in.
* Checks whether the 'AlwaysInstallElevated' policy is enabled for the current user and the machine.

Example commands|Purpose
----------------|--------
`python windows.py REGISTRY`| This enumerates registry keys.
`python windows.py R -sF registry_enum.txt`| This enumerates registry keys and saves the output to "registry_enum.txt".

<img src="output-image/registry_analysis.png" alt="Registry Analysis Output" width="800"><br />
* <i>This is an output image of the Registry Analysis result.</i>


## Log Analysis
* Checks the 'System' and 'Security' logs for specific event IDs and explains what each one means.
* Reading the 'Security' log requires Administrator rights or membership in Event Log Readers.
* Checks the 25 most recent events.

Example commands|Purpose
----------------|--------
`python windows.py LOG`| Checks the System and Security logs for specific event IDs.
`python windows.py L -sF log_enum.txt`| Checks the System and Security logs for specific event IDs and saves the output to "log_enum.txt".

<img src="output-image/log_analysis.png" alt="Log Analysis Output" width="800">
<img src="output-image/log_analysis1.png" alt="Log Analysis Output" width="1200"><br />
* <i>This is an output image of the Log Analysis result.</i>


## All Analysis
* As the name suggests, this runs all the analyses (User, File/Directory, Process, Registry, and Log).

Example commands|Purpose
----------------|--------
`python windows.py ALL`| This enumerates all of the following (User, File/Directory, Process, Registry, and Log).
`python windows.py A -sF all_enum.txt`| This enumerates all of the following (User, File/Directory, Process, Registry, and Log) and saves the output to "all_enum.txt".