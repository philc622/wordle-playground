import pytest
from unittest.mock import patch, MagicMock
import os
import datetime
from wordle.gmail_cleanup import cleanup_quordle_emails

@patch("wordle.gmail_cleanup.imaplib.IMAP4_SSL")
@patch.dict(os.environ, {"GMAIL_EMAIL": "test@gmail.com", "GMAIL_APP_PASSWORD": "password"})
def test_cleanup_quordle_emails_success(mock_imap):
    # Setup mock
    mock_mail = MagicMock()
    mock_imap.return_value = mock_mail

    # Mock search response: found 2 emails
    mock_mail.search.return_value = ("OK", [b"1 2"])

    # Run the function
    cleanup_quordle_emails()

    # Verify IMAP calls
    mock_mail.login.assert_called_once_with("test@gmail.com", "password")
    mock_mail.select.assert_called_once_with("INBOX")

    # Verify search query contains "Quordle" and "BEFORE"
    args, _ = mock_mail.search.call_args
    query = args[1]
    assert 'SUBJECT "Quordle"' in query
    assert "BEFORE" in query

    # Verify delete and expunge calls
    assert mock_mail.store.call_count == 2
    mock_mail.store.assert_any_call(b"1", "+FLAGS", "\\Deleted")
    mock_mail.store.assert_any_call(b"2", "+FLAGS", "\\Deleted")
    mock_mail.expunge.assert_called_once()
    mock_mail.logout.assert_called_once()

@patch("wordle.gmail_cleanup.imaplib.IMAP4_SSL")
@patch.dict(os.environ, {"GMAIL_EMAIL": "test@gmail.com", "GMAIL_APP_PASSWORD": "password"})
def test_cleanup_quordle_emails_none_found(mock_imap):
    # Setup mock
    mock_mail = MagicMock()
    mock_imap.return_value = mock_mail

    # Mock search response: no emails found
    mock_mail.search.return_value = ("OK", [b""])

    # Run the function
    cleanup_quordle_emails()

    # Verify delete and expunge NOT called
    mock_mail.store.assert_not_called()
    mock_mail.expunge.assert_not_called()
    mock_mail.logout.assert_called_once()

@patch.dict(os.environ, {}, clear=True)
@patch("builtins.print")
def test_cleanup_quordle_emails_missing_env(mock_print):
    cleanup_quordle_emails()
    mock_print.assert_called_with("Error: GMAIL_EMAIL and GMAIL_APP_PASSWORD environment variables must be set.")

@patch("wordle.gmail_cleanup.imaplib.IMAP4_SSL")
@patch.dict(os.environ, {"GMAIL_EMAIL": "test@gmail.com", "GMAIL_APP_PASSWORD": "password"})
@patch("builtins.print")
def test_cleanup_quordle_emails_exception(mock_print, mock_imap):
    mock_mail = MagicMock()
    mock_imap.return_value = mock_mail
    mock_mail.login.side_effect = Exception("Auth failed")

    cleanup_quordle_emails()

    mock_print.assert_called_with("An error occurred: Auth failed")
