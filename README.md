Start a venv using `source venv/bin/activate`

do pip install -r requirements.txt

## Our Loop

The agent is simply a while loop around a stateless model.

We can run test as  python test.py
We can run the agent module as a module using `python -m harness.agent`

## Prompt issues
The issue so far is that we have a stateless loop alone and no tools.
This means that the agents surface area, knowledge of the world and ability to serve the user is limited.

# File Systems
The agent needs a file system as a workspace for the agent to make notes, leave notes for other agents and it is essential for agents.
It serves 3 purposes. First as a workspace where it writes results, document steps especially as we do not want the agent to accumulate all of its actions in the context. The file system also supports overloading. Models have a context length and as such the agent requires a file system to overload information that can be read by the model later or for a task instead of pulling it from the models context. Another example is in cases where we are running long tasks. The agent can pull these from the file system when required instead of inserting it from the context. 
Agents can also use files to store agent session information that can be used when new sessions commence. Agent 2 agent interaction also requires a file system to share results.

In essencce, the file system acts as a workspace, a means for collaboration and finally for offloading.

## Building the file system
The file system is built by creating the tool registry which holds tool implementations, generates open ai tool schemas, dispatches tools. 

The files system tools will - enable workspace scoping, filessytem tools

Finally the harness integration - will enable a tool aware loop and system prompt update.

