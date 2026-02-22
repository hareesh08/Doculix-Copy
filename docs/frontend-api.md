# OCR Processing Backend - Frontend API Documentation

## Overview
This document provides comprehensive API specifications for building the frontend application. All endpoints return JSON responses and use JWT Bearer token authentication (except auth endpoints).

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication
All authenticated endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer <access_token>
```

---

## 1. Authentication Endpoints

### 1.1 Register User
**POST** `/auth/register`

Creates a new user account with default settings.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit

**Success Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Error Responses:**
- **400 Bad Request:** Email already exists or validation failed
```json
{
  "detail": "A user with this email already exists"
}
```

**Default User Settings:**
- Role: `"user"`
- Credits: `0`
- Storage Limit: `5368709120` bytes (5GB)

---

### 1.2 Login
**POST** `/auth/login`

Authenticate user with email and password.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid email or password"
}
```

---

### 1.3 Refresh Token
**POST** `/auth/refresh`

Exchange a valid refresh token for new access and refresh tokens.

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired refresh token"
}
```

---

### 1.4 Logout
**POST** `/auth/logout`

Invalidate the current session tokens.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Success Response (200 OK):**
```json
{
  "message": "Successfully logged out",
  "detail": "Your session has been invalidated"
}
```

---

### 1.5 Get Current User
**GET** `/auth/me`

Get the currently authenticated user's information.

**Headers:** `Authorization: Bearer <access_token>`

**Success Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "role": "user",
  "credits": 100,
  "workspace_storage_limit": 5368709120,
  "workspace_storage_used": 1048576,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-20T14:45:00Z"
}
```

---

## 2. User Profile Endpoints

### 2.1 Get User Profile
**GET** `/user/profile`

Get detailed user profile with storage metrics.

**Headers:** `Authorization: Bearer <access_token>`

