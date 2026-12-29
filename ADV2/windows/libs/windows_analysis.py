import ctypes
import os
import re
from concurrent.futures import ThreadPoolExecutor
from getpass import getuser
from pathlib import Path
from subprocess import CalledProcessError, run

from rich.panel import Panel

from libs import message

USER_NAME = getuser()


def user_privilege_analysis(file_name=None):
    """
    Analyzes the current user's privileges.

    Args:
        (file_name): The name of the file in which to store the output.
    """

    # This stores user analysis results in a list.
    user_analysis_result = []

    title_msg = Panel.fit("User Privilege Analysis", style="bold white")

    user_analysis_result.append(title_msg)

    def is_admin() -> bool:
        """Return True if the current process has administrator privileges."""
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False

    user_analysis_result.append(
        f"[+] Logged in username: {USER_NAME}"
    )
    user_analysis_result.append(
        f"[+] Current shell used by {USER_NAME}: {message.shell_name}"
    )
    local_users = run(
        ["net", "user"],
        check=True,
        capture_output=True,
        text=True,
    )
    user_analysis_result.append(
        "[+] All local user accounts:"
    )

    local_user_output = local_users.stdout.split()[5:]
    local_user_output = local_user_output[:len(local_user_output) - 4]

    for no, local_user in enumerate(local_user_output):
        user_analysis_result.append(f" {no+1} {local_user}")

    user_analysis_result.append(
        f"\n[+] Is the current user ({USER_NAME}) an Administrator?"
    )
    if is_admin():
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")

    is_user_admin = run(
        ["net", "user", USER_NAME],
        capture_output=True,
        check=True,
        text=True,
    )
    user_analysis_result.append(
        f"\n[+] Is the current user ({USER_NAME}) in the Administrator group?"
    )

    if "Administrators" in is_user_admin.stdout:
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")

    message.printing_data(user_analysis_result, file_name)


