from invoke import task
import os
import sys

@task
def install(c):
    """Install project dependencies"""
    print("Installing project dependencies...")
    c.run("python -m pip install --upgrade pip")
    c.run("python -m pip install -r requirements.txt")
    c.run("python -m pip install invoke")
    print("Dependencies installed successfully!")

@task
def run(c):
    """Run the FastAPI server on localhost:8000"""
    print("Starting FastAPI server at http://127.0.0.1:8000 ...")
    c.run("uvicorn app.main:app --host 127.0.0.1 --port 8000")

@task
def run_scheduler(c):
    """Run the polling scheduler (both polls)"""
    print("Starting polling processes...")
    print("This will start both input forms and OCR output polling services")
    print("Press Ctrl+C to stop the scheduler")
    c.run("python -m app.scheduler.task_scheduler")

@task
def run_input_forms(c):
    """Run only input forms polling"""
    print("Starting input forms polling...")
    c.run("python -c \"from app.services.polling_service import PollingService; ps = PollingService(); ps.poll_input_forms()\"")

@task
def run_ocr_output(c):
    """Run only OCR output polling"""
    print("Starting OCR output polling...")
    c.run("python -c \"from app.services.polling_service import PollingService; ps = PollingService(); ps.poll_ocr_output()\"")

@task
def test_s3_connection(c):
    """Test S3 connection and list buckets"""
    print("Testing S3 connection...")
    c.run("python -c \"from app.services.s3_service import S3Service; s3 = S3Service(); print('S3 connection successful'); print('Files in bucket:', s3.list_files())\"")

@task
def setup_env(c):
    """Setup environment file template"""
    env_template = """# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_REGION=us-east-1
S3_BUCKET_NAME=your_bucket_name_here

# Application Configuration
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///./finance.db
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_template)
        print("Created .env file template. Please update with your actual credentials.")
    else:
        print(".env file already exists.")

@task
def clean(c):
    """Clean processed files and temporary directories"""
    print("Cleaning processed files...")
    import shutil
    dirs_to_clean = ['processed_input_forms', 'processed_ocr_output']
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"Removed {dir_name} directory")
    print("Cleanup completed!")

@task
def status(c):
    """Show status of polling directories"""
    print("Polling Status:")
    print("=" * 50)
    
    dirs = ['processed_input_forms', 'processed_ocr_output']
    for dir_name in dirs:
        if os.path.exists(dir_name):
            files = os.listdir(dir_name)
            print(f"{dir_name}: {len(files)} files")
            if files:
                print(f"  Latest files: {files[:5]}")
        else:
            print(f"{dir_name}: Directory not found")
    print("=" * 50)

@task
def demo(c):
    """Run demonstration of polling processes (no AWS credentials required)"""
    print("Running polling processes demonstration...")
    c.run("python demo.py")

@task
def github_activity(c, username):
    """Summarize a GitHub user's recent public activity."""
    print(f"Fetching recent public GitHub activity for {username}...")
    c.run(f"python github_activity.py {username}")

@task
def help(c):
    """Show detailed help and usage instructions"""
    help_text = """
POLLING PROCESSES - HELP & USAGE

QUICK START:
1. invoke install          # Install dependencies
2. invoke setup-env        # Create .env template
3. invoke demo            # Run demonstration (no AWS needed)
4. invoke run             # Start API server (localhost:8000)

AVAILABLE COMMANDS:
- invoke install          # Install all dependencies
- invoke run              # Start FastAPI server (localhost:8000)
- invoke run-scheduler    # Start polling scheduler (both services)
- invoke run-input-forms  # Run input forms polling once
- invoke run-ocr-output   # Run OCR output polling once
- invoke demo             # Demo without AWS credentials
- invoke status           # Show processed files status
- invoke test-s3-connection # Test AWS S3 connection
- invoke setup-env        # Create .env file template
- invoke clean            # Remove processed files
- invoke help             # Show this help

CONFIGURATION:
- Edit .env file with your AWS credentials
- Set POLLING_INTERVAL_MINUTES environment variable to change frequency

MONITORING:
- Check polling_service.log for processing details
- Check scheduler.log for scheduling information
- Use 'invoke status' to see processed files

For detailed documentation, see README.md
"""
    print(help_text)
