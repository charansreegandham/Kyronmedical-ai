from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import os
from dotenv import load_dotenv

load_dotenv()

def send_confirmation_email(to_email, doctor, slot, name):

    message = Mail(
        from_email=os.getenv("FROM_EMAIL"),
        to_emails=to_email,
        subject="Appointment Confirmation - Kyron Medical",
        html_content=f"""
        <h2>Appointment Confirmed</h2>

        <p>Hello {name},</p>

        <p>Your appointment has been successfully scheduled.</p>

        <p><b>Doctor:</b> {doctor}</p>
        <p><b>Time:</b> {slot}</p>

        <p>Location:</p>
        <p>Kyron Medical Center<br>
        123 Health Street<br>
        New York</p>

        <p>Thank you,<br>Kyron Medical</p>
        """
    )

    try:
        sg = SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
        sg.send(message)
        print("Email sent successfully")

    except Exception as e:
        print("Email error:", e)