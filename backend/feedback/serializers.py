from rest_framework import serializers
from .models import Feedback

class FeedbackSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Feedback
        fields = ('id', 'user', 'username', 'message', 'sentiment', 'polarity_score', 'timestamp')
        read_only_fields = ('user', 'sentiment', 'polarity_score', 'timestamp')

    def validate_message(self, value):
        message = value.strip()

        if not message:
            raise serializers.ValidationError("Feedback message cannot be empty.")
        if len(message) < 5:
            raise serializers.ValidationError("Feedback message must be at least 5 characters long.")
        if len(message) > 1000:
            raise serializers.ValidationError("Feedback message cannot exceed 1000 characters.")

        return message
