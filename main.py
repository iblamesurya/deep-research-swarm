import os
import sys
import asyncio
from dotenv import load_dotenv
from core.swarm import Swarm

def main():
    # Load environment variables from .env file
    load_dotenv()
    
    # Check if API key is present
    if not os.environ.get("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY is not set in the environment.")
        print("Please add it to the .env file.")
        sys.exit(1)
        
    print("Deep Research Agent Swarm Initialized")
    print("=====================================")
    
    # Get user input
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        try:
            topic = input("Enter a research topic: ")
        except KeyboardInterrupt:
            print("\nExiting.")
            sys.exit(0)
            
    if not topic.strip():
        print("Topic cannot be empty.")
        sys.exit(1)
        
    # Run the swarm
    swarm = Swarm()
    
    try:
        final_report = asyncio.run(swarm.execute(topic))
        
        print("\n=====================================")
        print("         FINAL REPORT                ")
        print("=====================================\n")
        print(final_report)
        print("\n=====================================")
        
        # Save output to file
        output_filename = "final_report.md"
        with open(output_filename, "w", encoding="utf-8") as f:
            f.write(f"# Deep Research Report: {topic}\n\n")
            f.write(final_report)
            
        print(f"\nReport saved to {output_filename}")
        
    except Exception as e:
        print(f"\nAn error occurred during swarm execution: {e}")

if __name__ == "__main__":
    main()
