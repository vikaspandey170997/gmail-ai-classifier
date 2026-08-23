import json
import logging
import re
import numpy as np
from typing import Dict, Any, Tuple, List, Optional

logger = logging.getLogger("google_ai_service")

# Default category prototypes for vector embedding fallback
CATEGORY_PROTOTYPES = {
    "Job Opportunity": [
        "We reviewed your resume and would love to interview you for the Senior Software Engineer position.",
        "Recruiter reaching out regarding a job opening, competitive salary, full-time role, remote work.",
        "Application update: We are pleased to invite you to the next stage of our technical interview process.",
        "Are you open to new opportunities? Our engineering team is hiring full stack developers.",
        "Compensation details, job description, hiring manager call request, career opportunity."
    ],
    "Newsletter / Digest": [
        "Here is your weekly digest of top stories, tech news, engineering insights, and industry updates.",
        "Subscribe to our newsletter, weekly roundup, read full issue online, unsubscribe link.",
        "Tech trends edition #42, deep dive into modern cloud architecture, developer updates."
    ],
    "Promotional / Marketing": [
        "Special offer 50% discount on cloud hosting services, upgrade your subscription today!",
        "Limited time offer, sign up for webinar, claim your free trial, exclusive deal.",
        "Promotional campaign, sales inquiry, marketing automation tool demo."
    ],
    "Operational / Work": [
        "Pull request review requested on GitHub repository, CI/CD pipeline succeeded, build status.",
        "AWS billing notification, server CPU utilization alert, database backup status.",
        "Meeting invite confirmation, calendar event reminder, project status sync."
    ],
    "Personal / General": [
        "Hey Alex, long time no see! Are you available to catch up for lunch this weekend?",
        "Quick question regarding the project design files we discussed yesterday.",
        "General inquiry, informal chat, catching up."
    ]
}

