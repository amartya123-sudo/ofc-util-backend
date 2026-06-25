from rest_framework.views import APIView
from rest_framework.response import Response
from authentication.middleware import JWTAuthentication
from firm.models import Firm
from .jwt_utils import generate_token


class LoginView(APIView):

    def post(self, request):

        firm_code = request.data.get("firm_code")

        try:
            firm = Firm.objects.get(
                firm_code=firm_code
            )

            token = generate_token(firm)

            return Response({
                "success": True,
                "token": token,
                "firm": {
                    "id": firm.id,
                    "firm_name": firm.firm_name,
                    "firm_code": firm.firm_code
                }
            })

        except Firm.DoesNotExist:
            return Response({
                "success": False,
                "message": "Wrong Firm Code"
            })