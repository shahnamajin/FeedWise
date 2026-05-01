from rest_framework import generics, permissions
from .models import Feedback
from .serializers import FeedbackSerializer
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

class FeedbackListCreateView(generics.ListCreateAPIView):
    queryset = Feedback.objects.all().order_by('-timestamp')
    serializer_class = FeedbackSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        message = serializer.validated_data.get('message', '')
        
        # Perform sentiment analysis
        vs = analyzer.polarity_scores(message)
        compound = vs['compound']
        
        if compound >= 0.05:
            sentiment = 'Positive'
        elif compound <= -0.05:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'
            
        # Determine user
        user = self.request.user if self.request.user.is_authenticated else None
        
        serializer.save(user=user, sentiment=sentiment, polarity_score=compound)

class UserFeedbackListView(generics.ListAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Feedback.objects.filter(user=self.request.user).order_by('-timestamp')

class FeedbackDetailView(generics.RetrieveDestroyAPIView):
    queryset = Feedback.objects.all()
    serializer_class = FeedbackSerializer
    permission_classes = [permissions.IsAdminUser]
