from django.urls import path # Import the path function from django.urls
from .import views # Import the views module from the current directory

urlpatterns = [ # Define the urlpatterns list
    path('',views.index,name='index'), # Define a path for the index view
    path('login',views.user_login,name='login'), # Define a path for the user_login view
    path('signup',views.user_signup,name='signup'), # Define a path for the user_signup view
    path('logout',views.user_logout,name='logout'), # Define a path for the user_logout view
    path("generate_blog",views.generate_blog,name="generate_blog")
]