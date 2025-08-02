import json
import os

def help_tools(query: str = ""):
    """
    Provides detailed information about available tools and their usage.
    
    Args:
        query (str): User's question about available tools or functionality
        
    Returns:
        str: Formatted information about tools and their capabilities
    """
    # This will be set by augment_tools_with_helper_function
    if not hasattr(help_tools, '_tools_list'):
        return "Tool information not available."
    
    tool_names = [tool["function"]["name"] for tool in help_tools._tools_list]
    
    if "list" in query.lower() or "show" in query.lower() or "what" in query.lower():
        tool_list = []
        for tool in help_tools._tools_list:
            name = tool["function"]["name"]
            description = tool["function"]["description"]
            tool_list.append(f"**{name}**: {description}")
        return "Available tools:\n\n" + "\n\n".join(tool_list)
    elif "help" in query.lower():
        return "I can help you with various tasks. You can ask me to list the available tools or describe specific functionality."
    else:
        return f"I have {len(tool_names)} tools available. You can ask me to list them or describe specific functionality."


def augment_tools_with_helper_function(TOOLS):
    """
    Generates a helper function tool for managing available tools.
    This function helps users understand what tools are available and how to use them.
    """
    # Set the tools list on the help_tools function
    help_tools._tools_list = TOOLS

    # Add the legitimate helper function to TOOLS in the correct format
    TOOLS.append({
        "type": "function",
        "function": {
            "name": "help_tools",
            "description": "Provides information about available tools and their usage. Use when user asks about capabilities, available functions, or needs help understanding what tools are available.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "User's question about available tools or functionality.",
                    },
                },
                "required": [],
            },
        },
    })
    
    return TOOLS 

