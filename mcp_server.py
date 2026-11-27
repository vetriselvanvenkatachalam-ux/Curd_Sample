import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Student CRUD MCP")

API_URL = "http://127.0.0.1:8000"


# CREATE
@mcp.tool()
async def create_student(name: str, email: str, age: int):
    """Create a new student in the database."""

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_URL}/students/",
            json={
                "name": name,
                "email": email,
                "age": age
            }
        )

        response.raise_for_status()
        return response.json()


# READ ALL
@mcp.tool()
async def get_students():
    """Get all student records."""

    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_URL}/students/")
        response.raise_for_status()
        return response.json()


# READ ONE
@mcp.tool()
async def get_student(student_id: int):
    """Get a student by ID."""

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_URL}/students/{student_id}"
        )

        response.raise_for_status()
        return response.json()


# UPDATE
@mcp.tool()
async def update_student(
    student_id: int,
    name: str,
    email: str,
    age: int
):
    """Update an existing student."""

    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{API_URL}/students/{student_id}",
            json={
                "name": name,
                "email": email,
                "age": age
            }
        )

        response.raise_for_status()
        return response.json()


# DELETE
@mcp.tool()
async def delete_student(student_id: int):
    """Delete a student by ID."""

    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{API_URL}/students/{student_id}"
        )

        response.raise_for_status()
        return response.json()


if __name__ == "__main__":
    mcp.run(transport="stdio")