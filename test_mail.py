from app.email_service import send_email

send_email(to_email="reuvengoldberg2@gmail.com",
           subject="Vehical Damage AI - Test",
           body = "This is a test email from the Vehicle Damage AI project.",
)

print("Email send succesfully")