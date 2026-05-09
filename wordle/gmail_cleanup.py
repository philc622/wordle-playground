import imaplib
import os
import datetime
from datetime import timedelta

def cleanup_quordle_emails():
    """
    Deletes Gmail emails with "Quordle" in the subject that are older than 30 days.
    Requires GMAIL_EMAIL and GMAIL_APP_PASSWORD environment variables.
    """
    email_addr = os.environ.get("GMAIL_EMAIL")
    app_password = os.environ.get("GMAIL_APP_PASSWORD")

    if not email_addr or not app_password:
        print("Error: GMAIL_EMAIL and GMAIL_APP_PASSWORD environment variables must be set.")
        return

    try:
        # Connect to Gmail IMAP server
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email_addr, app_password)

        # We select INBOX, but one could also search "[Gmail]/All Mail"
        # depending on where the emails are kept.
        mail.select("INBOX")

        # Calculate date 30 days ago
        cutoff_date = datetime.datetime.now() - timedelta(days=30)
        date_str = cutoff_date.strftime("%d-%b-%Y")

        # Search for emails: SUBJECT "Quordle" and BEFORE <date>
        search_query = f'(SUBJECT "Quordle" BEFORE {date_str})'

        status, data = mail.search(None, search_query)

        if status != "OK":
            print(f"Search failed: {status}")
            return

        email_ids = data[0].split()
        count = len(email_ids)

        if count == 0:
            print("No matching emails found older than 30 days.")
        else:
            print(f"Found {count} emails to delete.")
            for eid in email_ids:
                mail.store(eid, "+FLAGS", "\\Deleted")

            mail.expunge()
            print(f"Successfully deleted {count} emails.")

        mail.logout()

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    cleanup_quordle_emails()
