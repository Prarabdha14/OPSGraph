import sys
from incidents.memory_leak import trigger_leak
from incidents.db_exhaustion import trigger_db_exhaustion

def main():
    if len(sys.argv) < 2:
        print("Usage: python chaos.py [leak|db|both]")
        return

    cmd = sys.argv[1].lower()

    if cmd == "leak":
        trigger_leak(iterations=50)
    elif cmd == "db":
        trigger_db_exhaustion(iterations=50)
    elif cmd == "both":
        print("Triggering FULL SYSTEM MELTDOWN...")
        # This will trigger both issues simultaneously
        trigger_leak(iterations=30)
        trigger_db_exhaustion(iterations=30)
    else:
        print("Unknown command!")

if __name__ == "__main__":
    main()
