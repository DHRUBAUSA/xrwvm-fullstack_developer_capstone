
# Required imports

from .restapis import get_request, analyze_review_sentiments, post_review

from django.shortcuts import render
from django.http import HttpResponseRedirect, HttpResponse, JsonResponse
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth import logout, login, authenticate
from django.contrib import messages
from datetime import datetime

import logging
import json

from django.views.decorators.csrf import csrf_exempt

from .models import CarMake, CarModel
from .populate import initiate


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Create your views here.


# Create a login view to handle sign in request
@csrf_exempt
def login_user(request):

    # Get username and password from request.POST dictionary
    data = json.loads(request.body)

    username = data['userName']
    password = data['password']

    # Authenticate the provided credentials
    user = authenticate(username=username, password=password)

    data = {"userName": username}

    if user is not None:

        # Login the authenticated user
        login(request, user)

        data = {
            "userName": username,
            "status": "Authenticated"
        }

    return JsonResponse(data)


# Create a logout view to handle sign out request
def logout_request(request):

    logout(request)

    data = {"userName": ""}

    return JsonResponse(data)


# Create a registration view to handle sign up request
@csrf_exempt
def registration(request):

    if request.method == "POST":

        data = json.loads(request.body)

        username = data['userName']
        password = data['password']
        first_name = data['firstName']
        last_name = data['lastName']
        email = data['email']

        if User.objects.filter(username=username).exists():

            return JsonResponse({"error": "Already Registered"})

        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            email=email
        )

        login(request, user)

        return JsonResponse({
            "userName": username,
            "status": True
        })


# Create a view to get all car makes and car models
def get_cars(request):

    # Check whether car makes are available
    count = CarMake.objects.count()

    # Populate the database if it is empty
    if count == 0:
        initiate()

    # Fetch all car models along with their related car makes
    car_models = CarModel.objects.select_related('car_make')

    cars = []

    for car_model in car_models:

        cars.append({
            "CarModel": car_model.name,
            "CarMake": car_model.car_make.name
        })

    return JsonResponse({
        "CarModels": cars
    })

# Get all dealerships or dealerships by state
def get_dealerships(request, state="All"):

    if state == "All":
        endpoint = "/fetchDealers"
    else:
        endpoint = "/fetchDealers/" + state

    dealerships = get_request(endpoint)

    return JsonResponse({
        "dealerships": dealerships
    })


# Get dealership details by ID
def get_dealer_details(request, dealer_id):

    endpoint = "/fetchDealer/" + str(dealer_id)

    dealership = get_request(endpoint)

    return JsonResponse(dealership, safe=False)

# Get reviews for a dealership and analyze their sentiments

def get_dealer_reviews(request, dealer_id):
    reviews = get_request(
        f"/fetchReviews/dealer/{dealer_id}"
    )

    for review in reviews:
        try:
            sentiment = analyze_review_sentiments(
                review.get("review", "")
            )
            review["sentiment"] = sentiment.get(
                "sentiment", "neutral"
            )
        except Exception as e:
            print("Sentiment analysis unavailable:", str(e))
            review["sentiment"] = "neutral"

    return JsonResponse({"reviews": reviews})


# Add a review for a dealership
def add_review(request):
    if request.user.is_anonymous:
        return JsonResponse({
            "status": 403,
            "message": "Unauthorized"
        })

    try:
        data = json.loads(request.body)
        print("REVIEW DEBUG - Authenticated:", request.user.is_authenticated)
        print("REVIEW DEBUG - Username:", request.user.username)
        print("REVIEW DEBUG - Received data:", data)

        # Get the reviewer's name from the authenticated Django session
        data["name"] = data.get("name") or request.user.username

        # Submit review to Express/MongoDB API
        response = post_review(data)

        # Check whether MongoDB returned an error
        if isinstance(response, dict) and response.get("error"):
            return JsonResponse({
                "status": 500,
                "message": response["error"]
            })

        return JsonResponse({"status": 200})

    except Exception as e:
        print("Review submission error:", str(e))
        return JsonResponse({
            "status": 500,
            "message": "Error in posting review"
        })
