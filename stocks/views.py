from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError

from .utils import process_csv_file
from .forms import UploadOHLCVForm

def upload_csv(request):
    if request.method == 'POST':
        form = UploadOHLCVForm(request.POST, request.FILES)

        if form.is_valid():
            ticker = form.cleaned_data['ticker'].strip().upper()
            csv_file = form.cleaned_data['csv_file']
            try:
                process_csv_file(ticker, csv_file)
                messages.success(request, 'Successfully uploaded file.')
            except ValidationError as e:
                # handle validation errors
                error_msg = getattr(e, 'message', str(e))
                messages.error(request, error_msg)
            except Exception as e:
                messages.error(request, f'An unexpected error has occured: {str(e)}')
            return redirect('upload_csv')
    else:
        form = UploadOHLCVForm()

    return render(request, "stocks/upload.html", {"form": form})

def dashboard(request):
    return render(request, "stocks/dashboard.html")