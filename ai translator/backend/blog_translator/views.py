import json
import os
from urllib.parse import urlparse, parse_qs
from urllib.error import HTTPError
from django.shortcuts import render ,redirect # Import render and redirect functions from django.shortcuts
from django.contrib.auth.models import User # Import User model from django.contrib.auth.models
from django.contrib.auth import authenticate,login,logout # Import authentication functions from django.contrib.auth
from django.contrib.auth.decorators import login_required # Import login_required decorator from django.contrib.auth.decorators
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse as JasonResponse
from httpx import RequestError
import yt_dlp
from django.conf import settings
import logging
import assemblyai as aai
from openai import OpenAI

logger = logging.getLogger(__name__)

@login_required
def index(request): # Define a function named index that takes a request object
    return render(request,'index.html') # Render the 'index.html' template
@csrf_exempt
def generate_blog(request):
    if(request.method == 'POST'):
        try:
            data = json.loads(request.body)
            yt_link = data['link']
        except(KeyError,json.JSONDecodeError):
            return JasonResponse({'error':'Invalid Post request'},status=405) 
        title = yt_title(yt_link)   
        transcript=get_transcript(yt_link)
        if not transcript:
            return JasonResponse({'error':'Unable to get transcript'},status=500)
        blog = generate_blog_from_transcript(transcript)
        if not blog:
            return JasonResponse({'error':'Unable to generate blog'},status=500)
        return JasonResponse({'content':blog},status=200)
    else:
        return JasonResponse({'error':'Invalid request method'},status=405)
       

def yt_title(link):
    try:
        clean_link = clean_yt_link(link)
        if not clean_link:
            logger.error(f"Invalid YouTube link: {link}")
            return None
        ydl_opts = {'quiet': True}  # Suppress console output
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(clean_link, download=False)
            return info.get('title')
    except HTTPError as e:
        logger.error(f"HTTP error Getting title for {link}: {str(e)}")
        return None    
    except OSError as e:
        logger.error(f"OSError Getting title for {link}: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error Getting title for {link}: {str(e)}")
        return None
def yt_audio(link):
    try:
        clean_link = clean_yt_link(link)
        if not clean_link:
            logger.error(f"Invalid YouTube link: {link}")
            return None
        ydl_opts = {'format': 'bestaudio/best', 'outtmpl': os.path.join(settings.MEDIA_ROOT, '%(id)s.%(ext)s'), 'postprocessors': [{'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3'}]}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(clean_link, download=True)
        return ydl.prepare_filename(info).replace('.webm', '.mp3')
    except HTTPError as e:
        logger.error(f"HTTP error downloading audio for {link}: {str(e)}")
    except OSError as e:
        logger.error(f"OSError downloading audio for {link}: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error downloading audio for {link}: {str(e)}")
        return None      


def get_transcript(link):
    try:
        audio_file = yt_audio(link)
        if not audio_file:
            logger.error(f"No audio file generated for {link}")
            return None
        aai.settings.api_key = os.environ.get("ASSEMBLYAI_API_KEY")
        if not aai.settings.api_key:
            logger.error("ASSEMBLYAI_API_KEY is not set")
            return None
        transcriber = aai.Transcriber()
        transcript = transcriber.transcribe(audio_file)
        if transcript.status == aai.TranscriptStatus.error:
            logger.error(f"Transcription failed for {link}: {transcript.error}")
            return None
        logger.info(f"Successfully transcribed audio for {link}")
        return transcript.text
    except OSError as e:
        logger.error(f"File operation error for {link}: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error transcribing audio for {link}: {str(e)}")
        return None

import openai  # Remove 'as openai' if present

def generate_blog_from_transcript(transcription):
    try:
        if not transcription or not isinstance(transcription, str):
            logger.error("Invalid or empty transcription provided")
            return None
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            logger.error("OPENAI_API_KEY is not set")
            return None
        client = OpenAI(api_key=api_key)  # Initialize client with API key
        prompt = f"Based on the following transcript from a YouTube video, write a comprehensive blog article. Write it based on the transcript, but ensure it reads like a professional blog article, not a YouTube video summary:\n\n{transcription}\n\nArticle:"
        response = client.chat.completions.create(
             model="gpt-3.5-turbo-instruct",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1000,
            top_p=1,
            frequency_penalty=0,
            presence_penalty=0
        )
        generated_blog = response.choices[0].message.content.strip()
        logger.info("Successfully generated blog from transcript")
        return generated_blog
    except openai.OpenAIError as e:  # Catch broad OpenAI errors
        logger.error(f"OpenAI error generating blog from transcript: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error generating blog from transcript: {str(e)}")
        return None
def clean_yt_link(link):
    parsed = urlparse(link)
    if 'youtube.com' not in parsed.netloc and 'youtu.be' not in parsed.netloc:
        return None
    if 'youtu.be' in parsed.netloc:
        video_id = parsed.path.lstrip('/')
    else:
        query = parse_qs(parsed.query)
        video_id = query.get('v', [None])[0]
    if not video_id:
        return None
    return f"https://www.youtube.com/watch?v={video_id}"    
def user_login(request): # Define a function named user_login that takes a request object
    if(request.method == 'POST'): # Check if the request method is POST
        username = request.POST.get('username') # Get the username from the POST request
        password = request.POST.get('password') # Get the password from the POST request
        user =authenticate(request,username=username,password=password) # Authenticate the user
        if user is not None:
            login(request,user) # Log in the user
            return redirect('/') # Redirect to the home page
        else:
            error_message = "Invalid username or password" # Set the error message
            return render(request,'login.html',{'error_message':error_message}) # Render the login page with the error message
    
    return render(request,'login.html') # Render the 'login.html' template
def user_signup(request): # Define a function named user_signup that takes a request object
    if(request.method == 'POST'): # Check if the request method is POST
        username = request.POST.get('username') # Get the username from the POST request
        email = request.POST.get('email') # Get the email from the POST request
        password =request.POST['password'] # Get the password from the POST request
        confirm_password = request.POST.get('confirm-password') # Get the confirm password from the POST request
        if(password == confirm_password): # Check if the password and confirm password match
            try: # Try to create a new user
                user = User.objects.create_user(username,email,password) # Create a new user object
                user.save() # Save the new user object to the database
                login(request,user) # Log in the new user
                return redirect('/') # Redirect to the home page
            except: # If an exception occurs
                error_message = "User already exists" # Set the error message
                return render(request,'signup.html',{'error_message':error_message}) # Render the signup page with the error message
        else: # If the password and confirm password do not match
            error_message = "Password and confirm password does not match" # Set the error message
            return render(request,'signup.html',{'error_message':error_message}) # Render the signup page with the error message

    return render(request,'signup.html') # Render the signup page

def user_logout(request): # Define a function named user_logout that takes a request object
    logout(request) # Log out the user
    return redirect('/') # Render the login page