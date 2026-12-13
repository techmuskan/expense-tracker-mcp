def main() -> None:
    """Start the Expense Tracker MCP server."""
    from .server import main as run_server

    run_server()
