try:
    import python_daraja
    print("✅ python-daraja is installed in the environment")
except ImportError as e:
    print(f"❌ python-daraja NOT installed: {e}")

# List installed packages
import subprocess
import sys
result = subprocess.run([sys.executable, "-m", "pip", "list"], capture_output=True, text=True)
print("\nInstalled packages (filtered):")
for line in result.stdout.split('\n'):
    if 'daraja' in line.lower() or 'python-' in line.lower():
        print(line)