def file_and_directory_permissions(file_name=None):
    """
    Analyzes the current user's file and directory permissions.

    Args:
        (file_name): The name of the file in which to store the output.
    """
    # This stores file and directory permission analysis results in a list.
    file_and_dir_analysis_result = []
    total_file_perm_read = 0

    title_msg = Panel.fit("File and Directory Analysis", style="bold white")

    file_and_dir_analysis_result.append(title_msg)

    def parse_flag_one(output):
        """
        This is used only to find the flag text.
        Args:
            output: icacls command output.
        """
        return re.findall(r":((?:\([A-Za-z,]+\))+)", output)

    def parse_flags_two(text):
        """
        This takes each match, splits it on commas, and
        collects all the pieces into one flat list.
        ex: 'F','GE,GX' -> F, GE, GX
        Args:
            text = icacls output flags.
        """
        FLAG_RE = re.compile(r"\(([A-Z]+(?:,[A-Z]+)*)\)")
        return " ".join(
            flag
            for group in FLAG_RE.findall(text)
            for flag in group.split(",")
        ).split()

    ICACLS_FLAGS = {
        # Basic (simple) rights
        "N": "No Access",
        "F": "Full Control",
        "M": "Modify",
        "RX": "Read & Execute",
        "R": "Read-Only",
        "W": "Write-Only",
        "D": "Delete",

        # Specific (advanced) rights
        "DE": "Delete",
        "RC": "Read Control (read permissions)",
        "WDAC": "Write DAC (change permissions)",
        "WO": "Write Owner (take ownership)",
        "S": "Synchronize",
        "AS": "Access System Security",
        "MA": "Maximum Allowed",
        "GR": "Generic Read",
        "GW": "Generic Write",
        "GE": "Generic Execute",
        "GA": "Generic All",
        "RD": "Read Data / List Directory",
        "WD": "Write Data / Add File",
        "AD": "Append Data / Add Subdirectory",
        "REA": "Read Extended Attributes",
        "WEA": "Write Extended Attributes",
        "X": "Execute / Traverse",
        "DC": "Delete Child",
        "RA": "Read Attributes",
        "WA": "Write Attributes",

        # Inheritance flags
        "I": "Inherited from parent container",
        "OI": "Object Inherit (files inherit)",
        "CI": "Container Inherit (subfolders inherit)",
        "IO": "Inherit Only (does not apply to this object)",
        "NP": "No Propagate (do not pass down further)",

        # Deny marker
        "DENY": "Explicit Deny",

        # Integrity label policies (on Mandatory Label entries)
        "NW": "No Write Up",
        "NR": "No Read Up",
        "NX": "No Execute Up",
    }

    FILES_AND_DIRS = [
        # SAM / SYSTEM hive backups (can dump local password hashes)
        r"C:\Windows\System32\config\SAM",
        r"C:\Windows\System32\config\SYSTEM",

        # Unattended / installation files
        r"C:\Windows\Panther\Unattend.xml",
        r"C:\Windows\Panther\Unattended.xml",
        r"C:\Windows\Panther\Unattend\Unattended.xml",
        r"C:\Windows\System32\Sysprep\Sysprep.xml",
        r"C:\Windows\System32\Sysprep\unattend.xml",
        r"C:\unattend.xml",

        # IIS configuration
        r"C:\inetpub\wwwroot\web.config",
        r"C:\Windows\System32\inetsrv\config\applicationHost.config",

        # PowerShell history
        r"%userprofile%\AppData\Roaming\Microsoft\Windows\PowerShell\PSReadLine\ConsoleHost_history.txt",

        # Scheduled tasks
        r"C:\Windows\System32\Tasks",

        # VNC configuration
        r"C:\Program Files\UltraVNC\ultravnc.ini",
        r"C:\Program Files (x86)\UltraVNC\ultravnc.ini",

        # Windows saved credentials
        r"C:\Users\%username%\AppData\Local\Microsoft\Credentials",

        # Cloud credentials
        r"%userprofile%\.aws\credentials",
        r"%userprofile%\.azure\accessTokens.json",
        r"%userprofile%\.ssh\id_rsa",

        # KeePass databases
        r"C:\Users\%userprofile%\Documents\*.kdbx",

        # Application configurations
        r"C:\inetpub\logs\LogFiles",
        r"C:\xampp\htdocs",
        r"C:\Program Files\MySQL\MySQL Server*\my.ini",

        # Recycle Bin
        r"C:\$Recycle.Bin",

        # Browser profiles
        r"%localappdata%\Google\Chrome\User Data\Default\Login Data",
        r"%localappdata%\Microsoft\Edge\User Data\Default\Login Data",

        # User directories
        r"C:\Users\%username%\Desktop",
        r"C:\Users\Administrator\Desktop",
    ]

    for file_and_dir in FILES_AND_DIRS:
        file_path = Path(os.path.expandvars(file_and_dir))
        try:
            icacls_cmd = run(
                ["icacls", file_path],
                capture_output=True,
                check=True,
                text=True,
            )

            file_and_dir_cmd_grep = run(
                ["findstr", "/i", f"{USER_NAME} administrators users"],
                input=icacls_cmd.stdout,
                capture_output=True,
                check=False,
                text=True,
            )
            # Filter the file name and store the group names only.
            filter_group = file_and_dir_cmd_grep.stdout.replace(
                file_and_dir, ""
            )
            # Only store group name with permission flag.
            group_list = "\n".join(
                line.strip()
                for line in filter_group.splitlines()
            )
            # Filter permission flag and store group name.
            file_group_list = re.sub(
                r":(?:\([A-Za-z,]+\))+", "", group_list
            ).splitlines()

            # Stores icacls flag from the string
            icacls_flag = parse_flag_one(group_list)
            file_and_dir_analysis_result.append(
                f"[+] Checking [dark_orange]{file_and_dir}[/] permission?"
            )
            file_and_dir_analysis_result.append("="*30)

            for i in range(len(file_group_list)):
                file_and_dir_analysis_result.append(
                    f"[purple3]{file_group_list[i]}[/]"
                )
                file_flags = parse_flags_two(icacls_flag[i])
                for flag in file_flags:
                    file_and_dir_analysis_result.append(
                        f"* {ICACLS_FLAGS[flag]}"
                    )
            total_file_perm_read += 1

            if file_path.is_file():
                file_and_dir_analysis_result.append("="*30)
                try:
                    file_and_dir_analysis_result.append(
                        "Printing Contents ..."
                    )
                    with open(file_path, "r") as file:
                        file_and_dir_analysis_result.append(
                            file.read()
                        )
                except UnicodeDecodeError:
                    file_and_dir_analysis_result.append(
                        "Invalid character occured when "
                        f"reading this file: {file_path}"
                    )
            file_and_dir_analysis_result.append("=*"*20)
            file_and_dir_analysis_result.append("\n")
        except CalledProcessError:
            file_and_dir_analysis_result.append(
                f"[-] Can't run this: '{file_path}'\n"
            )

    file_and_dir_analysis_result.append(
        f"Total file/folder permission read: {total_file_perm_read}"
    )

    message.printing_data(file_and_dir_analysis_result, file_name)


