import ctypes
import re
from getpass import getuser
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

    user_analysis_result.append(
        Panel.fit("User Privilege Analysis", style="bold white")
    )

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

    file_and_dir_analysis_result.append(
        Panel.fit("File and Directory  Analysis", style="bold white")
    )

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
        r"C:\Windows\repair\SAM",
        r"C:\Windows\repair\SYSTEM",
        r"C:\Windows\System32\config\SAM",
        r"C:\Windows\System32\config\SYSTEM",
        r"C:\Windows\System32\config\RegBack\SAM",
        r"C:\Windows\System32\config\RegBack\SYSTEM",

        # Unattended/autologon install files (often contain plaintext creds)
        r"C:\Windows\Panther\Unattend.xml",
        r"C:\Windows\Panther\Unattended.xml",
        r"C:\Windows\Panther\Unattend\Unattended.xml",
        r"C:\Windows\System32\Sysprep\Sysprep.xml",
        r"C:\Windows\System32\Sysprep\unattend.xml",
        r"C:\unattend.xml",

        # IIS / web config files (connection strings, app pool creds)
        r"C:\inetpub\wwwroot\web.config",
        r"C:\Windows\System32\inetsrv\config\applicationHost.config",

        # PowerShell history (commands, sometimes creds typed in)
        r"%userprofile%\AppData\Roaming\Microsoft\Windows\PowerShell"
        r"\PSReadLine\ConsoleHost_history.txt",

        # Scheduled tasks / scripts
        r"C:\Windows\System32\Tasks",
        r"C:\Windows\Tasks",

        # McAfee / antivirus configs (sometimes store SITELIST.XML with creds)
        r"C:\Program Files\McAfee\Common Framework\SiteList.xml",
        r"C:\Program Files (x86)\McAfee\Common Framework\SiteList.xml",

        # VNC / RDP saved creds
        r"C:\Program Files\UltraVNC\ultravnc.ini",
        r"C:\Program Files (x86)\UltraVNC\ultravnc.ini",
        r"HKCU\Software\SimonTatham\PuTTY\Sessions",  # registry path, not file

        # putty saved sessions (registry, listed for completeness)
        r"C:\Users\%username%\AppData\Local\Microsoft\Credentials",

        # Cloud / config credential files
        r"%userprofile%\.aws\credentials",
        r"%userprofile%\.azure\accessTokens.json",
        r"%userprofile%\.ssh\id_rsa",

        # KeePass / password manager databases
        r"C:\Users\%username%\Documents\*.kdbx",

        # Common app config/log files with hardcoded creds
        r"C:\inetpub\logs\LogFiles",
        r"C:\xampp\passwords.txt",
        r"C:\Program Files\MySQL\MySQL Server*\my.ini",

        # Recycle Bin
        r"C:\$Recycle.Bin",

        # Browser saved passwords (Chrome/Edge)
        r"%localappdata%\Google\Chrome\User Data\Default\Login Data",
        r"%localappdata%\Microsoft\Edge\User Data\Default\Login Data",

        r"C:\Users\%username%\Desktop",
        r"C:\Users\Administrator\Desktop",
        r"C:\xampp\htdocs",
    ]

    for file_and_dir in FILES_AND_DIRS:
        try:
            file_and_dir_cmd = run(
                ["icacls", file_and_dir],
                capture_output=True,
                check=True,
                text=True,
            )
            file_and_dir_cmd_grep = run(
                ["findstr", "/i", f"{USER_NAME} administrators users"],
                input=file_and_dir_cmd.stdout,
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
            file_and_dir_analysis_result.append("="*30)
            file_and_dir_analysis_result.append(
                f"[+] Checking [dark_orange]{file_and_dir}[/] permission?"
            )

            for i in range(len(file_group_list)):
                file_and_dir_analysis_result.append(
                    f"[purple3]{file_group_list[i]}[/]"
                )
                file_flags = parse_flags_two(icacls_flag[i])
                for flag in file_flags:
                    file_and_dir_analysis_result.append(
                        f"* {ICACLS_FLAGS[flag]}"
                    )

            file_and_dir_analysis_result.append("="*30)
            file_and_dir_analysis_result.append("\n")
            total_file_perm_read += 1

        except CalledProcessError:
            file_and_dir_analysis_result.append(
                f"[-] Can't run this: '{file_and_dir}'\n"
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

    process_analysis_result.append(
        Panel.fit("Process Analysis", style="bold white")
    )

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