**Success Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "role": "user",
  "credits": 100,
  "workspace_storage_limit": 5368709120,
  "workspace_storage_used": 1048576,
  "workspace_storage_limit_mb": 5120.0,
  "workspace_storage_used_mb": 1.0,
  "workspace_storage_available_mb": 5119.0,
  "storage_usage_percent": 0.02,
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-20T14:45:00Z"
}
```

**Field Descriptions:**
- `role`: Enum values: `"admin"` or `"user"`
- `credits`: Current credit balance
- `workspace_storage_limit`: Total storage in bytes
- `workspace_storage_used`: Used storage in bytes
- `workspace_storage_limit_mb`: Total storage in MB (rounded to 2 decimals)
- `workspace_storage_used_mb`: Used storage in MB (rounded to 2 decimals)
- `workspace_storage_available_mb`: Available storage in MB (rounded to 2 decimals)
- `storage_usage_percent`: Percentage of storage used (0-100, rounded to 2 decimals)

---

### 2.2 Update User Profile
**PUT** `/user/profile`

Update user email and/or password.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body (Update Email):**
```json
{
  "email": "newemail@example.com"
}
```

**Request Body (Update Password):**
```json
{
  "current_password": "OldPass123",
  "new_password": "NewSecurePass456"
}
```

**Request Body (Update Both):**
```json
{
  "email": "newemail@example.com",
  "current_password": "OldPass123",
  "new_password": "NewSecurePass456"
}
```

**Success Response (200 OK):**
```json
{
  "message": "Profile updated successfully",
  "user": {
    "id": 1,
    "email": "newemail@example.com",
    "role": "user",
    "credits": 100,
    "workspace_storage_limit": 5368709120,
    "workspace_storage_used": 1048576,
    "created_at": "2024-01-15T10:30:00Z",
    "updated_at": "2024-01-20T15:00:00Z"
  }
}
```

**Error Responses:**
- **400 Bad Request:** Email already in use or invalid current password
```json
{
  "detail": "Email address is already in use"
}
```
```json
{
  "detail": "Current password is incorrect"
}
```

---

### 2.3 Get Credits and Transaction History
**GET** `/user/credits?limit=100&offset=0`

Get credit balance and transaction history.

**Headers:** `Authorization: Bearer <access_token>`

**Query Parameters:**
- `limit` (optional): Number of transactions to return (default: 100)
- `offset` (optional): Number of transactions to skip (default: 0)

**Success Response (200 OK):**
```json
{
  "credits": 100,
  "transactions": [
    {
      "id": 5,
      "user_id": 1,
      "job_id": 3,
      "amount": -10,
      "transaction_type": "deduction",
      "balance_after": 100,
      "description": "OCR processing for job: Invoice Processing",
      "created_at": "2024-01-20T14:30:00Z"
    },
    {
      "id": 4,
      "user_id": 1,
      "job_id": null,
      "amount": 50,
      "transaction_type": "purchase",
      "balance_after": 110,
      "description": "Credit purchase",
      "created_at": "2024-01-20T10:00:00Z"
    }
  ],
  "total_transactions": 2,
  "limit": 100,
  "offset": 0
}
```

**Transaction Types:**
- `"purchase"`: Credits purchased
- `"deduction"`: Credits used for processing
- `"refund"`: Credits refunded
- `"admin_adjustment"`: Manual adjustment by admin

---

## 3. Workspace Endpoints

### 3.1 List Workspace Files
**GET** `/user/workspace`

Get all workspace files with storage information.

**Headers:** `Authorization: Bearer <access_token>`

**Success Response (200 OK):**
```json
{
  "files": [
    {
      "id": 1,
      "filename": "invoice_001.pdf",
      "file_size": 524288,
      "upload_date": "2024-01-20T10:00:00Z",
      "file_type": "pdf",
      "job_id": 1,
      "status": "completed"
    },
    {
      "id": 2,
      "filename": "receipt_002.jpg",
      "file_size": 204800,
      "upload_date": "2024-01-20T11:00:00Z",
      "file_type": "jpg",
      "job_id": 1,
      "status": "uploaded"
    }
  ],
  "total_files": 2,
  "storage_used_bytes": 729088,
  "storage_limit_bytes": 5368709120,
  "storage_used_mb": 0.7,
  "storage_limit_mb": 5120.0,
  "storage_available_mb": 5119.3,
  "storage_usage_percent": 0.01,
  "show_storage_warning": false,
  "message": "Storage usage is within limits"
}
```

**File Types:** `"jpg"`, `"png"`, `"pdf"`

**File Status:** `"uploaded"`, `"processing"`, `"completed"`, `"failed"`

**Storage Warning:** `show_storage_warning` is `true` when usage exceeds 90%

---

### 3.2 Delete Workspace File
**DELETE** `/user/workspace/{file_id}`

Delete a file from workspace and free up storage.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `file_id`: ID of the file to delete

**Success Response (200 OK):**
```json
{
  "message": "File deleted successfully",
  "file_id": 1,
  "storage_freed_bytes": 524288,
  "storage_freed_mb": 0.5
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "File not found or you don't have permission to delete it"
}
```

---

### 3.3 Download Workspace File
**GET** `/user/workspace/{file_id}/download`

Download a file from workspace.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `file_id`: ID of the file to download

**Success Response (200 OK):**
Returns the file as binary data with appropriate headers:
- `Content-Type`: `application/octet-stream`
- `Content-Disposition`: `attachment; filename="original_filename.pdf"`

**Error Response (404 Not Found):**
```json
{
  "detail": "File not found or you don't have permission to access it"
}
```

---

## 4. Job Management Endpoints

### 4.1 List Jobs
**GET** `/jobs?skip=0&limit=100`

List all jobs for the current user.

**Headers:** `Authorization: Bearer <access_token>`

**Query Parameters:**
- `skip` (optional): Number of jobs to skip (default: 0)
- `limit` (optional): Maximum jobs to return (default: 100)

**Success Response (200 OK):**
```json
{
  "jobs": [
    {
      "id": 1,
      "job_name": "Invoice Processing",
      "status": "completed",
      "total_files": 10,
      "processed_files": 10,
      "keywords": ["invoice_no", "date", "total", "customer_name"],
      "regex_patterns": null,
      "eta": null,
      "created_at": "2024-01-20T10:00:00Z",
      "updated_at": "2024-01-20T14:30:00Z"
    },
    {
      "id": 2,
      "job_name": "Receipt Extraction",
      "status": "processing",
      "total_files": 5,
      "processed_files": 3,
      "keywords": ["merchant", "amount", "date"],
      "regex_patterns": {
        "amount": ["\\$\\s*([0-9]+\\.[0-9]{2})"]
      },
      "eta": 120,
      "created_at": "2024-01-21T09:00:00Z",
      "updated_at": "2024-01-21T09:15:00Z"
    }
  ],
  "total": 2
}
```

**Job Status Values:**
- `"created"`: Job created, awaiting files
- `"uploading"`: Files being uploaded
- `"ready"`: Ready to start processing
- `"processing"`: Currently processing
- `"completed"`: Processing finished
- `"failed"`: Processing failed

---

### 4.2 Create Job
**POST** `/jobs`

Create a new job.

**Headers:** `Authorization: Bearer <access_token>`

**Request Body:**
```json
{
  "job_name": "Invoice Processing Batch 1"
}
```

**Success Response (201 Created):**
```json
{
  "id": 3,
  "job_name": "Invoice Processing Batch 1",
  "status": "created",
  "total_files": 0,
  "processed_files": 0,
  "keywords": null,
  "regex_patterns": null,
  "eta": null,
  "created_at": "2024-01-21T10:00:00Z",
  "updated_at": "2024-01-21T10:00:00Z"
}
```

---

### 4.3 Get Job Details
**GET** `/jobs/{job_id}`

Get detailed information about a specific job including all files.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job

**Success Response (200 OK):**
```json
{
  "id": 1,
  "job_name": "Invoice Processing",
  "status": "completed",
  "total_files": 2,
  "processed_files": 2,
  "keywords": ["invoice_no", "date", "total"],
  "regex_patterns": {
    "invoice_no": ["INV-\\d{6}"]
  },
  "eta": null,
  "created_at": "2024-01-20T10:00:00Z",
  "updated_at": "2024-01-20T14:30:00Z",
  "files": [
    {
      "id": 1,
      "filename": "invoice_001.pdf",
      "file_type": "pdf",
      "page_count": 3,
      "credits_cost": 3,
      "status": "completed",
      "error_message": null,
      "created_at": "2024-01-20T10:05:00Z"
    },
    {
      "id": 2,
      "filename": "invoice_002.jpg",
      "file_type": "jpg",
      "page_count": 1,
      "credits_cost": 1,
      "status": "completed",
      "error_message": null,
      "created_at": "2024-01-20T10:06:00Z"
    }
  ]
}
```

**Error Response (404 Not Found):**
```json
{
  "detail": "Job not found"
}
```

---

### 4.4 Delete Job
**DELETE** `/jobs/{job_id}`

Delete a job and all associated files and data.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job to delete

**Success Response (204 No Content):**
No response body.

**Error Response (404 Not Found):**
```json
{
  "detail": "Job not found"
}
```

---

### 4.5 Set Job Keywords
**POST** `/jobs/{job_id}/keywords`

Set extraction keywords for a job.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job

**Request Body:**
```json
{
  "keywords": ["invoice_no", "date", "total", "customer_name", "amount"]
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "job_name": "Invoice Processing",
  "status": "ready",
  "total_files": 2,
  "processed_files": 0,
  "keywords": ["invoice_no", "date", "total", "customer_name", "amount"],
  "regex_patterns": null,
  "eta": null,
  "created_at": "2024-01-20T10:00:00Z",
  "updated_at": "2024-01-20T10:30:00Z"
}
```

**Common Keywords Examples:**
- Invoice: `invoice_no`, `invoice_date`, `due_date`, `total`, `subtotal`, `tax`, `customer_name`, `vendor_name`
- Receipt: `merchant`, `date`, `amount`, `payment_method`, `transaction_id`
- Form: `name`, `address`, `phone`, `email`, `date`, `signature`

---

### 4.6 Upload Files to Job
**POST** `/jobs/{job_id}/upload`

Upload files to a job for processing.

**Headers:** 
- `Authorization: Bearer <access_token>`
- `Content-Type: multipart/form-data`

**Path Parameters:**
- `job_id`: ID of the job

**Form Data:**
- `files`: Multiple file uploads (JPG, PNG, PDF)

**Success Response (200 OK):**
```json
{
  "message": "Files uploaded successfully",
  "uploaded_files": 3,
  "total_credits_required": 5,
  "files": [
    {
      "filename": "invoice_001.pdf",
      "file_type": "pdf",
      "page_count": 3,
      "credits_cost": 3,
      "status": "uploaded"
    },
    {
      "filename": "receipt_001.jpg",
      "file_type": "jpg",
      "page_count": 1,
      "credits_cost": 1,
      "status": "uploaded"
    },
    {
      "filename": "receipt_002.png",
      "file_type": "png",
      "page_count": 1,
      "credits_cost": 1,
      "status": "uploaded"
    }
  ]
}
```

**Error Responses:**
- **400 Bad Request:** Invalid file type, file too large, or storage quota exceeded
```json
{
  "detail": "Unsupported file type. Only JPG, PNG, and PDF are allowed."
}
```
```json
{
  "detail": "Storage quota exceeded. Please delete some files or upgrade your plan."
}
```

**File Validation Rules:**
- Accepted types: JPG, PNG, PDF
- Maximum file size: Configurable (typically 10MB per file)
- Credits calculated: 1 credit per page (PDF) or 1 credit per image

---

### 4.7 Start Job Processing
**POST** `/jobs/{job_id}/start`

Start processing a job.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job

**Prerequisites:**
- Job must have files uploaded
- Job must have keywords set
- User must have sufficient credits

**Success Response (200 OK):**
```json
{
  "id": 1,
  "job_name": "Invoice Processing",
  "status": "processing",
  "total_files": 3,
  "processed_files": 0,
  "keywords": ["invoice_no", "date", "total"],
  "regex_patterns": null,
  "eta": 180,
  "created_at": "2024-01-20T10:00:00Z",
  "updated_at": "2024-01-20T10:35:00Z"
}
```

**Error Responses:**
- **400 Bad Request:** Missing prerequisites
```json
{
  "detail": "Job must have files uploaded before starting"
}
```
```json
{
  "detail": "Job must have keywords set before starting"
}
```
```json
{
  "detail": "Insufficient credits. Required: 10, Available: 5"
}
```

---

### 4.8 Get Job Progress
**GET** `/jobs/{job_id}/progress`

Get real-time processing progress for a job.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job

**Success Response (200 OK):**
```json
{
  "status": "processing",
  "processed_files": 7,
  "total_files": 10,
  "eta": 90,
  "current_file": "invoice_008.pdf"
}
```

**Field Descriptions:**
- `status`: Current job status
- `processed_files`: Number of files completed
- `total_files`: Total number of files in job
- `eta`: Estimated time to completion in seconds (null if not processing)
- `current_file`: Name of file currently being processed (null if not processing)

---

### 4.9 Get Job Results
**GET** `/jobs/{job_id}/results`

Get extraction results for a completed job.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job

**Success Response (200 OK):**
```json
[
  {
    "id": 1,
    "file_id": 1,
    "page_number": 1,
    "extracted_fields": {
      "invoice_no": "INV-123456",
      "date": "2024-01-15",
      "total": "1,250.00",
      "customer_name": "Acme Corporation"
    },
    "confidence_scores": {
      "invoice_no": 0.98,
      "date": 0.95,
      "total": 0.92,
      "customer_name": 0.88
    },
    "extraction_method": "regex",
    "created_at": "2024-01-20T14:25:00Z"
  },
  {
    "id": 2,
    "file_id": 1,
    "page_number": 2,
    "extracted_fields": {
      "invoice_no": "INV-123456",
      "line_items": "Product A, Product B"
    },
    "confidence_scores": {
      "invoice_no": 0.97,
      "line_items": 0.75
    },
    "extraction_method": "llm",
    "created_at": "2024-01-20T14:25:30Z"
  }
]
```

**Field Descriptions:**
- `extracted_fields`: Key-value pairs of extracted data
- `confidence_scores`: Confidence level for each field (0.0 to 1.0)
- `extraction_method`: `"regex"` or `"llm"`
- `page_number`: Page number in the document (1-indexed)

**Error Response (400 Bad Request):**
```json
{
  "detail": "Job is not completed yet"
}
```

---

### 4.10 Get Export Links
**GET** `/jobs/{job_id}/export`

Get download links for Excel and CSV exports.

**Headers:** `Authorization: Bearer <access_token>`

**Path Parameters:**
- `job_id`: ID of the job

**Success Response (200 OK):**
```json
{
  "excel_url": "/api/v1/jobs/1/export/download?format=excel&token=abc123",
  "csv_url": "/api/v1/jobs/1/export/download?format=csv&token=abc123"
}
```

**Note:** Export generation is implemented in Task 14. URLs may be `null` if exports are not yet generated.

---

## 5. Error Response Format

All error responses follow this structure:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

- **200 OK**: Request succeeded
- **201 Created**: Resource created successfully
- **204 No Content**: Request succeeded with no response body
- **400 Bad Request**: Invalid request data or validation error
- **401 Unauthorized**: Missing or invalid authentication token
- **403 Forbidden**: Authenticated but not authorized for this action
- **404 Not Found**: Resource not found
- **422 Unprocessable Entity**: Validation error with detailed field errors
- **500 Internal Server Error**: Server error

### Validation Error Response (422)

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    },
    {
      "loc": ["body", "password"],
      "msg": "ensure this value has at least 8 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

---

## 6. Data Models Reference

### User Roles
- `"admin"`: Administrator with full access
- `"user"`: Regular user with standard access

### Job Status
- `"created"`: Job created, awaiting files
- `"uploading"`: Files being uploaded
- `"ready"`: Ready to start processing
- `"processing"`: Currently processing
- `"completed"`: Processing finished successfully
- `"failed"`: Processing failed

### File Status
- `"uploaded"`: File uploaded, awaiting processing
- `"processing"`: File currently being processed
- `"completed"`: File processed successfully
- `"failed"`: File processing failed

### File Types
- `"jpg"`: JPEG image
- `"png"`: PNG image
- `"pdf"`: PDF document

### Transaction Types
- `"purchase"`: Credits purchased by user
- `"deduction"`: Credits deducted for processing
- `"refund"`: Credits refunded to user
- `"admin_adjustment"`: Manual adjustment by administrator

---

## 7. Frontend Implementation Guidelines

### Authentication Flow
1. User registers or logs in → Receive `access_token` and `refresh_token`
2. Store tokens securely (e.g., httpOnly cookies or secure storage)
3. Include `access_token` in Authorization header for all authenticated requests
4. When `access_token` expires (401 error), use `refresh_token` to get new tokens
5. If refresh fails, redirect to login page

### Token Management
```javascript
// Example: Axios interceptor for token refresh
axios.interceptors.response.use(
  response => response,
  async error => {
    if (error.response?.status === 401 && !error.config._retry) {
      error.config._retry = true;
      const refreshToken = getRefreshToken();
      const { data } = await axios.post('/auth/refresh', { refresh_token: refreshToken });
      setAccessToken(data.access_token);
      setRefreshToken(data.refresh_token);
      error.config.headers['Authorization'] = `Bearer ${data.access_token}`;
      return axios(error.config);
    }
    return Promise.reject(error);
  }
);
```

### Job Processing Workflow
1. **Create Job**: POST `/jobs` with job name
2. **Upload Files**: POST `/jobs/{job_id}/upload` with files
3. **Set Keywords**: POST `/jobs/{job_id}/keywords` with extraction keywords
4. **Start Processing**: POST `/jobs/{job_id}/start`
5. **Poll Progress**: GET `/jobs/{job_id}/progress` every 2-5 seconds
6. **Get Results**: GET `/jobs/{job_id}/results` when status is "completed"
7. **Export Data**: GET `/jobs/{job_id}/export` for download links

### Storage Management
- Display storage usage prominently in UI
- Show warning when `storage_usage_percent` >= 90%
- Allow users to delete files to free up space
- Update storage metrics after file operations

### Credit Management
- Display credit balance in header/navbar
- Show credit cost before starting job processing
- Prevent job start if insufficient credits
- Display transaction history for transparency

### Real-time Updates
Consider implementing WebSocket or polling for:
- Job progress updates
- File processing status
- Credit balance changes

### File Upload Best Practices
- Show upload progress bar
- Validate file types on client side before upload
- Display file size and estimated credit cost
- Support drag-and-drop file upload
- Allow multiple file selection

### Error Handling
- Display user-friendly error messages
- Handle network errors gracefully
- Show validation errors inline with form fields
- Implement retry logic for failed requests

### UI Components Needed
1. **Authentication**: Login, Register, Logout forms
2. **Dashboard**: Overview of jobs, credits, storage
3. **Job List**: Table/grid of all jobs with status
4. **Job Details**: File list, progress, results
5. **File Upload**: Drag-drop area, file list, progress
6. **Results Viewer**: Table/grid of extracted data
7. **Profile**: User info, storage metrics, settings
8. **Credit History**: Transaction list with filters

---

## 8. WebSocket Events (Future Enhancement)

For real-time updates, consider implementing WebSocket connections:

### Connection
```
ws://localhost:8000/ws?token=<access_token>
```

### Event Types
```json
{
  "event": "job_progress",
  "data": {
    "job_id": 1,
    "status": "processing",
    "processed_files": 5,
    "total_files": 10,
    "eta": 120
  }
}
```

```json
{
  "event": "job_completed",
  "data": {
    "job_id": 1,
    "status": "completed",
    "total_files": 10,
    "processed_files": 10
  }
}
```

```json
{
  "event": "credit_updated",
  "data": {
    "credits": 95,
    "change": -5
  }
}
```

---

## 9. Rate Limiting & Quotas

### Default Limits
- API requests: 100 requests per minute per user
- File uploads: 50 files per job
- Maximum file size: 10MB per file
- Storage quota: 5GB for standard users

### Rate Limit Headers
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1642780800
```

---

## 10. Testing Endpoints

### Health Check
**GET** `/health`

No authentication required.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-21T10:00:00Z"
}
```

### API Version
**GET** `/version`

No authentication required.

**Response:**
```json
{
  "version": "1.0.0",
  "api_version": "v1"
}
```

---

## Summary

This API provides a complete backend for an OCR processing application with:
- Secure authentication with JWT tokens
- User profile and workspace management
- Job creation and file upload
- Asynchronous OCR processing with progress tracking
- Credit-based billing system
- Data extraction with confidence scores
- Export capabilities (Excel/CSV)

All endpoints return consistent JSON responses with proper error handling and validation. The API is designed to support a modern, responsive frontend application with real-time updates and intuitive user workflows.
