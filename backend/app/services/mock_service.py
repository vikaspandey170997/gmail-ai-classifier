import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any

MOCK_EMAILS_DATA = [
    {
        "subject": "Senior Full Stack Engineer Opportunity - Stripe (Remote)",
        "sender": "Sarah Jenkins <sarah.jenkins@stripe.com>",
        "sender_email": "sarah.jenkins@stripe.com",
        "date_str": (datetime.now() - timedelta(hours=2)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "snippet": "Hi Alex, I came across your GitHub portfolio and impressive background in Python & React. We are expanding our Core Payments team...",
        "body": """Hi Alex,

I hope you're having a great week!

I came across your GitHub portfolio and was really impressed by your projects in Python, FastAPI, and modern frontend architecture. 

I'm a Technical Recruiter at Stripe, and we're currently searching for a Senior Full Stack Engineer to join our Core Infrastructure & Developer Tools team. This is a 100% remote position with competitive equity and compensation ($180k - $220k base + equity).

Key Responsibilities:
- Design high-throughput REST and GraphQL APIs using Python & FastAPI.
- Architect real-time frontend dashboards in React & TypeScript.
- Drive AI-assisted workflow optimizations for global merchants.

Would you be open for a quick 15-minute introductory call this Thursday or Friday to discuss the position?

Best regards,
Sarah Jenkins
Senior Talent Acquisition Specialist | Stripe
sarah.jenkins@stripe.com
"""
    },
    {
        "subject": "Interview Invitation: Lead AI Systems Engineer at Anthropic",
        "sender": "David Miller <d.miller@anthropic.com>",
        "sender_email": "d.miller@anthropic.com",
        "date_str": (datetime.now() - timedelta(hours=5)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "snippet": "Thanks for your application, Alex! We would love to move forward with a technical conversation...",
        "body": """Dear Alex,

Thank you for your interest in the Lead AI Systems Engineer role at Anthropic. 

We reviewed your technical background and engineering projects, and our hiring panel was very impressed with your experience building LLM pipelines and high-performance backends.

We would like to invite you to a 45-minute technical video interview with one of our Staff Engineers next week.

Please let us know your availability for Monday through Wednesday between 10:00 AM and 4:00 PM PST.

Looking forward to meeting you!

Best,
David Miller
Engineering Operations | Anthropic
"""
    },
    {
        "subject": "[GitHub] Successful deployment: Production pipeline #8942",
        "sender": "GitHub Notifications <notifications@github.com>",
        "sender_email": "notifications@github.com",
        "date_str": (datetime.now() - timedelta(hours=8)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "snippet": "Run #8942 for branch main completed with status SUCCESS. All 42 tests passed...",
        "body": """GitHub Actions Notification

Repository: alexjohnson-dev/smart-email-classifier
Workflow: Production Build & Deploy
Branch: main
Commit: 4a2b9f1 - Add Google Gemini 2.0 Flash classification pipeline

Status: SUCCESS ✅
Duration: 1m 42s
Tests: 42 passed, 0 failed.

View deployment logs online: https://github.com/alexjohnson-dev/smart-email-classifier/actions/runs/8942
"""
    },
    {
        "subject": "TLDR Tech Newsletter #412: Gemini 2.0 Flash Unleashed & Python 3.14 Benchmarks",
        "sender": "TLDR Tech <dan@tldr.tech>",
        "sender_email": "dan@tldr.tech",
        "date_str": (datetime.now() - timedelta(days=1, hours=3)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "snippet": "Google announces major performance upgrades to Gemini Flash models. Plus: Python 3.14 free-threading improvements...",
        "body": """TLDR Tech Newsletter - Edition #412

BIG TECH & AI
- Google Releases Next-Gen Gemini Flash Models with Sub-second Latency: The new Gemini API features improved JSON structured output mode and free-tier embedding support.
- Python 3.14 Performance Insights: Benchmark tests show significant speedups in async HTTP throughput and GIL removal progress.

DEVELOPER TOOLS
- React 19 Release Candidate: Server Actions and simplified hook state management.

Sponsor: AWS Cloud Optimization Summit - Register for free online sessions next Tuesday.

Unsubscribe: https://tldr.tech/unsubscribe?id=9281
"""
    },
    {
        "subject": "Special Offer: 70% Off AWS Cloud Architecture Mastery & Certification",
        "sender": "Udemy Promotions <promo@e.udemy.com>",
        "sender_email": "promo@e.udemy.com",
        "date_str": (datetime.now() - timedelta(days=1, hours=10)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "snippet": "Flash Sale Ends in 24 Hours! Learn Docker, Kubernetes, and AWS Solutions Architect...",
        "body": """Udemy Flash Sale!

Upgrade your developer skillset with top-rated courses starting at just $9.99!

Featured Courses:
- AWS Certified Solutions Architect Associate 2026
- Modern Full Stack Engineering with FastAPI & React
- Machine Learning & Vector Database Masterclass

Claim your 70% discount code: CLOUDSALE2026 at checkout.
Offer valid for the next 24 hours only!
"""
    },
    {
        "subject": "Weekend Coffee Catch-up?",
        "sender": "Marcus Vance <marcus.vance@gmail.com>",
        "sender_email": "marcus.vance@gmail.com",
        "date_str": (datetime.now() - timedelta(days=2)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "snippet": "Hey Alex! Long time no see. Are you free to grab coffee this Saturday at Blue Bottle?",
        "body": """Hey Alex,

Hope you're doing well! 

It's been a while since we caught up after the last hackathon. Are you free this Saturday around 11:00 AM to grab coffee at Blue Bottle downtown? 

Let me know what works for you!

Cheers,
Marcus
"""
    }
]

def get_synthetic_seed_emails() -> List[Dict[str, Any]]:
    formatted = []
    for item in MOCK_EMAILS_DATA:
        msg_id = f"mock_{uuid.uuid4().hex[:12]}"
        formatted.append({
            "message_id": msg_id,
            "thread_id": f"thread_{msg_id}",
            "subject": item["subject"],
            "sender": item["sender"],
            "sender_email": item["sender_email"],
            "recipient": "me@alexjohnson.dev",
            "date_str": item["date_str"],
            "body": item["body"],
            "snippet": item["snippet"]
        })
    return formatted
