"""
Ultra-minimal Cloud Function test
"""
import functions_framework
from datetime import datetime

@functions_framework.http
def hello_world(request):
    """Simple HTTP test function"""
    return {
        "message": "Hello from Cloud Functions!",
        "timestamp": datetime.now().isoformat(),
        "status": "working"
    }
