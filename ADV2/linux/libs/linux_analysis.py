from getpass import getuser
from os import getgid, getuid, path, stat
from pathlib import Path
from re import sub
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

    user_analysis_result.append(f"\n[+] Logged in username: {user_name}")
    user_analysis_result.append(f"[+] {user_name}'s User ID: {user_id}")
    user_analysis_result.append(f"[+] {user_name}'s Group ID: {user_gid}")
    user_analysis_result.append(
        f"[+] Current shell used by {user_name}: {message.shell_name}"
    )

    user_analysis_result.append("\n[+] Current users in the home directory")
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
        f"\n[+] Is the current user ({user_name}) in the root group?"
    )
    if "root" in group_list:
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")
    user_analysis_result.append(
        f"\n[+] Is the current user ({user_name}) root?"
    )
    if "root" == user_name:
        user_analysis_result.append(" Yes")
    else:
        user_analysis_result.append(" No")
    user_analysis_result.append(
        f"\n[+] Current user ({user_name}) groups?"
    )
    for group in group_list:
        user_analysis_result.append(f" * {group}")
    user_analysis_result.append(
        f"\n[+] Can {user_name} run 'sudo -ln' without a password?"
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
    files_and_dirs_analysis_result = []

    files_and_dirs_analysis_result.append(
        Panel.fit("File and Directory  Analysis", style="bold white")
    )

    perm_dict = {
        "7": "'read', 'write', 'execute'",
        "6": "'read', 'write'",
        "5": "'read', 'execute'",
        "4": "'read'",
        "3": "'write', 'execute'",
        "2": "'write'",
        "1": "'execute'",
        "0": 0,
    }

    files_and_dirs = [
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
    for file_and_dir in files_and_dirs:
        file_and_dir_path = path.expanduser(file_and_dir)

        files_and_dirs_analysis_result.append(
            f"\n[+] [red]{file_and_dir}[/] file permission?"
        )
        files_and_dirs_analysis_result.append(
                "=" * 14 + f"'{file_and_dir_path}'" + "=" * 14
        )
        try:
            file_and_dir_cmd = run(
                ["ls", "-alps", file_and_dir_path],
                capture_output=True,
                text=True,
                check=True,
            )
            file_and_dir_cmd_output = file_and_dir_cmd.stdout.rstrip()
            file_and_dir_output = file_and_dir_cmd_output.splitlines()
            file_and_dir_output_len = len(file_and_dir_output)

            file_and_dir_access = Path(file_and_dir_path)

            file_and_dir_owner_name = file_and_dir_access.owner()
            file_and_dir_group_name = file_and_dir_access.group()

            file_and_dir_perm = list(
                oct(stat(file_and_dir).st_mode)[5:]
            )
            access_classes = [
                "(Owner) " + file_and_dir_owner_name,
                "(Group) " + file_and_dir_group_name,
                "(Other)",
            ]
            for access_classes_no, octal_no in enumerate(file_and_dir_perm):
                files_and_dirs_analysis_result.append(
                    f"{access_classes[access_classes_no]} "
                    f"has {perm_dict[octal_no]} permission"
                )
            if file_name is None:
                if file_and_dir_output_len >= 15:
                    for i in range(15):
                        files_and_dirs_analysis_result.append(
                            file_and_dir_output[i]
                        )
                else:
                    files_and_dirs_analysis_result.append(
                        file_and_dir_cmd.stdout.rstrip()
                    )
            else:
                files_and_dirs_analysis_result.append(
                    file_and_dir_cmd.stdout.rstrip()
                )
        except (CalledProcessError, FileNotFoundError):
            files_and_dirs_analysis_result.append(
                f"[-] Can't list the file: [red]{file_and_dir}[/]"
            )
        files_and_dirs_analysis_result.append("=" * 42)
        if path.isfile(file_and_dir_path):
            try:
                reading_file_cmd = run(
                    ["cat", "-n", file_and_dir_path],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                reading_file_cmd_output = reading_file_cmd.stdout.rstrip()
                reading_file_output = reading_file_cmd_output.splitlines()
                reading_file_output_len = len(reading_file_output)

                if file_name is None:
                    if reading_file_output_len >= 15:
                        files_and_dirs_analysis_result.append(
                            "First 15 lines from the file: "
                            f"{file_and_dir_path}"
                        )
                        for i in range(15):
                            files_and_dirs_analysis_result.append(
                                reading_file_output[i]
                            )
                    elif reading_file_output_len <= 0:
                        files_and_dirs_analysis_result.append(
                            f"No contents: {file_and_dir_path}"
                        )
                    else:
                        files_and_dirs_analysis_result.append(
                            reading_file_cmd_output
                        )
                else:
                    files_and_dirs_analysis_result.append(
                        reading_file_cmd_output
                    )
            except CalledProcessError:
                files_and_dirs_analysis_result.append(
                    f"[-] Can't read the file: [red]{file_and_dir}[/]"
                )
            files_and_dirs_analysis_result.append("=*" * 22)

    message.printing_data(files_and_dirs_analysis_result, file_name)


def process_analysis(file_name=None):
    """
    Analyzes processes running under the root user.

    Args:
        (file_name): The name of the file in which to store the output.
    """

    # This stores process analysis results in a list.
    process_analysis_result = []
    # This pattern will remove [] around the process "comm".
    proc_pattern = r"\[([^\]]+)\]"

    process_analysis_result.append(
        Panel.fit("Process Analysis", style="bold white")
    )
    process_cmds = [
        ["ps", "-u", "root", "-o", "pid,user,comm"],
        ["crontab", "-l"],
    ]
    for process_cmd in process_cmds:
        print_process_cmd = " ".join(process_cmd)
        try:
            running_process_cmd = run(
                process_cmd,
                check=True,
                capture_output=True,
                text=True,
            )
            running_process_cmd_output = running_process_cmd.stdout.rstrip()
            sub(proc_pattern, r"\1", running_process_cmd_output)

            process_analysis_result.append(
                f"\n[+] Running [dark_orange]{print_process_cmd}[/]"
            )
            running_process_output = running_process_cmd_output.splitlines()
            running_process_output_len = len(running_process_output) - 1
            if file_name is None:
                if running_process_output_len >= 15:
                    try:
                        proc_limit_output_no = int(
                            input(
                                f">> Command {print_process_cmd} output "
                                "exceeds 15 lines "
                                f"({running_process_output_len} total).\n"
                                f">> Enter '{running_process_output_len}' "
                                "to print all or specify the number of lines: "
                            )
                        )
                        if proc_limit_output_no <= 0 or (
                            proc_limit_output_no > running_process_output_len
                        ):
                            message.invalid_no(proc_limit_output_no)
                            continue
                        else:
                            for i in range(proc_limit_output_no + 1):
                                process_analysis_result.append(
                                    running_process_output[i]
                                )
                    except ValueError as value:
                        message.invalid_option(value.args[0].rsplit(":")[1])
                    except KeyboardInterrupt:
                        message.aborting_prog()
                else:
                    process_analysis_result.append(running_process_cmd_output)
            else:
                process_analysis_result.append(running_process_cmd_output)
        except CalledProcessError:
            message.process_error(print_process_cmd)

    message.printing_data(process_analysis_result, file_name)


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
    try:
        journalctl_ssh_cmd = run(
            ["journalctl", "-u", "ssh", "-n", "300"],
            capture_output=True,
            check=True,
        )
        ssh_logs = [
            "Failed password",
            "Invalid user",
            "Accepted",
            "Too many authentication failures",
            "authentication failure",
            "Connection closed",
        ]
        journalctl_ssh_cmd_output = journalctl_ssh_cmd.stdout.rstrip()

        for ssh_log in ssh_logs:
            journalctl_grep_cmd = run(
                ["grep", ssh_log],
                input=journalctl_ssh_cmd_output,
                capture_output=True,
                check=False,
            )

            journalctl_grep_cmd_output = journalctl_grep_cmd.stdout.rstrip()

            print_process_cmd = " ".join(journalctl_ssh_cmd.args)
            print_process_cmd_grep = " ".join(journalctl_grep_cmd.args)

            log_analysis_result.append(
                f"\n[+] Running [dark_orange]"
                f"{print_process_cmd}"
                f" | {print_process_cmd_grep}"
            )
            if journalctl_grep_cmd_output:
                log_analysis_result.append(
                    journalctl_grep_cmd_output.decode()
                )
                log_analysis_result.append("\n")
            else:
                log_analysis_result.append(
                    f'No recent logs for[dark_orange] "{ssh_log}"\n'
                )
    except CalledProcessError:
        message.process_error(print_process_cmd, print_process_cmd_grep)

    try:
        journalctl_login_cmd = run(
            ["journalctl", "-t", "su", "-n", "300"],
            capture_output=True,
            check=True,
        )
        login_logs = ["FAILED", "authentication failure", "not allowed"]

        journalctl_login_cmd_output = journalctl_login_cmd.stdout.rstrip()

        for login_log in login_logs:
            journalctl_grep_cmd = run(
                ["grep", login_log],
                input=journalctl_login_cmd_output,
                capture_output=True,
                check=False,
            )

            journalctl_grep_cmd_output = journalctl_grep_cmd.stdout.rstrip()
            print_process_cmd = " ".join(journalctl_login_cmd.args)
            print_process_cmd_grep = " ".join(journalctl_grep_cmd.args)

            log_analysis_result.append(
                "[+] Running [dark_orange]"
                f"{print_process_cmd}"
                f" | {print_process_cmd_grep}[/]"
            )
            if journalctl_grep_cmd_output:
                log_analysis_result.append(
                    journalctl_grep_cmd_output.decode()
                )
                log_analysis_result.append("\n")
            else:
                log_analysis_result.append(
                    f'No recent logs for[dark_orange] "{login_log}"[/]\n'
                )
        log_analysis_result.append(
            "[light_goldenrod1]All these log results are recent ones![/]"
        )
    except CalledProcessError:
        message.process_error(print_process_cmd, print_process_cmd_grep)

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
    log_analysis(file_name)
