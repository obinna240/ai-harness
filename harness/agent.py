import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # Load environment variables from .env file


MODEL = "openai/gpt-oss-20b"

client = OpenAI(
    api_key=os.environ.get("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

def run():
    """Run the agent's conversation loop until the user decides to exit."""
    
    messages = []
        
    # messages = [{"role": "system", "content": "You are a helpful assistant."},]
    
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
        )

        # Print the assistant's response
        ASSISTANT_RESPONSE = response.choices[0].message.content
        print(f"Assistant: {ASSISTANT_RESPONSE}")

        #6. Append the assistant's response to the history
        messages.append({"role": "assistant", "content": ASSISTANT_RESPONSE})



if __name__ == "__main__":
    run()