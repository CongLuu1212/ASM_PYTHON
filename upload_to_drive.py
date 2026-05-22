"""
Simple script to upload a file to Google Drive and make it shareable.

Setup (one-time):
1. Enable Google Drive API in Google Cloud Console and create OAuth 2.0 Client ID (Desktop app).
2. Download `credentials.json` and place it in this project folder.
3. Install dependencies:
   pip install --user google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

Usage:
   python upload_to_drive.py /path/to/your/video.mp4

After running the script it prints the shareable link which you can paste into README.md.

Note: This script opens a browser for OAuth consent the first time.
"""
import os
import sys
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/drive.file', 'https://www.googleapis.com/auth/drive']


def get_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w', encoding='utf-8') as token:
            token.write(creds.to_json())
    service = build('drive', 'v3', credentials=creds)
    return service


def upload_file(filepath):
    service = get_service()
    file_metadata = {'name': os.path.basename(filepath)}
    media = MediaFileUpload(filepath, resumable=True)
    file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
    file_id = file.get('id')
    # Make file shareable (anyone with link can view)
    service.permissions().create(fileId=file_id, body={'type': 'anyone', 'role': 'reader'}).execute()
    link = f'https://drive.google.com/file/d/{file_id}/view?usp=sharing'
    return link


def main():
    if len(sys.argv) < 2:
        print('Usage: python upload_to_drive.py /path/to/file')
        sys.exit(1)
    path = sys.argv[1]
    if not os.path.exists(path):
        print('File not found:', path)
        sys.exit(1)
    link = upload_file(path)
    print('Uploaded. Shareable link:')
    print(link)


if __name__ == '__main__':
    main()
