from sqlalchemy.orm import Session
from app.models.platform import SchemaRegistry

def get_llm_schema_context(db: Session) -> str:
    """
    Fetches the schema registry from the database and formats it 
    into a clean text block that the Gemini AI can understand.
    """
    records = db.query(SchemaRegistry).all()
    
    if not records:
        return "No schema available."

    context = "Here is the database schema you must use to generate SQL:\n\n"
    
    for r in records:
        context += f"- Table: '{r.table_name}', Column: '{r.column_name}' ({r.data_type})\n"
        context += f"  Role: {r.semantic_role} | Description: {r.description}\n\n"
        
    return context