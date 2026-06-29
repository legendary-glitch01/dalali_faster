from django.shortcuts import render

from .models import Feedback

# Create your views here.

def index(request):
    feedback_success = False
    feedback_error = ''

    if request.method == 'POST' and request.POST.get('feedback_message'):
        name = request.POST.get('feedback_name', '').strip()
        email = request.POST.get('feedback_email', '').strip()
        region = request.POST.get('feedback_region', '').strip()
        message = request.POST.get('feedback_message', '').strip()

        if not name or not message:
            feedback_error = 'Please provide your name and feedback message before sending.'
        else:
            Feedback.objects.create(
                name=name,
                email=email,
                region=region,
                message=message,
            )
            feedback_success = True

    return render(request, 'main_app/index.html', {
        'feedback_success': feedback_success,
        'feedback_error': feedback_error,
    })
