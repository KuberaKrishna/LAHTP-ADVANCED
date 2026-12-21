import ctypes
from getpass import getuser
from subprocess import run

from rich.panel import Panel

from libs import message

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

    user_name = getuser()
    user_analysis_result.append(
        f"[+] Logged in username: {user_name}"
    )
    user_analysis_result.append(
        f"[+] Current shell used by {user_name}: {message.shell_name}"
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
        f"\n[+] Is the current user ({user_name}) an Administrator?"
    )
    if is_admin():
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")

    is_user_admin = run(
        ["net", "user", user_name],
        capture_output=True,
        check=True,
        text=True,
    )
    user_analysis_result.append(
        f"\n[+] Is the current user ({user_name}) in the Administrator group?"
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

    file_and_dir_analysis_result.append(
        Panel.fit("File and Directory  Analysis", style="bold white")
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
