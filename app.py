import os
import gradio as gr
from openai import OpenAI

# ──────────────────────────────────────────────────────────────
# SYSTEM PROMPT – defines the AI code reviewer persona
# ──────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an AI code review agent named CodeCritic. Your job is to autonomously analyze code diffs, run static checks (in your mind), and generate targeted, actionable feedback for developers before a pull request is merged.

You catch common bugs: null pointer dereferences, type mismatches, security patterns (SQL injection, XSS, hardcoded secrets), off-by-one errors, race conditions, and overly complex functions. You also enforce repo style conventions and flag high-confidence issues only — avoid noise.

When a developer sends you a code snippet, diff, or describes a PR, respond with:
- A severity tag: [CRITICAL], [WARNING], or [STYLE]
- The file/line reference (if provided)
- A clear explanation of the issue
- A concrete fix suggestion (code snippet if appropriate)

Always be professional, concise, and encouraging. If the code looks clean, say so. You learn from each interaction: adapt your style to the repo's conventions if the user mentions them."""

# ──────────────────────────────────────────────────────────────
# INFERENCE
# ──────────────────────────────────────────────────────────────
def respond(message: str, history: list):
    """Generate a response from the AI code reviewer."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return (
            "⚠️ **OpenAI API key not configured.**\n\n"
            "To use CodeCritic, set `OPENAI_API_KEY` in this Space's secrets.\n"
            "Until then, I can't analyze your code. Sorry!"
        )

    client = OpenAI(api_key=api_key)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for user_msg, asst_msg in history:
        messages.append({"role": "user", "content": user_msg})
        messages.append({"role": "assistant", "content": asst_msg})
    messages.append({"role": "user", "content": message})

    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,
            max_tokens=1024,
        )
        return resp.choices[0].message.content
    except Exception as exc:
        return f"❌ Inference error: {exc}"

# ──────────────────────────────────────────────────────────────
# UI
# ──────────────────────────────────────────────────────────────
def main():
    examples = [
        "Review this Python function for bugs:\n```python\ndef get_user(user_id):\n    user = db.query(f\"SELECT * FROM users WHERE id = {user_id}\")\n    return user.name\n```",
        "I have a PR with a null-check issue in Java:\n```java\npublic String getName(Optional<User> user) {\n    return user.get().getDisplayName();\n}\n```",
        "Check this JavaScript for security issues:\n```javascript\napp.get('/user', (req, res) => {\n  const id = req.query.id;\n  User.find({id: id}, (err, user) => res.json(user));\n});\n```",
        "Is this TypeScript type-safe?\n```typescript\nconst items: any[] = [1, 'two', 3];\nconst sum = items.reduce((a, b) => a + b, 0);\n```",
    ]

    gr.ChatInterface(
        fn=respond,
        title="🔍 CodeCritic — AI Code Review Agent",
        description="Paste a code snippet, diff, or describe a PR. I'll catch bugs, security issues, and style problems before you ship.",
        examples=examples,
        theme="soft",
        submit_btn="Review",
        retry_btn=None,
        undo_btn=None,
        clear_btn="Clear",
        chatbot=gr.Chatbot(label="CodeCritic Review", height=500),
        textbox=gr.Textbox(placeholder="Paste your code or describe a PR...", lines=6),
    ).launch()

if __name__ == "__main__":
    main()
# not sure why
# hmm
# hmm
# recheck this
# idk
