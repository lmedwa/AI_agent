import os
import argparse

from dotenv import load_dotenv
from google import genai 
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function




def main():
    

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError('Error occured')
    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for _ in range(20):

        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt))
        if response is None:
            raise RuntimeError('failed API request')
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print('Prompt tokens:', response.usage_metadata.prompt_token_count)
            print('Response tokens:', response.usage_metadata.candidates_token_count)

        if not response.function_calls:
            print(response.text)
            return 
        else:
            function_call_results = []
            for function_call in response.function_calls:
                function_call_response = call_function(function_call, verbose=args.verbose)
                if not function_call_response.parts:
                    raise Exception('No response from function call')
                if not function_call_response.parts[0].function_response:
                    raise Exception("No function response in function call response")
                if not function_call_response.parts[0].function_response.response:
                    raise Exception("No response in function call response's function response")
                function_call_results.append(function_call_response.parts[0])
                print(f"-> {function_call_response.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_call_results))
    
    print("Maximum iterations reached")
    sys.exit(0)

if __name__ == "__main__":
    main()

     
