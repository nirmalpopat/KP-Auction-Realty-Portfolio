import json
import logging
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from auctions.models import InstagramPost
from .instagram_client import InstagramClient

logger = logging.getLogger(__name__)

WEBHOOK_VERIFY_TOKEN = "bank_auction_secret_webhook_verify_2026"

@csrf_exempt
def instagram_webhook(request):
    """
    Meta Webhook Endpoint for Instagram Comments, Story Replies, and Direct Messages.
    """
    # 1. Verification Handshake (Meta Setup)
    if request.method == "GET":
        mode = request.GET.get("hub.mode")
        token = request.GET.get("hub.verify_token")
        challenge = request.GET.get("hub.challenge")

        if mode == "subscribe" and token == WEBHOOK_VERIFY_TOKEN:
            logger.info("Instagram Webhook verified successfully.")
            return HttpResponse(challenge, content_type="text/plain", status=200)
        else:
            return HttpResponse("Forbidden", status=403)

    # 2. Event Processing (Comments, Messages, Story Replies)
    elif request.method == "POST":
        try:
            payload = json.loads(request.body.decode("utf-8"))
            client = InstagramClient()

            for entry in payload.get("entry", []):
                # Handle Comments
                for change in entry.get("changes", []):
                    field = change.get("field")
                    value = change.get("value", {})

                    if field == "comments":
                        comment_id = value.get("id")
                        comment_text = value.get("text", "").upper()
                        sender_username = value.get("from", {}).get("username", "")
                        media_id = (value.get("media") or {}).get("id")

                        # Trigger keywords
                        keywords = ["DEAL", "PRICE", "NOTICE", "DETAILS", "LINK", "INFO", "INTERESTED"]
                        if any(k in comment_text for k in keywords):
                            completed_post = None
                            if media_id:
                                completed_post = InstagramPost.objects.filter(
                                    instagram_media_id=str(media_id),
                                    status="COMPLETED",
                                ).first()

                            if completed_post:
                                city = completed_post.city or "Ahmedabad"
                                dm_reply = (
                                    f"Hi @{sender_username}! 🏛️\n\n"
                                    f"The bank auction for this property has already been completed.\n"
                                    f"Explore our latest active & upcoming verified bank auction deals in {city} & Gujarat:\n"
                                    f"👉 https://kp-auction-realty.vercel.app/\n\n"
                                    f"Reply with your preferred area or budget and our team will share active tender notices!"
                                )
                                client.send_private_dm_to_commenter(comment_id, dm_reply)
                                client.reply_to_comment(
                                    comment_id,
                                    f"Hi @{sender_username}, this auction has been completed ✅ We have sent you a DM with our latest upcoming bank auction deals!"
                                )
                            else:
                                dm_reply = (
                                    f"Hi @{sender_username}! 🏛️\n\n"
                                    f"Here is the verified Bank Auction Tender Notice and official SARFAESI documents you requested:\n"
                                    f"👉 https://bankauctions.in/properties\n\n"
                                    f"Our advisory desk is available to assist you with EMD deposit and bank bidding registration."
                                )
                                # Send Private DM to commenter
                                client.send_private_dm_to_commenter(comment_id, dm_reply)
                                # Public comment acknowledgment
                                client.reply_to_comment(
                                    comment_id,
                                    f"Hi @{sender_username}, we have just sent the complete auction notice and tender link to your DM 📩"
                                )

                # Handle Direct Messages & Story Replies
                for messaging in entry.get("messaging", []):
                    sender_id = messaging.get("sender", {}).get("id")
                    message = messaging.get("message", {})
                    msg_text = message.get("text", "").upper()

                    # Ignore messages sent by ourselves
                    if "is_echo" in message and message["is_echo"]:
                        continue

                    if sender_id and msg_text:
                        reply_text = (
                            "Hello! Thank you for reaching out to Bank Auctions Deals 🏛️\n\n"
                            "Browse our daily verified properties & statutory SARFAESI notices here:\n"
                            "👉 https://bankauctions.in\n\n"
                            "Reply with your preferred location (e.g. 'Ahmedabad', 'Gandhinagar') or budget to see matched bank deals!"
                        )
                        client.send_dm(sender_id, reply_text)

            return JsonResponse({"status": "EVENT_RECEIVED"}, status=200)
        except Exception as e:
            logger.error(f"Error handling Instagram Webhook: {e}")
            return JsonResponse({"error": str(e)}, status=500)

    return HttpResponse("Method Not Allowed", status=405)
