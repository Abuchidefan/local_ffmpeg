import os
import subprocess
import tempfile
from typing import List
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
import uvicorn

app = FastAPI()

class ConcatRequest(BaseModel):
    input_files: List[str]
    output_file: str

@app.post("/concat")
async def concat_videos(request: ConcatRequest):
    """
    Concatenates video files using ffmpeg.
    """
    input_files = request.input_files
    output_file = request.output_file

    if not input_files:
        raise HTTPException(status_code=400, detail="No input files provided")
    
    if len(input_files) < 2:
        raise HTTPException(status_code=400, detail="At least two files are required for concatenation")

    # Validate input files exist
    for f in input_files:
        if not os.path.exists(f):
            raise HTTPException(status_code=400, detail=f"Input file not found: {f}")

    # Create a temporary file for the file list
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as temp_list_file:
        for file_path in input_files:
            # Escape single quotes in path
            safe_path = file_path.replace("'", "'\\''")
            temp_list_file.write(f"file '{safe_path}'\n")
        temp_list_path = temp_list_file.name

    try:
        # Construct ffmpeg command
        # -f concat: use the concat demuxer
        # -safe 0: allow absolute paths
        # -i temp_list_path: input list file
        # -c copy: copy streams without re-encoding (fastest)
        # -y: overwrite output file if exists
        command = [
            'ffmpeg',
            '-f', 'concat',
            '-safe', '0',
            '-i', temp_list_path,
            '-c', 'copy',
            '-y',
            output_file
        ]

        print(f"Running command: {' '.join(command)}")
        
        # Run ffmpeg
        process = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        if process.returncode != 0:
            print(f"ffmpeg error: {process.stderr}")
            raise HTTPException(status_code=500, detail=f"ffmpeg failed: {process.stderr}")

        return {
            "status": "success",
            "message": "Videos concatenated successfully",
            "output_file": output_file
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Clean up temporary list file
        if os.path.exists(temp_list_path):
            os.remove(temp_list_path)

if __name__ == "__main__":
    # Listen on all interfaces, port 8001 (to avoid conflict with 8000 if used)
    uvicorn.run(app, host="0.0.0.0", port=8001)
