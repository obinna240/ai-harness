Start a venv using `source venv/bin/activate`

do pip install -r requirements.txt

## Our Loop

The agent is simply a while loop around a stateless model.

We can run test as  python test.py
We can run the agent module as a module using `python -m harness.agent`

## Prompt issues
The issue so far is that we have a stateless loop alone and no tools.
This means that the agents surface area, knowledge of the world and ability to serve the user is limited.