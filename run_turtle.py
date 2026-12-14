#Jason Baffour
from pathlib import Path
import subprocess
import sys

# Check if the user provided a Turtle source file
if len(sys.argv) != 2:
    sys.exit("Usage: python3 run_turtle.py <file.turtle>")

# Locate the project folder and output files
root = Path(__file__).resolve().parent
source = Path(sys.argv[1]).resolve()
tc_file = root / "output.tc"
svg_file = root / "output.svg"

if not source.is_file():
    sys.exit(f"Source file not found: {source}")

# Compile the Turtle source file into instructions
subprocess.run(
    [sys.executable, str(root / "src/main.py"), str(source), str(tc_file)],
    cwd=root,
    check=True
)

# Execute the generated instructions to create an SVG drawing
result = subprocess.run(
    [sys.executable, str(root / "src/run_vm.py"), str(tc_file), str(svg_file)],
    cwd=root,
    check=False
)

if result.returncode != 0:
    sys.exit(result.returncode)

print(f"SVG drawing generated: {svg_file}") 
