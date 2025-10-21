#!/usr/bin/env python3
"""
Simple Upwork Job Monitor and Notification Bot
Easy to set up and use - perfect for beginners!
"""

import requests
import time
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
import json
import os

class UpworkJobMonitor:
    def __init__(self):
        self.config = self.load_config()
        self.seen_jobs = set()
        
    def load_config(self):
        """Load configuration from config.json"""
        config_file = 'config.json'
        if not os.path.exists(config_file):
            self.create_sample_config()
            print(f"Created {config_file}. Please edit it with your settings!")
            exit(1)
            
        with open(config_file, 'r') as f:
            return json.load(f)
    
    def create_sample_config(self):
        """Create a sample configuration file"""
        sample_config = {
            "email": {
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "sender_email": "your-email@gmail.com",
                "sender_password": "your-app-password",
                "recipient_email": "your-email@gmail.com"
            },
            "search_keywords": [
                "python",
                "web development",
                "AI",
                "machine learning",
                "data analysis"
            ],
            "min_budget": 500,
            "check_interval_minutes": 30,
            "upwork_rss_feeds": [
                "https://www.upwork.com/ab/feed/jobs/rss?q=python&sort=recency",
                "https://www.upwork.com/ab/feed/jobs/rss?q=web+development&sort=recency"
            ]
        }
        
        with open('config.json', 'w') as f:
            json.dump(sample_config, f, indent=2)
    
    def send_email_notification(self, subject, body):
        """Send email notification about new jobs"""
        try:
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = self.config['email']['sender_email']
            msg['To'] = self.config['email']['recipient_email']
            
            server = smtplib.SMTP(
                self.config['email']['smtp_server'], 
                self.config['email']['smtp_port']
            )
            server.starttls()
            server.login(
                self.config['email']['sender_email'], 
                self.config['email']['sender_password']
            )
            server.send_message(msg)
            server.quit()
            
            print(f"✅ Email sent: {subject}")
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
    
    def check_rss_feeds(self):
        """Check RSS feeds for new jobs"""
        import feedparser
        
        new_jobs = []
        
        for feed_url in self.config['upwork_rss_feeds']:
            try:
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:5]:  # Check last 5 entries
                    job_id = entry.link
                    
                    if job_id not in self.seen_jobs:
                        # Check if job matches our criteria
                        if self.job_matches_criteria(entry):
                            new_jobs.append({
                                'title': entry.title,
                                'description': entry.description,
                                'link': entry.link,
                                'published': entry.published
                            })
                        
                        self.seen_jobs.add(job_id)
                        
            except Exception as e:
                print(f"❌ Error checking feed {feed_url}: {e}")
        
        return new_jobs
    
    def job_matches_criteria(self, job_entry):
        """Check if job matches our search criteria"""
        title = job_entry.title.lower()
        description = job_entry.description.lower()
        
        # Check keywords
        keyword_match = any(
            keyword.lower() in title or keyword.lower() in description
            for keyword in self.config['search_keywords']
        )
        
        # You can add budget checking here if RSS includes budget info
        # For now, just check keywords
        
        return keyword_match
    
    def format_job_notification(self, jobs):
        """Format job list for email notification"""
        if not jobs:
            return None, None
            
        subject = f"🎯 {len(jobs)} New Upwork Job{'s' if len(jobs) > 1 else ''} Found!"
        
        body = f"Found {len(jobs)} new job(s) matching your criteria:\n\n"
        
        for i, job in enumerate(jobs, 1):
            body += f"{i}. {job['title']}\n"
            body += f"   Link: {job['link']}\n"
            body += f"   Published: {job['published']}\n"
            body += f"   Description: {job['description'][:200]}...\n\n"
        
        body += "\n🚀 Happy freelancing!"
        
        return subject, body
    
    def run_monitor(self):
        """Main monitoring loop"""
        print("🤖 Starting Upwork Job Monitor...")
        print(f"⏰ Checking every {self.config['check_interval_minutes']} minutes")
        print(f"🔍 Keywords: {', '.join(self.config['search_keywords'])}")
        
        while True:
            try:
                print(f"\n🔍 Checking for new jobs... {datetime.now()}")
                
                new_jobs = self.check_rss_feeds()
                
                if new_jobs:
                    subject, body = self.format_job_notification(new_jobs)
                    if subject and body:
                        self.send_email_notification(subject, body)
                else:
                    print("📭 No new matching jobs found")
                
                # Wait before next check
                time.sleep(self.config['check_interval_minutes'] * 60)
                
            except KeyboardInterrupt:
                print("\n👋 Stopping job monitor...")
                break
            except Exception as e:
                print(f"❌ Error in main loop: {e}")
                time.sleep(60)  # Wait 1 minute before retrying

def main():
    """Main function"""
    print("🚀 Easy Upwork Job Monitor")
    print("=" * 40)
    
    # Install required packages if not present
    try:
        import feedparser
    except ImportError:
        print("Installing required package: feedparser")
        os.system("pip install feedparser")
        import feedparser
    
    monitor = UpworkJobMonitor()
    monitor.run_monitor()

if __name__ == "__main__":
    main()