from functions.get_files_info import (
    get_files_info,
    get_file_content,
    write_file,
    run_python_file,
)
from google.genai import types
import os



def test_list_dir():
    print("Running test_list_dir...")
    result = get_files_info(working_directory=".", directory=".")
    if isinstance(result, str) and ("Error" not in result):
        # Filter out directories
        lines = result.strip().splitlines()
        files_only_lines = [line for line in lines if "is_dir=True" not in line]
        
        # Optionally print files only
        filtered_result = "\n".join(files_only_lines)
        print("Filtered files only:\n", filtered_result)

        # Basic pass/fail logic can check if expected files exist:
        expected_files = ["README.md", "lorem.txt"]
        if all(any(filename in line for line in files_only_lines) for filename in expected_files):
            print("PASS: test_list_dir")
        else:
            print("FAIL: test_list_dir (missing files)")
            print("Result:", filtered_result)
    else:
        print("FAIL: test_list_dir (error or wrong type)")
        print("Result:", result)



def test_read_nonexistent_file():
    print("Running test_read_nonexistent_file...")
    args = {"file_path": "nonexistent_file.txt", "working_directory": "."}
    result = get_file_content(args)
    if "does not exist" in result:
        print("PASS: test_read_nonexistent_file")
    else:
        print("FAIL: test_read_nonexistent_file")
        print("Result:", result)



def test_write_and_read_file():
    print("Running test_write_and_read_file...")
    test_file = "./calculator/test_write_file.txt"
    content = "Hello, test!"
    write_args = {"file_path": test_file, "content": content, "working_directory": "."}
    write_result = write_file(write_args)

    if "Successfully wrote" in write_result:
        read_args = {"file_path": test_file, "working_directory": "."}
        read_result = get_file_content(read_args)
        if read_result == content:
            print("PASS: test_write_and_read_file")
        else:
            print("FAIL: test_write_and_read_file (content mismatch)")
            print("Read content:", read_result)
    else:
        print("FAIL: test_write_and_read_file (write failed)")
        print("Write result:", write_result)

    # Cleanup test file
    try:
        os.remove(test_file)
    except Exception:
        pass



def test_run_python_file():
    print("Running test_run_python_file...")
    # Create a small test Python file to run
    test_script = "./calculator/test_script.py"
    script_content = "print('Hello from test script')"
    with open(test_script, "w") as f:
        f.write(script_content)

    args = {"file_path": test_script, "args": [], "working_directory": "."}
    result = run_python_file(args)

    if "Hello from test script" in result:
        print("PASS: test_run_python_file")
    else:
        print("FAIL: test_run_python_file")
        print("Result:", result)

    # Cleanup test script
    try:
        os.remove(test_script)
    except Exception:
        pass




# Run all tests:
if __name__ == "__main__":
    test_list_dir()
    test_read_nonexistent_file()
    test_write_and_read_file()
    test_run_python_file()

