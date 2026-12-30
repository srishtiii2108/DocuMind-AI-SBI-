
from llm.cohere_client import get_cohere_client

def main():
    print("=" * 50)
    print("COHERE LIVE API TEST")
    print("=" * 50)

    client = get_cohere_client()

    response = client.chat(
        model="command-a-plus-05-2026",
        messages=[
            {
                "role": "user",
                "content": (
                    "Explain in two simple sentences how "
                    "Generative AI can help reconstruct "
                    "multi-page banking tables."
                )
            }
        ],
        max_tokens=120
    )

    print("\nCOHERE RESPONSE:")
    for content_item in response.message.content:
        if content_item.type == "text":
            print(content_item.text)

    print("\nLIVE API TEST COMPLETED")

if __name__ == "__main__":
    main()
