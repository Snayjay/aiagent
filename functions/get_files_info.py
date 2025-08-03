import os
import subprocess
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        dir_path = os.path.abspath(os.path.join(working_directory, directory))
        working_directory_abs = os.path.abspath(working_directory)

        if not dir_path.startswith(working_directory_abs):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(dir_path):
            return f'Error: "{directory}" is not a directory'

        result_lines = []
        for item in os.listdir(dir_path):
            item_path = os.path.join(dir_path, item)
            try:
                is_dir = os.path.isdir(item_path)
                if not is_dir:  # <-- Only add files, skip directories
                    size = os.path.getsize(item_path)
                    result_lines.append(f"- {item}: file_size={size} bytes")
            except Exception as e:
                result_lines.append(f"- {item}: Error retrieving info: {str(e)}")

        return "\n".join(result_lines)
    except Exception as e:
        return f"Error: {str(e)}"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself."
            ),
        },
    ),
)

def get_file_content(args):
    file_path = args.get('file_path')
    if not file_path:
        return "Error: 'file_path' is required"
    if not os.path.isfile(file_path):
        return f"Error: File '{file_path}' does not exist"
    try:
        with open(file_path, 'r') as f:
            return f.read()
    except Exception as e:
        return str(e)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read the contents of a file relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to read within the working directory."
            ),
        },
        required=["file_path"],
    ),
)



def run_python_file(args):
    file_path = args.get('file_path')
    args_list = args.get('args', [])  # optional args list

    if not file_path:
        return "Error: 'file_path' is required"
    if not os.path.isfile(file_path):
        return f"Error: File '{file_path}' does not exist"

    try:
        cmd = ["python3", file_path] + args_list
        
        # Capture both stdout and stderr merged into stdout
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Combine stdout and stderr into one output string
        combined_output = (result.stdout or "") + (result.stderr or "")

        if result.returncode != 0:
            # Return combined output including errors if any error occurred
            return f"Error: {combined_output.strip()}"
        return combined_output.strip()
    except Exception as e:
        return str(e)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a Python script located within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python script to run, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)


def write_file(args):
    file_path = args.get('file_path')
    content = args.get('content')
    if not file_path or content is None:
        return "Error: 'file_path' and 'content' are required"
    try:
        with open(file_path, 'w') as f:
            f.write(content)
        return f"Successfully wrote content to {file_path}"
    except Exception as e:
        return str(e)

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite files as directed",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
 	    "file_path": types.Schema(
            type=types.Type.STRING,
            description="The path to the file to write."
            ),
            "content": types.Schema(
            type=types.Type.STRING,
            description="Content to write into the file."
            ),
        }
    ),
)
