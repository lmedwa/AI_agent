import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:

        working_dirctory_abs = os.path.abspath(working_directory)
        full_path_to_target_dir = os.path.normpath(os.path.join(working_dirctory_abs, directory))
        valid_target_dir = os.path.commonpath([working_dirctory_abs, full_path_to_target_dir]) == working_dirctory_abs
        
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
        if not os.path.isdir(full_path_to_target_dir):
            return f'Error: "{directory}" is not a directory.'
    
        lines = []

        for file_name in os.listdir(full_path_to_target_dir):
            file_path = os.path.join(full_path_to_target_dir, file_name)
            file_size = os.path.getsize(file_path)
            is_dir = os.path.isdir(file_path)
            lines.append(f"- {file_name}: file_size={file_size} bytes, is_dir={is_dir}")
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {str(e)}"
    
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)