def process_analysis(file_name=None):
    """
    Analyzes processes running under the root user.

    Args:
        (file_name): The name of the file in which to store the output.
    """

    # This stores process analysis results in a list.
    process_analysis_result = []
    title_msg = Panel.fit("Process Analysis", style="bold white")

    if file_name is not None:
        process_analysis_result.append(title_msg)

    def task_running():
        # Used for running this command on background.
        task_output = []

        task_cmd_list = [
            ["tasklist"],
            ["tasklist", "/v"],
            ["tasklist", "/svc"],
            ["tasklist", "/fi", "USERNAME eq SYSTEM"],
            ["tasklist", "/m"],
            ["netstat", "-ano"],
        ]

        for task_cmd in task_cmd_list:
            tasklist_cmd = run(
                task_cmd,
                capture_output=True,
                text=True,
                check=True,
            )
            if tasklist_cmd.returncode == 0:
                task_output.append(
                    f'[+] Command running: [orange1]{" ".join(task_cmd)}[/]'
                )
                task_output.append(tasklist_cmd.stdout)
            else:
                task_output.append(
                    f"[-] Failed to run this command: {task_cmd}"
                )
        return " ".join(task_output)

    with ThreadPoolExecutor() as executor:
        task_cmd_thread = executor.submit(task_running)
        if file_name is None:
            message.console.print(title_msg)
            message.console.print("[+] Collecting information ... \n")
        else:
            message.console.print(f"[+] Writing information to {file_name}")
        task_cmd_output = task_cmd_thread.result()

    process_analysis_result.append(task_cmd_output)

    message.printing_data(process_analysis_result, file_name)


def registry_analysis(file_name=None):
    """
    Analyzes registry of the current user.

    Args:
        (file_name): The name of the file in which to store the output.
    """
    # This stores log analysis results in a list.
    registry_analysis_result = []

    registry_analysis_result.append(
        Panel.fit("Registry Analysis", style="bold white")
    )

    AUTORUN_KEYS = [
        r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
        r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce",
        r"HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
        r"HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce",
        r"HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System",
        r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon",
        r"HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\SpecialAccounts\UserList",
        r"HKLM\SYSTEM\CurrentControlSet\Control\Lsa",

    ]

    ALWAYS_INSTALL_ELEVATED_KEYS = [
        r"HKLM\SOFTWARE\Policies\Microsoft\Windows\Installer",
        r"HKCU\SOFTWARE\Policies\Microsoft\Windows\Installer",
    ]
    # Checking app or command runs automaticaly.
    try:
        registry_analysis_result.append(
            "[+] Checking app or command runs automaticaly ...\n"
        )
        for i, keys in enumerate(AUTORUN_KEYS):
            reg_cmd = run(
                ["reg", "query", keys],
                capture_output=True,
                check=True,
                text=True,
            )
            reg_cmd_stdout = reg_cmd.stdout.strip()
            reg_cmd_len = len(reg_cmd_stdout)
            if reg_cmd_len == 0:
                registry_analysis_result.append(
                    f"\n[*] No registry: {keys}\n"
                )
            else:
                registry_analysis_result.append(
                    f"[{i}]: {reg_cmd_stdout}"
                )
    except CalledProcessError:
        registry_analysis_result.append(
            f"[-] Failed to query this registry: {keys}"
        )
    # Checking always install elevated.
    try:
        registry_analysis_result.append(
            "\n[+] Checking always install elevated registries ..."
        )
        for i, e_keys in enumerate(ALWAYS_INSTALL_ELEVATED_KEYS):
            reg_cmd = run(
                ["reg", "query", e_keys, "/v", "AlwaysInstallElevated"],
                capture_output=True,
                check=True,
                text=True,
            )
            reg_cmd_stdout = reg_cmd.stdout.strip()
            reg_cmd_len = len(reg_cmd_stdout)
            if reg_cmd_len == 0:
                registry_analysis_result.append(
                    f"\n[*] No registry: {e_keys}\n"
                )
            else:
                registry_analysis_result.append(
                   f"[{i}]: {reg_cmd_stdout}"
                )
    except CalledProcessError:
        registry_analysis_result.append(
            f"[-] Failed to query this registry: {e_keys}"
        )
    message.printing_data(registry_analysis_result, file_name)


