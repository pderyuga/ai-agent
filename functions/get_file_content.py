import os
from config import MAX_FILE_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the contents of the specified file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)

def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    file_path_abs = os.path.abspath(os.path.join(working_directory, file_path))

    if not file_path_abs.startswith(working_dir_abs):
         return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    elif not os.path.isfile(file_path_abs):
         return f'Error: File not found or is not a regular file: "{file_path}"'
    else:
        try:
            with open(file_path_abs, "r") as f:
                file_content_string = f.read(MAX_FILE_CHARS)
                if len(file_content_string) == MAX_FILE_CHARS:
                    return file_content_string + f'[...File "{file_path}" truncated at {MAX_FILE_CHARS} characters]'
                else:
                    return file_content_string 
        except Exception as e:
            return f'Error reading file "{file_path}": {e}'
