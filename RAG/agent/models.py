from django.db import models


class Recipe(models.Model):
    name = models.CharField(max_length=200)
    cuisine = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=50)
    prep_time = models.CharField(max_length=50)
    cook_time = models.CharField(max_length=50)
    serves = models.IntegerField()
    calories_per_serving = models.IntegerField()
    ingredients = models.TextField()
    instructions = models.TextField()

    


class Ingredient(models.Model):
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    calories_per_100g = models.FloatField()
    protein_per_100g = models.FloatField()
    carbs_per_100g = models.FloatField()
    fat_per_100g = models.FloatField()
    season = models.CharField(max_length=100, default='all-year')

class ChatMessage(models.Model):
    session = models.ForeignKey(on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20)  
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    