from typing import Dict, Any, Optional
from app.db.database import SessionLocal, UserProfileDB

class ProfileService:
    async def get_or_create_profile(self, username: str) -> dict:
        db = SessionLocal()
        profile = db.query(UserProfileDB).filter(UserProfileDB.username == username).first()
        if not profile:
            profile = UserProfileDB(username=username, preferences={}, history_count=0)
            db.add(profile)
            db.commit()
            db.refresh(profile)
        
        result = {
            "username": profile.username,
            "preferences": profile.preferences,
            "history_count": profile.history_count
        }
        db.close()
        return result

    async def update_preferences(self, username: str, new_prefs: dict):
        db = SessionLocal()
        profile = db.query(UserProfileDB).filter(UserProfileDB.username == username).first()
        if profile:
            current_prefs = profile.preferences or {}
            current_prefs.update(new_prefs)
            profile.preferences = current_prefs
            db.commit()
        db.close()

profile_service = ProfileService()
