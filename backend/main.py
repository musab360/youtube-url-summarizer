# # from urllib.parse import urlparse, parse_qs

# # def extract_video_id(youtube_url):
# #     query = urlparse(youtube_url)
# #     return parse_qs(query.query).get("v", [None])[0]

# # print(extract_video_id("https://www.youtube.com/watch?v=OorurBA6x4w"))

# from openai import OpenAI
# import yt_dlp
# import os

# video_url = "https://www.youtube.com/watch?v=BD8Dp3vfy_8"
# file_name = "audio.mp3"

# ydl_opts = {
#     "format": "bestaudio/best",
#     "outtmpl": file_name,
#     "postprocessors": [
#         {
#             "key": "FFmpegExtractAudio",
#             "preferredcodec": "mp3",
#             "preferredquality": "192",
#         }
#     ],
# }

# try:
#     with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#         ydl.download([video_url])

#     print ({
#         "status": "success",
#         "audio_file": file_name,
#         "download_path": os.path.abspath(file_name)
#     })

# except Exception as e:
#     print({"status": "error", "message": str(e)})


# client = OpenAI(api_key="api_key")
# audio_file = open("audio.mp3", "rb")

# text = client.audio.transcriptions.create(
#     model="whisper-1",
#     file=audio_file,
#     response_format="text"
# )

# print(text)



from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

from auth import router as auth_router
from utils import SECRET_KEY, ALGORITHM
from database import Base, engine

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
security = HTTPBearer()

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth_router)

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(401, "Invalid or expired token")

# @app.get("/protected")
# def protected_route(current_user: dict = Depends(get_current_user)):
#     return {"message": "Authorized access", "user": current_user}


def http_bearer_get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"message": "Authorized access", "user": payload}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/protected")
def protected_route(token: dict = Depends(http_bearer_get_current_user)):
    return token