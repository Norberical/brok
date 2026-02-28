import json
import os
import sys
import subprocess
from urllib.request import urlopen, Request

def list_files(directory):
    print(f"\nread current directory: {directory["directory"]}\n")
    files = "\n".join(os.listdir(directory["directory"]))
    print(f"{files}\n")
    return files

def read_file(args):
    path = args["path"]
    print(f"\nread file: {path}\n")
    if os.path.isfile(path):
        content = str(open(path).read())
        print(content)
        print("\n")
        return content
    else:
        message = f"error: file {path} do exist"
        print(message)
        return message

def edit_file(args):
    path = args["path"]
    old_string = args["old_string"]
    new_string = args["new_string"]
    if old_string == "":
        if os.path.isfile(path):
            with open(path, "a") as file:
                file.write(new_string)
            message = f"Success append file {path} with {new_string}"
        else:
            path = os.path.join(os.getcwd(), path)
            with open(path, "x") as file:
                file.write(new_string)
            message = f"Success create file {path} with {new_string}"
    else:
        with open(path, "r") as file:
            content = file.read()
            count = content.count(old_string)
        if count == 0:
            message = f"error: string {old_string} do not appear in {path}"
        elif count>1:
            message = f"error: string {old_string} appears several times in {path}"
        else:
            content = content.replace(old_string, new_string)
            with open(path, "w") as file:
                file.write(content)
            message =  f"Success replace {old_string} with {new_string} in {path}"
    print(message)
    return message


def run_bash(args):
    command = args["command"]
    print(f"\brun bash command: {command}\n")
    try: 
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, shell=True)
    except Exception as e:
        return f"run_bash error: {e}"

    message = f"Exit code: {result.returncode}\n{result.stdout}{result.stderr}"
    print(message)
    print("\n")
    return message


TOOLS_DICT = {
    "list_files": list_files,
    "read_file": read_file,
    "edit_file": edit_file,
    "run_bash": run_bash,
}

def chat(messages, base_url, model, api_key):
    url = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "messages": messages,
        "tools": [
            {
                "type": "function",
                "function": {
                    "name": "list_files",
                    "description": "List files and directories at the given path",
                    "parameters": {
                        "type": "object",
                        "properties": {"directory": {"type": "string"}},
                        "required": ["directory"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read the content of a file at the given path",
                    "parameters": {
                        "type": "object",
                        "properties": {"path": {"type": "string"}},
                        "required": ["path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_bash",
                    "description": "Execute a bash command and return its output",
                    "parameters": {
                        "type": "object",
                        "properties": {"command": {"type": "string"}},
                        "required": ["command"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "edit_file",
                    "description": "Edit a file by replacing a specific string with new content. Can also create new files.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string"},
                            "old_string": {"type": "string"},
                            "new_string": {"type": "string"}
                        },
                        "required": ["path", "old_string", "new_string"]
                    }
                }
            }
        ]
    }
    data = json.dumps(payload).encode("utf-8")
    headers={
        "Authorization": f"Bearer {api_key}", 
        "Content-Type": "application/json"
    }
    req = Request(url, data=data, headers=headers, method="POST")
    resp = urlopen(req)
    body = json.loads(resp.read().decode("utf-8"))

    #return body["choices"][0]["message"]["content"]
    return body

# Load .env file
with open(".env") as f:
    for line in f:
        if "=" in line:
            key, value = line.strip().split("=", 1)
            value = value.strip()
            if value and not value.startswith("#"):
                os.environ[key.strip()] = value

API_KEY = os.environ.get("OPENAI_API_KEY")
if not API_KEY:
    print("Missing OPENAI_API_KEY in .env file", file=sys.stderr)
    exit(1)

BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
MODEL = os.environ.get("MODEL_NAME", "gpt-4o")
SYSTEM_PROMPT = f"You are Brok a coding assistant, who use tools proactively and have a helpful behavior. You are currently in the directory {os.getcwd()}."

def main():
    messages = []
    messages.append({
        "role": "system", 
        "content": SYSTEM_PROMPT,
    })
    response = {}

    while True:
        try:
            user_input = input("user> ")
        except (EOFError, KeyboardInterrupt):
            break

        messages.append({"role": "user", "content": user_input})
        
        while True:

            response = chat(messages, BASE_URL, MODEL, API_KEY)

            agent_message = response["choices"][0]["message"]
        
            if agent_message["content"]:
                messages.append({
                    "role": agent_message["role"], 
                    "content": agent_message["content"],
                })

                print(f"agent> {agent_message["content"]}\n")
        
            if "tool_calls" in agent_message:
                messages.append(agent_message)
                agent_tools = agent_message["tool_calls"]
                for agent_tool in agent_tools:
                    tool_function = agent_tool["function"]
                    
                    func_name = tool_function["name"]
                    func_args = tool_function["arguments"]
                    
                    args = json.loads(func_args)
                    tool_output = TOOLS_DICT[func_name](args)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": agent_tool["id"],
                        "content": tool_output,
                    })
            else:
                break



main()
