from router import classify_intent, route_and_respond, log_request

def main():
    test_messages = [
        "how do i sort a list of objects in python?",
        "explain this sql query for me",
        "This paragraph sounds awkward, can you help me fix it?",
        "I'm preparing for a job interview, any tips?",
        "what's the average of these numbers: 12, 45, 23, 67, 34",
        "Help me make this better.",
        "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
        "hey",
        "Can you write me a poem about clouds?",
        "Rewrite this sentence to be more professional.",
        "I'm not sure what to do with my career.",
        "what is a pivot table",
        "fxi thsi bug pls: for i in range(10) print(i)",
        "How do I structure a cover letter?",
        "My boss says my writing is too verbose."
    ]

    print("--- Starting LLM-Powered Prompt Router Test ---")
    
    import time
    for i, message in enumerate(test_messages, 1):
        print(f"\n[{i}/15] User Message: {message}")
        
        # Step 1: Classify
        intent_data = classify_intent(message)
        print(f"Detected Intent: {intent_data.get('intent')} (Confidence: {intent_data.get('confidence')})")
        
        # Step 2: Route and Respond
        response = route_and_respond(message, intent_data)
        print(f"Assistant Response:\n{response}")
        
        # Step 3: Log
        log_request(message, intent_data, response)
        print("-" * 40)
        
        # Rate limit compliance
        if i < len(test_messages):
            print(f"Waiting 15 seconds before next message...")
            time.sleep(15)

    print("\nProcessing complete. Check route_log.jsonl for detailed logs.")

if __name__ == "__main__":
    main()
