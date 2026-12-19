"""MCP server that exposes add, multiply and divide as shared tools."""

from fastmcp import FastMCP

mcp = FastMCP("math")


@mcp.tool
def add(a: float, b: float) -> float:
    """Add two numbers and return the sum."""
    return a + b


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers and return the product."""
    return a * b


@mcp.tool
def divide(a: float, b: float) -> float:
    """Divide a by b and return the quotient."""
    if b == 0:
        # FastMCP sends this back to the client as a tool error the agent can explain.
        raise ValueError("Cannot divide by zero")
    return a / b


if __name__ == "__main__":
    # stdio: the client starts this script as a subprocess and talks over stdin/stdout.
    mcp.run(transport="stdio")
