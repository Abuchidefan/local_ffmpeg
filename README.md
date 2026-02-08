# Video Concatenation Server

This is a simple HTTP server built with FastAPI that exposes an endpoint to concatenate local video files using `ffmpeg`.

## Prerequisites

- Python 3.7+
- `ffmpeg` installed and available in the system PATH.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Start the server:
   ```bash
   python main.py
   ```
   The server will start on `http://0.0.0.0:8001`.

2. Send a POST request to `/concat` with the list of files to concatenate:

   **Endpoint:** `POST http://localhost:8001/concat`

   **Headers:** `Content-Type: application/json`

   **Body:**
   ```json
   {
       "input_files": [
           "/absolute/path/to/video1.mp4",
           "/absolute/path/to/video2.mp4"
       ],
       "output_file": "/absolute/path/to/output.mp4"
   }
   ```

## Response

- **200 OK**: Success
  ```json
  {
      "status": "success",
      "message": "Videos concatenated successfully",
      "output_file": "/absolute/path/to/output.mp4"
  }
  ```
- **400 Bad Request**: Input files missing or invalid.
- **500 Internal Server Error**: ffmpeg execution failed.
