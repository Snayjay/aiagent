import os
import subprocess

def run_python_file(working_directory, file_path, args=[]):

    original_file_path = file_path
    working_directory = os.path.abspath(working_directory)
    file_path = os.path.abspath(os.path.join(working_directory, file_path))



    # if the file_path is outside the working, return a string with an error
    if not file_path.startswith(working_directory + os.sep):
        return f'Error: Cannot execute "{original_file_path}" as it is outside the permitted working directory'
    # if the filej_path doesn't exist, return a string
    if not os.path.isfile(file_path):
        return f'Error: File "{os.path.basename(file_path)}" not found.'
    # if the file doesn't end with ".py", return an error string
    if not file_path.endswith(".py"):
        return f'Error: "{os.path.basename(file_path)}" is not a Python file.'

    try:

        completed_process = subprocess.run(
            ["python", file_path] + args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            cwd=working_directory,
            text=True,
        )

        stdout = completed_process.stdout.strip()
        stderr = completed_process.stderr.strip()

        output_parts = []

        if stdout:
            output_parts.append(f"STDOUT: {stdout}")
        if stderr:
            output_parts.append(f"STDOUT: {stderr}")

        if completed_process.returncode != 0:
            output_parts.append(f"Process exited with code {completed_process.returncode}")

        if not output_parts:
            return "No output produced."

        return "\n".join(output_parts)

    except Exception as e:
        return f"Error: {str(e)}"

