import json
import re
from urllib.parse import quote, urljoin, urlparse

from lxml import html

from request import pl_request, request

MAIN_URL = "https://www.zomato.com/"


class ScrapeError(Exception):
    def __init__(self, status, detail):
        super().__init__(detail)
        self.status = status


def read_state(data):
    """Return window.__PRELOADED_STATE__ from a page."""
    for script in html.fromstring(data).xpath("//script/text()"):
        if "window.__PRELOADED_STATE__" in script[:1000]:
            match = re.search(r'JSON\.parse\("(.*)"\)', script)
            if match:
                # decode the string literal; keeps symbols such as the rupee sign
                return json.loads(json.loads(f'"{match.group(1)}"'))
    raise ScrapeError(422, "Page data not found")


def get_page_json(url):
    data = request(url)
    if not data:
        raise ScrapeError(502, "Could not fetch restaurant page")
    return read_state(data)


def parse_restaurant(result):
    """One restaurant card of the listing page."""
    info = result.get("info") or {}
    rating = info.get("rating") or {}
    ratings = (info.get("ratingNew") or {}).get("ratings") or {}
    dining = ratings.get("DINING") or {}
    delivery = ratings.get("DELIVERY") or {}
    locality = info.get("locality") or {}
    order = result.get("order") or {}
    link = (order.get("actionInfo") or {}).get("clickUrl") or (result.get("cardAction") or {}).get("clickUrl")

    return {
        "res_id": info.get("resId"),
        "name": info.get("name"),
        "url": urljoin(MAIN_URL, link) if link else None,
        "image": (info.get("image") or {}).get("url") or None,
        "featured_image": (info.get("o2FeaturedImage") or {}).get("url") or None,
        "rating": rating.get("aggregate_rating"),
        "rating_text": rating.get("rating_subtitle"),
        "votes": rating.get("votes"),
        "delivery_rating": delivery.get("rating") or None,
        "delivery_reviews": delivery.get("reviewCount"),
        "dining_rating": dining.get("rating") or None,
        "dining_reviews": dining.get("reviewCount"),
        "cost_for_two": (info.get("cft") or {}).get("text"),
        "cost_for_one": (info.get("cfo") or {}).get("text"),
        "cuisines": [c.get("name") for c in info.get("cuisine") or []],
        "locality": locality.get("name"),
        "address": locality.get("address"),
        "timing": (info.get("timing") or {}).get("text") or None,
        "delivery_time": order.get("deliveryTime"),
        "distance": result.get("distance"),
        "offers": [o.get("text") for o in result.get("bulkOffers") or []],
        "is_serviceable": order.get("isServiceable"),
        "online_ordering": order.get("hasOnlineOrdering"),
        "is_promoted": result.get("isPromoted"),
    }


def get_pl_links(location, dish_name):
    if not all(re.fullmatch(r"[a-z0-9-]+", v) for v in (location, dish_name)):
        raise ScrapeError(400, "Invalid location or dish")
    data = pl_request(location, dish_name)
    if not data:
        raise ScrapeError(502, "Empty listing page")

    pages = read_state(data).get("pages") or {}
    for page in (pages.get("search") or {}).values():
        sections = page.get("sections") if isinstance(page, dict) else None
        if sections and sections.get("SECTION_SEARCH_RESULT"):
            break
    else:
        raise ScrapeError(422, "No restaurants found")

    restaurants = [parse_restaurant(r) for r in sections["SECTION_SEARCH_RESULT"]
                   if r.get("type") == "restaurant"]
    meta = (sections.get("SECTION_SEARCH_META_INFO") or {}).get("searchMetaData") or {}
    return {
        "heading": (sections.get("SECTION_BASIC_INFO") or {}).get("pageHeading"),
        "total_results": meta.get("totalResults"),
        "has_more": meta.get("hasMore"),
        "count": len(restaurants),
        "restaurants": restaurants,
    }


