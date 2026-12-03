"""Console-only first-administrator bootstrap."""

import argparse
import getpass

from . import auth


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage local TutorFlow authentication.")
    parser.add_argument("command", choices=["create-admin"])
    args = parser.parse_args()

    auth.init_db()
    if args.command == "create-admin":
        username = input("Admin username: ").strip()
        display_name = input("Admin display name: ").strip()
        password = getpass.getpass("Admin password (8-128 characters): ")
        confirmation = getpass.getpass("Confirm password: ")
        if password != confirmation:
            parser.error("Passwords do not match.")
        try:
            account = auth.bootstrap_admin(username, display_name, password)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"Created administrator @{account.username}. Existing local profiles were assigned to this account.")


if __name__ == "__main__":
    main()
