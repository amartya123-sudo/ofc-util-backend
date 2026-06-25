from firm.models import Firm
from .jwt_utils import decode_token


class JWTAuthentication:

    @staticmethod
    def authenticate(request):

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:
            return None

        try:

            token = auth_header.split(" ")[1]

            payload = decode_token(token)

            if not payload:
                return None

            firm = Firm.objects.get(
                id=payload["firm_id"]
            )

            return firm

        except:
            return None