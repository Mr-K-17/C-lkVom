from django.urls import path
from .views import ChatView, SuggestionsView

urlpatterns = [
    path('', ChatView.as_view(), name='chat'),
    path('suggestions/', SuggestionsView.as_view(), name='chat_suggestions'),
]
