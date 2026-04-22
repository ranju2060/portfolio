from rest_framework import serializers

class AnswerSerializer(serializers.Serializer):
    answer = serializers.CharField()