def restaurant_path(url):
    """Accept only Zomato restaurant URLs and return the clean path."""
    parts = urlparse(url)
    if parts.scheme != "https" or parts.netloc not in ("www.zomato.com", "zomato.com"):
        raise ScrapeError(400, "Only https://www.zomato.com URLs are allowed")
    path = re.sub(r"/(order|info|menu|photos|reviews|book)$", "", parts.path.strip("/"))
    if "/" not in path:
        raise ScrapeError(400, "Not a restaurant URL")
    return path


def get_api(path, tab):
    """Order / photos / menu call. A failure here does not fail the whole PDP."""
    try:
        url = (f"{MAIN_URL}webroutes/getPage?page_url={quote(f'{path}/{tab}', safe='/')}"
               "&location=&isMobile=0")
        return json.loads(request(url)) or {}
    except Exception as e:
        print(f"{tab} api failed: {e}")
        return {}


def parse_order(response, sections, dining_rating):
    order = (response.get("page_data") or {}).get("order") or {}
    menus = (order.get("menuList") or {}).get("menus") or []
    if not menus:
        return None

    menu_list = []
    for menu_data in menus:
        items = []
        for category in menu_data["menu"].get("categories", []):
            for item_data in category["category"].get("items", []):
                item = item_data["item"]
                items.append({"name": item.get("name"), "description": item.get("desc"),
                              "imageurl": item.get("item_image_url")})
        menu_list.append({"menu_name": menu_data["menu"].get("name"), "items": items})

    header = sections.get("SECTION_RES_HEADER_DETAILS") or {}
    contact = sections.get("SECTION_RES_CONTACT") or {}
    return {
        "address": contact.get("address"),
        "pincode": contact.get("zipcode"),
        "phone_no": (contact.get("phoneDetails") or {}).get("phoneStr"),
        "map_url": contact.get("static_map_url"),
        "lng": contact.get("longitude"),
        "lat": contact.get("latitude"),
        "cusine": [c.get("name") for c in header.get("CUISINES") or []] or None,
        "dining_rating": dining_rating,
        "menu_list": menu_list,
    }


def parser(url):
    path = restaurant_path(url)
    pages = get_page_json(MAIN_URL + path).get("pages") or {}
    current = pages.get("current") or {}
    res_id = current.get("resId")
    restaurant = (pages.get("restaurant") or {}).get(str(res_id)) or {}
    sections = restaurant.get("sections")
    if not sections:
        raise ScrapeError(422, "Restaurant details not found")

    basic = sections.get("SECTION_BASIC_INFO") or {}
    rating = basic.get("rating") or {}
    dining = ((basic.get("rating_new") or {}).get("ratings") or {}).get("DINING") or {}
    timing = (basic.get("timing") or {}).get("customised_timings") or {}

    # photos
    photos = get_api(path, "photos")
    gallery = ((photos.get("page_data") or {}).get("sections") or {}).get("SECTION_GALLERY_PHOTOS") or {}
    image_map = (photos.get("entities") or {}).get("IMAGES") or {}
    images = []
    for entity in gallery.get("entities") or []:
        if entity.get("entity_type") == "IMAGES":
            for image_id in entity.get("entity_ids") or []:
                image = image_map.get(str(image_id)) or {}
                if image.get("url"):
                    images.append(image["url"])

    # menu images
    menu = get_api(path, "menu")
    image_menu = ((menu.get("page_data") or {}).get("sections") or {}).get("SECTION_IMAGE_MENU") or {}
    menu_items = [{"label": m.get("label"), "pages_images": [p.get("url") for p in m.get("pages") or []]}
                  for m in image_menu.get("menuItems") or []]

    return {
        "outlet": current.get("pageTitle"),
        "res_id": res_id,
        "page_url": current.get("canonicalUrl"),
        "rating": float(rating.get("aggregate_rating") or 0),
        "votes": int(rating.get("votes") or 0),
        "review_count": dining.get("reviewCount") or 0,
        "open": basic.get("res_status_text"),
        "timing": timing.get("opening_hours"),
        "images": images or None,
        "order": parse_order(get_api(path, "order"), sections, dining.get("rating") or 0),
        "menu_items": menu_items or None,
    }