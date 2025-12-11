import json
import os
import argparse

def main():
    """
    Updates the video ID for the dashboard.
    """
    parser = argparse.ArgumentParser(description="Update YouTube video ID.")
    parser.add_argument("video_id", type=str, help="YouTube Video ID")
    args = parser.parse_args()
    
    docs_data_dir = os.path.join("docs", "data")
    os.makedirs(docs_data_dir, exist_ok=True)
    
    data = {"videoId": args.video_id}
    
    with open(os.path.join(docs_data_dir, "video.json"), "w") as f:
        json.dump(data, f, indent=2)
        
    print(f"Video ID updated to {args.video_id}")

if __name__ == "__main__":
    main()
