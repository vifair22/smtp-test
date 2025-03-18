import smtplib
from email.message import EmailMessage
import os
import mimetypes

# Collect user input
smtp_server = input("SMTP server: ")
smtp_port = int(input("SMTP port: "))
tls_input = input("Use TLS/StartTLS? (yes/no): ").strip().lower()
use_tls = tls_input in ["y", "yes"]
username = input("Username (press enter if not needed): ")
password = input("Password (press enter if not needed): ")
from_addr = input("From: ")
to_addr = input("To: ")
subject = input("Subject: ")
body = input("Body: ")

# Compose the email
msg = EmailMessage()
msg['Subject'] = subject
msg['From'] = from_addr
msg['To'] = to_addr
msg.set_content(body)

# Optional file attachment
attachment_path = input("Enter file path for attachment (or press enter to skip): ").strip()
if attachment_path:
    if os.path.exists(attachment_path):
        # Guess the MIME type of the file
        ctype, encoding = mimetypes.guess_type(attachment_path)
        if ctype is None or encoding is not None:
            ctype = 'application/octet-stream'
        maintype, subtype = ctype.split('/', 1)
        with open(attachment_path, 'rb') as f:
            file_data = f.read()
        # Attach the file
        msg.add_attachment(file_data, maintype=maintype, subtype=subtype,
                           filename=os.path.basename(attachment_path))
    else:
        print("File not found. Skipping attachment.")

try:
    # Establish connection and enable debugging output
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.set_debuglevel(1)  # Prints the conversation for debugging

        if use_tls:
            server.starttls()
            server.ehlo()  # Refresh capabilities after starting TLS
        
        if username and password:
            server.login(username, password)
        
        server.send_message(msg)
    
    print("Email sent successfully!")
except Exception as e:
    print("Failed to send email:", e)
