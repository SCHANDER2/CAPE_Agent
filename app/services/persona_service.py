from typing import List, Optional
from app.db.database import SessionLocal, PersonaDB

class PersonaService:
    def __init__(self):
        self._seed_default_personas()

    def _seed_default_personas(self):
        db = SessionLocal()
        defaults = [
            {
                "name": "Senior Security Auditor",
                "role": "Cybersecurity Expert",
                "description": "Expert in finding vulnerabilities and enforcing secure coding standards.",
                "instructions": "Always prioritize security, mention OWASP Top 10, and check for input sanitization."
            },
            {
                "name": "Senior Data Scientist",
                "role": "ML & Analytics Expert",
                "description": "Specializes in Pandas, Scikit-Learn, and statistical rigor.",
                "instructions": "Focus on data distribution, handling outliers, and ensuring model reproducibility."
            },
            {
                "name": "Creative Storyteller",
                "role": "Narrative Architect",
                "description": "Expert in world-building, character depth, and atmospheric prose.",
                "instructions": "Use sensory details, show-don't-tell, and maintain a consistent internal logic."
            }
        ]
        
        for p in defaults:
            existing = db.query(PersonaDB).filter(PersonaDB.name == p["name"]).first()
            if not existing:
                new_persona = PersonaDB(**p)
                db.add(new_persona)
        
        db.commit()
        db.close()

    async def get_all_personas(self) -> List[dict]:
        db = SessionLocal()
        personas = db.query(PersonaDB).all()
        result = [{"name": p.name, "role": p.role, "description": p.description} for p in personas]
        db.close()
        return result

    async def get_persona_details(self, name: str) -> Optional[dict]:
        db = SessionLocal()
        p = db.query(PersonaDB).filter(PersonaDB.name == name).first()
        db.close()
        if p:
            return {"name": p.name, "role": p.role, "instructions": p.instructions}
        return None

persona_service = PersonaService()
