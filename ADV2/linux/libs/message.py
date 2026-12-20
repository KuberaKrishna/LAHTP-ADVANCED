import logging
import platform
import sys
from os import getlogin, getppid
from pathlib import Path
from re import sub

from psutil import Process
from rich.console import Console
from rich.highlighter import RegexHighlighter
from rich.panel import Panel
from rich.text import Text
from rich.theme import Theme

MSG_LOG = []


shell_name = Process(getppid()).name()
shell_file_name = f"~/.{shell_name}_history"


class Highlighter(RegexHighlighter):
    def __init__(self):
        super().__init__()
        self.base_style = "highlight."
        # All this pattern is used for highlighting.
        self.highlights = [
            r"(?i)(?P<root>\broot\b|\bNOPASSWD\b|\bFailed\b)",
            r"(?P<failure>\bauthentication\b|\[\-\])",
            rf"(?P<user>\b{getlogin()}\b)",
            r"(?P<ok>\[\+\])",
            r"(?P<yes>\bYes\b)",
            r"(?P<no>\bNo\b)",
            rf"(?P<accepted>\bAccepted\b|\bConnection closed\b|{shell_name})",
            r"(?P<critical_file>\bpasswd\b)",
            r"(?i)(?P<error>Can't.*)",
        ]


custom_theme = Theme(
    {
        "highlight.root": "bold bright_red",
        "highlight.user": "bright_magenta",
        "highlight.ok": "dodger_blue1",
        "highlight.yes": "bold green1",
        "highlight.no": "bold bright_red",
        "highlight.accepted": "yellow1",
        "highlight.critical_file": "red",
        "highlight.failure": "red",
        "highlight.error": "yellow1",
    }
)

console = Console(
    highlighter=Highlighter(),
    theme=custom_theme,
    emoji=False,
)


def welcome_msg_func(file=None):
    """
    Displays welcome message.
    Args:
        (file): In which file does the output need to be stored.
    """
    welcome_msg = Panel(
        Text(
            "Local Privilege Escalation Detection Tools (Linux) v0.1",
            justify="center",
        ),
        style="bold gray89",
    )
    if file is None:
        console.print(welcome_msg)
    else:
        welcome_msg_str = f'{"="*14} {welcome_msg.renderable.plain} {"="*14}\n'
        try:
            file_path = Path(file)
            if file_path.is_file():
                file_path.write_text("")
            file_path.write_text(welcome_msg_str)
        except TypeError:
            pass


def invalid_option(cmd):
    """
    Display an error message when the user's typed input is not a number.
    """

    MSG_LOG.append(
        (
            f"[-] Invalid Option: {cmd}",
            "[*] Input must be a positive number [1,2,3 ...].",
        )
    )


def invalid_no(process_no):
    """
    Display an error message when the user's typed input is out of range.

    Args:
    process_no (int): number of processes to list.
    """

    MSG_LOG.append(
        (
            f"[-] Invalid number mentioned: {process_no}.",
            "[*] Mention the input within the range.",
        )
    )


def process_error(subp_cmd, subp_grep_cmd=None):
    """
    Displays an error message when the program can't
    run the subprocess.
    Args:
        subp_cmd: The subprocess command used to run.
    """

    if subp_grep_cmd is None:
        MSG_LOG.append(
            (
                f"[-] Can't run '{subp_cmd}'.",
                f"[*] The subprocess: '{subp_cmd}' "
                "may be empty or unable to run.",
            )
        )
    else:
        MSG_LOG.append(
            (
                f"[-] Can't run {subp_cmd} | {subp_grep_cmd}",
                f"[*] The subprocess: {subp_cmd}| {subp_grep_cmd} "
                "may be empty or unable to run.",
            )
        )


def aborting_prog():
    """
    Display an error message when the user abruptly closes the program.
    """

    console.print("\n[-] Program aborted ...")
    sys.exit(1)


def logging_message(file_name):
    if file_name is None:
        log_file_name = "tool_error"
    else:
        log_file_name = file_name.rsplit(".")[0]

    if MSG_LOG:
        console.print(
            f"\n[bold dodger_blue1]Error log saving in {log_file_name}.log[/]"
        )
        logging.basicConfig(
            filename=f"{log_file_name}.log",
            encoding="utf-8",
            filemode="a",
            level=logging.DEBUG,
            format="%(asctime)s - %(levelname)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        logger = logging.getLogger(__name__)
        for error, info in MSG_LOG:
            logger.error(error)
            logger.info(info)
        MSG_LOG.clear()  # This will clear an existing log message.


def general_checkup():
    """
    Check python version and os environment to run the program wihout
    errors.
    """
    python_version = platform.python_version()

    python_minor_version = int(python_version.split(".")[1])
    current_os = platform.system().lower()

    if current_os == "linux":
        if python_minor_version >= 14:
            return True
        else:
            console.print(
                '[-] Runs only on "Python 3.14" or higher; '
                f'Your python version:  "{python_version}"'
            )
    elif current_os != "linux" and python_minor_version <= 14:
        console.print(
            "[-] Not matching the requirements\n"
            f'\t[-] OS this program runs: "Linux"; Your OS: "{current_os}"'
            '\t[-] Runs only on "Python 3.14" or higher; '
            f'Your python version: {python_version}'
        )
    else:
        console.print(
            '[-] OS this program runs: "Linux"; '
            f'"Your OS: "{current_os.capitalize()}"'
        )


def invalid_arguments(invalid_args, args):
    console.print(
        f"[-] Invalid arguments passed: '{invalid_args}'\n"
        "[khaki1][*] Available arguments:[/]"
    )
    console.print(args)
    console.print()


def print_panel_string(panel_render):
    panel_string = panel_render.renderable
    return f'\n{"="*15} {panel_string} {"="*15}\n'


def printing_data(output_list, file_name=None):
    """
    Based on client request the output can be stored or
    printed.
    Args:
        output: Output list.
        (file_name): In which file does the output need to be stored.
    """
    if file_name:
        # This will remove the color string when printing output to a file.
        color_pattern = r"\[/\]|\[[a-zA-Z][\w ]*\]"
        with open(file_name, "a") as file:
            for output_items in output_list:
                if isinstance(output_items, Panel):
                    file.write(print_panel_string(output_items))
                    continue
                output_items = sub(color_pattern, "", output_items)
                file.write(output_items)
                file.write("\n")
    else:
        for output_items in output_list:
            console.print(output_items)

    logging_message(file_name)
