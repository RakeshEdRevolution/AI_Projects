"""
Simulates a live clickstream and publishes events to Pub/Sub.
Stand-in for a real source (GA4 export, Segment webhook, app SDK, etc.) --
swap this out for a real producer without touching anything downstream.

Usage:
    python generate_events.py --project my-project --rate 5
"""
import argparse
import json
import random
import time
import uuid
from datetime import datetime, timezone

from google.cloud import pubsub_v1

EVENT_TYPES = ["page_view", "click", "add_to_cart", "purchase", "search"]
# Rough weights so purchase is rarer than page_view, like real funnels
EVENT_WEIGHTS = [0.45, 0.25, 0.15, 0.08, 0.07]

PRODUCT_CATEGORIES = ["electronics", "apparel", "home", "beauty", "sports", "books"]
DEVICES = ["mobile", "desktop", "tablet"]
COUNTRIES = ["US", "IN", "GB", "DE", "BR", "JP", "CA", "AU"]
PAGES = ["/home", "/product", "/category", "/cart", "/checkout", "/search-results"]
REFERRERS = ["google", "direct", "instagram", "email", "facebook", "bing"]


def random_event(session_pool):
    # Reuse a session sometimes to simulate multi-event sessions
    if session_pool and random.random() < 0.6:
        user_id, session_id = random.choice(session_pool)
    else:
        user_id, session_id = f"u_{uuid.uuid4().hex[:8]}", f"s_{uuid.uuid4().hex[:8]}"
        session_pool.append((user_id, session_id))
        if len(session_pool) > 200:
            session_pool.pop(0)

    event_type = random.choices(EVENT_TYPES, weights=EVENT_WEIGHTS, k=1)[0]

    event = {
        "event_id": str(uuid.uuid4()),
        "event_time": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "session_id": session_id,
        "event_type": event_type,
        "page_url": random.choice(PAGES),
        "device_type": random.choice(DEVICES),
        "country": random.choice(COUNTRIES),
        "referrer": random.choice(REFERRERS),
    }

    if event_type in ("add_to_cart", "purchase"):
        event["product_id"] = f"p_{random.randint(1000, 1050)}"
        event["product_category"] = random.choice(PRODUCT_CATEGORIES)
        event["price"] = round(random.uniform(5, 500), 2)
        event["quantity"] = random.randint(1, 3)

    return event


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--topic", default="clickstream-events")
    parser.add_argument("--rate", type=float, default=2.0, help="events per second")
    parser.add_argument("--duration", type=int, default=0, help="seconds to run, 0=forever")
    args = parser.parse_args()

    publisher = pubsub_v1.PublisherClient()
    topic_path = publisher.topic_path(args.project, args.topic)

    session_pool = []
    start = time.time()
    sent = 0

    print(f"Publishing to {topic_path} at ~{args.rate} events/sec. Ctrl+C to stop.")
    try:
        while args.duration == 0 or (time.time() - start) < args.duration:
            event = random_event(session_pool)
            data = json.dumps(event).encode("utf-8")
            publisher.publish(topic_path, data)
            sent += 1
            if sent % 25 == 0:
                print(f"  sent {sent} events...")
            time.sleep(1.0 / args.rate)
    except KeyboardInterrupt:
        pass

    print(f"Done. Sent {sent} events.")


if __name__ == "__main__":
    main()
