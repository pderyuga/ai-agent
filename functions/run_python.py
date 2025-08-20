import os
import sys
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Edecutes a Python file with optional arguments, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the python file to execute, relative to the working directory. Must be a valid Python file.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to pass to the Python file.",
                ),
                description="Optional arguments to pass to the Python file.",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    working_dir_abs = os.path.abspath(working_directory)
    file_path_abs = os.path.abspath(os.path.join(working_directory, file_path))

    if not file_path_abs.startswith(working_dir_abs):
         return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.exists(file_path_abs):
         return f'Error: File "{file_path}" not found.'
    
    if not file_path_abs.endswith('.py'):
         return f'Error: "{file_path}" is not a Python file.'
    
    python_executable = sys.executable
    command = [python_executable, file_path_abs] + args
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, cwd=working_dir_abs)
        results = []
        if result.stdout:
            results.append(f"STDOUT: {result.stdout}")
        if result.stderr:
            results.append(f"STDERR: {result.stderr}")
        if result.returncode != 0:
            results.append(f"\nProcess exited with code {result.returncode}")
            return results
        
        return "\n".join(results) if results else "No output produced."
    except Exception as e:
         return f"Error: executing Python file: {e}"
    
