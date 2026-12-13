from getpass import getuser
from os import getgid, getuid
from subprocess import CalledProcessError, run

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
    user_name = getuser()
    user_gid = getgid()
    user_id = getuid()

    user_analysis_result.append(f"[+] Logged in username: {user_name}")
    user_analysis_result.append(f"[+] {user_name}'s User ID: {user_id}")
    user_analysis_result.append(f"[+] {user_name}'s Group ID: {user_gid}")
    user_analysis_result.append(
        f"[+] Current shell used by {user_name}: {message.shell_name}"
    )

    user_analysis_result.append("\n[+] Current user's in home directory")
    current_users = run(
        ["ls", "-al", "/home/"],
        check=True,
        capture_output=True,
        text=True,
    )
    current_users_output = current_users.stdout.rstrip()
    user_analysis_result.append(current_users_output)

    group_process = run(
        ["groups", user_name],
        check=True,
        capture_output=True,
        text=True
    )
    group_process_output = group_process.stdout.rstrip()
    group_list = group_process_output.split(" ")

    user_analysis_result.append(
        f"\n[+] Is current user ({user_name}) on root group?"
    )
    if "root" in group_list:
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")
    user_analysis_result.append(
        f"\n[+] Is current user ({user_name}) a root?"
    )
    if "root" == user_name:
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")
    user_analysis_result.append(
        f"\n[+] Current user {user_name} groups?"
    )
    for group in group_list:
        user_analysis_result.append(f" * {group}")
    user_analysis_result.append(
        "\n[+] Can run 'sudo -ln' without password?"
    )
    try:
        sudo_ln = run(
            ["sudo", "-ln"],
            capture_output=True,
            check=True,
            text=True,
        )
        sudo_ln_output = sudo_ln.stdout.rstrip()
        user_analysis_result.append(f" Yes\n{sudo_ln_output}")
    except CalledProcessError:
        user_analysis_result.append(" No\n")

    user_analysis_result.append("[+] Currently logged users?")
    logged_user = run(
        ["who"],
        capture_output=True,
        check=True,
        text=True,
    )
    logged_user_output = logged_user.stdout.rstrip()
    user_analysis_result.append(logged_user_output)

    message.printing_data(user_analysis_result, file_name)