def log_analysis(file_name=None):
    """
    Analyzes the user's recent critical event logs.

    Args:
        (file_name): The name of the file in which to store the output.
    """
    # This stores log analysis results in a list.
    log_analysis_result = []

    log_analysis_result.append(
        Panel.fit("Log Analysis", style="bold white")
    )

    INTERESTING_SECURITY_IDS = {
        "4624": "Successful logon",
        "4625": "Failed logon",
        "4648": "Logon with explicit credentials",
        "4672": "Logon with special/admin privileges",
        "4688": "New process created (requires process-creation auditing)",
        "4697": "Service installed",
        "4698": "Scheduled task created or changed",
        "4702": "Scheduled task created or changed",
        "4720": "User account created",
        "4719": "Audit policy changed",
        "4728": "Member added to a security-enabled local group",
        "4756": "Member added to a security-enabled local group",
        "4732": "Member added to a security-enabled local group",
    }

    wevtutil_sec_cmd = run(
        ["wevtutil", "qe", "Security", "/c:50", "/rd:True", "/f:text"],
        capture_output=True,
        text=True,
    )
    if wevtutil_sec_cmd.returncode == 5:
        log_analysis_result.append(
            "[*] This log usually requires admin rights: "
            f"{wevtutil_sec_cmd.args}\n"
        )
    else:
        log_analysis_result.append(
            "[+] Security log enumeration ..."
        )
        log_analysis_result.append(wevtutil_sec_cmd.stdout)

        for id in INTERESTING_SECURITY_IDS:
            if id in wevtutil_sec_cmd.stdout:
                log_analysis_result.append(
                    f"[+] {INTERESTING_SECURITY_IDS[id]} !!"
                )

    INTERESTING_SYSTEM_IDS = {
        "7045": "New service installed (classic priv-esc vector — check binary path & permissions)",
        "7040": "Service start type changed (e.g. Disabled -> Auto, often done to persist/escalate)",
        "7034": "Service crashed unexpectedly (may reveal unstable/exploitable service)",
        "7036": "Service entered running/stopped state (confirms a service execution, useful for timeline)",
        "7000": "Service failed to start (can reveal misconfigured service paths, e.g. unquoted path issue)",
        "7001": "Service failed to start due to a dependency (reveals service dependency chains to abuse)",
        "6005": "Event log service started (system boot — useful as a timeline anchor)",
        "6006": "Event log service stopped (clean shutdown — timeline anchor)",
        "6008": "Unexpected shutdown (may hint at crash exploited during priv-esc or instability)",
        "1074": "System shutdown/restart initiated by a process or user (check who/what triggered it)",
        "1102": "Log cleared",
        "104": "Log cleared",
        "41":   "System rebooted without clean shutdown (kernel-level crash — could hint at a driver/kernel exploit)",
    }
    wevtutil_sys_cmd = run(
        ["wevtutil", "qe", "System", "/c:50", "/rd:True", "/f:text"],
        capture_output=True,
        text=True,
    )

    if wevtutil_sys_cmd.returncode == 5:
        log_analysis_result.append(
            "[*] This log usually requires admin rights:"
            f" {wevtutil_sys_cmd.args}"
        )
    else:
        log_analysis_result.append(
            "[+] System logs enumeration .. "
        )
        log_analysis_result.append(wevtutil_sys_cmd.stdout)

        for id in INTERESTING_SYSTEM_IDS:
            if id in wevtutil_sys_cmd.stdout:
                log_analysis_result.append(
                    f"[+]ID: {id}; {INTERESTING_SYSTEM_IDS[id]} !!"
                )

    message.printing_data(log_analysis_result, file_name)


def all_analysis(file_name=None):
    """
    Performs all detection operations.

    Args:
        (file_name): The name of the file in which to store the output.
    """

    user_privilege_analysis(file_name)
    file_and_directory_permissions(file_name)
    process_analysis(file_name)
    registry_analysis(file_name)
    log_analysis(file_name)
