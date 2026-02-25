import sys
import os

from main import run_crew

def test():
    try:
        print("Starting crew run...")
        os.makedirs('data', exist_ok=True)
        # Create a dummy pdf using pypdf to avoid parsing errors
        with open('data/sample.pdf', 'wb') as f:
            f.write(b"%PDF-1.4\n% dummy\n")
        
        res = run_crew("Analyze tech risks", "data/sample.pdf")
        print("\n\nSUCCESS! Output:")
        # Print structured logic if available
        if hasattr(res, 'json_dict'):
            print(res.json_dict)
        else:
            print(res)
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"FAILED: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test()
