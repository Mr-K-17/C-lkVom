from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from . import matcher


class ChatView(APIView):
    """
    POST api/chat/
    Body: { "q": str, "lang": "en"|"kn"|"hi" }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        query = request.data.get("q", "").strip()
        lang = request.data.get("lang", "en")

        if not query:
            return Response(
                {"error": "Question parameter 'q' is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        result = matcher.find_answer(query=query, lang=lang)
        return Response(result, status=status.HTTP_200_OK)


class SuggestionsView(APIView):
    """
    GET api/chat/suggestions/?lang=en
    """
    permission_classes = [AllowAny]

    def get(self, request):
        lang = request.query_params.get("lang", "en")
        suggestions = matcher.get_suggestions(lang=lang, n=5)
        return Response({"suggestions": suggestions}, status=status.HTTP_200_OK)
