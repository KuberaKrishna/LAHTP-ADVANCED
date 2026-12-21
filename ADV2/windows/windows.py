from argparse import ArgumentParser

from libs import message, windows_analysis

if message.general_checkup() is True:
    parser = ArgumentParser(
        description="Local Privilege Escalation Detection Tools (Linux) v0.1",
        usage="%(prog)s analysis [-sF file_name.txt]",
        suggest_on_error=True,
    )
    parser.add_argument(
        "analysis",
        help="""
        Mention which area you need to check
        [USER, FILE(includes directory), PROCESS, REGISTRY, LOG, ALL)]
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
    available_argument = [
        "USER",
        "FILE",
        "PROCESS",
        "REGISTRY",
        "LOG",
        "ALL",
        "U",
        "F",
        "P",
        "R",
        "L",
        "A",
    ]
    if analysis in available_argument:
        message.welcome_msg_func(file)

        try:
            if analysis == "U" or analysis == "USER":
                if file:
                    windows_analysis.user_privilege_analysis(file)
                else:
                    windows_analysis.user_privilege_analysis()

            elif analysis == "F" or analysis == "FILE":
                if file:
                    windows_analysis.file_and_directory_permissions(file)
                else:
                    windows_analysis.file_and_directory_permissions()

            elif analysis == "P" or analysis == "PROCESS":
                if file:
                    windows_analysis.process_analysis(file)
                else:
                    windows_analysis.process_analysis()

            elif analysis == "R" or analysis == "REGISTRY":
                if file:
                    windows_analysis.registry_analysis(file)
                else:
                    windows_analysis.registry_analysis()

            elif analysis == "L" or analysis == "LOG":
                if file:
                    windows_analysis.log_analysis(file)
                else:
                    windows_analysis.log_analysis()
            elif analysis == "A" or analysis == "ALL":
                if file:
                    windows_analysis.all_analysis(file)
                else:
                    windows_analysis.all_analysis()
        except KeyboardInterrupt:
            message.aborting_prog()
    else:
        message.invalid_arguments(args.analysis, available_argument)
