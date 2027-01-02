from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file

# client = OpenAI(api_key=os.getenv("GROQ_API_KEY"))
client = OpenAI(
    api_key=os.environ.get("GROK_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Hello! Can you help me with a programming question?"}
    ],
    extra_body={},
)

# response = client.responses.create(
#     input="Explain the importance of fast language models",
#     model="openai/gpt-oss-20b",
# )

# print(response.output_text)

print(response.choices[0].message.content)