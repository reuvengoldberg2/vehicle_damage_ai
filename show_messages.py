from app.database import get_all_messages

messages = get_all_messages()

for message in messages:
    print("-"*60)
    print("Message ID:",message["message_id"])
    print("Message:",message["message_text"])
    print("Received:",message["received_at"])