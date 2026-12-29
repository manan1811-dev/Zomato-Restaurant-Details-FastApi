"""Zomato scraper API: PL (listing) and PDP (restaurant details)."""
import json
import os
import traceback
import uuid
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pymongo import MongoClient

import request as zrequest
from parser import ScrapeError, get_pl_links, parser

IST = timezone(timedelta(hours=5, minutes=30))
db = MongoClient(os.getenv("MONGO_URI", "mongodb://localhost:27017"),
                 serverSelectionTimeoutMS=5000)[os.getenv("MONGO_DB", "zomato_api")]

# one log per request (safe when many requests run together)
current_log = ContextVar("current_log", default=None)

MESSAGES = {
    200: "Data fetched successfully",
    400: "Required parameter is missing or invalid",
    401: "Invalid API key provided",
    403: "API Request is blocked. Contact admin.",
    404: "Requested product/page not found",
    408: "Scraping request timed out",
    422: "Failed to parse details",
    500: "Something went wrong on the server",
    502: "Target site unavailable",
}


# ==================== LOG HELPERS ====================

def now():
    return datetime.now(IST)


def mask_key(key):
    if not key:
        return ""
    return f"{key[:4]}***{key[-2:]}" if len(key) > 6 else "***"


def add_error(stage, error):
    log = current_log.get()
    if log is not None:
        log["errors"].append({"time": now(), "stage": stage, "message": str(error)[:500]})
        print(log["request_id"], stage, error)


# ==================== TRACK OUTBOUND CALLS ====================

original_get = zrequest.re.get


def tracked_get(url, **kwargs):
    log = current_log.get()
    if log is None:
        return original_get(url, **kwargs)
    log["Request_count"] += 1
    log["last_status"] = None
    response = original_get(url, **kwargs)
    log["last_status"] = response.status_code
    if response.status_code != 200:
        add_error("outbound_call", f"HTTP {response.status_code}: {url.split('?')[0]}")
    return response


zrequest.re.get = tracked_get


# ==================== COMMON LOGIC ====================

def check_key(key):
    doc = db["key_tables"].find_one({"key": key})
    if not doc:
        return 401
    if doc.get("blocked"):
        return 403
    deleted = doc.get("deletedAt")
    if not doc.get("status") or (deleted and deleted.year > 1970):
        return 401
    return None


def handle(req, endpoint, key, params, scrape):
    """Common flow: log -> validate -> key check -> scrape -> log -> respond."""
    start = now()
    masked = mask_key(key)
    request_id = f"{start:%Y%m%d%H%M%S}_{masked or 'NOKEY'}_{uuid.uuid4()}"
    forwarded = req.headers.get("x-forwarded-for")
    ip = (forwarded or (req.client.host if req.client else "Unknown")).split(",")[0].strip()[:100]

    log = {
        "request_id": request_id, "endpoint": endpoint, "vendor_name": "zomato",
        "ip": ip, "params": {**params, "api_key": masked}, "key": masked,
        "request_time": start, "response_time": None, "status_code": None,
        "execution_time": 0, "Request_count": 0, "last_status": None,
        "success": False, "message": "Processing", "errors": [],
    }
    token = current_log.set(log)
    collection = db[f"logs_table_{start:%Y_%m_%d}"]
    status, data, errors = 500, None, {}

    try:
        try:
            collection.insert_one(dict(log))
        except Exception as e:
            add_error("initial_log", e)

        missing = [name for name, value in {"api_key": key, **params}.items() if not value]
        if missing:
            status, errors = 400, {name: "required" for name in missing}
        else:
            status = check_key(key)
            if not status:
                data = scrape()
                status = 200
                try:
                    db["key_tables"].update_one(
                        {"key": key}, {"$inc": {"usage": 1}, "$set": {"updatedAt": now()}})
                except Exception as e:
                    add_error("usage_increment", e)
    except ScrapeError as e:
        status = 404 if log["last_status"] == 404 else e.status
        add_error("scrape", e)
    except Exception as e:
        text = str(e).lower()
        status = 408 if "timed out" in text or "timeout" in text else 500
        add_error("unhandled_exception", traceback.format_exc()[-500:])
    finally:
        end = now()
        log.update(response_time=end, status_code=status, success=status == 200,
                   message=MESSAGES[status],
                   execution_time=round((end - start).total_seconds() * 1000, 2))
        try:
            collection.update_one({"request_id": request_id}, {"$set": log}, upsert=True)
        except Exception as e:
            print("LOG_FALLBACK", e, log)
        current_log.reset(token)

    body = {"success": status == 200, "message": MESSAGES[status], "code": status}
    body.update({"data": data} if status == 200 else {"errors": errors})
    return JSONResponse(content=json.loads(json.dumps(body, default=str)),
                        status_code=status, headers={"X-Request-ID": request_id})


# ==================== ENDPOINTS ====================

app = FastAPI(title="Zomato API")


@app.get("/zomato/pl")
def product_listing(req: Request, location: str = "", dish: str = "", api_key: str = ""):
    location, dish = location.strip().lower(), dish.strip().lower().replace(" ", "-")

    def scrape():
        return get_pl_links(location, dish)

    return handle(req, "pl", api_key.strip(), {"location": location, "dish": dish}, scrape)


@app.get("/zomato/pdp")
def product_details(req: Request, url: str = "", api_key: str = ""):
    url = url.strip()
    return handle(req, "pdp", api_key.strip(), {"url": url}, lambda: parser(url))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)