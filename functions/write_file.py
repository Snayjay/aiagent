import os


def write_file(working_directory, file_path, content):
    # if the file_path is outside of the working_directory, return a string with an error:
    try:
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
        if not abs_file_path.startswith(abs_working_dir):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    # if the file_path doesn't exist, create it.  As always, if there are errors, return a
    # string representing the error, prefined with "error"
        directory_name = os.path.dirname(abs_file_path)
        if not os.path.exists(directory_name):
            os.makedirs(directory_name)

    # overwrite the contents of the file with the content argument
        with open(abs_file_path, "w") as f:
            f.write(content)
    # if successful, return a string with a message
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: {str(e)}"



