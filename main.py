import argparse
import getpass
import mimetypes
import smtplib
import sys
from email.message import EmailMessage
from pathlib import Path

class CustomArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.print_help(sys.stderr)
        sys.exit(2)

def prompt_if_blank(value, prompt, is_password=False):
    if value:
        return value
    if is_password:
        return getpass.getpass(prompt)
    else:
        return input(prompt)

def normalize_path_input(path_str: str) -> Path:
    path_str = path_str.strip()
    if (len(path_str) >= 2
        and path_str[0] == path_str[-1]
        and path_str[0] in ("'", '"')
    ):
        path_str = path_str[1:-1]
    return Path(path_str).expanduser()

def main():
    parser = CustomArgumentParser(description="Send an email via SMTP")
    parser.add_argument("--smtp-server", help="SMTP server hostname or IP")
    parser.add_argument("--smtp-port",   type=int, help="SMTP server port")
    parser.add_argument("--tls",
                        choices=["yes", "no"],
                        help="Use TLS/StartTLS? (yes/no)")
    parser.add_argument("--username",
                        help="Username for SMTP authentication (leave blank if none)")
    parser.add_argument("--password",
                        help="Password for SMTP authentication (leave blank to prompt)")
    parser.add_argument("--from-addr", dest="from_addr", help="From address")
    parser.add_argument("--to-addr",   dest="to_addr",   help="To address")
    parser.add_argument("--subject",   help="Email subject")
    parser.add_argument("--body",      help="Email body")
    parser.add_argument("--attachment", dest="attachment_path",
                        help="Path to file to attach (optional)")

    args = parser.parse_args()

    smtp_server     = prompt_if_blank(args.smtp_server, "SMTP server: ")
    smtp_port       = int(prompt_if_blank(
                            str(args.smtp_port) if args.smtp_port else "",
                            "SMTP port: "
                        ))
    tls_input       = prompt_if_blank(
                            args.tls,
                            "Use TLS/StartTLS? (yes/no): "
                       ).strip().lower()
    use_tls         = tls_input in ("y", "yes")
    username        = prompt_if_blank(
                            args.username,
                            "Username (press enter if not needed): "
                       )
    password        = prompt_if_blank(
                            args.password,
                            "Password (press enter if not needed): ",
                            is_password=True
                       )
    from_addr       = prompt_if_blank(args.from_addr, "From: ")
    to_addr         = prompt_if_blank(args.to_addr,   "To: ")
    subject         = prompt_if_blank(args.subject,   "Subject: ")
    body            = prompt_if_blank(args.body,      "Body: ")

    raw_attach = prompt_if_blank(
                    args.attachment_path or "",
                    "Enter file path for attachment (or press enter to skip): "
                 )
    attachment_path = None
    if raw_attach.strip():
        attachment_path = normalize_path_input(raw_attach)

    print("\n--- Input Summary ---")
    print(f"SMTP server: {smtp_server}")
    print(f"SMTP port:   {smtp_port}")
    print(f"Use TLS:     {'yes' if use_tls else 'no'}")
    print(f"Username:    {username or '<none>'}")
    print(f"Password:    {'<yes>' if password else '<none>'}")
    print(f"From:        {from_addr}")
    print(f"To:          {to_addr}")
    print(f"Subject:     {subject}")
    print(f"Body:        {body}")
    print(f"Attachment:  {attachment_path if attachment_path else '<none>'}")

    while attachment_path:
        if attachment_path.exists() and attachment_path.is_file():
            break
        print(f"\nError: Cannot access attachment at {attachment_path}")
        raw_attach = input("Enter a valid file path for attachment (or press enter to skip): ").strip()
        if not raw_attach:
            attachment_path = None
            break
        attachment_path = normalize_path_input(raw_attach)

    print("\n" + "-" * 40 + "\n")

    confirm = input("Send email? (Y/N): ").strip().lower()
    if confirm not in ("y", "yes"):
        print("Email sending aborted.")
        sys.exit(0)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"]    = from_addr
    msg["To"]      = to_addr
    msg.set_content(body)

    if attachment_path:
        ctype, encoding = mimetypes.guess_type(str(attachment_path))
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)
        with open(attachment_path, "rb") as f:
            file_data = f.read()
        msg.add_attachment(
            file_data,
            maintype=maintype,
            subtype=subtype,
            filename=attachment_path.name
        )

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.set_debuglevel(1)
            if use_tls:
                server.starttls()
                server.ehlo()
            if username and password:
                server.login(username, password)
            server.send_message(msg)

        print("\n" + "-" * 40 + "\n")
        print("Email sent successfully!")
    except Exception as e:
        print("\n" + "-" * 40 + "\n")
        print("Failed to send email:", e)

if __name__ == "__main__":
    main()
