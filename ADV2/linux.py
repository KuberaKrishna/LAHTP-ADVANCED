from argparse import ArgumentParser

from libs import message, linux_analysis

parser = ArgumentParser(
    description="Local Privilege Escalation Detection Tools (Linux) v0.1",
    usage="%(prog)s analysis [-sF file_name.txt]",
    suggest_on_error=True,
)
parser.add_argument(
    "analysis",
    help="""
    Mention which area you need to check
    [USER, FILE(include directory, PROCESS,LOG, ALL)]
    """,
)
parser.add_argument(
    "-sF",
    "--save-file",
    help="Saving output to a file.",
)


args = parser.parse_args()
file = args.save_file
analysis = args.analysis.upper()

message.welcome_msg_func(file)

try:
    if analysis == "U" or analysis == "USER":
        if file:
            linux_analysis.user_privilege_analysis(file)
        else:
            linux_analysis.user_privilege_analysis()

    elif analysis == "F" or analysis == "FILE":
        if file:
            # File and Directory Analysis (file)
            pass
        else:
            # File and Directory Analysis ()
            pass

    elif analysis == "P" or analysis == "PROCESS":
        if file:
            # Process Analysis (file)
            pass
        else:
           # Process Analysis ()
            pass

    elif analysis == "L" or analysis == "LOG":
        if file:
            # Log Analysis (file)
            pass
        else:
            # Log Analysis ()
            pass
    elif analysis == "A" or analysis == "ALL":
        if file:
            # All Analysis (file)
            pass
        else:
            # All Analysis ()
            pass
except KeyboardInterrupt:
    message.aborting_prog()