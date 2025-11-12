import os
import sys
import requests


def main():
    if len(sys.argv) < 3:
        print("Usage: python scripts/upload_sample.py <token> <file_path> [task_id]")
        sys.exit(1)
    token = sys.argv[1]
    file_path = sys.argv[2]
    task_id = sys.argv[3] if len(sys.argv) > 3 else None

    base_url = os.environ.get("API_BASE_URL", "http://localhost:8000")
    url = f"{base_url}/api/attachments/upload/"
    headers = {"Authorization": f"Bearer {token}"}

    with open(file_path, "rb") as f:
        files = {"file": (os.path.basename(file_path), f)}
        data = {"task_id": task_id} if task_id else {}
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=60)
    print(resp.status_code)
    print(resp.text)


if __name__ == "__main__":
    main()


