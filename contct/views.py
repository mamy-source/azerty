from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import os
import requests

BREVO_API_KEY = os.getenv("BREVO_API_KEY")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
RECEIVER_EMAIL = os.getenv("RECEIVER_EMAIL")

@csrf_exempt
def send_contact_email(request):
    if request.method != "POST":
        return JsonResponse({"error": "Méthode non autorisée."}, status=405)

    try:
        data = json.loads(request.body)
        name = data.get("name")
        email = data.get("email")
        message = data.get("message")

        if not name or not email or not message:
            return JsonResponse({"error": "Tous les champs sont requis."}, status=400)

        payload = {
            "sender": {"email": SENDER_EMAIL, "name": "Contact Form"},
            "to": [{"email": RECEIVER_EMAIL, "name": "Admin"}],
            "replyTo": {"email": email, "name": name},
            "subject": f"Nouveau message de {name}",
            "htmlContent": f"<p><strong>Nom:</strong> {name}</p><p><strong>Email:</strong> {email}</p><p><strong>Message:</strong><br>{message}</p>"
        }

        headers = {
            "accept": "application/json",
            "api-key": BREVO_API_KEY,
            "content-type": "application/json"
        }

        response = requests.post("https://api.brevo.com/v3/smtp/email", json=payload, headers=headers)

        if response.status_code in [200, 201]:
            return JsonResponse({"success": True, "message": "Votre message a été envoyé !"})
        else:
            return JsonResponse({"error": response.text}, status=500)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
