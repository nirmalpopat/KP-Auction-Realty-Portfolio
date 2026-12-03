#!/usr/bin/env python3
"""
send_workflow_failure_alert.py - GitHub Actions Failure Email Dispatcher
Sends clean, professional, easy-to-understand failure alerts via SMTP (Gmail)
whenever a CI/CD pipeline or daily scheduled job encounters a failure.
"""

import os
import sys
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime, timezone, timedelta

try:
    import winreg
except ImportError:
    winreg = None


def get_credential(name, default=""):
    val = os.environ.get(name)
    if val:
        return val.strip()
    if winreg:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as k:
                v, _ = winreg.QueryValueEx(k, name)
                if v:
                    return str(v).strip()
        except Exception:
            pass
    return default


def main():
    email_user = get_credential("EMAIL_HOST_USER")
    email_pass = get_credential("EMAIL_HOST_PASSWORD").replace(" ", "")
    email_host = os.environ.get("EMAIL_HOST", "smtp.gmail.com").strip()
    email_port = int(os.environ.get("EMAIL_PORT", "587"))

    # Recipients (defaults to project owner & alerts inbox)
    raw_recipients = os.environ.get(
        "ALERT_RECIPIENT_EMAIL",
        f"nirmalpopatpre@gmail.com, {email_user}" if email_user else "nirmalpopatpre@gmail.com",
    )
    recipients = [r.strip() for r in raw_recipients.replace(";", ",").split(",") if r.strip()]

    # GitHub Context Variables
    workflow_name = os.environ.get("WORKFLOW_NAME") or os.environ.get("GITHUB_WORKFLOW") or "GitHub Action Workflow"
    job_name = os.environ.get("JOB_NAME") or "Pipeline Job"
    run_id = os.environ.get("GITHUB_RUN_ID") or "N/A"
    server_url = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
    repository = os.environ.get("GITHUB_REPOSITORY", "nirmalpopatpre-coder/KP-Auction-Realty")
    run_url = os.environ.get("RUN_URL") or f"{server_url}/{repository}/actions/runs/{run_id}"
    ref_name = os.environ.get("REF_NAME") or os.environ.get("GITHUB_REF_NAME") or "main"
    sha = (os.environ.get("COMMIT_SHA") or os.environ.get("GITHUB_SHA") or "HEAD")[:7]
    commit_msg = os.environ.get("COMMIT_MSG") or "Automated execution"
    event_name = os.environ.get("GITHUB_EVENT_NAME") or "event"
    error_details = os.environ.get("ERROR_DETAILS", "").strip()

    # Time in IST (UTC + 5:30)
    now_utc = datetime.now(timezone.utc)
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    now_ist = now_utc.astimezone(ist_tz)
    time_str = now_ist.strftime("%d %b %Y, %I:%M %p IST")

    event_labels = {
        "schedule": "⏰ Daily Scheduled Automation Run",
        "push": "🚀 Code Push / Deployment Trigger",
        "pull_request": "🔀 Pull Request Verification",
        "workflow_dispatch": "👤 Manual Workflow Dispatch",
    }
    trigger_desc = event_labels.get(event_name, f"Triggered by {event_name}")

    if not email_user or not email_pass:
        print(f"[AlertNotifier] EMAIL_HOST_USER or EMAIL_HOST_PASSWORD not provided.")
        print(f"[AlertNotifier] Mock Alert for {workflow_name} - {trigger_desc} at {run_url}")
        return 0

    subject = f"🚨 [FAILURE ALERT] {workflow_name} Failed on {ref_name} ({sha})"

    err_summary_text = f"Error Summary:\n{error_details}\n\n" if error_details else ""
    err_summary_html = f'''<!-- Error Box -->
      <div style="background: #1e293b; border-radius: 8px; padding: 14px 16px; margin-bottom: 24px; color: #f87171; font-family: monospace; font-size: 12px; overflow-x: auto; white-space: pre-wrap;">
{error_details}
</div>''' if error_details else ""

    text_body = f"""=======================================================
KP AUCTION REALTY — GITHUB ACTION FAILURE ALERT
=======================================================

A pipeline or daily automated job has failed:

• Workflow: {workflow_name}
• Job: {job_name}
• Trigger: {trigger_desc}
• Branch: {ref_name}
• Commit: {sha} ({commit_msg})
• Time: {time_str}

Direct Link to View Failure Logs:
{run_url}

{err_summary_text}Recommended Next Steps:
1. Open the URL above to inspect the step error logs.
2. If this was caused by an external portal IP block, re-run failed jobs from GitHub UI.
3. If this was code-related, review the recent commit.

—
KP Auction Realty Automated CI/CD Monitoring
"""

    html_body = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{subject}</title>
