DANGEROUS_ACTIONS = {
    "file_delete",
    "send_whatsapp",
    "send_gmail",
    "shutdown_windows",
    "restart_windows",
    "sleep_windows",
}


def ask_confirmation(description):
    answer = input(
        "\n⚠️ JARVIS CONFIRMATION\n"
        + description
        + "\nProceed? [y/N]: "
    ).strip().lower()

    return answer in {"y", "yes"}
