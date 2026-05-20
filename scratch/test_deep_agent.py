import os
from deepagents import create_deep_agent
from langchain_core.tools import tool

@tool
def get_weather(location: str):
    """Returns the weather for a location."""
    return f"The weather in {location} is sunny."

def test_agent():
    print("Initializing Deep Agent with Groq...")
    agent = create_deep_agent(
        model="groq:llama-3.3-70b-versatile",
        tools=[get_weather],
        system_prompt="""
        You are a weather assistant. 
        
        CRITICAL: To call a tool, you MUST use this exact format:
        <function=tool_name>{"arg1": "value"}</function>
        
        Example: <function=get_weather>{"location": "Bangalore"}</function>
        """
    )
    
    print("Invoking agent...")
    try:
        # We use a simple task that requires tool calling
        result = agent.invoke({
            "messages": [{"role": "user", "content": "What's the weather in Bangalore?"}]
        })
        print("\n--- AGENT RESPONSE ---")
        print(result["messages"][-1].content)
        print("\n--- MESSAGE HISTORY ---")
        for msg in result["messages"]:
            print(f"[{msg.type}] {msg.content}")
            if hasattr(msg, "tool_calls"):
                print(f"   Tool Calls: {msg.tool_calls}")
    except Exception as e:
        print(f"\n--- ERROR ---")
        print(e)

if __name__ == "__main__":
    test_agent()
