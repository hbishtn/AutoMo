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