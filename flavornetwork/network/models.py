from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class Profile(models.Model):
    """Extended user profile with culinary preferences."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    culinary_preferences = models.TextField(blank=True)
    dietary_restrictions = models.TextField(blank=True)
    image = models.ImageField(upload_to='users/images/', default='users/images/default.png', blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Auto-create Profile and Cookbook when a new user is created."""
    if created:
        Profile.objects.create(user=instance)
        Cookbook.objects.create(user=instance, title="Cookbook")
    else:
        instance.profile.save()


class Recipe(models.Model):
    """A cooking recipe with ingredients, steps, and nutritional info."""
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('review', 'Review'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    )
    title = models.CharField(max_length=255)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipes')
    description = models.TextField()
    ingredients = models.TextField()
    preparation_steps = models.TextField()
    preparation_time = models.IntegerField()
    images = models.ImageField(upload_to='recipes/images/', blank=True, null=True)
    publication_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    calories = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    fat = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    carbs = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)
    proteins = models.DecimalField(max_digits=6, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return self.title


class Comment(models.Model):
    """A comment on a recipe."""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    text = models.TextField()
    publication_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user.username} on {self.recipe.title}"


class Rating(models.Model):
    """A 1-5 star rating for a recipe."""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    score = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)

    class Meta:
        unique_together = ['user', 'recipe']

    def clean(self):
        if not (1 <= self.score <= 5):
            raise ValidationError('Score must be between 1 and 5.')

    def __str__(self):
        return f"Rating {self.score}/5 by {self.user.username} for {self.recipe.title}"


class Challenge(models.Model):
    """A time-based cooking challenge with recipe submissions."""
    title = models.CharField(max_length=255)
    description = models.TextField()
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    recipes = models.ManyToManyField(Recipe, through='RecipeChallenge', related_name='challenges')
    image = models.ImageField(upload_to='challenges/images/', blank=True, null=True)

    def clean(self):
        if self.end_date <= self.start_date:
            raise ValidationError("End date must be after start date.")
        if self.start_date < timezone.now():
            raise ValidationError("Start date must be in the future.")

    def __str__(self):
        return self.title


class RecipeChallenge(models.Model):
    """Links a recipe to a challenge with submission date."""
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    submission_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['recipe', 'challenge']

    def __str__(self):
        return f"{self.recipe.title} in {self.challenge.title}"


class Favorite(models.Model):
    """A user's favorite recipe."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)

    class Meta:
        unique_together = ['user', 'recipe']

    def __str__(self):
        return f"{self.user.username}'s favorite recipe {self.recipe.title}"


class Cookbook(models.Model):
    """A collection of recipes belonging to a user."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cookbooks')
    recipes = models.ManyToManyField(Recipe)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s cookbook: {self.title}"


class Message(models.Model):
    """A direct message between two users."""
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.username} to {self.receiver.username}"
