# app/bonus/resend_alerts.py - Email Alert System
import os
import httpx
from typing import List, Dict
from datetime import datetime

class ResendAlerts:
    def __init__(self):
        self.api_key = os.getenv("RESEND_API_KEY")
        self.base_url = "https://api.resend.com"
        self.from_email = "alerts@graphshield.app"
    
    async def send_high_risk_alert(self, account_data: Dict) -> bool:
        """Send immediate email alert for HIGH risk accounts"""
        if not self.api_key:
            return False
        
        try:
            # Create HTML email content
            html_content = self._generate_alert_html(account_data)
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/emails",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "from": f"GraphShield <{self.from_email}>",
                        "to": ["fraud-team@unionbank.com"],
                        "subject": f"🚨 URGENT: High-Risk Fraud Alert - {account_data.get('account_id', 'Unknown')}",
                        "html": html_content
                    },
                    timeout=10
                )
                
                return response.status_code == 200
        except Exception as e:
            print(f"Failed to send alert email: {e}")
            return False
    
    def _generate_alert_html(self, account_data: Dict) -> str:
        """Generate professional HTML email content"""
        account_id = account_data.get('account_id', 'Unknown')
        score = account_data.get('score', 0)
        ai_summary = account_data.get('ai_summary', 'No AI analysis available')
        patterns = account_data.get('detectors_fired', [])
        
        pattern_list = ""
        for pattern in patterns[:5]:  # Top 5 patterns
            pattern_name = pattern.get('detector_name', 'Unknown').replace('_', ' ').title()
            confidence = pattern.get('confidence', 0)
            evidence = pattern.get('evidence', 'No evidence')
            pattern_list += f"""
            <div style="background: #f8f9fa; padding: 10px; margin: 5px 0; border-left: 4px solid #ef4444; border-radius: 4px;">
                <div style="font-weight: bold; color: #dc2626; margin-bottom: 5px;">
                    {pattern_name} (Confidence: {int(confidence * 100)}%)
                </div>
                <div style="font-size: 12px; color: #6b7280;">
                    {evidence}
                </div>
            </div>
            """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>GraphShield Fraud Alert</title>
        </head>
        <body style="font-family: Arial, sans-serif; background-color: #f3f4f6; margin: 0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
                
                <!-- Header -->
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0;">
                    <h1 style="margin: 0; font-size: 24px; font-weight: bold;">🚨 URGENT FRAUD ALERT</h1>
                    <p style="margin: 5px 0 0 0; font-size: 16px;">Account {account_id} - Risk Score: {score}/100</p>
                </div>
                
                <!-- Alert Details -->
                <div style="padding: 20px;">
                    <h2 style="color: #dc2626; border-bottom: 2px solid #fca5a5; padding-bottom: 10px;">
                        📊 Risk Analysis Details
                    </h2>
                    
                    <div style="background: #fef2f2; padding: 15px; border-radius: 6px; margin: 15px 0;">
                        <h3 style="color: #059669; margin-top: 0;">🤖 AI Analysis Summary</h3>
                        <p style="line-height: 1.6; color: #374151;">{ai_summary}</p>
                    </div>
                    
                    <h2 style="color: #dc2626; border-bottom: 2px solid #fca5a5; padding-bottom: 10px;">
                        🔍 Detected Fraud Patterns
                    </h2>
                    
                    {pattern_list}
                </div>
                
                <!-- Action Required -->
                <div style="background: #fee2e2; padding: 20px; border-radius: 6px; margin: 15px 0;">
                    <h3 style="color: #dc2626; margin-top: 0;">⚡ Immediate Action Required</h3>
                    <ul style="color: #374151; line-height: 1.6;">
                        <li>Review full account details in GraphShield Dashboard</li>
                        <li>Generate STR PDF for FIU-IND submission</li>
                        <li>Consider immediate account freezing if patterns confirm fraud</li>
                    </ul>
                </div>
                
                <!-- Dashboard Link -->
                <div style="text-align: center; padding: 20px; background: #1f2937; margin: 0 -20px -20px -20px; border-radius: 0 0 8px 8px;">
                    <a href="http://localhost:3000" style="background: #3b82f6; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block;">
                        🛡️ Open GraphShield Dashboard
                    </a>
                </div>
                
            </div>
            
            <!-- Footer -->
            <div style="text-align: center; padding: 20px; color: #6b7280; font-size: 12px;">
                <p>This alert was generated by GraphShield AI Fraud Detection System</p>
                <p>Generated: {datetime.now().strftime('%d %B %Y at %I:%M %p')}</p>
            </div>
        </body>
        </html>
        """
    
    async def send_weekly_report(self, weekly_stats: Dict) -> bool:
        """Send weekly fraud detection summary report"""
        if not self.api_key:
            return False
        
        try:
            html_content = self._generate_weekly_html(weekly_stats)
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/emails",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "from": f"GraphShield Reports <{self.from_email}>",
                        "to": ["management@unionbank.com"],
                        "subject": f"📊 Weekly Fraud Detection Report - {datetime.now().strftime('%d %B %Y')}",
                        "html": html_content
                    },
                    timeout=10
                )
                
                return response.status_code == 200
        except Exception as e:
            print(f"Failed to send weekly report: {e}")
            return False
    
    def _generate_weekly_html(self, stats: Dict) -> str:
        """Generate weekly report HTML content"""
        total_cases = stats.get('total_cases', 0)
        high_risk = stats.get('high_risk_count', 0)
        top_pattern = stats.get('most_common_pattern', 'None')
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>GraphShield Weekly Report</title>
        </head>
        <body style="font-family: Arial, sans-serif; background: #f8fafc; margin: 0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background: white; border-radius: 8px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
                
                <div style="background: #1f2937; color: white; padding: 20px; border-radius: 8px 8px 0 0;">
                    <h1 style="margin: 0; font-size: 24px;">📊 Weekly Fraud Detection Report</h1>
                    <p>{datetime.now().strftime('%d %B %Y')}</p>
                </div>
                
                <div style="padding: 20px;">
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 20px; margin-bottom: 20px;">
                        <div style="background: #dbeafe; padding: 20px; border-radius: 6px; text-align: center;">
                            <h3 style="color: #1e40af; margin: 0;">{total_cases}</h3>
                            <p style="color: #64748b;">Total Cases</p>
                        </div>
                        <div style="background: #fee2e2; padding: 20px; border-radius: 6px; text-align: center;">
                            <h3 style="color: #dc2626; margin: 0;">{high_risk}</h3>
                            <p style="color: #6b7280;">High Risk Cases</p>
                        </div>
                        <div style="background: #d1fae5; padding: 20px; border-radius: 6px; text-align: center;">
                            <h3 style="color: #059669; margin: 0;">{top_pattern}</h3>
                            <p style="color: #6b7280;">Most Common Pattern</p>
                        </div>
                    </div>
                </div>
                
            </div>
        </body>
        </html>
        """

# Singleton instance
resend_alerts = ResendAlerts()

async def send_urgent_alert(account_data: Dict):
    """Send immediate alert for HIGH risk cases"""
    return await resend_alerts.send_high_risk_alert(account_data)

async def send_weekly_summary(weekly_stats: Dict):
    """Send weekly fraud detection summary"""
    return await resend_alerts.send_weekly_report(weekly_stats)
