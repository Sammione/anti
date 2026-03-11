import docker
import os
from ..config import settings

client = docker.from_env()

def execute_in_sandbox(command: str, workdir: str):
    """
    Executes a command inside a Docker container for safety.
    """
    try:
        container = client.containers.run(
            image=settings.DOCKER_IMAGE,
            command=command,
            volumes={os.path.abspath(workdir): {'bind': '/app', 'mode': 'rw'}},
            working_dir='/app',
            detach=True,
            remove=True
        )
        result = container.wait()
        logs = container.logs().decode('utf-8')
        return {
            "exit_code": result['StatusCode'],
            "output": logs
        }
    except Exception as e:
        return {
            "exit_code": 1,
            "output": str(e)
        }

def run_tests(workdir: str):
    """
    Attempts to find and run tests automatically.
    """
    # Simple check for pytest or unittest
    return execute_in_sandbox("pytest", workdir)
