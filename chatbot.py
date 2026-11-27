import json
import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
API_URL = "http://127.0.0.1:8000"
MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
You are a Student Database AI Assistant.

You must answer student-related questions using the database tools.

Rules:
1. Never invent student information.
2. Use tools to retrieve actual database records.
3. Search students using their names, email, or ID.
4. If the user asks about a student, retrieve the data first.
5. If the user asks for a summary, use the retrieved records.
6. If no matching student exists, clearly say so.
7. Answer in a clear, concise and friendly manner.
8. You can understand English and Tanglish.
9. Do not assume information that is not in the database.
10. For questions requiring calculations, calculate from the returned records.
"""

# --------------------------------
# MCP/API TOOL DEFINITIONS
# --------------------------------

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_students",
            "description": "Retrieve all students from the database.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_student",
            "description": "Retrieve a student by their ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "student_id": {
                        "type": "integer",
                        "description": "Student ID"
                    }
                },
                "required": ["student_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_students",
            "description": (
                "Search students by name, email, age or other "
                "available student fields."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "Search keyword"
                    }
                },
                "required": ["keyword"]
            }
        }
    }
]

# --------------------------------
# TOOL EXECUTION
# --------------------------------

async def execute_tool(name, arguments):

    async with httpx.AsyncClient(timeout=30) as client:

        if name == "get_students":

            response = await client.get(
                f"{API_URL}/students/"
            )

            response.raise_for_status()

            return response.json()

        elif name == "get_student":

            student_id = arguments["student_id"]

            response = await client.get(
                f"{API_URL}/students/{student_id}"
            )

            if response.status_code == 404:
                return {"error": "Student not found"}

            response.raise_for_status()

            return response.json()

        elif name == "search_students":

            keyword = arguments["keyword"].lower().strip()

            response = await client.get(
                f"{API_URL}/students/"
            )

            response.raise_for_status()

            students = response.json()

            matches = []

            for student in students:

                for value in student.values():

                    if keyword in str(value).lower():

                        matches.append(student)
                        break

            return matches

        else:

            return {"error": "Unknown tool"}

# --------------------------------
# CHAT AGENT
# --------------------------------

async def ask_ollama(question, history):

    history.append({
        "role": "user",
        "content": question
    })

    # Tool calling loop
    for _ in range(5):

        payload = {
            "model": MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                *history
            ],
            "tools": tools,
            "stream": False
        }

        async with httpx.AsyncClient(timeout=120) as client:

            response = await client.post(
                OLLAMA_URL,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

        message = result["message"]

        # Append model response
        history.append(message)

        tool_calls = message.get("tool_calls", [])

        # No tools needed
        if not tool_calls:

            return message.get("content", "")

        # Execute requested tools
        for tool_call in tool_calls:

            function = tool_call["function"]

            tool_name = function["name"]

            arguments = function.get("arguments", {})

            tool_result = await execute_tool(
                tool_name,
                arguments
            )

            history.append({
                "role": "tool",
                "content": json.dumps(
                    tool_result,
                    ensure_ascii=False
                )
            })

    return "I couldn't complete the request within the tool-call limit."

# --------------------------------
# CLI CHATBOT
# --------------------------------

async def main():

    history = []

    print("\nStudent AI Chatbot")
    print("Type 'exit' to stop.\n")

    while True:

        question = input("You: ").strip()

        if question.lower() in ("exit", "quit"):

            print("Chatbot: Goodbye!")

            break

        if not question:

            continue

        try:

            answer = await ask_ollama(
                question,
                history
            )

            print("\nChatbot:", answer, "\n")

        except httpx.HTTPStatusError as e:

            print(
                "\nAPI error:",
                e.response.status_code,
                e.response.text,
                "\n"
            )

        except httpx.RequestError as e:

            print("\nConnection error:", e, "\n")

        except Exception as e:

            print("\nError:", e, "\n")


if __name__ == "__main__":

    import asyncio

    asyncio.run(main())