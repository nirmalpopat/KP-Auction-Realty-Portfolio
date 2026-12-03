"""
Auction completion tracker & updater for published Instagram posts.

Checks published InstagramPost entries whose auction date/time has ended (in IST),
updates the database record to status='COMPLETED' (updating stored caption & metadata),
and posts an official 'AUCTION COMPLETED' update on the live Instagram post via Meta Graph API.
"""
import logging
import re
import time
from datetime import datetime, timedelta, timezone

from auctions.models import InstagramPost
from .instagram_client import InstagramClient

logger = logging.getLogger(__name__)

IST = timezone(timedelta(hours=5, minutes=30))

COMPLETED_BANNER = "✅ AUCTION COMPLETED ✅"

# Date/time formats encountered across Indian bank auction portals (Baanknet, eAuctionsIndia, Hecta, etc.)
_DATETIME_FORMATS = (
    ("%d-%m-%Y %I:%M %p", True),
    ("%d-%m-%Y %I:%M:%S %p", True),
    ("%d-%m-%Y %H:%M:%S", True),
    ("%d-%m-%Y %H:%M", True),
    ("%Y-%m-%d %I:%M %p", True),
    ("%Y-%m-%d %H:%M:%S", True),
    ("%Y-%m-%d %H:%M", True),
    ("%d/%m/%Y %I:%M %p", True),
    ("%d/%m/%Y %H:%M:%S", True),
    ("%d/%m/%Y %H:%M", True),
    ("%d %b %Y %I:%M %p", True),
    ("%d %B %Y %I:%M %p", True),
    ("%d %b %Y %H:%M", True),
    ("%d-%m-%Y", False),
    ("%Y-%m-%d", False),
    ("%d/%m/%Y", False),
    ("%d %b %Y", False),
    ("%d %B %Y", False),
    ("%d-%b-%Y", False),
    ("%d-%B-%Y", False),
)

_CAPTION_DATE_RE = re.compile(
    r"(?:Auction\s*(?:End\s*)?Date)\s*:\s*([^\r\n]+)",
    flags=re.IGNORECASE,
)


