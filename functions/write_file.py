import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes specified content to the specified file path, relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path of the file relative to the working directory"
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The actual contents that need to be written to the file"
            )
        },
        required=["file_path", "content"]
    )
)

def write_file(working_directory, file_path, content):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_file = os.path.commonpath([working_dir_abs, target_file_path]) == working_dir_abs

        if not valid_target_file:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(target_file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs('/'.join(target_file_path.split('/')[:-1]), exist_ok=True)

        with open(target_file_path, 'w') as f:
            f.write(content)

        return f'Successfully wrote to "{target_file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f'Something went wrong. Message: {e}'
