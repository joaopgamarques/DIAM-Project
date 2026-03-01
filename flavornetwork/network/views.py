from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Avg
from django.http import HttpResponseNotAllowed, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .forms import (
    ChallengeForm, CommentForm, ProfileForm,
    RecipeForm, RecipeSubmissionForm, UserRegistrationForm,
)
from .models import (
    Challenge, Comment, Cookbook, Favorite, Message,
    Profile, Rating, Recipe, RecipeChallenge,
)
from .serializers import MessageSerializer, UserSerializer


def is_superuser(user):
    return user.is_authenticated and user.is_superuser


@login_required(login_url='network:login')
def index(request):
    """Home page with active challenges carousel."""
    published_recipes = Recipe.objects.filter(status='published')
    challenges = Challenge.objects.filter(
        start_date__lte=timezone.now(),
        end_date__gte=timezone.now()
    )
    return render(request, 'network/index.html', {
        'published_recipes': published_recipes,
        'profile': request.user.profile,
        'challenges': challenges,
    })


def register(request):
    """Handle user registration with first/last name."""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = form.cleaned_data.get('first_name')
            user.last_name = form.cleaned_data.get('last_name')
            user.save()
            user = authenticate(
                username=user.username,
                password=request.POST['password1']
            )
            login(request, user)
            return redirect('network:index')
    else:
        form = UserRegistrationForm()
    return render(request, 'network/register.html', {'form': form})


