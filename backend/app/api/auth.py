import os
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import DBSettings

# Allow relaxed token scope in OAuthLib
os.environ['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'

router = APIRouter(prefix="/api/auth", tags=["auth"])

def get_dynamic_redirect_uri(request: Request) -> str:
    base_url = str(request.base_url).rstrip('/')
    if "onrender.com" in base_url and base_url.startswith("http://"):
        base_url = base_url.replace("http://", "https://")
    return f"{base_url}/api/auth/google/callback"

@router.get("/status")
def get_auth_status(db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    if not settings:
        return {
            "has_google_credentials": False,
            "has_gemini_api_key": False,
            "is_gmail_connected": False
        }
    
    return {
        "has_google_credentials": bool(settings.google_client_id and settings.google_client_secret),
        "has_gemini_api_key": bool(settings.gemini_api_key),
        "is_gmail_connected": bool(settings.oauth_token_json),
        "google_client_id": settings.google_client_id[:8] + "..." if settings.google_client_id else ""
    }

@router.get("/google/url")
def get_google_auth_url(request: Request, db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    if not settings or not settings.google_client_id:
        raise HTTPException(status_code=400, detail="Google Client ID is not configured in Settings.")

    redirect_uri = get_dynamic_redirect_uri(request)
    scopes = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.send",
        "https://www.googleapis.com/auth/gmail.compose"
    ]
    scope_str = "%20".join(scopes)
    
    auth_url = (
        f"https://accounts.google.com/o/oauth2/v2/auth?"
        f"client_id={settings.google_client_id}&"
        f"redirect_uri={redirect_uri}&"
        f"response_type=code&"
        f"scope={scope_str}&"
        f"access_type=offline&"
        f"prompt=consent"
    )

    return {"auth_url": auth_url, "redirect_uri": redirect_uri}

@router.get("/google/callback")
def google_callback(code: str, request: Request, db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    if not settings or not settings.google_client_secret:
        raise HTTPException(status_code=400, detail="Google Client Secret not configured.")

    try:
        os.environ['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'
        redirect_uri = get_dynamic_redirect_uri(request)
        
        from google_auth_oauthlib.flow import Flow
        client_config = {
            "web": {
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token"
            }
        }
        flow = Flow.from_client_config(
            client_config,
            scopes=None,
            redirect_uri=redirect_uri
        )
        flow.fetch_token(code=code)
        credentials = flow.credentials

        settings.oauth_token_json = credentials.to_json()
        db.commit()

        base_url = str(request.base_url).rstrip('/')
        if "onrender.com" in base_url and base_url.startswith("http://"):
            base_url = base_url.replace("http://", "https://")

        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=f"""
            <html>
                <body style="font-family: sans-serif; text-align: center; padding: 50px; background-color: #0b0f19; color: #f8fafc;">
                    <h2 style="color: #4ade80;">✅ Gmail Authorization Successful!</h2>
                    <p>Your Gmail account has been successfully connected to the AI Email Classifier.</p>
                    <script>
                        setTimeout(function() {{
                            window.location.href = "{base_url}/";
                        }}, 1500);
                    </script>
                    <p style="color: #94a3b8;">Redirecting back to dashboard...</p>
                </body>
            </html>
        """)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OAuth Token exchange failed: {str(e)}")
