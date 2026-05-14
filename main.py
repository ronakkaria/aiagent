import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
import prompts
from call_function import available_functions, call_function
import sys

def generate_content(client, messages, verbose):
    for attempt in range(20):

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=prompts.system_prompt, 
                temperature=0,
                tools=[available_functions]
            )
        )

        messages += response.candidates

        if response.usage_metadata is None:
            raise RuntimeError("something went wrong when requesting the LLM response")

        if verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        print("Response:")
        function_results = []
        if (response.function_calls and len(response.function_calls) > 0):
            for function_call in response.function_calls:
                function_result = call_function(function_call)
                if len(function_result.parts) == 0:
                    raise Exception("Function returned a non empty parts list")
                if function_result.parts[0].function_response is None:
                    raise Exception("The function response of parts list is of None type")
                if function_result.parts[0].function_response.response is None:
                    raise Exception("The response is None")
                if verbose:
                    print(f"-> {function_result.parts[0].function_response.response}")
                function_results.append(function_result.parts[0])
        else:
            print(response.text)
            break

        messages.append(types.Content(role="user", parts=function_results))

        if attempt == 20 - 1:
            print('The agent could not arrive at an answer after 20 messages. Exiting.')
            sys.exit(1)

def main():

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("ensure your .env file has an api key")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
    generate_content(client, messages, args.verbose)

if __name__ == "__main__":
    main()
