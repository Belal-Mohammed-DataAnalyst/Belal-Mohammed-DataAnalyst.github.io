import os
import smtplib
from abc import ABC, abstractmethod
from email.message import EmailMessage
from pathlib import Path


class ReviewSender(ABC):
    @abstractmethod
    def send(
        self, subject: str, body: str, pdf_path: Path, image_path: Path
    ) -> None:
        """Deliver generated card files and the caption to a human reviewer."""


class SMTPReviewSender(ReviewSender):
    def __init__(self) -> None:
        self.host = _required_env("CARD_SMTP_HOST")
        self.username = _required_env("CARD_SMTP_USER")
        self.password = _required_env("CARD_SMTP_PASSWORD")
        self.sender = _required_env("CARD_FROM_EMAIL")
        self.recipient = _required_env("CARD_REVIEW_TO")
        try:
            self.port = int(os.environ.get("CARD_SMTP_PORT", "587"))
        except ValueError as error:
            raise ValueError("CARD_SMTP_PORT must be an integer.") from error

    def send(
        self, subject: str, body: str, pdf_path: Path, image_path: Path
    ) -> None:
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.sender
        message["To"] = self.recipient
        message.set_content(body)
        message.add_attachment(
            pdf_path.read_bytes(),
            maintype="application",
            subtype="pdf",
            filename=pdf_path.name,
        )
        message.add_attachment(
            image_path.read_bytes(),
            maintype="image",
            subtype="png",
            filename=image_path.name,
        )
        with smtplib.SMTP(self.host, self.port, timeout=20) as smtp:
            smtp.starttls()
            smtp.login(self.username, self.password)
            smtp.send_message(message)


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Set the {name} environment variable to enable email review.")
    return value
