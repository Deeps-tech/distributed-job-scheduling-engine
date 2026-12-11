
import os
import signal
import subprocess
import sys
import time

processes = []

def start_process(name, command):
    print(f"Starting {name}...", flush=True)
    process = subprocess.Popen(command)
    processes.append((name, process))

def shutdown(signum=None, frame=None):
    print("Shutting down all processes...", flush=True)

    for name, process in processes:
        if process.poll() is None:
            process.terminate()

    for name, process in processes:
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()

    sys.exit(0)

signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)

start_process(
    "Scheduler",
    [sys.executable, "-m", "app.services.scheduler"]
)

start_process(
    "Worker",
    [sys.executable, "-m", "app.services.worker"]
)

start_process(
    "API",
    [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "0.0.0.0",
        "--port",
        os.environ.get("PORT", "8000")
    ]
)

print("PulseQueue processes started.", flush=True)

while True:
    for name, process in processes:
        exit_code = process.poll()

        if exit_code is not None:
            print(
                f"{name} stopped with exit code {exit_code}.",
                flush=True
            )
            shutdown()

    time.sleep(5)
