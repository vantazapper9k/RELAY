
import sys
import shlex
import sqlite3

from engine import RelayEngine
from storage import RelayStorage
from allocator import AutoAllocator


HELP = """
RELAY v0.1

create <project>
rename <old_name> <new_name>
delete <project>
allocate <project> <amount>
consume <project> <amount>
release <project> <amount>
transfer <source> <target> <amount>
auto <reserve>
status
history
help
exit
"""


def handle_command(storage, relay, command, args):

    if command == "status":
        print(relay.get_status())

        for name, project in relay.projects.items():
            print(name, project)

        return []

    if command == "history":
        for event in storage.get_events():
            print(event)

        return []

    if command == "help":
        print(HELP)
        return []

    if command == "create":
        name, = args
        relay.create_project(name)

        return [("CREATE", name, 0)]

    if command in ("allocate", "consume", "release"):
        name, amount = args
        amount = int(amount)

        operations = {
            "allocate": relay.allocate,
            "consume": relay.consume,
            "release": relay.release
        }

        operations[command](name, amount)

        return [(command.upper(), name, amount)]

    if command == "transfer":
        source, target, amount = args
        amount = int(amount)

        relay.transfer(source, target, amount)

        return [
            ("TRANSFER", f"{source} -> {target}", amount)
        ]

    if command == "auto":
        reserve, = args
        reserve = int(reserve)

        profiles = {}

        for name in relay.projects:
            print(f"\nProject: {name}")

            priority = int(input("Priority (1-5): "))
            demand = int(input("Demand (0-10): "))

            profiles[name] = {
                "priority": priority,
                "demand": demand
            }

        allocator = AutoAllocator(relay)
        plan = allocator.create_plan(profiles, reserve)

        print("PLAN:", plan)

        allocator.execute_plan(plan)

        return [
            ("AUTO_ALLOCATE", name, amount)
            for name, amount in plan.items()
            if amount > 0
        ]
    
    if command == "rename":
        old_name, new_name = args
        relay.rename_project(old_name, new_name)

        return [
            ("RENAME", f"{old_name} -> {new_name}", 0)
        ]

    if command == "delete":
        name, = args
        released = relay.delete_project(name)

        events = []

        if released > 0:
            events.append(("RELEASE", name, released))

        events.append(("DELETE", name, 0))

        return events

    raise ValueError("Unknown command")


def main():
    db_path = sys.argv[1] if len(sys.argv) > 1 else "relay.db"
    storage = RelayStorage(db_path)

    try:
        if storage.load() is None:
            storage.save(RelayEngine(100))

        print(HELP)

        while True:
            try:
                parts = shlex.split(input("\nrelay> "))

                if not parts:
                    continue

                command, *args = parts
                command = command.lower()

                if command == "exit":
                    break

                relay = storage.load()

                events = handle_command(
                    storage, relay, command, args
                )

                if events:
                    storage.save(relay, events=events)
                    print("SUCCESS:", relay.get_status())

            except (ValueError, KeyError, sqlite3.Error) as e:
                print("ERROR:", e)

            except (KeyboardInterrupt, EOFError):
                break

    finally:
        storage.close()


if __name__ == "__main__":
    main()
