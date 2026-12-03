
from agent import get_agent_response, reset_customer_session

CUSTOMER_ID = "DemoCustomer001"

print("=" * 50)
print("       E-COMMERCE AI SHOPPING ASSISTANT")
print("=" * 50)
print("Type 'exit' to quit.")
print("Type 'reset' to start a new conversation.")
print("-" * 50)

while True:

    message = input("\nYou: ").strip()

    if message.lower() == "exit":
        print("Goodbye!")
        break

    if message.lower() == "reset":
        reset_customer_session(CUSTOMER_ID)
        print("Conversation reset successfully.")
        continue

    if not message:
        continue

    try:
        response = get_agent_response(
            CUSTOMER_ID,
            message
        )

        print("\nAI Agent:", response)

    except Exception as error:
        print("\nError:", error)
