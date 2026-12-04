
# Required imports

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
