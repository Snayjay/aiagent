import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import (
    get_files_info,
    get_file_content,
    write_file,
    run_python_file,
    schema_get_files_info,
    schema_get_file_content,
    schema_write_file,
    schema_run_python_file,
)

## This is just a test to see if my code is being changed when I make updates in VS Code

def call_function(function_call_part: types.FunctionCall, verbose=False) -> types.Content:

    # with each test scenario, 2 variables are passed. Function name and (opt) arguments - set to false
    function_name = function_call_part.name
    args = function_call_part.args or {}

    try:
        # Print which function is being called
        print(f"- Calling function: {function_name}")

        # If function is get_files_info
        if function_name == "get_files_info":
            #directory = args.get("directory", ".")
            # passes result for get_files_info scenario
            result = get_files_info(working_directory=".", directory="./" )
            
            # if function is get_file_content
        elif function_name == "get_file_content":
            file_path = args.get("file_path")
            if not file_path:
                raise ValueError("file_path is required for get_file_content")

            normalized_path = os.path.normpath(file_path)
            working_dir_norm = os.path.normpath("./calculator")
            if not (normalized_path == working_dir_norm or normalized_path.startswith(working_dir_norm + os.sep)):
                safe_path = os.path.join("./calculator", normalized_path)
            else:
                safe_path = normalized_path

            # passes result for get_file_content scenario
            result = get_file_content({"file_path": safe_path})

        # if function is Write_file
        elif function_name == "write_file":
            file_path = args.get("file_path")
            content = args.get("content")
            if not file_path:
                raise ValueError("file_path is required for write_file")

            normalized_path = os.path.normpath(file_path)
            working_dir_norm = os.path.normpath("./calculator")
            if not (normalized_path == working_dir_norm or normalized_path.startswith(working_dir_norm + os.sep)):
                safe_path = os.path.join("./calculator", normalized_path)
            else:
                safe_path = normalized_path

            # passes result for write_file scenario
            result = write_file({
                "file_path": safe_path,
                "content": content,
            })

        # if function is run_python_file
        elif function_name == "run_python_file":
            file_path = args.get("file_path")
            if not file_path:
                raise ValueError("file_path is required for run_python_file")

            normalized_path = os.path.normpath(file_path)
            working_dir_norm = os.path.normpath("./calculator")

            # If it's a simple relative filename (no slashes) and missing working directory, prepend it
            if (not (file_path.startswith("./") or file_path.startswith("/"))
                    and "/" not in file_path and not file_path.startswith(working_dir_norm)):
                safe_path = os.path.join("./calculator", normalized_path)
            # If starts with "./" but not the working directory, replace with working directory prefix
            elif file_path.startswith("./") and not normalized_path.startswith(working_dir_norm):
                safe_path = os.path.join("./calculator", normalized_path[3:] if normalized_path.startswith("./") else normalized_path)
            else:
                safe_path = normalized_path

            # passes result for run_python_file scenario
            result = run_python_file({"file_path": safe_path})

        # error handling if function is other than the provided functions
        else:
            return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_name,
                        response={"error": f"Unknown function: {function_name}"},
                    )
                ],
            )

    # error handling for other than unknown functions
    except Exception as e:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Exception: {str(e)}"},
                )
            ],
        )
    # the magic
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                # line gives reponse to user based on the individual functions above - result lines
                response={"result": result},
            )
        ],
    )




def main():
    # Load environment variables from .env file
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    # Validate that prompt argument is supplied
    if len(sys.argv) < 2:
        print("Error: Prompt argument is required.\nUsage: uv run main.py \"Your prompt here\"", file=sys.stderr)
        sys.exit(1)

    # Assign prompt from command line argument
    prompt = sys.argv[1]

    # Assign system prompt to override or provide context for user prompt
    system_prompt = """
Before answering any question about code behavior, always:
1. Use get_files_info to list all files in the './calculator' directory.
2. Use get_file_content to read the contents of each file in that directory and child directories.
3. Only then, answer the user's question using the information from all files.
5. Do not tell me the steps as you are doing them, just answer the question at the end.
4. Use bulleted lists to summarize the information in your response where appropriate.
Do not ask the user which file to read.
"""


    # Create tool registration with schema declarations
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    # Initialize the Gemini client
    client = genai.Client(api_key=api_key)

    # Compose user message content
    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)]),
    ]

    verbose = '--verbose' in sys.argv
    max_iterations = 20

    # Generate AI content with tool support (to understand this, you need to read up on AI API imported from
    # google.genai... if then statements use arguments known to the API and sytax is found at 
    # https://ai.google.dev/gemini-api/docs - go there to understand this better:  Code was written by AI.
    try:
        for iteration in range(max_iterations):
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                ),
            )

            # Add all candidate contents to the conversation history
            if hasattr(response, "candidates") and response.candidates:
                for candidate in response.candidates:
                    if hasattr(candidate, "content") and candidate.content:
                        messages.append(candidate.content)

            # If the model returned a final text response, print and exit
            if hasattr(response, "text") and response.text:
                print(response.text)
                if verbose and hasattr(response, "usage_metadata"):
                    usage = response.usage_metadata
                    print(f"User prompt: {prompt}")
                    print(f"Prompt tokens: {usage.prompt_token_count}")
                    print(f"Response tokens: {usage.candidates_token_count}")
                    break

            # If there are function calls, handle them and append tool response
            if response.function_calls:
                tool_response_parts = []
                for function_call_part in response.function_calls:
                    function_call_result = call_function(function_call_part, verbose=verbose)

                    # Validate response structure
                    if (
                        not function_call_result.parts or
                        not hasattr(function_call_result.parts[0], "function_response") or
                        not function_call_result.parts[0].function_response or
                        not function_call_result.parts[0].function_response.response
                    ):
                        raise RuntimeError(
                            "call_function did not return a valid function_response with a response"
                        )
                    tool_response_parts.extend(function_call_result.parts)
                    # Append the tool response to the conversation
                    messages.append(
                        types.Content(
                            role="tool",
                            parts=tool_response_parts
                        )    
                    )


                    if verbose:
                        response_content = function_call_result.parts[0].function_response.response
                        print(f"-> {response_content}")
            else:
                # If no function calls and no text, break to avoid infinite loop
                break
        else:
            print("Max iterations reached without a final response.")    

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
