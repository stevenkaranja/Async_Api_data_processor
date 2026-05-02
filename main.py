import asyncio
import aiohttp
import csv
import logging


# configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler("app.log"), logging.StreamHandler()]
)

BASE_URL = "https://jsonplaceholder.typicode.com"

# --- Retry-enabled fetch ---
async def fetch_with_retries(session, endpoint, retries=3, backoff_factor=1):
    url = f"{BASE_URL}/{endpoint}"

    for attempt in range(1, retries + 1):
        try:
            logging.info(f"Fetching {endpoint}, attempt {attempt}")
            async with session.get(url, timeout=5) as response:
                response.raise_for_status()
                data = await response.json()
                logging.info(f"Completed fetch for {endpoint}")
                return data
        except Exception as e:
            logging.warning(f"Fetch failed for {endpoint}: {e}")
            if attempt < retries:
                sleep_time = backoff_factor * (2 ** (attempt - 1))
                logging.info(f"Retrying in {sleep_time} seconds")
                await asyncio.sleep(sleep_time)

    logging.error(f"Giving up on {endpoint} after {retries} attempts")
    return []


# --- Data Fetching Functions ---
async def get_even_users(session):
    users = await fetch_with_retries(session, "users")
    even_users = [u for u in users if isinstance(u.get("id"), int) and u["id"] % 2 == 0]
    logging.info(f"Filtered down to {len(even_users)} users with even IDs")
    return even_users

async def fetch_user_posts(session, user_id):
    posts = await fetch_with_retries(session, f"users/{user_id}/posts")
    posts_sorted = sorted(posts, key=lambda p: p.get("id", 0), reverse=True)
    return posts_sorted[:5]

async def fetch_post_comments(session, post_id):
    comments = await fetch_with_retries(session, f"posts/{post_id}/comments")
    comments_sorted = sorted(comments, key=lambda c: c.get("id", 0), reverse=True)
    return comments_sorted[:3]

# --- Main Processing ---
async def process_user(session, user):
    results = []

    user_id = user.get("id")
    user_name = user.get("name")

    if not user_id or not user_name:
        logging.warning(f"Invalid user data encountered: {user}")
        return results

    posts = await fetch_user_posts(session, user_id)

    for post in posts:
        post_id = post.get("id")
        post_title = post.get("title")

        if not post_id or not post_title:
            logging.warning(f"Invalid post data for user {user_id}: {post}")
            continue

        comments = await fetch_post_comments(session, post_id)

        for comment in comments:
            if not all(k in comment for k in ("id", "body", "email")):
                logging.warning(f"Invalid comment data for post {post_id}: {comment}")
                continue

            results.append({
                "user_id": user_id,
                "user_name": user_name,
                "post_id": post_id,
                "post_title": post_title,
                "comment_id": comment["id"],
                "comment_body": comment["body"],
                "comment_email": comment["email"]
            })

    return results

# --- Main orchestration ---

async def main():
    async with aiohttp.ClientSession() as session:
        users = await get_even_users(session)

        tasks = [process_user(session, user) for user in users]
        all_results_nested = await asyncio.gather(*tasks)

        all_results = [row for sublist in all_results_nested for row in sublist]

        # --- Write to CSV ---
        with open("output.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=[
                    "user_id",
                    "user_name",
                    "post_id",
                    "post_title",
                    "comment_id",
                    "comment_body",
                    "comment_email"
                ]
            )
            writer.writeheader()
            writer.writerows(all_results)

        logging.info("output.csv created successfully!")

if __name__ == "__main__":
    asyncio.run(main())
