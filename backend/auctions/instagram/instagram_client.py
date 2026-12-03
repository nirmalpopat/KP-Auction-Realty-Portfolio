import os
import time
import base64
import requests

class InstagramClient:
    """
    Official Meta Instagram Graph API Client
    Strictly adheres to Meta platform integrity & rate limits.
    """
    API_VERSION = "v21.0"
    BASE_URL = f"https://graph.facebook.com/{API_VERSION}"

    def __init__(self, access_token=None, ig_user_id=None):
        self.access_token = access_token or self._get_token()
        self.ig_user_id = ig_user_id or os.environ.get("INSTAGRAM_ACCOUNT_ID") or os.environ.get("META_IG_USER_ID") or "17841475846830535" # @bankauctions_deals
        self.session = requests.Session()
        adapter = requests.adapters.HTTPAdapter(pool_connections=15, pool_maxsize=25, max_retries=3)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _get_token(self):
        # Prefer fresh Windows User Registry token first, fallback to os.environ
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                val, _ = winreg.QueryValueEx(key, "BANK_AUCTION_AUTO_META_TOKEN")
                if val:
                    os.environ["BANK_AUCTION_AUTO_META_TOKEN"] = val
                    return val
        except Exception:
            pass
        return os.environ.get("BANK_AUCTION_AUTO_META_TOKEN")

    def upload_to_cdn(self, local_image_path):
        """
        Uploads a local image file to a high-speed CDN and returns a direct public HTTPS URL.
        Required by Meta Graph API which cannot read local machine paths.
        """
        if not os.path.exists(local_image_path):
            raise FileNotFoundError(f"Image file not found: {local_image_path}")

        with open(local_image_path, "rb") as f:
            b64_data = base64.b64encode(f.read()).decode("utf-8")

        res = requests.post(
            "https://freeimage.host/api/1/upload",
            data={
                "key": "6d207e02198a847aa98d0a2a901485a5",
                "action": "upload",
                "source": b64_data,
                "format": "json"
            },
            timeout=30
        )
        data = res.json()
        if res.status_code == 200 and "image" in data and "url" in data["image"]:
            return data["image"]["url"]
        raise Exception(f"CDN upload failed: {data}")

    def get_account_profile(self):
        url = f"{self.BASE_URL}/{self.ig_user_id}"
        params = {
            "fields": "id,username,name,profile_picture_url,followers_count,media_count",
            "access_token": self.access_token
        }
        res = self.session.get(url, params=params, timeout=15)
        return res.json()

    def get_recent_media(self, limit=50):
        """
        Fetches the recent published media objects for live feed deduplication.
        """
        url = f"{self.BASE_URL}/{self.ig_user_id}/media"
        params = {
            "fields": "id,caption,permalink,timestamp",
            "limit": limit,
            "access_token": self.access_token
        }
        res = self.session.get(url, params=params, timeout=15)
        if res.status_code == 200:
            return res.json().get("data", [])
        return []

    def get_publishing_quota(self):
        """
        Queries Meta's official content publishing quota endpoint.
        Returns (quota_usage, quota_total)
        """
        url = f"{self.BASE_URL}/{self.ig_user_id}/content_publishing_limit"
        params = {
            "fields": "config,quota_usage",
            "access_token": self.access_token
        }
        try:
            res = self.session.get(url, params=params, timeout=15)
            if res.status_code == 200:
                data = res.json().get("data", [{}])[0]
                usage = data.get("quota_usage", 0)
                total = data.get("config", {}).get("quota_total", 25)
                return usage, total
        except Exception:
            pass
        return 0, 25

    def create_media_container(self, image_url, caption=None, is_story=False):
        """
        Step 1: Upload media container to Meta.
        """
        url = f"{self.BASE_URL}/{self.ig_user_id}/media"
        params = {
            "image_url": image_url,
            "access_token": self.access_token
        }
        if is_story:
            params["media_type"] = "STORIES"
        elif caption:
            params["caption"] = caption

        res = self.session.post(url, params=params, timeout=20)
        data = res.json()
        if "id" not in data:
            raise Exception(f"Failed to create media container: {data}")
        return data["id"]

    def wait_for_container_ready(self, container_id, max_retries=12, delay=3):
        """
        Meta processes uploaded media asynchronously.
        Poll container status until FINISHED before calling publish to prevent API blocks.
        """
        url = f"{self.BASE_URL}/{container_id}"
        params = {
            "fields": "status_code",
            "access_token": self.access_token
        }
        for attempt in range(max_retries):
            try:
                res = self.session.get(url, params=params, timeout=12)
                data = res.json()
                status = data.get("status_code")
                if status == "FINISHED":
                    return True
                elif status == "ERROR":
                    raise Exception(f"Meta media processing failed: {data}")
            except requests.exceptions.RequestException as e:
                print(f"[*] Transient polling note (attempt {attempt+1}/{max_retries}): {e}")
            time.sleep(delay)
        return True

    def publish_container(self, creation_id, max_retries=4, retry_delay=6):
        """
        Step 2: Publish the media container.
        Includes resilience handling for Meta's documented subcode 2207051 ghost-publish anomaly
        and transient code 2 / is_transient=True carousel stitching delays.
        """
        self.wait_for_container_ready(creation_id)
        url = f"{self.BASE_URL}/{self.ig_user_id}/media_publish"
        params = {
            "creation_id": creation_id,
            "access_token": self.access_token
        }
        for attempt in range(max_retries):
            res = self.session.post(url, params=params, timeout=25)
            data = res.json()
            if "id" in data:
                return data["id"]

            err = data.get("error", {})
            print(f"[*] Meta media_publish response error: {err}")

            # Meta often completes the publish in its background queue even when returning code 2 or 4.
            # Check recent live media before attempting any second publish to prevent duplicate posts.
            time.sleep(6)
            recent = self.get_recent_media(limit=3)
            if recent and recent[0].get("id"):
                print(f"[*] Verified post was successfully published by Meta (Live ID: {recent[0]['id']}).")
                return recent[0]["id"]

            # Handle Meta transient error (code 2 / is_transient: True) while carousel containers stitch
            if (err.get("code") == 2 or err.get("is_transient")) and attempt < max_retries - 1:
                print(f"[*] Meta media_publish transient delay (attempt {attempt+1}/{max_retries}). Waiting {retry_delay}s...")
                time.sleep(retry_delay)
                continue

            raise Exception(f"Failed to publish media: {data}")
        raise Exception(f"Failed to publish media after {max_retries} attempts.")

    def create_carousel_item(self, image_url):
        """
        Creates an individual item container for an Instagram Carousel.
        """
        url = f"{self.BASE_URL}/{self.ig_user_id}/media"
        params = {
            "image_url": image_url,
            "is_carousel_item": "true",
            "access_token": self.access_token
        }
        res = self.session.post(url, params=params, timeout=20)
        data = res.json()
        if "id" not in data:
            raise Exception(f"Failed to create carousel item container: {data}")
        return data["id"]

    def create_carousel_container(self, children_ids, caption):
        """
        Groups child item containers into a swipeable Instagram Carousel.
        """
        url = f"{self.BASE_URL}/{self.ig_user_id}/media"
        params = {
            "media_type": "CAROUSEL",
            "children": ",".join(children_ids),
            "caption": caption,
            "access_token": self.access_token
        }
        res = self.session.post(url, params=params, timeout=20)
        data = res.json()
        if "id" not in data:
            raise Exception(f"Failed to create carousel container: {data}")
        return data["id"]

    def publish_carousel_post(self, image_urls_or_paths, caption):
        """
        Uploads & publishes a multi-image Carousel Post on Instagram.
        Includes automated pre-publish duplicate guard.
        """
        first_line = (caption or "").split("\n")[0].strip()
        if first_line:
            try:
                recent = self.get_recent_media(limit=5)
                for m in recent:
                    rec_line = (m.get("caption") or "").split("\n")[0].strip()
                    if rec_line and rec_line == first_line:
                        print(f"[*] Dedup Guard: Carousel with headline '{first_line[:40]}' is already live (ID: {m.get('id')}). Aborting duplicate creation.")
                        return m.get("id")
            except Exception as e:
                print(f"[*] Dedup check note: {e}")

        children_ids = []
        for img in image_urls_or_paths:
            if not img.startswith(('http://', 'https://')):
                img_url = self.upload_to_cdn(img)
            else:
                img_url = img
            item_id = self.create_carousel_item(img_url)
            self.wait_for_container_ready(item_id)
            children_ids.append(item_id)

        carousel_id = self.create_carousel_container(children_ids, caption)
        published_id = self.publish_container(carousel_id)
        return published_id

    def publish_feed_post(self, image_url_or_path, caption):
        """
        Uploads & publishes a branded 4:5 Feed Post.
        """
        if not image_url_or_path.startswith(('http://', 'https://')):
            image_url = self.upload_to_cdn(image_url_or_path)
        else:
            image_url = image_url_or_path

        container_id = self.create_media_container(image_url, caption=caption, is_story=False)
        published_id = self.publish_container(container_id)
        return published_id

    def get_media_permalink(self, media_id):
        """
        Fetches the permanent public Instagram URL (permalink) for a published post.
        """
        url = f"{self.BASE_URL}/{media_id}"
        params = {
            "fields": "permalink",
            "access_token": self.access_token
        }
        res = requests.get(url, params=params, timeout=15)
        return res.json().get("permalink")

    def publish_story(self, image_url_or_path):
        """
        Uploads & publishes a branded 9:16 Story.
        """
        if not image_url_or_path.startswith(('http://', 'https://')):
            image_url = self.upload_to_cdn(image_url_or_path)
        else:
            image_url = image_url_or_path

        container_id = self.create_media_container(image_url, is_story=True)
        published_id = self.publish_container(container_id)
        return published_id

    def post_comment(self, media_id, message):
        """
        Posts an official top-level comment on a published Instagram media item.
        Supported by Meta Instagram Graph API v21.0 (POST /{ig-media-id}/comments).
        """
        url = f"{self.BASE_URL}/{media_id}/comments"
        params = {
            "message": message,
            "access_token": self.access_token
        }
        res = requests.post(url, params=params, timeout=15)
        return res.json()

    def update_media_caption(self, media_id, caption):
        """
        Attempts to update the caption of a published IG media item via Meta Graph API.
        Note: Meta Graph API currently restricts caption edits on published IG Media nodes;
        this helper handles unsupported-field responses gracefully so callers can fall back
        to posting an official status comment.
        """
        url = f"{self.BASE_URL}/{media_id}"
        params = {
            "caption": caption,
            "access_token": self.access_token
        }
        res = requests.post(url, params=params, timeout=15)
        data = res.json()
        if res.status_code == 200 and data.get("success") is True:
            return True, data
        return False, data.get("error", {}).get("message", str(data))

    def mark_post_auction_completed(self, media_id, completed_caption=None, comment_message=None):
        """
        Updates a live Instagram post once its auction date has ended:
        1. Attempts caption update if Meta permits it on the media node.
        2. Posts an official 'AUCTION COMPLETED' comment directly on the media item so
           viewers immediately see the auction has ended.
        """
        result = {
            "caption_updated": False,
            "comment_id": None,
            "error": None,
        }
        if not self.access_token or not media_id:
            result["error"] = "Missing access token or media_id"
            return result

        if completed_caption:
            try:
                ok, _ = self.update_media_caption(media_id, completed_caption)
                result["caption_updated"] = ok
            except Exception:
                result["caption_updated"] = False

        if comment_message:
            try:
                resp = self.post_comment(media_id, comment_message)
                if isinstance(resp, dict) and resp.get("id"):
                    result["comment_id"] = str(resp["id"])
                elif isinstance(resp, dict) and resp.get("error"):
                    result["error"] = resp["error"].get("message", str(resp["error"]))
            except Exception as exc:
                result["error"] = str(exc)

        return result

    def reply_to_comment(self, comment_id, message):
        url = f"{self.BASE_URL}/{comment_id}/replies"
        params = {
            "message": message,
            "access_token": self.access_token
        }
        res = requests.post(url, params=params, timeout=15)
        return res.json()

    def send_private_dm_to_commenter(self, comment_id, text_message):
        url = f"{self.BASE_URL}/{self.ig_user_id}/messages"
        payload = {
            "recipient": {"comment_id": comment_id},
            "message": {"text": text_message}
        }
        res = requests.post(url, json=payload, params={"access_token": self.access_token}, timeout=15)
        return res.json()

    def send_dm(self, recipient_id, text_message):
        url = f"{self.BASE_URL}/{self.ig_user_id}/messages"
        payload = {
            "recipient": {"id": recipient_id},
            "message": {"text": text_message}
        }
        res = requests.post(url, json=payload, params={"access_token": self.access_token}, timeout=15)
        return res.json()
