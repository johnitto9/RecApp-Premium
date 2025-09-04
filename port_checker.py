"""
Port availability checker for RecApp Premium
Helps find the first available port starting from 8002
"""

import socket
import sys

def check_port(host='localhost', port=8000):
    """Check if a specific port is available"""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex((host, port))
            return result != 0  # True if available (connection failed)
    except:
        return False

def find_free_port(start_port=8002, max_ports=100):
    """Find the first available port starting from start_port"""
    for port in range(start_port, start_port + max_ports):
        if check_port(port=port):
            return port
    return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            start_port = int(sys.argv[1])
        except:
            start_port = 8002
    else:
        start_port = 8002
    
    # Check common ports first
    busy_ports = []
    for port in [8000, 8001, 8002, 8003, 8004]:
        if not check_port(port=port):
            busy_ports.append(port)
    
    if busy_ports:
        print(f"BUSY_PORTS:{','.join(map(str, busy_ports))}")
    
    # Find free port
    free_port = find_free_port(start_port)
    if free_port:
        print(f"FREE_PORT:{free_port}")
    else:
        print("FREE_PORT:NONE")