"""
Direct Groq API code-fixing — no Chrome/browser needed. Faster and more
reliable than the ChatGPT-browser route, since it skips DOM scraping
entirely. Uses the same GROQ_API_KEY already configured for chat/STT.
"""
import logging
import re

import config

logger = logging.getLogger("voice_agent.groq_fix")


def get_fix(command, error_output, file_contents: dict) -> tuple:
    """
    file_contents: {filename: content} for every relevant file.
    Returns (filename, new_code) on success, or (None, error_message) on failure.
    """
    if not config.GROQ_API_KEY:
        return None, "Groq API key set nahi hai .env me."

    files_block = "\n\n".join(
        f"--- {name} ---\n```\n{content}\n```" for name, content in file_contents.items()
    )

    prompt = (
        f"Is error ko fix karo. Command tha: {command}\n\n"
        f"Error/output:\n{error_output}\n\n"
        f"Files:\n{files_block}\n\n"
        "IMPORTANT FORMAT: jawab ka SABSE PEHLA word bilkul yeh hona chahiye: "
        "FILE: <exact filename with extension> — jis file me badlav karna hai. "
        "Uske turant baad, usi file ka poora corrected code do (markdown code "
        "fence ``` ke andar), aur kuch extra text mat likho."
    )

    try:
        from groq import Groq

        client = Groq(api_key=config.GROQ_API_KEY)
        response = client.chat.completions.create(
            model=config.GROQ_LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
        )
        reply = response.choices[0].message.content.strip()
    except Exception as exc:  # noqa: BLE001
        logger.error("Groq fix request failed: %s", exc)
        return None, f"Groq se jawab nahi mila: {exc}"

    file_match = re.search(r"(?i)file:?\**\s*`?(\S+?\.(?:py|js|jsx|ts|tsx))`?", reply)
    if not file_match:
        return None, "Groq ne file ka naam nahi bataya."
    filename = file_match.group(1)

    code_match = re.search(r"```(?:\w+)?\n(.*?)```", reply, re.DOTALL)
    if not code_match:
        return None, "Groq ke jawab me code block nahi mila."
    new_code = code_match.group(1).strip()

    logger.info("Groq fix generated for %s", filename)
    return filename, new_code

def get_new_feature(description: str) -> tuple:
    """Returns (filename, code) for a brand-new feature, or (None, error_message)."""
    if not config.GROQ_API_KEY:
        return None, "Groq API key set nahi hai .env me."

    prompt = (
        f"Mujhe yeh feature chahiye: {description}\n\n"
        "Pehle decide karo yeh feature kis language me best banega (Python, "
        "JavaScript, React/.jsx, ya TypeScript).\n\n"
        "IMPORTANT FORMAT: jawab ka SABSE PEHLA word bilkul yeh hona chahiye: "
        "FILE: <filename.ext> — sahi extension ke saath (.py, .js, .jsx, .ts, "
        "ya .tsx). Uske turant baad, us file ka poora code do (markdown code "
        "fence ``` ke andar), aur kuch extra text mat likho."
    )

    try:
        from groq import Groq

        client = Groq(api_key=config.GROQ_API_KEY)
        response = client.chat.completions.create(
            model=config.GROQ_LLM_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
        )
        reply = response.choices[0].message.content.strip()
    except Exception as exc:  # noqa: BLE001
        logger.error("Groq feature request failed: %s", exc)
        return None, f"Groq se jawab nahi mila: {exc}"

    file_match = re.search(r"(?i)file:?\**\s*`?(\S+?\.(?:py|js|jsx|ts|tsx))`?", reply)
    if not file_match:
        return None, "Groq ne file ka naam nahi bataya."
    filename = file_match.group(1)

    code_match = re.search(r"```(?:\w+)?\n(.*?)```", reply, re.DOTALL)
    if not code_match:
        return None, "Groq ke jawab me code block nahi mila."
    new_code = code_match.group(1).strip()

    logger.info("Groq feature generated: %s", filename)
    return filename, new_code


_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a file's content from the project folder",
            "parameters": {
                "type": "object",
                "properties": {"filename": {"type": "string"}},
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write/overwrite a file in the project folder",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string"},
                    "content": {"type": "string"},
                },
                "required": ["filename", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run a shell command in the project folder",
            "parameters": {
                "type": "object",
                "properties": {"command": {"type": "string"}},
                "required": ["command"],
            },
        },
    },
]

def _execute_tool(name: str, args: dict, project_root) -> str:
    if name == "read_file":
        target = (project_root / args["filename"]).resolve()
        if not target.exists():
            return f"Error: {args['filename']} not found."
        return target.read_text(encoding="utf-8", errors="replace")

    if name == "write_file":
        target = (project_root / args["filename"]).resolve()
        target.write_text(args["content"], encoding="utf-8")
        return f"Written {args['filename']}."

    if name == "run_command":
        import subprocess
        result = subprocess.run(
            args["command"], cwd=project_root, shell=True,
            capture_output=True, text=True, timeout=30,
        )
        output = (result.stdout or "") + (result.stderr or "")
        status = "SUCCESS" if result.returncode == 0 else f"FAILED (exit {result.returncode})"
        return f"{status}\n{output.strip()[:1500]}"

    return f"Unknown tool: {name}"

def run_agentic_task(task_description: str, project_root, max_steps: int = 6) -> str:
    from groq import Groq
    from core import mcp_client
    import json

    if not config.GROQ_API_KEY:
        return "Groq API key set nahi hai."

    async def _inner(session):
        client = Groq(api_key=config.GROQ_API_KEY)

        mcp_tools = await session._list()
        groq_tools = [
            {
                "type": "function",
                "function": {
                    "name": t.name,
                    "description": t.description or "",
                    "parameters": t.input_schema,
                },
            }
            for t in mcp_tools
        ]

        await session._call("set_project", {"path": str(project_root)})

        messages = [
            {"role": "system", "content": (
                "Tum ek coding agent ho jo MCP tools use karta hai. Task "
                "complete karne ke liye jitni baar zaroori ho tools call "
                "karo. Project pehle se set hai, set_project dobara mat "
                "bolo. Jab task complete ho jaye, normal text reply do."
            )},
            {"role": "user", "content": task_description},
        ]

        for _ in range(max_steps):
            response = client.chat.completions.create(
                model=config.GROQ_LLM_MODEL,
                messages=messages,
                tools=groq_tools,
                max_tokens=2000,
            )
            msg = response.choices[0].message

            if not msg.tool_calls:
                return msg.content or "Task complete."

            messages.append(msg)
            for call in msg.tool_calls:
                args = json.loads(call.function.arguments)
                result = await session._call(call.function.name, args)
                logger.info("MCP tool called: %s", call.function.name)
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result,
                })

        return "Max steps reach ho gaye."

    return mcp_client.run_session_task(_inner)