# Polling Processes for S3 File Processing

This project implements automated polling processes for fetching and processing files from AWS S3. It includes two main polling services:

1. **Input Forms Polling** - Monitors and processes input form files
2. **OCR Output Polling** - Monitors and processes OCR output files

## Features

- **Automated Polling**: Scheduled polling every 5 minutes (configurable)
- **S3 Integration**: Direct integration with AWS S3 for file operations
- **File Processing**: Downloads, processes, and moves files to organized directories
- **Logging**: Comprehensive logging for monitoring and debugging
- **Health Checks**: Automated system health monitoring
- **Invoke Tasks**: Easy-to-use command-line interface

## Project Structure

```
hello-demo-project/
├── app/
│   ├── services/
│   │   ├── polling_service.py      # Main polling logic
│   │   └── s3_service.py          # S3 operations
│   ├── scheduler/
│   │   └── task_scheduler.py      # Task scheduling
│   └── core/
│       └── config.py              # Configuration settings
├── tasks.py                       # Invoke tasks
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Prerequisites

- Python 3.7+
- AWS Account with S3 access
- AWS credentials configured

## Installation

### 1. Install Dependencies

```bash
python -m pip install invoke
invoke install
```

This will install all required dependencies including:
- boto3 (AWS SDK)
- apscheduler (Task scheduling)
- pydantic (Configuration management)
- And other required packages

### 2. Configure Environment

Set up your environment variables by creating a `.env` file:

```bash
invoke setup-env
```

Then edit the `.env` file with your actual AWS credentials:

```env
# AWS Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_here
AWS_SECRET_ACCESS_KEY=your_aws_secret_key_here
AWS_REGION=us-east-1
S3_BUCKET_NAME=your_bucket_name_here

# Application Configuration
SECRET_KEY=your_secret_key_here
DATABASE_URL=sqlite:///./finance.db
```

## Usage

### Running the Polling Processes

#### Start All Polling Services (Recommended)

```bash
invoke run
```

This starts the scheduler with both input forms and OCR output polling services running every 5 minutes.

#### Run Individual Polling Services

**Input Forms Only:**
```bash
invoke run-input-forms
```

**OCR Output Only:**
```bash
invoke run-ocr-output
```

### Configuration Options

You can configure the polling interval by setting an environment variable:

```bash
# Set polling interval to 10 minutes
set POLLING_INTERVAL_MINUTES=10
invoke run
```

### Monitoring and Management

#### Check System Status

```bash
invoke status
```

This shows:
- Number of processed files in each category
- Latest processed files
- Directory status

#### Test S3 Connection

```bash
invoke test-s3-connection
```

Verifies your S3 configuration and lists available files.

#### Clean Processed Files

```bash
invoke clean
```

Removes all processed files and directories (useful for testing).
#### GitHub Activity Reporter

```bash
python github_activity.py ge0ffrey
```

Fetches public GitHub activity for a user and summarizes recent repository contributions by activity category. Owned repositories are flagged automatically.
## How It Works

### S3 Folder Structure

The system expects the following S3 folder structure:

```
your-s3-bucket/
├── input_forms/           # Source folder for input forms
│   ├── form1.pdf
│   └── form2.jpg
├── ocr_output/           # Source folder for OCR output
│   ├── output1.json
│   └── output2.txt
├── processed_input_forms/ # Processed input forms (auto-created)
└── processed_ocr_output/  # Processed OCR output (auto-created)
```

### Processing Flow

1. **Polling**: Every 5 minutes (configurable), the system checks S3 folders
2. **Detection**: If files are found (list > 0), they are queued for processing
3. **Download**: Files are downloaded from S3 to local storage
4. **Local Storage**: Files are saved in timestamped directories:
   - `processed_input_forms/YYYYMMDD_HHMMSS/`
   - `processed_ocr_output/YYYYMMDD_HHMMSS/`
5. **S3 Movement**: Files are moved to `processed_*` folders in S3
6. **Cleanup**: Original files are removed from source folders

### Logging

The system generates detailed logs:

- `polling_service.log` - Polling operations and file processing
- `scheduler.log` - Scheduler operations and job execution
- Console output - Real-time status updates

## Scheduled Jobs

The scheduler runs the following jobs:

| Job | Frequency | Description |
|-----|-----------|-------------|
| Input Forms Polling | Every 5 minutes | Processes input form files |
| OCR Output Polling | Every 5 minutes | Processes OCR output files |
| Comprehensive Polling | Every 15 minutes | Processes both types together |
| Health Check | Every hour | System status and S3 connectivity |

## Error Handling

- **S3 Connection Issues**: Logged and retried on next cycle
- **File Download Failures**: Individual files are skipped, others continue
- **Processing Errors**: Logged with details, processing continues
- **Network Issues**: Automatic retry on next scheduled run

## Troubleshooting

### Common Issues

1. **AWS Credentials Error**
   ```
   Error: NoCredentialsError
   ```
   - Check your `.env` file has correct AWS credentials
   - Verify AWS credentials have S3 access permissions

2. **S3 Bucket Not Found**
   ```
   Error: NoSuchBucket
   ```
   - Verify bucket name in `.env` file
   - Check bucket exists and is accessible

3. **Permission Denied**
   ```
   Error: AccessDenied
   ```
   - Verify AWS credentials have read/write permissions for the S3 bucket

### Debug Mode

For detailed debugging, check the log files:

```bash
# View polling service logs
type polling_service.log

# View scheduler logs
type scheduler.log
```

## Development

### Adding Custom Processing Logic

To add custom processing logic, modify the `_process_files` method in `app/services/polling_service.py`:

```python
def _process_files(self, files: List[str], prefix: str, processed_base_dir: str, file_type: str) -> int:
    # Add your custom processing logic here
    # For example: OCR processing, data extraction, validation, etc.
    pass
```

### Extending S3 Operations

Additional S3 operations can be added to `app/services/s3_service.py`:

```python
def custom_s3_operation(self, file_name: str):
    # Add custom S3 operations here
    pass
```

## Performance Considerations

- **Concurrent Processing**: Uses ThreadPoolExecutor with 4 workers
- **Memory Usage**: Files are processed one at a time to manage memory
- **Network Optimization**: Uses boto3 with connection pooling
- **Error Recovery**: Individual file failures don't stop batch processing

## Security

- AWS credentials are stored in environment variables
- No hardcoded secrets in code
- S3 operations use IAM permissions
- Local files are stored in project directory only

## Support

For issues or questions:

1. Check the log files for detailed error messages
2. Verify AWS credentials and permissions
3. Test S3 connection using `invoke test-s3-connection`
4. Review the troubleshooting section above

## License

This project is for internal use and follows your organization's licensing terms.
