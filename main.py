import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python import schema_run_python_file

from functions.call_function import call_function

from config import MAX_ITERATIONS

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

model_name = 'gemini-2.0-flash-001'

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

Do not ask the user questions about your function call plan, just follow the plan.
"""

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

def main():
    if len(sys.argv) > 1:
        user_prompt = sys.argv[1]
        verbose = len(sys.argv) > 2 and sys.argv[2] == '--verbose'
        messages = [
            types.Content(role="user", parts=[types.Part(text=user_prompt)]),
            ]

        for i in range(MAX_ITERATIONS):
            print(f"ITERATION: {i}")
            try:
                response = client.models.generate_content(
                model=model_name, 
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                    )
                )

                if response.text:
                    print(response.text)
                    # print("RETURNED TEXT, EXITING LOOP")
                    # break

                if response.candidates:
                    for candidate in response.candidates:
                        messages.append(candidate.content)

                if response.function_calls:
                    function_responses = []
                    for function_call_part in response.function_calls:
                        function_call_result = call_function(function_call_part, verbose)
                        if function_call_result.parts[0].function_response.response:
                            function_responses.append(types.Part(function_response=function_call_result.parts[0].function_response))
                            if verbose:
                                print(f"-> {function_call_result.parts[0].function_response.response}")
                        else:
                            raise Exception(f"FATAL: {function_call_part.name}({function_call_part.args}) returned no results")
                    messages.append(types.Content(role="user", parts=function_responses))

                if verbose:
                    print(f"User prompt: {user_prompt}")
                    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

            except Exception as e:
                print(f"ERROR: {e}")

    else:
        print('ERROR: Please provide a prompt')
        sys.exit(1)


if __name__ == "__main__":
    main()
