import subprocess
import sys
import time

def main():
    print("=======================================")
    print("🚀 Starting Secure File Transfer System")
    print("=======================================")
    
    # Start the socket server
    print("[*] Starting Local Socket Server...")
    server_process = subprocess.Popen([sys.executable, "-m", "server.server"])
    
    # Small delay to ensure server binds to port
    time.sleep(1)
    
    # Start the Flask Web App
    print("[*] Starting Web Interface...")
    web_process = subprocess.Popen([sys.executable, "-m", "frontend.app"])
    
    print("=======================================")
    print("✅ System is running!")
    print("👉 Open http://127.0.0.1:5000 on this computer to get the QR code.")
    print("Press Ctrl+C to stop both servers.")
    print("=======================================")
    
    try:
        # Keep main thread alive waiting for subprocesses
        server_process.wait()
        web_process.wait()
    except KeyboardInterrupt:
        print("\n[*] Shutting down servers gracefully...")
        server_process.terminate()
        web_process.terminate()
        server_process.wait()
        web_process.wait()
        print("✅ Shutdown complete.")

if __name__ == "__main__":
    main()
