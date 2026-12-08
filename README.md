# Echoes — AI Memory Companion

Echoes is an AI-powered memory companion built with Python and Streamlit. It helps families preserve meaningful memories by combining old photographs, personal voice recordings, AI-generated stories, and cinematic videos.

The goal of Echoes is to make it easier for families to capture, document, and revisit personal memories through an interactive experience.

## Features

1. **Photograph Upload:** Upload an old family photograph in JPG or PNG format.
2. **AI Memory Questions:** Use DeepSeek Flash to analyse the photograph and generate a gentle, open-ended question.
3. **Voice Recording:** Record a personal memory using the browser microphone.
4. **Speech-to-Text:** Convert spoken recordings into text using DeepSeek ASR.
5. **AI Story Generation:** Transform the transcript into a lightly edited first-person memory while preserving the speaker's original meaning and details.
6. **Cinematic Video Generation:** Use fal.ai, powered by ByteDance Seedance 2.5, to transform the uploaded photograph into a short cinematic video.
7. **Original Voice Narration:** Combine the generated video with the person's original voice recording using FFmpeg.
8. **Memory Presentation:** Bring together the original photograph, written story, voice recording, and generated video on one memory page.

## 1. Requirements

Before running Echoes, make sure you have:

- Python 3.10 or newer
- A DeepSeek API account and API key: https://platform.deepseek.com/
- A fal.ai account and API key: https://fal.ai/
- Sufficient video generation credits on fal.ai
- A modern browser that supports microphone access
- VS Code or Cursor

## 2. Open the Project in VS Code

1. Extract the project ZIP file.
2. Open the `echoes_memory_companion` folder in VS Code.
3. Select **Terminal → New Terminal**.

## 3. Create a Virtual Environment

Open the VS Code terminal and create a virtual environment.

**Windows PowerShell:**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt instead:

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
```

Install the required libraries:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Required Libraries

- Streamlit
- OpenAI Python SDK
- Requests
- imageio-ffmpeg
- fal-client (fal.ai Python SDK)

## 4. Configure Your API Keys

Echoes uses two external AI services.

### DeepSeek API Key

1. Visit https://platform.deepseek.com/
2. Sign in to your account.
3. Open the API Keys section.
4. Generate an API key.
5. Add API balance if required.

DeepSeek is used for photograph questions, speech transcription, and story generation.

### fal.ai API Key

1. Visit https://fal.ai/
2. Sign in to your account.
3. Access the API Keys section in your dashboard.
4. Create an API key.
5. Check that you have sufficient credits.

fal.ai uses a pay-as-you-go model for video generation.

### Save Your API Keys

1. Create a `.streamlit` folder in your project if it does not already exist.
2. Create a file named `secrets.toml` inside that folder.
3. Add your API keys:

```toml
DEEPSEEK_API_KEY = "your-deepseek-api-key"
FAL_KEY = "your-fal-api-key"
```

**Important:** Do not hardcode API keys in `app.py`, upload them to GitHub, or share them publicly.

Make sure `.streamlit/secrets.toml` is included in your `.gitignore` file.

## 5. Run the Application

Activate your virtual environment and run:

```powershell
python -m streamlit run app.py
```

Open the local address provided by Streamlit, usually:

http://localhost:8501

## 6. Demo Workflow

### Step 1: Upload a Photograph

- Upload an old family photograph.
- Echoes displays the selected photograph.

### Step 2: Generate a Memory Question

- Click **Ask me about this memory**.
- DeepSeek Flash analyses the photograph.
- Echoes generates a gentle question to encourage the user to share a personal memory.

### Step 3: Record a Memory

- Use the browser microphone to record a spoken response.
- Listen to the recording.
- Click **Transcribe my recording**.

### Step 4: Transcribe the Recording

- DeepSeek ASR converts the spoken response into text.
- Review the generated transcription.

### Step 5: Prepare the Story

- Click **Prepare my story page**.
- DeepSeek transforms the transcript into a lightly edited first-person memory.
- The story preserves the speaker's original meaning and details.

### Step 6: Generate a Cinematic Video

- Click **Create my cinematic memory video**.
- fal.ai, through Seedance 2.5, generates a cinematic video using the uploaded photograph.
- FFmpeg combines the generated video with the original voice recording as narration.
- Preview the finished video and download the MP4 file.

### Step 7: Preserve the Memory

The completed memory brings together:

- The original family photograph.
- The written memory.
- The original voice recording.
- The generated cinematic video with narration.

## 7. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main application programming language |
| Streamlit | Interactive web application |
| DeepSeek Flash | Photograph analysis and story generation |
| DeepSeek ASR | Voice transcription |
| OpenAI Python SDK | API communication with DeepSeek |
| fal-client | Communication with fal.ai |
| Seedance 2.5 | Cinematic image-to-video generation |
| FFmpeg | Combining generated video with original voice narration |
| imageio-ffmpeg | Providing FFmpeg for video processing |
| Requests | API communication and video retrieval |

## 8. Important Notes

- DeepSeek handles photograph questions, speech transcription, and story generation.
- fal.ai handles cinematic image-to-video generation through Seedance 2.5.
- The original voice recording is used as narration. Echoes does not clone the speaker's voice.
- Video generation requires sufficient fal.ai credits and access to the selected model.
- Video generation is asynchronous and may take several minutes.
- The generated video is an AI-generated interpretation of the photograph, not a complete reconstruction of the original event.
- Although the prompt instructs Seedance to preserve the original appearance of people, AI-generated videos may still introduce visual inconsistencies.
- If the voice recording is longer than the generated video, the video visuals can be looped to match the narration duration, depending on the FFmpeg implementation.
- DeepSeek ASR has audio-format, duration, and file-size requirements. Refer to the [DeepSeek ASR documentation](https://api-docs.deepseek.com/guides/asr/).
- Photographs and audio recordings are sent to external AI services for processing. Obtain permission before uploading personal photographs or recording someone.
- The current prototype does not permanently save memories to a database. Refreshing or restarting the application may clear the session.
- Keep a backup demonstration in case of internet connectivity or API issues.

## 9. Future Improvements

- **Memory Library:** Allow users to save and revisit previously created memories.
- **Family Sharing:** Allow families to share preserved memories with one another.
- **Memory Timeline:** Organise family memories by year or event.
- **Improved Video Personalisation:** Allow users to customise cinematic styles, video duration, and narration settings.

---

**Echoes — Every photo holds a story. Every voice deserves to be remembered.**