def parse_auction_datetime(raw_value):
    """
    Parses a portal auction date/end-date string into a timezone-aware IST datetime.
    Returns (datetime_ist, has_explicit_time) or (None, False) if unparseable.
    For date-only values (no time), sets time to 23:59:59 IST so the auction is
    treated as completed only after the entire auction day has ended.
    """
    if not raw_value:
        return None, False

    text = str(raw_value).strip()
    if not text or text.lower() in ("none", "upcoming", "n/a", "tba", "tbd"):
        return None, False

    # Strip trailing timezone tags like 'IST', 'UTC' and collapse whitespace
    cleaned = re.sub(r"\b(IST|UTC|GMT)\b", "", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s+", " ", cleaned).strip().strip(",")

    # If a range like "25-11-2026 11:00 AM to 04:00 PM" is given, prefer the end time
    range_match = re.match(
        r"^(\d{1,2}[-/]\d{1,2}[-/]\d{4})\s+\d{1,2}:\d{2}\s*(?:AM|PM)?\s*(?:to|-)\s*(\d{1,2}:\d{2}\s*(?:AM|PM)?)$",
        cleaned,
        flags=re.IGNORECASE,
    )
    if range_match:
        cleaned = f"{range_match.group(1)} {range_match.group(2).strip()}"

    for fmt, has_time in _DATETIME_FORMATS:
        try:
            dt = datetime.strptime(cleaned, fmt)
            if not has_time:
                dt = dt.replace(hour=23, minute=59, second=59)
            return dt.replace(tzinfo=IST), has_time
        except ValueError:
            continue

    # Fallback: extract first recognizable date token anywhere inside a noisy string
    date_token = re.search(
        r"(\d{1,2}[-/]\d{1,2}[-/]\d{4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})",
        cleaned,
    )
    if date_token and date_token.group(1) != cleaned:
        return parse_auction_datetime(date_token.group(1))

    return None, False


def extract_post_auction_end(post):
    """
    Resolves the most authoritative auction end date/time for an InstagramPost:
    1. Linked Property.auction_end_date
    2. Linked Property.auction_date
    3. Persisted InstagramPost.auction_end_date
    4. 'Auction Date: ...' parsed from InstagramPost.caption (handles purged Property rows)
    Returns (raw_date_str, parsed_end_datetime_ist).
    """
    candidates = []
    if post.property_id and post.property is not None:
        if getattr(post.property, "auction_end_date", ""):
            candidates.append(post.property.auction_end_date)
        if getattr(post.property, "auction_date", ""):
            candidates.append(post.property.auction_date)

    if getattr(post, "auction_end_date", ""):
        candidates.append(post.auction_end_date)

    if post.caption:
        m = _CAPTION_DATE_RE.search(post.caption)
        if m:
            candidates.append(m.group(1).strip())

    for raw in candidates:
        dt_ist, _ = parse_auction_datetime(raw)
        if dt_ist is not None:
            return str(raw).strip(), dt_ist

    return (candidates[0] if candidates else ""), None


def build_completed_caption(original_caption, auction_date_str=""):
    """
    Returns an idempotent updated caption clearly marking the post as Auction Completed.
    """
    caption = (original_caption or "").strip()
    if COMPLETED_BANNER in caption or "AUCTION COMPLETED" in caption.upper():
        return caption

    status_line = f"{COMPLETED_BANNER}"
    if auction_date_str:
        note_line = f"📌 Status: Auction Completed (Ended: {auction_date_str})"
    else:
        note_line = "📌 Status: Auction Completed"

    if "🚨 UPCOMING BANK AUCTION DEAL 🚨" in caption:
        updated = caption.replace("🚨 UPCOMING BANK AUCTION DEAL 🚨", f"{status_line}\n{note_line}", 1)
        return updated

    return f"{status_line}\n{note_line}\n\n{caption}".strip()


def build_completed_comment(post, auction_date_str=""):
    """
    Builds the official Instagram comment announcing that the auction has completed.
    """
    city = (post.city or "Ahmedabad").strip()
    date_part = f" ({auction_date_str})" if auction_date_str else ""
    return (
        f"✅ AUCTION COMPLETED\n\n"
        f"The scheduled bank auction date{date_part} for this property has ended.\n"
        f"Comment \"DEAL\" or DM us to receive upcoming verified SARFAESI bank auction "
        f"opportunities in {city} & Gujarat! 🏛️"
    )


def process_completed_auction_posts(
    now_ist=None,
    dry_run=False,
    skip_instagram=False,
    limit=None,
    delay_sec=2.0,
    client=None,
):
    """
    Scans all PUBLISHED InstagramPost records and marks any whose auction date/time
    has ended as status='COMPLETED' (both in Django DB and on live Instagram).
    """
    if now_ist is None:
        now_ist = datetime.now(IST)
    elif now_ist.tzinfo is None:
        now_ist = now_ist.replace(tzinfo=IST)
    else:
        now_ist = now_ist.astimezone(IST)

    qs = InstagramPost.objects.select_related("property").filter(status="PUBLISHED").order_by("id")
    posts = list(qs)

    ig_client = None
    if not dry_run and not skip_instagram:
        ig_client = client or InstagramClient()
        if not ig_client.access_token:
            logger.warning("BANK_AUCTION_AUTO_META_TOKEN not configured; updating DB records only.")
            ig_client = None

    summary = {
        "as_of_ist": now_ist.isoformat(),
        "checked": 0,
        "expired": 0,
        "updated_db": 0,
        "updated_instagram": 0,
        "skipped_upcoming": 0,
        "skipped_unparseable": 0,
        "errors": [],
        "items": [],
    }

    processed_expired = 0
    for post in posts:
        summary["checked"] += 1
        raw_date, end_dt = extract_post_auction_end(post)

        if end_dt is None:
            summary["skipped_unparseable"] += 1
            continue

        if end_dt >= now_ist:
            summary["skipped_upcoming"] += 1
            # Backfill persisted auction_end_date if missing so future runs still have it if Property is purged
            if not dry_run and raw_date and not post.auction_end_date:
                post.auction_end_date = raw_date[:100]
                post.save(update_fields=["auction_end_date", "updated_at"])
            continue

        if limit is not None and processed_expired >= limit:
            break

        summary["expired"] += 1
        processed_expired += 1

        new_caption = build_completed_caption(post.caption, raw_date)
        comment_msg = build_completed_comment(post, raw_date)
        item_info = {
            "id": post.id,
            "property_code": post.property_code,
            "instagram_media_id": post.instagram_media_id,
            "auction_end_date": raw_date,
            "parsed_end_ist": end_dt.isoformat(),
            "ig_caption_updated": False,
            "ig_comment_id": post.completion_comment_id,
            "dry_run": dry_run,
        }

        if dry_run:
            summary["items"].append(item_info)
            continue

        # Update live Instagram post if token & media_id are present and not already commented
        if ig_client and post.instagram_media_id and not post.completion_comment_id:
            ig_res = ig_client.mark_post_auction_completed(
                media_id=post.instagram_media_id,
                completed_caption=new_caption,
                comment_message=comment_msg,
            )
            item_info["ig_caption_updated"] = ig_res["caption_updated"]
            if ig_res["comment_id"]:
                post.completion_comment_id = ig_res["comment_id"]
                item_info["ig_comment_id"] = ig_res["comment_id"]
                summary["updated_instagram"] += 1
            elif ig_res["caption_updated"]:
                summary["updated_instagram"] += 1
            elif ig_res["error"]:
                err_msg = f"Post {post.property_code} (media {post.instagram_media_id}): {ig_res['error']}"
                summary["errors"].append(err_msg)
                logger.warning(err_msg)

            if delay_sec and delay_sec > 0:
                time.sleep(delay_sec)

        # Always persist completed status in Django DB
        post.status = "COMPLETED"
        post.auction_end_date = (raw_date or post.auction_end_date)[:100]
        post.auction_completed_at = now_ist
        post.caption = new_caption
        post.save(
            update_fields=[
                "status",
                "auction_end_date",
                "auction_completed_at",
                "completion_comment_id",
                "caption",
                "updated_at",
            ]
        )
        summary["updated_db"] += 1
        summary["items"].append(item_info)

    return summary
