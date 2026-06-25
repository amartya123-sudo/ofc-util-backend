import jwt
from datetime import datetime, timedelta
from django.conf import settings


def generate_token(firm):

    payload = {
        "firm_id": firm.id,
        "firm_code": firm.firm_code,
        "exp": datetime.utcnow() + timedelta(days=7)
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm="HS256"
    )

    return token


def decode_token(token):

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )

        return payload

    except:
        return None