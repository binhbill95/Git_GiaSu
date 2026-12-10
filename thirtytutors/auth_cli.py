"""Console-only administrator bootstrap and account creation."""

import argparse
import getpass

from . import auth


def _read_account(role_label: str) -> tuple[str, str, str]:
    username = input(f"{role_label} username: ").strip()
    display_name = input(f"{role_label} display name: ").strip()
    password = getpass.getpass(f"{role_label} password (8-128 characters): ")
    confirmation = getpass.getpass("Confirm password: ")
    if password != confirmation:
        raise ValueError("Passwords do not match.")
    return username, display_name, password


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage local TutorFlow authentication.")
    parser.add_argument("command", choices=["create-admin", "create-editor"])
    args = parser.parse_args()

    auth.init_db()
    if args.command == "create-admin":
        try:
            username, display_name, password = _read_account("Admin")
            account = auth.bootstrap_admin(username, display_name, password)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Created administrator @{account.username}. Existing local profiles were assigned to this account.")
        return

    if auth.account_count() == 0:
        parser.error("Create an administrator first.")
    try:
        username, display_name, password = _read_account("Editor")
        account = auth.create_editor_account(username, display_name, password)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Created blog editor @{account.username}.")


if __name__ == "__main__":
    main()
