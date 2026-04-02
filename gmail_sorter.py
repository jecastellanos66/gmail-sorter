import os
import base64
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


def authenticate():
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def list_messages(service, query="", max_results=100):
    results = service.users().messages().list(
        userId="me", q=query, maxResults=max_results
    ).execute()
    return results.get("messages", [])


def get_message(service, msg_id):
    return service.users().messages().get(userId="me", id=msg_id, format="full").execute()


def get_header(message, name):
    headers = message["payload"].get("headers", [])
    for header in headers:
        if header["name"].lower() == name.lower():
            return header["value"]
    return ""


def apply_label(service, msg_id, label_id):
    service.users().messages().modify(
        userId="me",
        id=msg_id,
        body={"addLabelIds": [label_id]},
    ).execute()


def get_or_create_label(service, name):
    labels = service.users().labels().list(userId="me").execute().get("labels", [])
    for label in labels:
        if label["name"].lower() == name.lower():
            return label["id"]
    created = service.users().labels().create(
        userId="me", body={"name": name}
    ).execute()
    return created["id"]


def sort_emails(service, rules):
    """
    rules: list of dicts with keys:
        - query: Gmail search query string
        - label: label name to apply
    """
    for rule in rules:
        label_id = get_or_create_label(service, rule["label"])
        messages = list_messages(service, query=rule["query"])
        for msg in messages:
            apply_label(service, msg["id"], label_id)
        print(f"Applied label '{rule['label']}' to {len(messages)} messages.")


def main():
    service = authenticate()

    rules = [
        {"query": "from:newsletter@example.com", "label": "Newsletters"},
        {"query": "subject:invoice OR subject:receipt", "label": "Finance"},
        {"query": "from:github.com", "label": "GitHub"},
    ]

    sort_emails(service, rules)


if __name__ == "__main__":
    main()
