# ============================================================
#  models/sms.py
#  SMS notification helper using MSG91 API (India)
#  Free signup at: https://msg91.com/  (free trial credits)
# ============================================================

import requests

# ── MSG91 credentials — fill after signup ───────────────────
MSG91_AUTH_KEY   = "498218AmTYF2K06Q069a971bdP1"
MSG91_SENDER_ID  = "RSHOP"               # 6-char sender name (customize)
MSG91_ROUTE      = "1"                   # 4 = transactional, 1 = promotional


def send_distribution_sms(phone: str, holder_name: str,
                           item_name: str, quantity, unit: str,
                           dist_date: str) -> bool:
    """
    Sends an SMS to the ration card holder after distribution is recorded.
    Returns True if sent successfully, False otherwise.
    """
    if not MSG91_AUTH_KEY or MSG91_AUTH_KEY == "YOUR_MSG91_AUTHKEY":
        print("[SMS] MSG91 auth key not configured. Skipping SMS.")
        return False

    # Ensure 10-digit Indian mobile number
    phone = phone.strip().lstrip('+')
    if phone.startswith('91') and len(phone) == 12:
        phone = phone[2:]
    if len(phone) != 10:
        print(f"[SMS] Invalid phone number: {phone}")
        return False

    message = (
        f"Dear {holder_name}, your ration has been distributed. "
        f"Item: {item_name}, Qty: {quantity} {unit}, Date: {dist_date}. "
        f"-Smart Ration System"
    )

    try:
        response = requests.get(
            "https://api.msg91.com/api/sendhttp.php",
            params={
                "authkey":  MSG91_AUTH_KEY,
                "mobiles":  f"91{phone}",
                "message":  message,
                "sender":   MSG91_SENDER_ID,
                "route":    MSG91_ROUTE,
                "country":  "91",
            },
            timeout=10
        )
        resp_text = response.text.strip()
        print(f"[SMS] MSG91 response: {resp_text}")
        # MSG91 returns a numeric message-id on success
        if resp_text.isdigit() or resp_text.startswith("16") or resp_text.startswith("25"):
            print(f"[SMS] Sent to 91{phone} successfully.")
            return True
        else:
            print(f"[SMS] Failed: {resp_text}")
            return False
    except Exception as e:
        print(f"[SMS] Error sending SMS: {e}")
        return False
