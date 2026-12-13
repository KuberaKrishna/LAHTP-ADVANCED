from getpass import getuser
from os import getgid, getuid, path, stat
from pathlib import Path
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


def file_and_directory_permissions(file_name=None):
    """
    Analyzes the current user's file and directory permissions.

    Args:
        (file_name): The name of the file in which to store the output.
    """
    # This stores file analysis results in a list.
    file_analysis_result = []

    file_analysis_result.append(
        Panel.fit("File and Directory  Analysis", style="bold white")
    )

    file_perm_dict = {
        "7": "'read', 'write', 'execute'",
        "6": "'read', 'write'",
        "5": "'read', 'execute'",
        "4": "'read'",
        "3": "'write', 'execute'",
        "2": "'write'",
        "1": "'execute'",
        "0": 0,
    }

    files_and_folders = [
        # Directories
        "/", "/bin", "/sbin", "/usr", "/etc", "/home", "/root", "/var", "/tmp",
        "/boot", "/dev", "/proc", "/sys", "/lib", "/lib64", "/opt", "/mnt",
        "/media", "/run", "/srv", "/var/log", "/usr/bin", "/usr/lib",
        "/usr/share", "/etc/systemd/system", "/etc/yum.repos.d",

        # Files
        "/etc/passwd", "/etc/shadow", "/etc/group", "/etc/sudoers",
        "/etc/fstab", "/etc/hostname", "/etc/hosts", "/etc/resolv.conf",
        "/etc/os-release", "/etc/ssh/sshd_config", "/etc/crontab",
        "/etc/apt/sources.list",
        "/var/log/syslog", "/var/log/messages", "/var/log/auth.log",
        "/var/log/secure", "/var/log/dmesg",
        "/proc/cpuinfo", "/proc/meminfo",
        "~/.bashrc", "~/.profile", "~/.ssh/authorized_keys",
        f"{message.shell_file_name}",
    ]
    for file_and_folder in files_and_folders:
        file_and_folder_path = path.expanduser(file_and_folder)

        file_analysis_result.append(
            f"\n[+] [red]{file_and_folder}[/] file permission?"
        )
        file_analysis_result.append(
                "=" * 14 + f"'{file_and_folder_path}'" + "=" * 14
        )
        try:
            file_and_folder_cmd = run(
                ["ls", "-alps", file_and_folder_path],
                capture_output=True,
                text=True,
                check=True,
            )
            file_and_folder_cmd_output = file_and_folder_cmd.stdout.rstrip()
            file_and_folder_output = file_and_folder_cmd_output.splitlines()
            file_and_folder_output_len = len(file_and_folder_output)

            file_and_folder_access = Path(file_and_folder_path)

            file_owner_name = file_and_folder_access.owner()
            file_group_name = file_and_folder_access.group()

            file_permission = list(
                oct(stat(file_and_folder).st_mode)[5:]
            )
            access_classes = [
                "(Owner) " + file_owner_name,
                "(Group) " + file_group_name,
                "(Other)",
            ]
            for access_classes_no, octal_no in enumerate(file_permission):
                file_analysis_result.append(
                    f"{access_classes[access_classes_no]} "
                    f"has {file_perm_dict[octal_no]} permission"
                )
            if file_name is None:
                if file_and_folder_output_len >= 15:
                    for i in range(15):
                        file_analysis_result.append(file_and_folder_output[i])
                else:
                    file_analysis_result.append(
                        file_and_folder_cmd.stdout.rstrip()
                    )
            else:
                file_analysis_result.append(
                    file_and_folder_cmd.stdout.rstrip()
                )
        except (CalledProcessError, FileNotFoundError):
            file_analysis_result.append(
                f"[-] Can't list the file: [red]{file_and_folder}[/]"
            )
        file_analysis_result.append("=" * 42)
        if path.isfile(file_and_folder_path):
            try:
                reading_file_cmd = run(
                    ["cat", "-n", file_and_folder_path],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                reading_file_cmd_output = reading_file_cmd.stdout.rstrip()
                reading_file_output = reading_file_cmd_output.splitlines()
                reading_file_output_len = len(reading_file_output)

                if file_name is None:
                    if reading_file_output_len >= 15:
                        file_analysis_result.append(
                            "First 15 lines from the file: "
                            f"{file_and_folder_path}"
                        )
                        for i in range(15):
                            file_analysis_result.append(reading_file_output[i])
                    elif reading_file_output_len <= 0:
                        file_analysis_result.append(
                            f"No contents: {file_and_folder_path}"
                        )
                    else:
                        file_analysis_result.append(
                            reading_file_cmd_output
                        )
                else:
                    file_analysis_result.append(reading_file_cmd_output)
            except CalledProcessError:
                file_analysis_result.append(
                    f"[-] Can't read the file: [red]{file_and_folder}[/]"
                )
            file_analysis_result.append("=*" * 22)

    message.printing_data(file_analysis_result, file_name)
