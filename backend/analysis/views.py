from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.db.models import Count
from django.db.models.functions import TruncMonth
from feedback.models import Feedback

class SummaryView(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        # Sentiment distribution
        sentiment_counts = Feedback.objects.values('sentiment').annotate(count=Count('id'))
        
        # Monthly trends
        monthly_trends = Feedback.objects.annotate(
            month=TruncMonth('timestamp')
        ).values('month').annotate(count=Count('id')).order_by('month')
        
        # Format for Chart.js
        sentiment_labels = [item['sentiment'] for item in sentiment_counts]
        sentiment_data = [item['count'] for item in sentiment_counts]
        
        trend_labels = [item['month'].strftime('%Y-%m') if item['month'] else 'Unknown' for item in monthly_trends]
        trend_data = [item['count'] for item in monthly_trends]
        
        return Response({
            'sentiment_distribution': {
                'labels': sentiment_labels,
                'data': sentiment_data
            },
            'monthly_trends': {
                'labels': trend_labels,
                'data': trend_data
            }
        })
