import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified python file, relative to the working directory, with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the python file to run, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="The optional list of arguments for the python program"
            )
        },
        required=["file_path"]
    )
)

def run_python_file(working_directory, file_path, args=None):
    try:

        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_path = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if not valid_target_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file_path]
        if args and len(args) > 0:
            command.extend(args)

        result = subprocess.run(command, capture_output=True, text=True, timeout=30, cwd=working_directory)
        
        result_messages = []
        if result.returncode != 0:
            result_messages.append(f'Process exited with code {result.returncode}')
        
        if not result.stdout and not result.stderr:
            result_messages.append('No output produced')

        if result.stdout:
            result_messages.append(f'STDOUT: {result.stdout}')
        if result.stderr:
            result_messages.append(f'STDERR: {result.stderr}')

        return '\n'.join(result_messages)

    except Exception as e:
        return f"Error: executing Python file: {e}"