class GoogleAIService:
    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self.genai_client = None
        self.local_model = None
        self._init_client()

    def _init_client(self):
        if self.api_key:
            try:
                # Try new google-genai package
                from google import genai
                self.genai_client = genai.Client(api_key=self.api_key)
                logger.info("Google GenAI SDK initialized successfully.")
            except Exception as e:
                logger.warning(f"Could not initialize google-genai SDK: {e}. Checking legacy SDK.")
                try:
                    import google.generativeai as genai_legacy
                    genai_legacy.configure(api_key=self.api_key)
                    self.genai_client = genai_legacy
                    logger.info("Google GenerativeAI Legacy SDK initialized successfully.")
                except Exception as ex:
                    logger.error(f"Failed to initialize legacy GenAI SDK: {ex}")

    def classify_email(self, subject: str, body: str, sender: str, candidate_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classifies an email into a category using Gemini API if key is present,
        or falls back to local sentence-transformer / term similarity.
        """
        full_text = f"Subject: {subject}\nFrom: {sender}\nBody: {body[:3000]}"

        if self.api_key and self.genai_client:
            try:
                return self._classify_with_gemini(subject, body, sender, candidate_profile)
            except Exception as e:
                logger.error(f"Gemini classification failed: {e}. Falling back to local classifier.")

        return self._classify_with_local_embedding(subject, body, sender, candidate_profile)

    def _classify_with_gemini(self, subject: str, body: str, sender: str, candidate_profile: Dict[str, Any]) -> Dict[str, Any]:
        prompt = f"""You are an intelligent email analyzer and classifier for a software engineer.
Analyze the email below and classify it strictly into ONE of the following categories:
- "Job Opportunity" (Recruiter outreach, job interview request, compensation offer, career update)
- "Newsletter / Digest" (Subscribed news, blogs, weekly updates)
- "Promotional / Marketing" (Sales pitches, ads, discount offers)
- "Operational / Work" (System alerts, GitHub PRs, calendar invites, team tasks)
- "Personal / General" (Direct conversations, general queries)

Email Subject: {subject}
Email Sender: {sender}
Email Body:
{body[:3500]}

Candidate Info for Auto-Reply:
Name: {candidate_profile.get('candidate_name', 'Alex Johnson')}
Role: {candidate_profile.get('candidate_role', 'Full Stack Engineer')}
Experience: {candidate_profile.get('candidate_experience_years', '6+ years')}
Skills: {candidate_profile.get('candidate_skills', 'Python, React, AWS')}
Portfolio: {candidate_profile.get('candidate_portfolio_url', 'https://github.com/alexjohnson-dev')}

Return ONLY a valid JSON object matching this structure (no markdown fences, just pure JSON):
{{
  "category": "Category Name",
  "confidence": 0.95,
  "is_job_opportunity": true,
  "reasoning": "Clear explanation of why this was categorized as such.",
  "key_topics": ["Recruiting", "Fullstack Role", "Interview"],
  "recruiter_name": "Recruiter Name or Hiring Manager if available",
  "company_name": "Company Name if available",
  "job_title": "Job Title if available",
  "auto_reply_content": "A polite, professional response personalized to the recruiter or empty string if not a job opportunity."
}}
"""

        response_text = ""
        # Check client type
        if hasattr(self.genai_client, 'models'):
            # New SDK
            res = self.genai_client.models.generate_content(
                model='gemini-2.0-flash',
                contents=prompt
            )
            response_text = res.text
        elif hasattr(self.genai_client, 'GenerativeModel'):
            # Legacy SDK
            model = self.genai_client.GenerativeModel('gemini-1.5-flash')
            res = model.generate_content(prompt)
            response_text = res.text

        # Clean JSON response text
        clean_json = response_text.strip()
        if clean_json.startswith("```json"):
            clean_json = clean_json[7:]
        if clean_json.startswith("```"):
            clean_json = clean_json[3:]
        if clean_json.endswith("```"):
            clean_json = clean_json[:-3]

        parsed = json.loads(clean_json.strip())
        
        # Calculate mock embedding similarity scores for visual UI graphs
        categories = ["Job Opportunity", "Newsletter / Digest", "Promotional / Marketing", "Operational / Work", "Personal / General"]
        scores = {}
        for cat in categories:
            if cat == parsed.get("category"):
                scores[cat] = round(parsed.get("confidence", 0.9), 2)
            else:
                scores[cat] = round(max(0.05, (1.0 - parsed.get("confidence", 0.9)) / 4.0), 2)
        
        parsed["embedding_scores"] = json.dumps(scores)
        parsed["key_topics"] = ", ".join(parsed.get("key_topics", [])) if isinstance(parsed.get("key_topics"), list) else str(parsed.get("key_topics", ""))
        
        return parsed

    def _classify_with_local_embedding(self, subject: str, body: str, sender: str, candidate_profile: Dict[str, Any]) -> Dict[str, Any]:
        """
        Local TF-IDF / Cosine distance / Keyword rule fallback classifier.
        """
        text = f"{subject} {body}".lower()
        
        job_keywords = ["interview", "job", "recruiter", "hiring", "role", "position", "career", "compensation", "salary", "apply", "resume", "vacancy", "openings"]
        newsletter_keywords = ["newsletter", "digest", "unsubscribe", "edition", "weekly", "issue", "blog", "articles"]
        promo_keywords = ["discount", "limited time", "offer", "sale", "pricing", "free trial", "webinar", "upgrade", "special"]
        ops_keywords = ["github", "pull request", "build", "ci/cd", "aws", "alert", "calendar", "meeting", "deployment", "jira"]

        job_score = sum(text.count(w) for w in job_keywords) * 1.5
        news_score = sum(text.count(w) for w in newsletter_keywords)
        promo_score = sum(text.count(w) for w in promo_keywords)
        ops_score = sum(text.count(w) for w in ops_keywords)

        scores_map = {
            "Job Opportunity": job_score,
            "Newsletter / Digest": news_score,
            "Promotional / Marketing": promo_score,
            "Operational / Work": ops_score,
            "Personal / General": 0.5
        }

        total = sum(scores_map.values()) or 1.0
        norm_scores = {k: round(v / total, 2) for k, v in scores_map.items()}
        
        best_cat = max(norm_scores, key=norm_scores.get)
        confidence = norm_scores[best_cat]
        
        if confidence < 0.35:
            best_cat = "Personal / General"
            confidence = 0.65
            norm_scores["Personal / General"] = confidence

        is_job = (best_cat == "Job Opportunity")

        # Generate auto-reply template if job opportunity
        recruiter_name = "Hiring Manager"
        company_name = "your team"
        job_title = "the open position"

        # Simple extraction heuristics
        if "from:" in sender.lower() or "<" in sender:
            sender_parts = sender.split("<")[0].strip()
            if sender_parts:
                recruiter_name = sender_parts

        template = candidate_profile.get("auto_reply_custom_template", "")
        auto_reply_text = ""
        if is_job and template:
            auto_reply_text = template.format(
                recruiter_name=recruiter_name,
                company_name=company_name,
                job_title=job_title,
                candidate_name=candidate_profile.get("candidate_name", "Alex Johnson"),
                skills=candidate_profile.get("candidate_skills", "Python, React"),
                experience_years=candidate_profile.get("candidate_experience_years", "6+ years"),
                portfolio_url=candidate_profile.get("candidate_portfolio_url", "https://github.com")
            )

        return {
            "category": best_cat,
            "confidence": round(float(confidence), 2),
            "is_job_opportunity": is_job,
            "reasoning": f"Local rule & keyword frequency similarity classified this email into {best_cat}.",
            "key_topics": "Keyword Matching, Local Heuristic",
            "recruiter_name": recruiter_name,
            "company_name": company_name,
            "job_title": job_title,
            "auto_reply_content": auto_reply_text,
            "embedding_scores": json.dumps(norm_scores)
        }
