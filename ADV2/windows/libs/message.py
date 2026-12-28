import platform
import sys
from os import environ, getlogin, path
from pathlib import Path
from re import sub

from rich.console import Console
from rich.highlighter import RegexHighlighter
from rich.panel import Panel
from rich.text import Text
from rich.theme import Theme


shell_path = environ.get("COMSPEC")
shell_name = path.basename(shell_path)


class Highlighter(RegexHighlighter):
    def __init__(self):
        super().__init__()
        self.base_style = "highlight."
        # All this pattern is used for highlighting.
        self.highlights = [
            r"(?i)(?P<root>\badministrator\b|\bNOPASSWD\b|\bFailed\b)",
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
            "Local Privilege Escalation Detection Tools (Windows) v0.1",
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


def aborting_prog():
    """
    Display an error message when the user abruptly closes the program.
    """

    console.print("\n[-] Program aborted ...")
    sys.exit(1)


def general_checkup():
    """
    Check python version and os environment to run the program wihout
    errors.
    """
    python_version = platform.python_version()

    python_minor_version = int(python_version.split(".")[1])
    current_os = platform.system().lower()

    if current_os == "windows":
        if python_minor_version >= 14:
            return True
        else:
            console.print(
                '[-] Runs only on "Python 3.14" or higher; '
                f'Your python version:  "{python_version}"'
            )
    elif current_os != "windows" and python_minor_version <= 14:
        console.print(
            "[-] Not matching the requirements\n"
            f'\t[-] OS this program runs: "Windows"; Your OS: "{current_os}"'
            '\t[-] Runs only on "Python 3.14" or higher; '
            f'Your python version: {python_version}'
        )
    else:
        console.print(
            '[-] OS this program runs: "Windows"; '
            f'"Your OS: "{current_os.capitalize()}"'
        )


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
