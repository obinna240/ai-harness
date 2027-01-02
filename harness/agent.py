import os
from dotenv import load_dotenv
from openai import OpenAI
import json
from harness.tools import registry

load_dotenv()  # Load environment variables from .env file


MODEL = "openai/gpt-oss-20b"
BASE_URL="https://api.groq.com/openai/v1"
SYSTEM_PROMPT = """
    You are a personal assistant capable of managing my finances, keeping tabs on incoming emails, letters and documents and running on my computer with access to my yahoo email and gmail.
    Be concise. Use easy to understand terms and language. Provide responses as tables that can work in csv format.
    You have access to file system tools -cread, list, mkdir, delete - operating on a workspace directory. Use them whenever a task involves reading, modifying, creating or organizaing files. Paths are relative to the workspace root. Prefer reading and writing real files over describing them in conversation.
"""

client = OpenAI(
    api_key=os.environ.get("GROK_API_KEY"),
    base_url= BASE_URL,
)


def run():
    """Run the agent's conversation loop until the user decides to exit."""
    
    # messages = []
        
    messages = [{"role": "system", "content": SYSTEM_PROMPT},]
    
    print("Welcome to the AI Harness! Type 'exit' to quit.")
    while True:

        #1. Get the user's input
        user_input = input("You: ").strip()
        
        #2. Check if the user wants to exit
        if user_input.lower() in {"exit", "quit"}:
            print("Exiting the AI Harness. Goodbye!")
            break

        #3. Check if the user enters an empty string or is blank
        if not user_input:
            print("Please enter a valid input.")
            continue

        #4. Append the user's message to the history
        messages.append({"role": "user", "content": user_input})

        #5. Call the model to get a response
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            extra_body={},
            tools=registry.get_schemas()
        )

        # # Print the assistant's response
        # ASSISTANT_RESPONSE = response.choices[0].message.content
        # print(f"Assistant: {ASSISTANT_RESPONSE}")

        # #6. Append the assistant's response to the history
        # messages.append({"role": "assistant", "content": ASSISTANT_RESPONSE})
        message = response.choices[0].message
        if message.tool_calls:
            messages.append(message)

            for call in message.tool_calls:
                arguments = json.loads(call.function.arguments)
                result = registry.dispatch(call.function.name, arguments)
                messages.append({"role": "tool", 
                                 "tool_call_id": call.id,
                                 "content": result,
                                 })
                print(f"Tool call detected: {call.function.name} with arguments: {call.function.arguments}")
            
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                extra_body={},
                tools=registry.get_schemas()
            )

            message = response.choices[0].message
            print(f"Assistant: {message.content}")
            # Append the tool's response to the conversation history
            messages.append({"role": "assistant", "content": message.content})

if __name__ == "__main__":
    run()
