import subprocess
import sys
import signal
import os
import time
from threading import Thread

def get_backend_python():
    # Resolve absolute path to avoid issues with cwd
    venv_python = os.path.abspath(os.path.join("backend", ".venv", "bin", "python"))
    if os.path.exists(venv_python):
        return venv_python
    return sys.executable

def run_backend():
    print("Starting Backend...", flush=True)
    backend_python = get_backend_python()
    print(f"Using python: {backend_python}", flush=True)
    try:
        # Run the backend module
        subprocess.run([backend_python, "-m", "app"], cwd="backend", check=True)
    except subprocess.CalledProcessError as e:
        print(f"Backend failed with error: {e}", flush=True)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Backend thread error: {e}", flush=True)

def run_frontend():
    print("Starting Frontend...", flush=True)
    try:
        # Run npm run dev
        # Pass --clearScreen false to vite to prevent wiping backend logs
        subprocess.run(["npm", "run", "dev", "--", "--clearScreen", "false"], cwd="frontend", check=True)
    except subprocess.CalledProcessError as e:
        print(f"Frontend failed with error: {e}", flush=True)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Frontend thread error: {e}", flush=True)

def main():
    # Create threads for backend and frontend
    backend_thread = Thread(target=run_backend)
    frontend_thread = Thread(target=run_frontend)

    # Daemonize threads so they die when main thread dies
    backend_thread.daemon = True
    frontend_thread.daemon = True

    try:
        backend_thread.start()
        # Give backend a moment to start or fail
        time.sleep(2)
        frontend_thread.start()

        # Keep main thread alive to catch KeyboardInterrupt
        while backend_thread.is_alive() and frontend_thread.is_alive():
            time.sleep(1)
        
        if not backend_thread.is_alive():
            print("Backend thread exited unexpectedly.", flush=True)
        if not frontend_thread.is_alive():
            print("Frontend thread exited unexpectedly.", flush=True)

    except KeyboardInterrupt:
        print("\nStopping services...", flush=True)
        pass

if __name__ == "__main__":
    main()