</head>
<body style="margin: 0; padding: 24px 12px; background-color: #f1f5f9; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #0f172a;">
  <div style="max-width: 600px; margin: 0 auto; background: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 16px rgba(0,0,0,0.08); border: 1px solid #e2e8f0;">

    <!-- Header Banner -->
    <div style="background: #0A1628; padding: 24px; text-align: center; border-bottom: 3px solid #D4AF37;">
      <h1 style="color: #ffffff; margin: 0 0 6px 0; font-size: 20px; font-weight: 800; letter-spacing: 0.5px;">
        🏛️ KP AUCTION REALTY
      </h1>
      <p style="color: #F6D16B; margin: 0; font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">
        Automated CI/CD & Scraper Alert
      </p>
    </div>

    <!-- Main Alert Container -->
    <div style="padding: 28px 24px;">

      <!-- Big Red Status Badge -->
      <div style="background: #fef2f2; border: 1px solid #fecaca; border-left: 5px solid #ef4444; border-radius: 8px; padding: 14px 18px; margin-bottom: 22px;">
        <div style="display: flex; align-items: center; gap: 8px;">
          <span style="font-size: 18px;">❌</span>
          <strong style="color: #991b1b; font-size: 15px;">Workflow Execution Failed</strong>
        </div>
        <p style="margin: 6px 0 0 0; color: #7f1d1d; font-size: 13px; line-height: 1.4;">
          The workflow <strong>{workflow_name}</strong> encountered an error during automated execution.
        </p>
      </div>

      <!-- Execution Details Card -->
      <div style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px; margin-bottom: 24px;">
        <table style="width: 100%; border-collapse: collapse; font-size: 13px;">
          <tr>
            <td style="padding: 6px 0; color: #64748b; width: 110px; font-weight: 600;">Workflow:</td>
            <td style="padding: 6px 0; color: #0f172a; font-weight: 700;">{workflow_name}</td>
          </tr>
          <tr>
            <td style="padding: 6px 0; color: #64748b; font-weight: 600;">Trigger:</td>
            <td style="padding: 6px 0; color: #0f172a;">{trigger_desc}</td>
          </tr>
          <tr>
            <td style="padding: 6px 0; color: #64748b; font-weight: 600;">Branch / Tag:</td>
            <td style="padding: 6px 0; color: #0f172a; font-family: monospace; font-weight: 600;">{ref_name}</td>
          </tr>
          <tr>
            <td style="padding: 6px 0; color: #64748b; font-weight: 600;">Commit:</td>
            <td style="padding: 6px 0; color: #0f172a; font-family: monospace;">{sha} — <span style="font-family: inherit; color: #475569;">{commit_msg[:50]}</span></td>
          </tr>
          <tr>
            <td style="padding: 6px 0; color: #64748b; font-weight: 600;">Time (IST):</td>
            <td style="padding: 6px 0; color: #0f172a;">{time_str}</td>
          </tr>
        </table>
      </div>

      {err_summary_html}

      <!-- Action Button -->
      <div style="text-align: center; margin: 28px 0 20px 0;">
        <a href="{run_url}" target="_blank" style="display: inline-block; background: #0A1628; color: #F5EBD6; text-decoration: none; font-size: 14px; font-weight: 700; padding: 14px 28px; border-radius: 10px; border: 1px solid #D4AF37; box-shadow: 0 4px 12px rgba(10,22,40,0.2);">
          🔍 View Failed Job Logs on GitHub ↗
        </a>
      </div>

      <!-- Helper Tips -->
      <div style="border-top: 1px solid #e2e8f0; padding-top: 18px; margin-top: 18px; font-size: 12px; color: #64748b; line-height: 1.5;">
        <strong style="color: #334155;">Troubleshooting Tips:</strong>
        <ul style="margin: 6px 0 0 0; padding-left: 20px;">
          <li>Click the button above to view which specific test or step caused the failure.</li>
          <li>For scraper runs: External portal Cloudflare or datacenter blocks can be re-run directly via GitHub Actions UI.</li>
          <li>If new code was pushed, check your git log with <code>git log -n 1</code>.</li>
        </ul>
      </div>

    </div>

    <!-- Footer -->
    <div style="background: #f8fafc; padding: 14px 24px; text-align: center; border-top: 1px solid #e2e8f0; font-size: 11px; color: #94a3b8;">
      KP Auction Realty • Institutional Distressed Asset Intelligence Platform
    </div>

  </div>
</body>
</html>
"""

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"KP Auction Realty Alerts <{email_user}>"
    msg["To"] = ", ".join(recipients)

    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        context = ssl.create_default_context()
        print(f"[AlertNotifier] Connecting to SMTP server {email_host}:{email_port}...")
        with smtplib.SMTP(email_host, email_port, timeout=25) as server:
            server.ehlo()
            server.starttls(context=context)
            server.ehlo()
            server.login(email_user, email_pass)
            server.sendmail(email_user, recipients, msg.as_string())
        print(f"[AlertNotifier] ✅ Failure alert successfully sent to: {', '.join(recipients)}")
        return 0
    except Exception as e:
        print(f"[AlertNotifier] ❌ Warning: Could not send failure alert email via SMTP: {e}")
        return 0


if __name__ == "__main__":
    sys.exit(main())
