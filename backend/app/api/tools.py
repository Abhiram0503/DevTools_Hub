import base64, csv, difflib, hashlib, io, json, re, time, uuid
from urllib.parse import quote, unquote
import sqlparse
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.usage import ToolUsage

router = APIRouter()

def record_usage(db: Session, tool: str):
    db.add(ToolUsage(tool=tool))
    db.commit()

@router.post("/json/format")
def format_json(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "json_format")
    try:
        parsed = json.loads(request["data"])
        return {"valid": True, "formatted": json.dumps(parsed, indent=2, ensure_ascii=False)}
    except json.JSONDecodeError as e:
        return {"valid": False, "error": e.msg, "line": e.lineno, "column": e.colno}

@router.post("/json/minify")
def minify_json(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "json_minify")
    try:
        parsed = json.loads(request["data"])
        return {"valid": True, "result": json.dumps(parsed, separators=(",", ":"))}
    except json.JSONDecodeError as e:
        return {"valid": False, "error": e.msg}

@router.post("/encoding/base64/encode")
def base64_encode(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "base64_encode")
    return {"result": base64.b64encode(request["value"].encode()).decode()}

@router.post("/encoding/url/encode")
def url_encode(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "url_encode")
    return {"result": quote(request["value"], safe="")}

@router.post("/tokens/jwt/decode")
def decode_jwt(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "jwt_decode")
    parts = request["token"].split(".")
    if len(parts) != 3:
        return {"valid": False, "error": "JWT must contain three parts"}
    try:
        def part(v):
            return base64.urlsafe_b64decode(v + "=" * (-len(v) % 4)).decode()
        return {
            "valid": True,
            "header": json.loads(part(parts[0])),
            "payload": json.loads(part(parts[1])),
            "signature": parts[2],
        }
    except Exception:
        return {"valid": False, "error": "Invalid JWT"}

@router.get("/utilities/uuid")
def generate_uuid(db: Session = Depends(get_db)):
    record_usage(db, "uuid")
    return {"result": str(uuid.uuid4())}

@router.get("/utilities/timestamp")
def timestamp(db: Session = Depends(get_db)):
    record_usage(db, "timestamp")
    now = int(time.time())
    return {"unix": now, "unix_ms": now * 1000}

@router.post("/utilities/hash")
def hash_text(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "hash")
    algorithm = request.get("algorithm", "sha256").lower()
    if algorithm not in hashlib.algorithms_available:
        return {"error": "Unsupported algorithm"}
    return {"algorithm": algorithm, "result": hashlib.new(algorithm, request["value"].encode()).hexdigest()}

@router.post("/text/regex/test")
def regex_test(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "regex")
    try:
        matches = [
            {"match": m.group(0), "start": m.start(), "end": m.end()}
            for m in re.finditer(request["pattern"], request["text"])
        ]
        return {"valid": True, "matches": matches}
    except re.error as e:
        return {"valid": False, "error": str(e)}

@router.post("/text/diff")
def text_diff(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "diff")
    result = list(difflib.unified_diff(
        request["left"].splitlines(),
        request["right"].splitlines(),
        fromfile="original", tofile="modified", lineterm=""
    ))
    return {"result": "\n".join(result)}

@router.post("/text/csv/to-json")
def csv_to_json(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "csv_to_json")
    return {"result": list(csv.DictReader(io.StringIO(request["csv_text"])))}

@router.post("/sql/format")
def format_sql(request: dict, db: Session = Depends(get_db)):
    record_usage(db, "sql_format")
    return {"result": sqlparse.format(request["sql"], reindent=True, keyword_case="upper")}

@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    total = db.query(func.count(ToolUsage.id)).scalar() or 0
    rows = db.query(ToolUsage.tool, func.count(ToolUsage.id)).group_by(ToolUsage.tool).all()
    return {"total_requests": total, "tools": [{"tool": t, "count": c} for t, c in rows]}
