import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
        working_abs = os.path.abspath(working_directory)
        dir_abs = os.path.abspath(os.path.join(working_directory, directory))

        if not dir_abs.startswith(working_abs):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        elif not os.path.isdir(dir_abs):
            return f'Error: "{directory}" is not a directory'
        else:
            try:
                contents_unsorted = os.listdir(dir_abs)
                contents = sorted(contents_unsorted, key = lambda content: (os.path.isdir(os.path.abspath(os.path.join(dir_abs, content))), content.lower()))
                contents_list = []
                for content in contents:
                    full_path = os.path.abspath(os.path.join(dir_abs, content))
                    file_size = 0
                    file_size = os.path.getsize(full_path)
                    is_dir = os.path.isdir(full_path)
                    contents_list.append(f" - {content}: file_size={file_size} bytes, is_dir={is_dir}")
                return "\n".join(contents_list)
            except Exception as e:
                return f"Error: {e}"
