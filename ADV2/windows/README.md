# Local Privilege Escalation Detection Tool (Windows 🪟) | PRESENTING MY LAHTP ADVANCED ASSIGNMENT - 2

## ⚠️ Disclaimer
* This toolkit is intended for educational purposes only. Do not use it against systems you do not own or do not have explicit permission to test.

## Table of contents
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


## Tool Introduction
* This tool runs a fast, general enumeration of your Windows system (user privileges, critical files and folders, root-owned processes and scheduled tasks, and recent logs) so you can find escalation paths before an attacker does.
* It checks whether someone can escalate privileges from the logged-in user's account.
* It uses the Rich Python module to highlight important information, which makes the output easier to understand.

## Requirements
* Python 3.14 or higher.
* Python packages: `rich`(installed in Setup).
* Tested on: "Windows 11".

## Cloning
* Run `git clone https://github.com/KuberaKrishna/LAHTP-ADVANCED.git` to download the entire Advanced Project.
* To run this program, go to "ADV2": `cd LAHTP-ADVANCED/ADV2/windows`

## Setup
* The application requires Python 3.14 or higher.
* You need to create a Python virtual environment to install the modules required to run the program.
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

## Rich colors
* Colors used in the output:
    * Bold Red: Very important.
    * Red: Important, not working, errors.
    * Blue: Printing commands.
    * Bold Blue: Log printing.
    * Yellow: Warnings.
    * Dark Orange: File/Folder name.
    * Magenta: Current logged-in user
    * Light Purple: All Groups. (purple3)

## Usage
* You can run one analysis at a time, or run all analyses using 'A' or 'ALL'.
* On screen, long results are truncated to 15 items. Use `-sF <output_file>` to save the complete output.
* `-sF` / `--save-file` overwrites an existing file without asking.
* `<ANALYSIS>` is case-insensitive: `USER` (`U`), `FILE` (`F`), `PROCESS` (`P`), `LOG` (`L`), or `ALL` (`A`).
* **Syntax:** `python3 windows.py <ANALYSIS> [-sF output_file.txt]`.
* This tool is a starting point, not a complete audit. Don't rely on it alone.
* Output files may contain sensitive data. Restrict access, and delete the file when you're done:
```shell
icacls <output_file> /inheritance:r
icacls <output_file> /grant:r "%USERNAME%:(R,W)"
del <output_file>
```

## Limitations
* The file permission only checks whether the file has owner permission and Administrator permission.

## Error Log
* Log entries are stored in a separate log file.
* All entries are appended in chronological order.
* Two entry types are logged: 'Info' and 'Error'.
    * Error: An actual error, meaning a subprocess command failed.
    * Info: Helps the user troubleshoot errors by explaining what the problem is.
* The log file's name depends on the user's choice:
    * If the user specifies a file to store the program's output and an error or info entry is logged, the log file is named after the user-entered file name (e.g., if the user enters "process.txt", a log file named "process.log" is created).
    * If the user does not specify a file name, the log is stored in "tool_error.log" by default.

## User Privilege Analysis
* This analyzes the current user's privileges and the user's current shell and lists all the local user accounts.
* It also checks whether the current user is in the Administrators group.

Example commands|Purpose
----------------|--------
`python3 windows.py USER`|This enumerates only users.
`python3 windows.py U -sF user_detect.txt`|This enumerates only users and saves the output to "user_detect.txt".

<img src="output-image/user_privilege_analysis.png" alt="User Privilege Analysis Output" width="800"><br />
* <i>This is an output image of the User Privilege Analysis result.</i>

## File and Directory Permissions Analysis
* Analyse 20+ files/folder.
* If you see repeated group name, it's usually not a true duplicate. `icacls` prints one line per access control entry (ACE), and the same group can have several ACEs with different rights or inheritance settings.
* Instead of searching through every file manually, you can simply run this program; it lists all file permissions, owners, and group details in a formatted way.

Example commands|Purpose
----------------|--------
`python3 windows.py FILE`|This enumerates file and directories permission.
`python3 windows.py F -sF file_dir_detect.txt`| This enumerates file and directories permission and saves the output to "file_dir_detect.txt".

<img src="output-image/file_and_dir_permissions_analysis.png" alt="File and Directory Permissions Analysis Output" width="800"><br />
* <i>This is an output image of the File and Directory Permissions Analysis result.</i>