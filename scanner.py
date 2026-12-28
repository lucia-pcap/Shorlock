"""Connect to a TLS server with OpenSSL and show the connection details"""
import sys
import subprocess

if len(sys.argv) < 2:
    sys.exit("Usage: python3 scanner.py host:port")

target = sys.argv[1]
print("Target:", target)

result = subprocess.run(["openssl", "s_client", "-connect", target], input="", text=True, capture_output=True, timeout=10)
print("Result:", result.stdout)