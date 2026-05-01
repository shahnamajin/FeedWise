from django.urls import path
from .views import FeedbackListCreateView, UserFeedbackListView, FeedbackDetailView

urlpatterns = [
    path('', FeedbackListCreateView.as_view(), name='feedback_list_create'),
    path('user/', UserFeedbackListView.as_view(), name='user_feedback_list'),
    path('<int:pk>/', FeedbackDetailView.as_view(), name='feedback_detail'),
]