def user_login(request):
    """Handle user login."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return HttpResponseRedirect(reverse('network:index'))
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'network/login.html', {'form': form})


@login_required(login_url='network:login')
def user_logout(request):
    """Log out the user."""
    logout(request)
    return HttpResponseRedirect(reverse('network:login'))


@login_required(login_url='network:login')
def profile(request):
    """Display the current user's profile."""
    return render(request, 'network/profile.html', {
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def edit_profile(request):
    """Edit the current user's profile."""
    try:
        user_profile = request.user.profile
    except Profile.DoesNotExist:
        user_profile = Profile.objects.create(user=request.user)

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('network:profile')
    else:
        form = ProfileForm(instance=user_profile)

    return render(request, 'network/edit_profile.html', {
        'form': form,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def add_recipe(request):
    """Add a new recipe to the user's cookbook."""
    try:
        cookbook = Cookbook.objects.get(user=request.user, title="Cookbook")
    except Cookbook.DoesNotExist:
        cookbook = Cookbook.objects.create(user=request.user, title="Cookbook")

    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.user = request.user
            recipe.save()
            cookbook.recipes.add(recipe)
            return redirect('network:view-cookbook', user_id=request.user.id)
    else:
        form = RecipeForm()

    return render(request, 'network/add_recipe.html', {
        'form': form,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def view_recipe(request, recipe_id):
    """Display recipe details with ratings and comments."""
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    is_favorite = Favorite.objects.filter(user=request.user, recipe=recipe).exists()
    average_rating = Rating.objects.filter(recipe=recipe).aggregate(Avg('score'))['score__avg'] or 0
    user_rating = Rating.objects.filter(user=request.user, recipe=recipe_id).first()
    comments = Comment.objects.filter(recipe=recipe).order_by('-publication_date')
    comment_form = CommentForm(request.POST or None, auto_id=False)

    if request.method == 'POST' and comment_form.is_valid():
        comment = comment_form.save(commit=False)
        comment.recipe = recipe
        comment.user = request.user
        comment.save()
        return redirect('network:view-recipe', recipe_id=recipe_id)

    return render(request, 'network/view_recipe.html', {
        'recipe': recipe,
        'is_favorite': is_favorite,
        'rating': user_rating,
        'average_rating': round(average_rating, 1),
        'comments': comments,
        'comment_form': comment_form,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def view_cookbook(request, user_id):
    """Display the user's cookbook."""
    if request.user.id != user_id:
        return redirect('network:index')
    cookbook = get_object_or_404(Cookbook, user_id=user_id)
    return render(request, 'network/view_cookbook.html', {
        'cookbook': cookbook,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def edit_recipe(request, recipe_id):
    """Edit a recipe owned by the current user."""
    recipe = get_object_or_404(Recipe, pk=recipe_id, user=request.user)

    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, 'Recipe updated successfully!')
            return redirect('network:view-recipe', recipe_id=recipe.id)
    else:
        form = RecipeForm(instance=recipe)

    return render(request, 'network/edit_recipe.html', {
        'form': form,
        'recipe': recipe,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def add_to_favorites(request, recipe_id):
    """Add a recipe to the user's favorites."""
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    favorite, created = Favorite.objects.get_or_create(user=request.user, recipe=recipe)
    if created:
        messages.success(request, "Recipe added to your favorites!")
    else:
        messages.info(request, "This recipe is already in your favorites.")
    return redirect('network:view-recipe', recipe_id=recipe_id)


@login_required(login_url='network:login')
def view_favorites(request):
    """Display the user's favorite recipes."""
    user_favorites = Favorite.objects.filter(user=request.user)
    return render(request, 'network/view_favorites.html', {
        'favorites': user_favorites,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def remove_from_favorites(request, recipe_id):
    """Remove a recipe from the user's favorites."""
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    deleted_count, _ = Favorite.objects.filter(user=request.user, recipe=recipe).delete()
    if deleted_count:
        messages.success(request, "Recipe removed from your favorites.")
    else:
        messages.info(request, "Recipe was not in your favorites.")
    return redirect('network:view-recipe', recipe_id=recipe_id)


@login_required(login_url='network:login')
def delete_recipe(request, recipe_id):
    """Delete a recipe (owner or superuser only)."""
    recipe = get_object_or_404(Recipe, pk=recipe_id)
    if request.user == recipe.user or request.user.is_superuser:
        recipe.delete()
        messages.success(request, "Recipe deleted successfully.")
        return redirect('network:index')
    else:
        messages.error(request, "You do not have permission to delete this recipe.")
        return redirect('network:view-recipe', recipe_id=recipe_id)


@login_required(login_url='network:login')
def feed(request):
    """Display the recipe feed with pagination and filters."""
    recipes = Recipe.objects.filter(status='published').select_related('user').order_by('-publication_date')

    # Ingredient search
    q = request.GET.get('q', '').strip()
    if q:
        recipes = recipes.filter(ingredients__icontains=q)

    # Prep time filter
    prep = request.GET.get('prep', '')
    if prep == '30':
        recipes = recipes.filter(preparation_time__lte=30)
    elif prep == '60':
        recipes = recipes.filter(preparation_time__gt=30, preparation_time__lte=60)
    elif prep == '60+':
        recipes = recipes.filter(preparation_time__gt=60)

    # Calories filter
    cal = request.GET.get('cal', '')
    if cal == '300':
        recipes = recipes.filter(calories__lte=300)
    elif cal == '600':
        recipes = recipes.filter(calories__gt=300, calories__lte=600)
    elif cal == '600+':
        recipes = recipes.filter(calories__gt=600)

    paginator = Paginator(recipes, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'network/feed.html', {
        'page_obj': page_obj,
        'profile': request.user.profile,
        'current_q': q,
        'current_prep': prep,
        'current_cal': cal,
    })


@user_passes_test(is_superuser, login_url='network:login')
def add_challenge(request):
    """Create a new cooking challenge (superuser only)."""
    if request.method == 'POST':
        form = ChallengeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Challenge created successfully!')
            return redirect('network:index')
    else:
        form = ChallengeForm()
    return render(request, 'network/add_challenge.html', {
        'form': form,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def view_challenge(request, challenge_id):
    """View challenge details and submit recipes to it."""
    challenge = get_object_or_404(Challenge, pk=challenge_id)
    user_recipes = Recipe.objects.filter(user=request.user)

    if request.method == 'POST':
        form = RecipeSubmissionForm(request.POST, user=request.user)
        if form.is_valid():
            recipe = form.cleaned_data['recipe']
            if RecipeChallenge.objects.filter(recipe=recipe, challenge=challenge).exists():
                messages.error(request, 'This recipe has already been submitted to the challenge.')
            else:
                recipe_challenge = form.save(commit=False)
                recipe_challenge.challenge = challenge
                recipe_challenge.save()
                messages.success(request, 'Recipe submitted successfully!')
                return redirect('network:view-challenge', challenge_id=challenge.id)
    else:
        form = RecipeSubmissionForm(user=request.user)
        form.fields['challenge'].initial = challenge
        form.fields['challenge'].queryset = Challenge.objects.filter(pk=challenge_id)

    return render(request, 'network/view_challenge.html', {
        'challenge': challenge,
        'form': form,
        'user_recipes': user_recipes,
        'profile': request.user.profile,
    })


@user_passes_test(is_superuser, login_url='network:login')
def manage_challenges(request):
    """Manage challenges - edit or delete (superuser only)."""
    challenges = Challenge.objects.all()

    if request.method == 'POST':
        challenge_id = request.POST.get('challenge_id')
        action = request.POST.get('action')
        if action == 'edit':
            return redirect('network:edit-challenge', challenge_id=challenge_id)
        elif action == 'delete':
            challenge = get_object_or_404(Challenge, pk=challenge_id)
            challenge.delete()
            messages.success(request, "Challenge deleted successfully.")
            return redirect('network:manage-challenges')

    return render(request, 'network/manage_challenges.html', {
        'challenges': challenges,
        'profile': request.user.profile,
    })


@user_passes_test(is_superuser, login_url='network:login')
def delete_challenge(request):
    """Delete a challenge (superuser only, POST only)."""
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    challenge_id = request.POST.get('challenge_id')
    challenge = get_object_or_404(Challenge, pk=challenge_id)
    challenge.delete()
    messages.success(request, "Challenge deleted successfully.")
    return redirect('network:manage-challenges')


@user_passes_test(is_superuser, login_url='network:login')
def edit_challenge(request, challenge_id):
    """Edit an existing challenge (superuser only)."""
    challenge = get_object_or_404(Challenge, pk=challenge_id)

    if request.method == 'POST':
        form = ChallengeForm(request.POST, request.FILES, instance=challenge)
        if form.is_valid():
            form.save()
            messages.success(request, 'Challenge updated successfully!')
            return redirect('network:view-challenge', challenge_id=challenge.id)
    else:
        form = ChallengeForm(instance=challenge)

    return render(request, 'network/edit_challenge.html', {
        'form': form,
        'challenge': challenge,
        'profile': request.user.profile,
    })


@user_passes_test(is_superuser, login_url='network:login')
def delete_user(request):
    """Delete a user (superuser only, POST only)."""
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    user_id = request.POST.get('user_id')
    if request.user.id == int(user_id):
        messages.error(request, "You cannot delete yourself.")
        return redirect('network:manage-users')
    user_to_delete = get_object_or_404(User, pk=user_id)
    user_to_delete.delete()
    messages.success(request, "User deleted successfully.")
    return redirect('network:manage-users')


@user_passes_test(is_superuser, login_url='network:login')
def manage_users(request):
    """Display user management interface (superuser only)."""
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'network/manage_users.html', {
        'users': users,
        'profile': request.user.profile,
    })


@login_required(login_url='network:login')
def rate_recipe(request, recipe_id):
    """Rate a recipe (create or update)."""
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    score = request.POST.get('score')
    Rating.objects.update_or_create(
        user=request.user,
        recipe_id=recipe_id,
        defaults={'score': score}
    )
    return redirect('network:view-recipe', recipe_id=recipe_id)


@login_required(login_url='network:login')
def remove_recipe_from_challenge(request, challenge_id, recipe_id):
    """Remove a recipe from a challenge."""
    challenge = get_object_or_404(Challenge, pk=challenge_id)
    recipe = get_object_or_404(Recipe, pk=recipe_id)

    if request.user == recipe.user or request.user.is_superuser:
        recipe_challenge = get_object_or_404(RecipeChallenge, challenge=challenge, recipe=recipe)
        recipe_challenge.delete()
        messages.success(request, "Recipe removed from the challenge successfully.")
    else:
        messages.error(request, "You do not have permission to remove this recipe.")

    return redirect('network:view-challenge', challenge_id=challenge_id)


# ============================================
# REST API Views
# ============================================

@api_view(['POST'])
def create_message(request):
    """Create a new direct message."""
    serializer = MessageSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserListView(generics.ListAPIView):
    """List all users."""
    queryset = User.objects.all()
    serializer_class = UserSerializer


@api_view(['GET'])
def get_user_messages(request):
    """Retrieve all messages for a user (sent and received)."""
    user_id = request.query_params.get('user_id')
    if not user_id:
        return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    user_messages = Message.objects.filter(sender_id=user_id) | Message.objects.filter(receiver_id=user_id)
    serializer = MessageSerializer(user_messages, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_user_detail(request, pk):
    """Retrieve details of a specific user."""
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    serializer = UserSerializer(user)
    return Response(serializer.data)
