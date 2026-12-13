# Local Privilege Escalation Detection Tool (Linux) | PRESENTING MY LAHTP ADVANCED ASSIGNMENT - 2

## ⚠️ Disclaimer
* This toolkit is intended for educational purposes only. Do not use it against systems you do not own or do not have explicit permission to test.

## Table of contents
- 🐧 Linux
    - 📜 [Tool Introduction](#tool-introduction)
    - 🧰 [Requirements](#requirements)
    - 👥 [Cloning](#cloning)
    - ⚙️ [Setup](#setup)
    - 🎨 [Rich colors](#rich-colors)
    - 💡 [Usage](#usage)
    - ⛔️ [Limitations](#limitations)
    - ❌ [Error Log](#error-log)
    - 👤 [User Privilege Analysis](#user-privilege-analysis)
    - 📁 [File and Directory Permissions Analysis](#file-and-directory-permissions-analysis)
    - 🔄 [Process Analysis](#process-analysis)
    - 📝 [Log Analysis](#log-analysis)
    - 💯 [All Analysis](#all-analysis)


## 📜 Tool Introduction
* This tool runs a fast, general enumeration of your Linux system (user privileges, critical files and folders, root-owned processes and scheduled tasks, and recent logs) so you can find escalation paths before an attacker does.
* It checks whether someone can escalate privileges from the logged-in user's account.
* It uses the rich Python module to highlight important information, which makes the output easier to understand.

## 🧰 Requirements
* Linux with systemd (the Log analysis relies on `journalctl`)
* Python 3.14 or higher.
* Python packages: `rich`, `psutil` (installed in Setup).
* Tested on: "Kali GNU/Linux 2026.4", "Parrot Security 7.4 (echo)".

## 👥 Cloning
* Run `git clone https://github.com/KuberaKrishna/LAHTP-ADVANCED.git` to download the entire Advanced Project.
* To run this program, go to "ADV2": `cd LAHTP-ADVANCED/ADV2/`

## ⚙️ Setup
* The application requires Python 3.14 or higher.
* You need to create a Python virtual environment to install the modules required to run the program.
* Paste the following commands into your shell to create a virtual environment and install the necessary modules:
```bash
python3 -m venv .venv
source .venv/bin/activate # activates the virtual environment
pip3 install rich # used for printing output.
pip3 install psutil # used for getting shell flavour.
```
* Use this command to deactivate the virtual environment (only when you want to exit):
```bash
deactivate
```

## 🎨 Rich colors
* Colors used in the output:
    * Bold Red: Very important.
    * Red: Important, not working, errors.
    * Blue: Printing commands.
    * Bold Blue: Log printing.
    * Yellow: Warnings.
    * Dark Orange: Linux commands.
    * Magenta: Current logged-in user.

## 💡 Usage
* You can run one analysis at a time, or run all analyses using 'A' or 'ALL'.
* On screen, long results are truncated to 15 items. Use `-sF <output_file>` to save the complete output. 
* `-sF` / `--save-file` overwrites an existing file without asking.
* `<ANALYSIS>` is case-insensitive: `USER` (`U`), `FILE` (`F`), `PROCESS` (`P`), `LOG` (`L`), or `ALL` (`A`).
* **Syntax:** `python3 linux.py <ANALYSIS> [-sF output_file.txt]`.
* This tool is a starting point, not a complete audit. Don't rely on it alone.
* Output files may contain sensitive data. Restrict access, and delete the file when you're done:
```bash
chmod 600 <output_file>
rm <output_file>
```

## ⛔️ Limitations
* This tool does not check:
    * SUID/SGID binaries and file capabilities.
    * System-wide cron jobs and systemd timers.
    * Kernel version and known local exploits.
    * Membership in privileged groups such as `docker` or `lxd`.
* Results depend on the current user's permissions, and non-systemd systems are not supported by the Log analysis.

## ❌ Error Log
* Logs are stored in a separate log file.
* All content will be appended according to the time.
* Two entry types are logged: 'Info' and 'Error'.
    * Error: An actual error, meaning a subprocess command is not working.
    * Info: Helps the user troubleshoot errors by explaining what the problem is.
* The log file's name depends on the user's choice:
    * If the user specifies a file to store the program's output and an error or info entry is logged, the log file is named after the user-entered file name (e.g., if the user enters "process.txt", a log file named "process.log" is created).
    * If the user does not specify a file name, the log is stored in "tool_error.log" by default.

## 👤 User Privilege Analysis
* This analyses the current user's privileges, user ID, group IDs, home directory, and other logged-in users.
* It also checks whether the current user is in root's group.
* Check if the current user can run `sudo -ln` without password.

Example commands|Purpose
----------------|--------
`python3 linux.py USER`|This enumerates only users.
`python3 linux.py U -sF user_detect.txt`|This enumerates only users and saves the output to "user_detect.txt".

<img src="output-image/user_privilege_analysis.png" alt="User Privilege Analysis Output" width="800"><br />
* <i>This is an output image for User Privilege Analysis result.</i>

## 📁 File and Directory Permissions Analysis
* This analyses whether the current user has permission to read, write, or execute any critical file.
* Critical files and folders include "/", "/bin/", "/etc/", "/var/", "authorized_keys", "sshd_config" etc.
* If the logged-in user has permission to read the content, it is printed.
* Instead of searching through every file manually, you can simply run this program; it lists all the file permissions, owners, and group details in a formatted way.

Example commands|Purpose
----------------|--------
`python3 linux.py FILE`|This enumerates only File and Directory permissions.
`python3 linux.py F -sF file_and_dir_detect.txt`|This enumerates only File and Directory permissions and saves the output to "file_and_dir_detect.txt".

<div>
    <img src="output-image/directory_permissions_analysis.png" alt="Directory Permissions Analysis Output" width="800"><br>
    * <i>This is an output image for File and Directory Analysis result specifically for 'Directory'.</i>
    <img src="output-image/file_permissions_analysis.png" alt="File Permissions Analysis Output" width="800"><br>
    * <i>This is an output image for File and Directory Analysis result specifically for 'File'.</i>
</div>
* The output image shows the same analysis, but in two different areas.

## 🔄 Process Analysis
* This checks for any tasks running in the background and for processes running as root.
* To check scheduled tasks of the current user, it uses `crontab -l`; to check running processes, it uses `ps`.

Example commands|Purpose
----------------|--------
`python3 linux.py PROCESS`|This analyses running processes.
`python3 linux.py P -sF process_detect.txt`|This analyses running processes and saves the output to "process_detect.txt".

<img src="output-image/process_analysis.png" alt="Process Analysis Output" width="800"><br />
* <i>This is an output image for Process Analysis result and log file created "tool_error.log".</i>

## 📝 Log Analysis
* This analyses recent SSH login attempts and attempts to switch to root.
* This analysis uses journalctl to check logs because newer Linux versions use journalctl as well. It does not need sudo permission.
* Without being in the 'adm' or 'systemd-journal' group, a normal user mostly sees only their own logs, so SSH and su entries may be empty.
* For SSH login attempts, this checks critical recent logs for: "Failed password", "Invalid user", "Accepted", "Too many authentication failures", "authentication failure", "Connection closed".
* For attempts to switch user to root, this checks critical recent logs for: "FAILED", "authentication failure", "not allowed".

Example commands|Purpose
----------------|--------
`python3 linux.py LOG`|This enumerates recent important logs from SSH and from attempts to switch user to root.
`python3 linux.py L -sF log_detect.txt`|This enumerates recent important logs from SSH and from attempts to switch user to root and saves the output to "log_detect.txt".

<img src="output-image/log_analysis.png" alt="Log Analysis Output" width="800"><br />
* <i>This is an output image for Log Analysis result.</i>

## 💯 All Analysis
As the name suggests, this runs all the analyses.

Example commands|Purpose
----------------|--------
`python3 linux.py ALL`|This enumerates all of the following: (USER, FILE, PROCESS, and LOG).
`python3 linux.py A -sF all_detection.txt`|This enumerates all of the following (USER, FILE, PROCESS, and LOG) and saves the output to "all_detection.txt".
