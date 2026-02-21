from google.cloud import firestore
from google.oauth2 import service_account

credentials = service_account.Credentials.from_service_account_file(
    "firebase_credentials.json"
)

database = firestore.Client(credentials=credentials)