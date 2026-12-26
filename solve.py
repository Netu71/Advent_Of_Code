import sys
import subprocess
from pathlib import Path


def main():
    # Read the command-line arguments
    day = sys.argv[1]
    input_path = Path(sys.argv[2]).resolve()

    # Find the solution for the selected day
    root = Path(__file__).resolve().parent
    solution_path = root / day / f"{day}.py"

    # Execute the selected solution
    subprocess.run(
        [sys.executable, str(solution_path), str(input_path)],
        check=True
    )


if __name__ == "__main__":
    main()