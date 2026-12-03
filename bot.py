
from neonize.client import NewClient
from neonize.events import ConnectedEv, MessageEv, PairStatusEv
from neonize import extract_text

from agent import get_agent_response


# ==========================================
# 1. WHATSAPP CLIENT
# ==========================================

client = NewClient("whatsapp_session.db")


# ==========================================
# 2. CONNECTION EVENTS
# ==========================================

@client.event(ConnectedEv)
def on_connected(client, event):
    print("WhatsApp connected successfully!")
    print("AI Shopping Agent is ready.")


@client.event(PairStatusEv)
def on_paired(client, event):
    print("WhatsApp device paired successfully!")


# ==========================================
# 3. RECEIVE CUSTOMER MESSAGES
# ==========================================

@client.event(MessageEv)
def on_message(client, message):

    source = message.Info.MessageSource

    # Ignore messages sent by the bot itself
    if source.IsFromMe:
        return

    # Ignore groups and broadcast messages
    if source.IsGroup or source.Chat.Server == "broadcast":
        return

    # Extract message text
    text = extract_text(message.Message)

    if not text or not text.strip():
        return

    text = text.strip()

    # Customer WhatsApp identifier
    customer_id = source.Sender.User

    print(f"\nCustomer [{customer_id}]: {text}")

    try:
        # Send message to Gemini AI Agent
        response = get_agent_response(
            customer_id,
            text
        )

        print(f"AI Agent: {response}")

        # Send response back to WhatsApp
        client.send_message(
            source.Chat,
            response
        )

    except Exception as error:

        print(f"Error processing message: {error}")

        client.send_message(
            source.Chat,
            "Sorry, something went wrong. Please try again."
        )


# ==========================================
# 4. START WHATSAPP BOT
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("E-COMMERCE WHATSAPP AI AGENT")
    print("=" * 50)

    print("Starting WhatsApp connection...")

    client.connect()
